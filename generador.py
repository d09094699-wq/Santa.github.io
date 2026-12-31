import os
import time
import random
import re
from io import BytesIO
from datetime import datetime
from PIL import Image
from google import genai
from google.genai.errors import APIError

CARPETA_ARTICULOS = "articulos"
CARPETA_IMAGENES = os.path.join(CARPETA_ARTICULOS, "imagenes")
ARCHIVO_HISTORIAL = "historial.txt"

MODELOS_TEXTO = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3-flash"
]

CATEGORIAS = [
    "Curiosidades sorprendentes de la ciencia y el espacio",
    "Trucos ocultos de tecnología y celulares Android",
    "Herramientas gratuitas de Inteligencia Artificial poco conocidas",
    "Datos históricos increíbles que parecen mentira",
    "Consejos prácticos de productividad y ahorro de tiempo"
]

os.makedirs(CARPETA_IMAGENES, exist_ok=True)
client = genai.Client()

def cargar_historial():
    if not os.path.exists(ARCHIVO_HISTORIAL):
        return []
    with open(ARCHIVO_HISTORIAL, "r", encoding="utf-8") as f:
        return [linea.strip() for linea in f if linea.strip()]

def guardar_historial(titulo):
    with open(ARCHIVO_HISTORIAL, "a", encoding="utf-8") as f:
        f.write(titulo + "\n")

def generar_texto_con_reintentos(prompt, intentos_por_modelo=3, espera=10):
    for modelo_actual in MODELOS_TEXTO:
        for i in range(intentos_por_modelo):
            try:
                print(f"Generando texto con {modelo_actual} (intento {i+1})...")
                res = client.models.generate_content(model=modelo_actual, contents=prompt)
                if res.text:
                    return res.text
            except APIError as e:
                print(f"[{modelo_actual}] Error {e.code}: {e.message}")
                if e.code == 404:
                    break
                time.sleep(espera)
            except Exception as e:
                print(f"[{modelo_actual}] Error: {e}")
                time.sleep(espera)
    return None

def generar_imagen_articulo(titulo, nombre_base):
    prompt_img = f"Editorial digital illustration, modern, vibrant, high quality, no text, about: {titulo}"
    ruta_img = os.path.join(CARPETA_IMAGENES, f"{nombre_base}.jpg")
    
    try:
        print("Probando generar imagen con Imagen 3...")
        res = client.models.generate_images(
            model="imagen-3.0-generate-002",
            prompt=prompt_img,
            config={"number_of_images": 1, "output_mime_type": "image/jpeg"}
        )
        if res.generated_images:
            img = Image.open(BytesIO(res.generated_images[0].image.image_bytes)).convert("RGB")
            img.thumbnail((800, 450))
            img.save(ruta_img, "JPEG", quality=82, optimize=True)
            print("Imagen 3 generada y optimizada con éxito.")
            return f"imagenes/{nombre_base}.jpg"
    except Exception as e1:
        print(f"Imagen 3 no disponible ({e1}), probando Gemini Image...")
        try:
            res = client.models.generate_content(
                model="gemini-2.5-flash-image",
                contents=prompt_img
            )
            for part in res.candidates[0].content.parts:
                if part.inline_data:
                    img = Image.open(BytesIO(part.inline_data.data)).convert("RGB")
                    img.thumbnail((800, 450))
                    img.save(ruta_img, "JPEG", quality=82, optimize=True)
                    print("Gemini Image generada con éxito.")
                    return f"imagenes/{nombre_base}.jpg"
        except Exception as e2:
            print(f"Detalle error imagen: {e2}")
    return None

def limpiar_nombre_archivo(texto):
    texto = texto.lower()
    texto = re.sub(r'[^a-z0-9]+', '-', texto)
    return texto.strip('-')[:60]

def actualizar_index():
    archivos = sorted([f for f in os.listdir(CARPETA_ARTICULOS) if f.endswith(".html")], reverse=True)
    enlaces = ""
    for archivo in archivos[:30]:
        ruta = os.path.join(CARPETA_ARTICULOS, archivo)
        with open(ruta, "r", encoding="utf-8") as fa:
            m = re.search(r'<title>(.*?)</title>', fa.read(), re.IGNORECASE)
        titulo_limpio = m.group(1) if m else archivo.replace(".html", "").replace("-", " ").capitalize()
        enlaces += f'<li><a href="{CARPETA_ARTICULOS}/{archivo}">{titulo_limpio}</a></li>\n'

    html_index = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <script src="https://quge5.com" data-zone="329971" async data-cfasync="false"></script>
    <meta name="monetag" content="bb67e8d572786e74a47578394ac5fdbd">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Descubrimientos y Guías Diarias</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 750px; margin: auto; padding: 20px; line-height: 1.6; color: #222; }}
        h1 {{ color: #111; border-bottom: 2px solid #0066cc; padding-bottom: 10px; }}
        ul {{ list-style: none; padding: 0; }}
        li {{ margin: 12px 0; padding: 14px; background: #f9f9f9; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
        a {{ text-decoration: none; color: #0066cc; font-weight: bold; font-size: 1.1em; }}
    </style>
</head>
<body>
    <h1>Artículos Recientes</h1>
    <ul>
        {enlaces}
    </ul>
</body>
</html>"""
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html_index)

def main():
    historial = cargar_historial()
    categoria = random.choice(CATEGORIAS)
    evitar = ", ".join(historial[-15:]) if historial else "ninguno"

    prompt = f"""
    Escribe un artículo interesante, fácil de leer y bien estructurado en español.
    Categoría: {categoria}.
    Temas que NO debes repetir: {evitar}.

    Usa este formato exacto:
    TITULO: Escribe un título irresistible de máximo 12 palabras que genere mucha curiosidad (usa números, secretos útiles, advertencias o beneficios claros; nunca lo dejes incompleto)
    CONTENIDO:
    <p>Primer párrafo...</p>
    <h2>Subtítulo</h2>
    <p>Más contenido...</p>
    """

    respuesta = generar_texto_con_reintentos(prompt)
    if not respuesta:
        print("Error: Ningún modelo devolvió respuesta.")
        return

    match_titulo = re.search(r'TITULO:\s*(.+)', respuesta, re.IGNORECASE)
    match_contenido = re.search(r'CONTENIDO:\s*(.+)', respuesta, re.IGNORECASE | re.DOTALL)

    if match_titulo and match_contenido:
        titulo = match_titulo.group(1).replace("*", "").strip()
        cuerpo = match_contenido.group(1).replace("```html", "").replace("```", "").strip()
    else:
        lineas = [l.strip() for l in respuesta.strip().split("\n") if l.strip()]
        titulo = lineas[0].replace("#", "").replace("*", "").strip()[:90]
        cuerpo = "\n".join(lineas[1:])

    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    nombre_base = f"{fecha_hoy}-{limpiar_nombre_archivo(titulo)}"
    nombre_archivo = f"{nombre_base}.html"
    ruta_completa = os.path.join(CARPETA_ARTICULOS, nombre_archivo)

    ruta_relativa_img = generar_imagen_articulo(titulo, nombre_base)
    bloque_img = f'<img src="{ruta_relativa_img}" alt="{titulo}" style="width:100%; max-height:420px; object-fit:cover; border-radius:10px; margin:15px 0;">' if ruta_relativa_img else ""
    meta_og_img = f'<meta property="og:image" content="https://github.io{ruta_relativa_img}">' if ruta_relativa_img else ""

    html_articulo = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <script src="https://quge5.com" data-zone="329971" async data-cfasync="false"></script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{titulo}</title>
    <meta property="og:title" content="{titulo}">
    {meta_og_img}
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 750px; margin: auto; padding: 20px; line-height: 1.7; color: #222; }}
        h1 {{ color: #111; line-height: 1.3; }}
        h2 {{ color: #0066cc; margin-top: 25px; }}
        .volver {{ display: inline-block; margin-bottom: 15px; color: #555; text-decoration: none; font-weight: bold; }}
    </style>
</head>
<body>
    <a class="volver" href="../index.html">← Volver al inicio</a>
    <h1>{titulo}</h1>
    {bloque_img}
    {cuerpo}
    <br>
    <a class="volver" href="../index.html">← Ver más artículos</a>
</body>
</html>"""

    with open(ruta_completa, "w", encoding="utf-8") as f:
        f.write(html_articulo)

    guardar_historial(titulo)
    actualizar_index()
    print(f"Artículo creado con éxito: {titulo}")

if __name__ == "__main__":
    main()

import os
import re
import urllib.request
import urllib.parse
import json

TOKEN = os.environ.get("TG_BOT_TOKEN")
CHAT_ID = os.environ.get("TG_CHAT_ID")
BASE_URL = "https://" + "d09094699-wq.github.io" + "/Santa.github.io"

def enviar_ultimo_articulo():
    if not TOKEN or not CHAT_ID:
        print("Faltan TG_BOT_TOKEN o TG_CHAT_ID en ~/.bashrc")
        return

    archivos = sorted([f for f in os.listdir("articulos") if f.endswith(".html")], reverse=True)
    if not archivos:
        return

    ultimo = archivos[0]
    nombre_base = ultimo.replace(".html", "")
    ruta_html = os.path.join("articulos", ultimo)
    ruta_img_local = os.path.join("articulos", "imagenes", f"{nombre_base}.jpg")

    with open(ruta_html, "r", encoding="utf-8") as f:
        contenido = f.read()

    match = re.search(r'<title>(.*?)</title>', contenido, re.IGNORECASE)
    titulo = match.group(1).strip() if match else ultimo[11:].replace(".html", "").replace("-", " ").capitalize()
    enlace = f"{BASE_URL}/articulos/{ultimo}"

    mensaje = (
        f"🔥 <b>{titulo}</b>\n\n"
        f"👉 Conoce todos los detalles aquí:\n"
        f"{enlace}"
    )

    try:
        if os.path.exists(ruta_img_local):
            url_foto = f"{BASE_URL}/articulos/imagenes/{nombre_base}.jpg"
            url_api = "https://" + "api.telegram.org" + f"/bot{TOKEN}/sendPhoto"
            datos = urllib.parse.urlencode({
                "chat_id": CHAT_ID,
                "photo": url_foto,
                "caption": mensaje,
                "parse_mode": "HTML"
            }).encode("utf-8")
        else:
            url_api = "https://" + "api.telegram.org" + f"/bot{TOKEN}/sendMessage"
            datos = urllib.parse.urlencode({
                "chat_id": CHAT_ID,
                "text": mensaje,
                "parse_mode": "HTML"
            }).encode("utf-8")

        req = urllib.request.Request(url_api, data=datos)
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            if res.get("ok"):
                print(f"Publicado en Telegram con éxito: {titulo}")
    except Exception as e:
        print(f"Error al enviar a Telegram: {e}")

if __name__ == "__main__":
    enviar_ultimo_articulo()

import os
import urllib.request
import urllib.parse
import json

TOKEN = os.environ.get("TG_BOT_TOKEN")
CHAT_ID = os.environ.get("TG_CHAT_ID")
BASE_URL = "https://d09094699-wq.github.io/Santa.github.io"

def enviar_ultimo_articulo():
    if not TOKEN or not CHAT_ID:
        print("Faltan TG_BOT_TOKEN o TG_CHAT_ID en ~/.bashrc")
        return

    archivos = sorted([f for f in os.listdir("articulos") if f.endswith(".html")], reverse=True)
    if not archivos:
        print("No hay artículos en la carpeta.")
        return

    ultimo = archivos[0]
    titulo = ultimo[11:].replace(".html", "").replace("-", " ").capitalize()
    enlace = f"{BASE_URL}/articulos/{ultimo}"

    mensaje = (
        f"🔥 <b>{titulo}</b>\n\n"
        f"👉 Conoce todos los detalles aquí:\n"
        f"{enlace}"
    )

    url_api = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    datos = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": mensaje,
        "parse_mode": "HTML"
    }).encode("utf-8")

    try:
        req = urllib.request.Request(url_api, data=datos)
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            if res.get("ok"):
                print(f"Publicado en Telegram con éxito: {titulo}")
    except urllib.error.HTTPError as e:
        print(f"Error HTTP {e.code}: {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"Error de conexión: {e}")

if __name__ == "__main__":
    enviar_ultimo_articulo()

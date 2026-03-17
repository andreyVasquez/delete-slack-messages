"""
=============================================================
 Eliminar todos tus mensajes de un canal de Slack
=============================================================

 REQUISITOS:
   pip install slack-sdk

 CONFIGURACIÓN:
   1. Ve a https://api.slack.com/apps y crea una app.
   2. En "OAuth & Permissions", añade estos scopes:
      - channels:history  (leer mensajes de canales públicos)
      - groups:history     (leer mensajes de canales privados)
      - chat:write         (eliminar mensajes)
      - users:read         (obtener tu user ID)
   3. Instala la app en tu workspace y copia el "User OAuth Token"
      (empieza con xoxp-...).
   4. Rellena las variables SLACK_TOKEN y CHANNEL_ID abajo.

 USO:
   python delete_slack_messages.py
=============================================================
"""

import time
import sys
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

# ─────────────── CONFIGURACIÓN ───────────────
SLACK_TOKEN = "xoxp-YOUR-TOKEN-HERE"       # Tu User OAuth Token
CHANNEL_ID  = "C0XXXXXXXXX"               # ID del canal (clic derecho en el canal → "Copy link" o "View channel details")
# ──────────────────────────────────────────────

DRY_RUN = False  # Cambiar a True para solo contar mensajes sin eliminarlos

client = WebClient(token=SLACK_TOKEN)


def get_my_user_id() -> str:
    """Obtiene el user ID del dueño del token."""
    response = client.auth_test()
    return response["user_id"]


def fetch_messages(channel_id: str, user_id: str) -> list:
    """Recupera todos los mensajes del usuario en el canal (paginado)."""
    messages = []
    cursor = None

    while True:
        try:
            response = client.conversations_history(
                channel=channel_id,
                cursor=cursor,
                limit=200,
            )
        except SlackApiError as e:
            print(f"❌ Error al leer historial: {e.response['error']}")
            sys.exit(1)

        for msg in response.get("messages", []):
            # Solo mensajes normales del usuario (no bot messages, etc.)
            if msg.get("user") == user_id and msg.get("subtype") is None:
                messages.append(msg["ts"])

        cursor = response.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            break

    return messages


def delete_messages(channel_id: str, timestamps: list):
    """Elimina los mensajes uno por uno respetando el rate limit."""
    total = len(timestamps)
    deleted = 0
    errors = 0

    for i, ts in enumerate(timestamps, 1):
        if DRY_RUN:
            print(f"  [DRY RUN] {i}/{total} — se eliminaría mensaje {ts}")
            continue

        try:
            client.chat_delete(channel=channel_id, ts=ts)
            deleted += 1
            print(f"  ✅ {i}/{total} — eliminado ({ts})")
        except SlackApiError as e:
            error = e.response["error"]
            if error == "ratelimited":
                retry_after = int(e.response.headers.get("Retry-After", 3))
                print(f"  ⏳ Rate limit alcanzado, esperando {retry_after}s...")
                time.sleep(retry_after)
                # Reintentar
                try:
                    client.chat_delete(channel=channel_id, ts=ts)
                    deleted += 1
                    print(f"  ✅ {i}/{total} — eliminado (reintento) ({ts})")
                except SlackApiError:
                    errors += 1
                    print(f"  ❌ {i}/{total} — falló tras reintento ({ts})")
            else:
                errors += 1
                print(f"  ❌ {i}/{total} — error: {error} ({ts})")

        # Pausa entre peticiones para evitar rate limits
        time.sleep(1.2)

    return deleted, errors


def main():
    print("🔍 Obteniendo tu usuario...")
    user_id = get_my_user_id()
    print(f"   Tu user ID: {user_id}\n")

    print(f"📨 Buscando tus mensajes en el canal {CHANNEL_ID}...")
    timestamps = fetch_messages(CHANNEL_ID, user_id)
    print(f"   Encontrados: {len(timestamps)} mensajes\n")

    if not timestamps:
        print("🎉 No hay mensajes para eliminar.")
        return

    if DRY_RUN:
        print("⚠️  Modo DRY RUN activado (no se eliminará nada).\n")
    else:
        confirm = input(f"⚠️  ¿Eliminar {len(timestamps)} mensajes? (s/N): ")
        if confirm.lower() not in ("s", "si", "sí", "y", "yes"):
            print("Cancelado.")
            return
        print()

    print("🗑️  Eliminando mensajes...")
    deleted, errors = delete_messages(CHANNEL_ID, timestamps)

    print(f"\n{'─' * 40}")
    print(f"  Total encontrados : {len(timestamps)}")
    print(f"  Eliminados        : {deleted}")
    print(f"  Errores           : {errors}")
    print(f"{'─' * 40}")
    print("✅ Proceso completado.")


if __name__ == "__main__":
    main()

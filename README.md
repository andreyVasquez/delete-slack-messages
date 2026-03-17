# 🗑️ Slack Message Deleter
Script de Python para eliminar todos los mensajes que hayas enviado en un canal, grupo o DM de Slack.
---
## Requisitos
- Python 3.x
- Librería `slack-sdk`
- Una Slack App con los permisos necesarios
---
## Instalación
### 1. Instalar Python
#### macOS
Mac generalmente ya trae Python. Abre **Terminal** (`Cmd + Espacio` → escribe "Terminal") y verifica:
```bash
python3 --version
```
Si no lo tienes, descárgalo desde [python.org/downloads](https://www.python.org/downloads/) e instala el `.pkg`.
#### Windows
1. Descarga Python desde [python.org/downloads](https://www.python.org/downloads/).
2. **Marca la casilla "Add Python to PATH"** durante la instalación.
3. Abre **CMD** (busca "cmd" en el menú inicio) y verifica:
```bash
python --version
```
### 2. Instalar la librería de Slack
#### macOS
```bash
pip3 install slack-sdk
```
Si da error de permisos:
```bash
pip3 install slack-sdk --user
```
#### Windows
```bash
pip install slack-sdk
```
---
## Configurar la App de Slack
### 3. Crear la App
1. Ve a **[api.slack.com/apps](https://api.slack.com/apps)** e inicia sesión.
2. Haz clic en **"Create New App"** → **"From scratch"**.
3. Ponle un nombre (ej: "Borrar mensajes"), selecciona tu workspace y haz clic en **"Create App"**.
### 4. Agregar permisos
1. En el menú izquierdo ve a **"OAuth & Permissions"**.
2. Baja hasta **"User Token Scopes"** y agrega los siguientes permisos con **"Add an OAuth Scope"**:
| Scope | Para qué sirve |
|---|---|
| `channels:history` | Leer mensajes de canales públicos |
| `groups:history` | Leer mensajes de canales privados |
| `mpim:history` | Leer mensajes de grupos DM (multi-persona) |
| `im:history` | Leer mensajes de DMs individuales |
| `chat:write` | Eliminar mensajes |
| `users:read` | Obtener tu user ID |
> **Nota:** Si solo vas a usar el script en canales públicos, `channels:history` es suficiente.
> Para grupos de mensajes directos (multi-person DMs), necesitas `mpim:history`.
### 5. Instalar la App en tu Workspace
1. Sube a la parte de arriba de "OAuth & Permissions".
2. Haz clic en **"Install to Workspace"** → **"Permitir"**.
3. Copia el **User OAuth Token** que aparece (empieza con `xoxp-...`).
> ⚠️ Si agregas permisos después de instalar, debes hacer clic en **"Reinstall to Workspace"** y copiar el nuevo token.
---
## Configurar el Script
### 6. Obtener el ID del canal / grupo
1. Abre **Slack** (app de escritorio o web).
2. Haz clic en el nombre del canal o grupo en la parte superior → se abren los detalles.
3. Hasta abajo verás el **Channel ID** (algo como `C07XXXXXXXX`). Cópialo.
### 7. Editar el script
Abre `delete_slack_messages.py` con cualquier editor de texto y modifica estas dos líneas:
```python
SLACK_TOKEN = "xoxp-TU-TOKEN-AQUI"       # Pega tu User OAuth Token
CHANNEL_ID  = "C0XXXXXXXXX"               # Pega el ID del canal o grupo
```
Guarda el archivo.
---
## Uso
### 8. Ejecutar el script
#### macOS
```bash
cd ~/Downloads
python3 delete_slack_messages.py
```
#### Windows
```bash
cd %USERPROFILE%\Downloads
python delete_slack_messages.py
```
> Ajusta la ruta si guardaste el archivo en otra carpeta.
### 9. Confirmar la eliminación
El script mostrará cuántos mensajes encontró y te pedirá confirmación:
```
🔍 Obteniendo tu usuario...
   Tu user ID: U06XXXXXXXX
📨 Buscando tus mensajes en el canal C07XXXXXXXX...
   Encontrados: 42 mensajes
⚠️  ¿Eliminar 42 mensajes? (s/N): s
🗑️  Eliminando mensajes...
  ✅ 1/42 — eliminado
  ✅ 2/42 — eliminado
  ...
```
Escribe `s` y presiona **Enter** para confirmar.
---
## Modo Dry Run (Prueba sin eliminar)
Si quieres ver cuántos mensajes se eliminarían sin borrar nada, cambia esta línea en el script:
```python
DRY_RUN = True
```
Ejecuta el script normalmente y solo contará los mensajes.
---
## Solución de Errores
| Error | Causa | Solución |
|---|---|---|
| `missing_scope` | Faltan permisos en la app | Agrega los scopes faltantes, reinstala la app y copia el nuevo token |
| `channel_not_found` | ID del canal incorrecto | Verifica el Channel ID en los detalles del canal |
| `invalid_auth` | Token incorrecto o expirado | Reinstala la app y copia el nuevo token |
| `ratelimited` | Demasiadas peticiones | El script maneja esto automáticamente con pausas |
| `cant_delete_message` | No tienes permiso para borrar | Solo puedes borrar tus propios mensajes |
---
## Notas
- Solo se eliminan **tus mensajes** (no los de otros usuarios).
- El script hace una pausa de ~1.2 segundos entre cada eliminación para respetar los rate limits de Slack.
- Los mensajes de bots, system messages y archivos compartidos no se eliminan.
- Una vez eliminados, **los mensajes no se pueden recuperar**.

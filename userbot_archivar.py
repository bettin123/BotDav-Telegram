import os
from pathlib import Path
from dotenv import load_dotenv
from telethon import TelegramClient, events
from openai import OpenAI

# Cargar variables de entorno
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

# Credenciales de my.telegram.org
API_ID = int(os.getenv("TELEGRAM_API_ID") or 123456)  # Reemplaza con tu API ID
API_HASH = os.getenv("TELEGRAM_API_HASH") or "tu_api_hash_aqui"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Cliente de Groq y Telethon
ai_client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
client = TelegramClient('sesion_steven', API_ID, API_HASH)

async def archivar_grupos_excepto(grupo_excluido="Cupones Udemy"):
    """Recorre todos los chats y archiva los grupos excepto el especificado."""
    archivados = []
    async for dialog in client.iter_dialogs():
        # Verificar si es un grupo o supergrupo
        if dialog.is_group:
            if grupo_excluido.lower() not in dialog.name.lower():
                # Archivar el grupo (folder_id=1 equivale a la carpeta de Archivados)
                await client.edit_folder(dialog.entity, folder=1)
                archivados.append(dialog.name)
    return archivados

@client.on(events.NewMessage(pattern=r'/archivar_grupos'))
async def comando_archivar(event):
    await event.respond("🔄 Procesando y archivando grupos...")
    
    grupos_archivados = await archivar_grupos_excepto(grupo_excluido="Cupones Udemy")
    
    if grupos_archivados:
        mensaje = "✅ **Grupos archivados exitosamente:**\n\n" + "\n".join([f"• {g}" for g in grupos_archivados])
    else:
        mensaje = "No se encontraron grupos para archivar."
        
    await event.respond(mensaje)

if __name__ == '__main__':
    print("Userbot activo. Envía /archivar_grupos desde cualquier chat o 'Saved Messages' para ejecutar.")
    client.start()
    client.run_until_disconnected()
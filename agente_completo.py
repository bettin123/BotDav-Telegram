import os
import asyncio
from dotenv import load_dotenv
from telethon import TelegramClient, events
from groq import Groq

# 1. Cargar variables de entorno desde .env
load_dotenv()

API_ID = os.getenv("TELEGRAM_API_ID")
API_HASH = os.getenv("TELEGRAM_API_HASH")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# 2. Inicializar clientes de Telethon y Groq
client = TelegramClient("sesion_propia", API_ID, API_HASH)
groq_client = Groq(api_key=GROQ_API_KEY)

# Prefijo para identificar los mensajes emitidos por el asistente
BOT_PREFIX = "🤖 *BotDav:*"
MODELO_ACTIVO = "openai/gpt-oss-20b"

# Diccionario para llevar el registro de usuarios a los que ya se les avisó
usuarios_avisados = set()


async def consultar_ia(prompt: str, es_tercero: bool = False) -> str:
    """Envía la solicitud a la API de Groq adaptando el rol según sea el dueño o un tercero."""
    if es_tercero:
        system_instruction = (
            "Eres BotDav, un asistente personal virtual amigable y servicial. "
            "El usuario ha invocado tu nombre para hacerte una pregunta. "
            "Responde a su consulta de forma concisa, útil y natural."
        )
    else:
        system_instruction = (
            "Eres BotDav, un asistente personal inteligente integrado en Telegram. "
            "Tienes la capacidad de realizar acciones a petición del dueño. "
            "Si el dueño te pide enviar un mensaje a un número o contacto, "
            "responde estrictamente con este formato:\n"
            "[ACCION: ENVIAR_MENSAJE]\n"
            "[DESTINO: <número o contacto>]\n"
            "[TEXTO: <contenido>]\n\n"
            "Si es una conversación normal, responde de manera concisa y directa."
        )

    try:
        response = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt},
            ],
            model=MODELO_ACTIVO,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error al procesar la solicitud con la IA: {str(e)}"


@client.on(events.NewMessage)
async def manejador_mensajes(event):
    texto = event.raw_text
    if not texto:
        return

    # Evitar bucles infinitos: Ignorar mensajes generados por el propio bot
    if texto.startswith(BOT_PREFIX):
        return

    me = await client.get_me()

    # CASO 1: Mensaje propio enviado en "Saved Messages" (Tus comandos como dueño)
    if event.is_private and event.chat_id == me.id:
        print(f"[Comando Propio]: {texto}")
        
        respuesta_ia = await consultar_ia(texto, es_tercero=False)

        if "[ACCION: ENVIAR_MENSAJE]" in respuesta_ia:
            try:
                lineas = respuesta_ia.split("\n")
                destino = ""
                contenido = ""
                for linea in lineas:
                    if "[DESTINO:" in linea:
                        destino = linea.split("[DESTINO:")[1].replace("]", "").strip()
                    elif "[TEXTO:" in linea:
                        contenido = linea.split("[TEXTO:")[1].replace("]", "").strip()

                if destino and contenido:
                    await client.send_message(destino, contenido)
                    await event.reply(f"{BOT_PREFIX}\n✅ Mensaje enviado a `{destino}`:\n> {contenido}")
                else:
                    await event.reply(f"{BOT_PREFIX}\n⚠️ No pude interpretar el destino o el texto.")
            except Exception as e:
                await event.reply(f"{BOT_PREFIX}\n❌ Error al ejecutar la acción: `{str(e)}`")
        else:
            await event.reply(f"{BOT_PREFIX}\n{respuesta_ia}")
        return

    # CASO 2: Mensaje entrante de un tercero
    if not event.out:
        sender = await event.get_sender()
        user_id = event.chat_id
        nombre = getattr(sender, "first_name", "Usuario")
        texto_lower = texto.lower()

        print(f"[Mensaje Entrante de {nombre}]: {texto}")

        # Verificar si el usuario invocó la palabra clave "botdav"
        if "botdav" in texto_lower:
            prompt_limpio = texto.replace("botdav", "").replace("BotDav", "").strip()
            if not prompt_limpio:
                prompt_limpio = "Hola"
            
            respuesta_tercero = await consultar_ia(prompt_limpio, es_tercero=True)
            await event.reply(f"{BOT_PREFIX}\n{respuesta_tercero}")
            
            if user_id in usuarios_avisados:
                usuarios_avisados.remove(user_id)
        else:
            # Si NO usa la palabra clave y no se le ha avisado antes
            if user_id not in usuarios_avisados:
                usuarios_avisados.add(user_id)
                await event.reply(
                    f"{BOT_PREFIX}\n👋 Hola, para hacer una consulta debes incluir la palabra **botdav** en tu mensaje."
                )
            else:
                print(f"[Ignorado]: Mensaje de {nombre} sin la palabra clave.")


async def main():
    print(f"Iniciando BotDav en Telegram con modelo {MODELO_ACTIVO} (Sistema completo)...")
    await client.start()
    print("BotDav está activo y escuchando...")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
import os
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters
from openai import OpenAI

# Cargar variables de entorno
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MI_CHAT_ID = os.getenv("MI_CHAT_ID")

# Cliente de Groq
ai_client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# Diccionario para almacenar el historial de conversación en memoria
historial_chats = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    # Inicializar el historial del usuario con el prompt de sistema
    historial_chats[chat_id] = [
        {"role": "system", "content": "Eres BotDav, un agente asistente útil, amigable y técnico."}
    ]
    await update.message.reply_text("¡Hola! Soy BotDav. La memoria de nuestra conversación está activa. ¿En qué te puedo ayudar?")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_text = update.message.text
    
    # Inicializar historial si no existe
    if chat_id not in historial_chats:
        historial_chats[chat_id] = [
            {"role": "system", "content": "Eres BotDav, un agente asistente útil, amigable y técnico."}
        ]
    
    # 1. Agregar mensaje del usuario al historial
    historial_chats[chat_id].append({"role": "user", "content": user_text})
    
    # 2. Limitar el historial a los últimos 10 mensajes para no exceder los tokens del modelo
    if len(historial_chats[chat_id]) > 11:
        historial_chats[chat_id] = [historial_chats[chat_id][0]] + historial_chats[chat_id][-10:]
    
    # 3. Consultar al modelo con todo el contexto guardado (UNA SOLA VEZ)
    response = ai_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=historial_chats[chat_id]
    )
    
    bot_reply = response.choices[0].message.content
    
    # 4. Agregar respuesta del bot al historial
    historial_chats[chat_id].append({"role": "assistant", "content": bot_reply})
    
    # 5. Dividir y enviar el mensaje en partes si supera el límite de Telegram (4000 chars)
    MAX_LENGTH = 4000
    for i in range(0, len(bot_reply), MAX_LENGTH):
        chunk = bot_reply[i:i + MAX_LENGTH]
        await update.message.reply_text(chunk)

# Ejemplo de envío directo / autónomo
async def enviar_notificacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if MI_CHAT_ID:
        await context.bot.send_message(
            chat_id=int(MI_CHAT_ID),
            text="🔔 ¡Alerta autónoma de BotDav! Este es un mensaje directo iniciado por el sistema."
        )
    else:
        await update.message.reply_text("No has configurado MI_CHAT_ID en el archivo .env.")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("notificar", enviar_notificacion))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("BotDav iniciado con memoria y capacidades de notificación...")
    app.run_polling()
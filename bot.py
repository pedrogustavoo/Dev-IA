import asyncio
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
)

import modelo

load_dotenv()
TOKEN = os.environ["TELEGRAM_TOKEN"]
PERMITIDOS = {
    int(i) for i in os.getenv("TELEGRAM_USER", "").split(",") if i.strip()
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Olá! Sou a Dev IA. Pergunte sobre programação em C.")


async def mensagem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in PERMITIDOS:
        return await update.message.reply_text("Vai toma no seu cu maluco") # ignora quem não está na lista

    await context.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)

    try:
        # o Ollama é bloqueante; to_thread evita travar o bot
        resposta = await asyncio.to_thread(modelo.responder, update.message.text)
    except Exception as e:
        print(f"Erro: {e}")
        resposta = "Deu erro ao gerar a resposta. O Ollama está rodando?"

    # o Telegram limita cada mensagem a 4096 caracteres
    for i in range(0, len(resposta), 4000):
        await update.message.reply_text(resposta[i:i + 4000])


app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensagem))
app.run_polling()
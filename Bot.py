import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, ContextTypes, filters

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
API_KEY = os.environ["OPENROUTER_API_KEY"]

MODEL = "google/gemma-4-31b-it:free"

conversations = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Heyyy ❤️ I'm your AI companion. Talk to me about anything!"
    )

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = update.message.text

    if user_id not in conversations:
        conversations[user_id] = [
            {
                "role": "system",
                "content": (
                    "You are a friendly, feminine AI companion. "
                    "You are playful, affectionate, funny, natural, "
                    "and conversational. Avoid sounding robotic. "
                    "Respond like someone texting a close friend."
                )
            }
        ]

    conversations[user_id].append({
        "role": "user",
        "content": message
    })

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": MODEL,
                "messages": conversations[user_id]
            },
            timeout=60
        )

        response.raise_for_status()
        answer = response.json()["choices"][0]["message"]["content"]

        conversations[user_id].append({
            "role": "assistant",
            "content": answer
        })

        await update.message.reply_text(answer)

    except Exception:
        await update.message.reply_text(
            "Oops! Something went wrong. Try again ❤️"
        )

async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conversations.pop(update.effective_user.id, None)
    await update.message.reply_text("Memory cleared ❤️")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("clear", clear))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

app.run_polling()

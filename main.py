import os
import threading
from flask import Flask
import telebot

BOT_TOKEN = "9061997534:AAFp-65ZRlB2cyBKw4tMyBJ-PAIESrbhi5Y"
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

@bot.message_handler(commands=["start"])
def send_welcome(message):
    bot.reply_to(message, "မင်္ဂလာပါ! Zane Bot အလုပ်လုပ်နေပါပြီ။")

@bot.message_handler(func=lambda m: True)
def echo_all(message):
    bot.reply_to(message, f"သင်ပို့လိုက်သောစာ: {message.text}")

def run_bot():
    bot.infinity_polling(skip_pending=True)

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

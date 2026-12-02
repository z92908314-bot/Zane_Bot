import os
import threading
from flask import Flask
import telebot
from telebot import types

BOT_TOKEN = "9061997534:AAFp-65ZRlB2cyBKw4tMyBJ-PAIESrbhi5Y"
ADMIN_CHAT_ID = 123456789  # ကိုယ့် Telegram Numeric ID ဖြင့် အစားထိုးပါ

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# Customer များ မှာယူမှု/စာပို့မှု အခြေအနေ မှတ်ရန်
waiting_for_order = set()


def main_menu_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("📋 ဝန်ဆောင်မှုနှင့် ဈေးနှုန်း")
    btn2 = types.KeyboardButton("🛒 မှာယူရန် / စာပို့ရန်")
    btn3 = types.KeyboardButton("📞 ဆက်သွယ်ရန်")
    markup.add(btn1, btn2)
    markup.add(btn3)
    return markup


@app.route("/")
def home():
    return "Bot is running!"


@bot.message_handler(commands=["start", "menu"])
def send_welcome(message):
    waiting_for_order.discard(message.chat.id)
    text = (
        "မင်္ဂလာပါ! Zane Bot မှ ကြိုဆိုပါတယ်။\n"
        "အောက်ပါ ခလုတ်များထဲမှ တစ်ခုကို ရွေးချယ်နှိပ်ပါ သို့မဟုတ် /price ဟု ရိုက်ပို့ပါ။"
    )
    bot.reply_to(message, text, reply_markup=main_menu_keyboard())


@bot.message_handler(commands=["price"])
def send_price_command(message):
    price_text = (
        "📋 **ဝန်ဆောင်မှုနှင့် ဈေးနှုန်းစာရင်း**\n\n"
        "• ဝန်ဆောင်မှု (၁) — ဈေးနှုန်း သတ်မှတ်ပါ\n"
        "• ဝန်ဆောင်မှု (၂) — ဈေးနှုန်း သတ်မှတ်ပါ\n"
        "• ဝန်ဆောင်မှု (၃) — ဈေးနှုန်း သတ်မှတ်ပါ\n\n"
        "မှာယူလိုပါက '🛒 မှာယူရန် / စာပို့ရန်' ခလုတ်ကို နှိပ်ပါ။"
    )
    bot.send_message(message.chat.id, price_text, parse_mode="Markdown", reply_markup=main_menu_keyboard())


@bot.message_handler(func=lambda m: m.text == "📋 ဝန်ဆောင်မှုနှင့် ဈေးနှုန်း")
def handle_price_button(message):
    send_price_command(message)


@bot.message_handler(func=lambda m: m.text == "📞 ဆက်သွယ်ရန်")
def handle_contact_button(message):
    contact_text = (
        "📞 **ဆက်သွယ်ရန် အချက်အလက်**\n\n"
        "အသေးစိတ် သိလိုပါက ဤ Bot မှတစ်ဆင့် စာပို့နိုင်သလို "
        "အောက်ပါ ခလုတ်မှလည်း မှာယူမှုစာ ပို့နိုင်ပါသည်။"
    )
    bot.send_message(message.chat.id, contact_text, parse_mode="Markdown", reply_markup=main_menu_keyboard())


@bot.message_handler(func=lambda m: m.text == "🛒 မှာယူရန် / စာပို့ရန်")
def handle_order_button(message):
    waiting_for_order.add(message.chat.id)
    bot.send_message(
        message.chat.id,
        "✍️ မှာယူလိုသော အချက်အလက် သို့မဟုတ် ပို့လိုသော စာကို ရိုက်ပို့ပေးပါ။",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: True)
def handle_all_messages(message):
    user = message.from_user
    username_display = f"@{user.username}" if user and user.username else "Username မရှိ"
    full_name = user.first_name if user and user.first_name else "User"
    user_id = user.id if user else message.chat.id

    if message.chat.id in waiting_for_order:
        waiting_for_order.discard(message.chat.id)

        admin_alert = (
            "🛒 **မှာယူမှု / စာသစ် ရောက်ရှိပါသည်**\n\n"
            f"• အမည်: {full_name}\n"
            f"• Username: {username_display}\n"
            f"• User ID: `{user_id}`\n"
            f"• ပေးပို့သောစာ:\n{message.text}"
        )
        try:
            bot.send_message(ADMIN_CHAT_ID, admin_alert, parse_mode="Markdown")
        except Exception as e:
            print("Admin notify error:", e)

        bot.reply_to(
            message,
            "✅ သင့်မှာယူမှု/စာကို လက်ခံရရှိပါပြီ။ မကြာမီ ပြန်လည်ဆက်သွယ်ပေးပါမည်။",
            reply_markup=main_menu_keyboard(),
        )
    else:
        admin_note = (
            "📩 **Bot သို့ စာတစ်စောင် ပို့လာပါသည်**\n\n"
            f"• အမည်: {full_name} ({username_display})\n"
            f"• User ID: `{user_id}`\n"
            f"• စာသား: {message.text}"
        )
        try:
            bot.send_message(ADMIN_CHAT_ID, admin_note, parse_mode="Markdown")
        except Exception as e:
            print("Admin notify error:", e)

        bot.reply_to(
            message,
            f"သင်ပို့လိုက်သောစာ: {message.text}\n\nMenu ကြည့်ရန် /start ကို နှိပ်ပါ။",
            reply_markup=main_menu_keyboard(),
        )


def run_bot():
    bot.infinity_polling(skip_pending=True)


if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

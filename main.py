import os
import threading
from flask import Flask
import telebot
from telebot import types

BOT_TOKEN = "9061997534:AAFp-65ZRlB2cyBKw4tMyBJ-PAIESrbhi5Y"
ADMIN_CHAT_ID = 123456789  # ကိုယ့် Telegram Numeric ID ဖြင့် အစားထိုးပါ

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# Customer များ ဘာလုပ်နေလဲ မှတ်ရန် ("sell" သို့မဟုတ် "buy")
user_action_mode = {}


def main_menu_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("Sell")
    btn2 = types.KeyboardButton("Buy")
    btn3 = types.KeyboardButton("📞 owner ဆက်သွယ်ရန်")
    markup.add(btn1, btn2)
    markup.add(btn3)
    return markup


@app.route("/")
def home():
    return "Bot is running!"


@bot.message_handler(commands=["start", "menu"])
def send_welcome(message):
    user_action_mode.pop(message.chat.id, None)
    text = (
        "မင်္ဂလာပါ Zane Bot မှ ကြိုဆိုပါတယ်🤖။\n"
        "အောက်ပါ Menu ခလုတ်များထဲမှ တစ်ခုကို ရွေးချယ်နှိပ်ပါ—"
    )
    bot.reply_to(message, text, reply_markup=main_menu_keyboard())


@bot.message_handler(func=lambda m: m.text == "Sell")
def handle_sell_button(message):
    user_action_mode[message.chat.id] = "Sell"
    bot.send_message(
        message.chat.id,
        "💼 **Sell**\n\nရောင်းချလိုသော (acc All info နဲ့ ဈေးနှုန်းဖြတ်ပေးထားခဲ့ပါဗျ လိုင်းတက်ရင် စာပြန်ပေးပါမယ်ဗျ) ကျေးဇူးပါဗျ💝။",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.text == "Buy")
def handle_buy_button(message):
    user_action_mode[message.chat.id] = "Buy"
    bot.send_message(
        message.chat.id,
        "🛒 **Buy**\n\nဝယ်ယူလိုသော Acc ပုံနဲ့ ငွေလွဲပြေစာလေးပို့ပေးပါဗျ 
        (Kpay/Wave.09758651883) 
        ဝယ်ယူအားပေးလို့ ကျေးဇူးပါဗျ။",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.text == "📞 owner ဆက်သွယ်ရန်")
def handle_contact_owner_button(message):
    user_action_mode.pop(message.chat.id, None)
    contact_text = (
        "📞 **owner ဆက်သွယ်ရန်**\n\n"
        "• Owner: @Mg_Zane_1 
        လိုင်းပေါ်မရှိလည်း စာပို့ထားနိုင်ပါတယ်ဗျ အရေးကြီးရင် ဖှန်းဆက်နိုင်ပါတယ်ဗျ"

        "• ဤ Bot မှတစ်ဆင့်လည်း Sell / Buy ခလုတ်နှိပ်၍ စာပို့နိုင်ပါသည်။"
    )
    bot.send_message(message.chat.id, contact_text, parse_mode="Markdown", reply_markup=main_menu_keyboard())


@bot.message_handler(func=lambda m: True)
def handle_messages(message):
    user = message.from_user
    username_display = f"@{user.username}" if user and user.username else "Username မရှိ"
    full_name = user.first_name if user and user.first_name else "User"
    user_id = user.id if user else message.chat.id

    mode = user_action_mode.pop(message.chat.id, None)

    if mode == "Sell":
        admin_alert = (
            "💼 **Sell အချက်အလက် ပို့လာပါသည်**\n\n"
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
            "✅ Sell အချက်အလက်ကို လက်ခံရရှိပါပြီ။ Owner မှ မကြာမီ ပြန်လည်ဆက်သွယ်ပေးပါမည်။",
            reply_markup=main_menu_keyboard(),
        )

    elif mode == "Buy":
        admin_alert = (
            "🛒 **Buy မှာယူမှု ပို့လာပါသည်**\n\n"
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
            "✅ Buy မှာယူမှုကို လက်ခံရရှိပါပြီ။ Owner မှ မကြာမီ ပြန်လည်ဆက်သွယ်ပေးပါမည်။",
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

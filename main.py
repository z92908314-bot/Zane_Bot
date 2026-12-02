import os
import threading
from flask import Flask
import telebot
from telebot import types

BOT_TOKEN = "9061997534:AAFp-65ZRlB2cyBKw4tMyBJ-PAIESrbhi5Y"
ADMIN_CHAT_ID = 123456789  # ကိုယ့် Telegram Numeric ID ဖြင့် အစားထိုးပါ
CHANNEL_ID = "@YourChannelUsername"  # သို့မဟုတ် -1001234567890

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

user_action_mode = {}


def main_menu_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("Sell")
    btn2 = types.KeyboardButton("Buy")
    btn3 = types.KeyboardButton("All Info")
    btn4 = types.KeyboardButton("Owner ဆက်သွယ်ရန်")
    btn5 = types.KeyboardButton("Payment")
    markup.add(btn1, btn2)
    markup.add(btn3, btn4)
    markup.add(btn5)
    return markup


@app.route("/")
def home():
    return "Bot is running!"


@bot.message_handler(commands=["start", "menu"])
def send_welcome(message):
    user_action_mode.pop(message.chat.id, None)
    args = message.text.split()

    if len(args) > 1 and args[1] == "from_channel":
        user_action_mode[message.chat.id] = "Buy"
        channel_welcome = (
            "🛒 Channel မှ ဝယ်ယူရန် ကြိုဆိုပါတယ်\n\n"
            "ဝယ်ယူလိုသော အကောင့် ပုံနဲ့ ငွေလွဲ ပြေစာလေးပို့ပေးထားပါဗျ လိုင်းတက်တာနဲ့ စာပြန်ပေးပါမယ် ကျေးဇူးပါဗျ"
        )
        bot.send_message(
            message.chat.id,
            channel_welcome,
            reply_markup=main_menu_keyboard(),
        )
        return

    text = (
        "မင်္ဂလာပါ! Selling By Zane Bot မှ ကြိုဆိုပါတယ်။\n"
        "အောက်ပါ Menu ခလုတ်များထဲမှ တစ်ခုကို ရွေးချယ်နှိပ်ပါ—"
    )
    bot.reply_to(message, text, reply_markup=main_menu_keyboard())


@bot.message_handler(commands=["post"])
def post_to_channel(message):
    if message.chat.id != ADMIN_CHAT_ID:
        return

    post_body = message.text.replace("/post", "", 1).strip()
    if not post_body:
        bot.reply_to(message, "အသုံးပြုနည်း: /post ကြော်ငြာစာသား ဟု ရိုက်ပို့ပါ။")
        return

    bot_username = bot.get_me().username
    markup = types.InlineKeyboardMarkup()
    buy_btn = types.InlineKeyboardButton(
        "🛒 ဝယ်ယူရန် / Bot သို့ သွားရန်",
        url=f"https://t.me/{bot_username}?start=from_channel",
    )
    markup.add(buy_btn)

    try:
        bot.send_message(CHANNEL_ID, post_body, reply_markup=markup)
        bot.reply_to(message, "✅ Channel ထဲသို့ Post နှင့် ဝယ်ယူရန် ခလုတ် တင်ပြီးပါပြီ။")
    except Exception as e:
        bot.reply_to(message, f"❌ Post တင်မရပါ: {e}")


@bot.message_handler(func=lambda m: m.text == "Sell")
def handle_sell_button(message):
    user_action_mode[message.chat.id] = "Sell"
    bot.send_message(
        message.chat.id,
        "ရောင်းလိုသော Acc All Info လေးနဲ့ စျေးနှုန်းဖြတ်ပေးထားခဲ့ပါ လိုင်းတက်တာနဲ့ စာပြန်ပေးပါမယ် ကျေးဇူးပါဗျ",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.text == "Buy")
def handle_buy_button(message):
    user_action_mode[message.chat.id] = "Buy"
    bot.send_message(
        message.chat.id,
        "ဝယ်ယူလိုသော အကောင့် ပုံနဲ့ ငွေလွဲ ပြေစာလေးပို့ပေးထားပါဗျ လိုင်းတက်တာနဲ့ စာပြန်ပေးပါမယ် ကျေးဇူးပါဗျ",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.text == "All Info")
def handle_all_info_button(message):
    user_action_mode.pop(message.chat.id, None)
    bot.send_message(
        message.chat.id,
        "https://t.me/allinfo123",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.text == "Owner ဆက်သွယ်ရန်")
def handle_contact_owner_button(message):
    user_action_mode.pop(message.chat.id, None)
    bot.send_message(
        message.chat.id,
        "@Mg_Zane_1"
        "စာပို့ထားလို့ရပါတယ်နော်အရေးကြီးရင် ဖှန်းဆက်နိုင်ပါတယ်ဗျ",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: m.text == "Payment")
def handle_payment_button(message):
    user_action_mode.pop(message.chat.id, None)
    payment_text = (
        "Kpay.Wave.Aya\n"
        "09758651883\n"
        "(ဒီတစ်ခုဘဲသုံးပါတယ်ဗျ)"
    )
    bot.send_message(
        message.chat.id,
        payment_text,
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(content_types=["text", "photo"])
def handle_messages(message):
    user = message.from_user
    username_display = f"@{user.username}" if user and user.username else "Username မရှိ"
    full_name = user.first_name if user and user.first_name else "User"
    user_id = user.id if user else message.chat.id

    content_text = message.text if message.content_type == "text" else (message.caption or "[ဓာတ်ပုံ/ပြေစာ ပို့လာပါသည်]")
    mode = user_action_mode.pop(message.chat.id, None)

    if mode == "Sell":
        admin_alert = (
            "💼 Sell အချက်အလက် ပို့လာပါသည်\n\n"
            f"• အမည်: {full_name}\n"
            f"• Username: {username_display}\n"
            f"• User ID: {user_id}\n"
            f"• ပေးပို့သောစာ:\n{content_text}"
        )
        try:
            if message.content_type == "photo":
                photo_id = message.photo[-1].file_id
                bot.send_photo(ADMIN_CHAT_ID, photo_id, caption=admin_alert)
            else:
                bot.send_message(ADMIN_CHAT_ID, admin_alert)
        except Exception as e:
            print("Admin notify error:", e)

        bot.reply_to(
            message,
            "✅ Sell အချက်အလက်ကို လက်ခံရရှိပါပြီဗျ။ လိုင်းတက်တာနဲ့ စာပြန်ပေးပါမယ် ကျေးဇူးပါဗျ။",
            reply_markup=main_menu_keyboard(),
        )

    elif mode == "Buy":
        admin_alert = (
            "🛒 Buy မှာယူမှု ပို့လာပါသည်\n\n"
            f"• အမည်: {full_name}\n"
            f"• Username: {username_display}\n"
            f"• User ID: {user_id}\n"
            f"• မှာယူမှု:\n{content_text}"
        )
        try:
            if message.content_type == "photo":
                photo_id = message.photo[-1].file_id
                bot.send_photo(ADMIN_CHAT_ID, photo_id, caption=admin_alert)
            else:
                bot.send_message(ADMIN_CHAT_ID, admin_alert)
        except Exception as e:
            print("Admin notify error:", e)

        bot.reply_to(
            message,
            "✅ မှာယူမှုကို လက်ခံရရှိပါပြီဗျ။ လိုင်းတက်တာနဲ့ စာပြန်ပေးပါမယ် ကျေးဇူးပါဗျ။",
            reply_markup=main_menu_keyboard(),
        )

    else:
        admin_note = (
            "📩 Bot သို့ စာတစ်စောင် ပို့လာပါသည်\n\n"
            f"• အမည်: {full_name} ({username_display})\n"
            f"• User ID: {user_id}\n"
            f"• စာသား: {content_text}"
        )
        try:
            if message.content_type == "photo":
                photo_id = message.photo[-1].file_id
                bot.send_photo(ADMIN_CHAT_ID, photo_id, caption=admin_note)
            else:
                bot.send_message(ADMIN_CHAT_ID, admin_note)
        except Exception as e:
            print("Admin notify error:", e)

        bot.reply_to(
            message,
            f"သင်ပို့လိုက်သောစာ: {content_text}\n\nMenu ကြည့်ရန် /start ကို နှိပ်ပါ။",
            reply_markup=main_menu_keyboard(),
        )


def run_bot():
    bot.infinity_polling(skip_pending=True)


if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port

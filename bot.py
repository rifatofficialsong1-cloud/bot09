import os
import logging
import threading
import http.server
import socketserver
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# ১. লগিং সেটআপ
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ২. টোকেন ও পোর্ট (Render থেকে আসবে)
TOKEN = os.getenv("BOT_TOKEN")
PORT = int(os.getenv("PORT", 8080))

# ৩. ৫টি ভাষায় মেসেজ ডিকশনারি
MESSAGES = {
    'en': {
        'welcome': "🚀 Welcome to CryptoPulse! Your A-Z Crypto Signal Hub.\nUse /language to change anytime.",
        'plans': "💰 *Subscription Plans:*\n- Free: 1 signal/day\n- Basic: $10 / 700⭐\n- Pro: $30-$60 / 2100-4200⭐",
        'help': "🆘 Support: @Admin_User"
    },
    'ru': {
        'welcome': "🚀 Добро пожаловать в CryptoPulse! Ваш центр криптосигналов.\nИспользуйте /language для смены.",
        'plans': "💰 *Тарифные планы:*\n- Бесплатно: 1 сигнал/день\n- Базовый: $10 / 700⭐\n- Про: $30-$60 / 2100-4200⭐",
        'help': "🆘 Поддержка: @Admin_User"
    },
    'ar': {
        'welcome': "🚀 مرحبًا بك في CryptoPulse! مركز إشارات الكريبتو الخاص بك.\nاستخدم /language للتغيير.",
        'plans': "💰 *خطط الاشتراك:*\n- مجاني: 1 إشارة/يوم\n- أساسي: $10 / 700⭐\n- برو: $30-$60 / 2100-4200⭐",
        'help': "🆘 الدعم: @Admin_User"
    },
    'bn': {
        'welcome': "🚀 CryptoPulse-এ স্বাগতম! আপনার ক্রিপ্টো সিগন্যাল হাব।\nভাষা বদলাতে /language ব্যবহার করুন।",
        'plans': "💰 *সাবস্ক্রিপশন প্ল্যান:*\n- ফ্রি: ১টি সিগন্যাল/দিন\n- বেসিক: $১০ / ৭০০⭐\n- প্রো: $৩০-$৬০ / ২১০০-৪২০০⭐",
        'help': "🆘 সাপোর্ট: @Admin_User"
    },
    'cn': {
        'welcome': "🚀 欢迎来到 CryptoPulse！您的全方位加密货币信号中心。\n随时使用 /language 更改语言。",
        'plans': "💰 *订阅计划:*\n- 免费：1 个信号/天\n- 基础版：$10 / 700⭐\n- 专业版：$30-$60 / 2100-4200⭐",
        'help': "🆘 支持：@Admin_User"
    }
}

# ৪. হ্যান্ডলার ফাংশনসমূহ
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🇬🇧 English", callback_data='lang_en'),
         InlineKeyboardButton("🇷🇺 Russian", callback_data='lang_ru')],
        [InlineKeyboardButton("🇸🇦 Arabic", callback_data='lang_ar'),
         InlineKeyboardButton("🇧🇩 Bangla", callback_data='lang_bn')],
        [InlineKeyboardButton("🇨🇳 Chinese", callback_data='lang_cn')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Please select your language / ভাষা নির্বাচন করুন:", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data.startswith('lang_'):
        lang_code = query.data.split('_')[1]
        context.user_data['lang'] = lang_code
        msg = MESSAGES.get(lang_code, MESSAGES['en'])
        await query.edit_message_text(text=msg['welcome'])

async def plans(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get('lang', 'en')
    msg = MESSAGES.get(lang, MESSAGES['en'])
    await update.message.reply_text(msg['plans'], parse_mode='Markdown')

# ৫. রেন্ডার ফ্রি প্ল্যানের জন্য ফেক ওয়েব সার্ভার (যাতে পোর্ট এরর না আসে)
def run_dummy_server():
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"Serving at port {PORT}")
        httpd.serve_forever()

if __name__ == '__main__':
    if not TOKEN:
        print("Error: BOT_TOKEN not found!")
    else:
        # আলাদা থ্রেডে ওয়েব সার্ভার চালানো
        threading.Thread(target=run_dummy_server, daemon=True).start()
        
        # বট অ্যাপ্লিকেশন তৈরি
        app = ApplicationBuilder().token(TOKEN).build()
        
        # কমান্ড সেটআপ
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("plans", plans))
        app.add_handler(CommandHandler("language", start))
        app.add_handler(CallbackQueryHandler(button_handler))
        
        print("CryptoPulse Bot is running on Render Free Web Service...")
        app.run_polling()

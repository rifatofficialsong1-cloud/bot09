import os
import logging
import threading
import http.server
import socketserver
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# ১. লগিং ও কনফিগারেশন
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
TOKEN = os.getenv("BOT_TOKEN")
PORT = int(os.getenv("PORT", 8080))

# ২. মাল্টি-ল্যাঙ্গুয়েজ মেসেজ ডাটাবেস
MESSAGES = {
    'en': {
        'welcome': "🚀 *Welcome to CryptoPulse!*\n\nYour premium A-Z Crypto Signal assistant is now active. We provide real-time signals, whale alerts, and market analysis.\n\n👇 *Select an option below to start:*",
        'plans': "💰 *CryptoPulse Subscription Plans*\n\n🔹 *Free:* 1 Signal/day (Trend + Entry)\n🔹 *Basic:* 3-4 Signals/day (SL/TP1) - $10 / 700⭐\n🔹 *Pro:* 12+ Signals/day (A-Z Analysis) - $30-$60 / 2100⭐\n\nUse /subscribe to upgrade!",
        'help': "🆘 *CryptoPulse Help Center*\n\n/signals - Get current trading signals\n/plans - View subscription details\n/language - Change bot language\n/referral - Earn by inviting friends\n\nContact Admin: @YourAdminUsername",
        'signals': "📈 *Market Signals*\n\n(Free User: 0/1 signal used today)\n\n⚠️ No high-confidence signals available right now. Please check back later!",
        'about': "ℹ️ *About CryptoPulse*\nCryptoPulse uses a powerful engine scanning Top 100 coins using RSI, MACD, and EMA indicators to give you the best entry points."
    },
    'bn': {
        'welcome': "🚀 *CryptoPulse-এ স্বাগতম!*\n\nআপনার প্রিমিয়াম ক্রিপ্টো সিগন্যাল অ্যাসিস্ট্যান্ট এখন সচল। আমরা রিয়েল-টাইম সিগন্যাল, মার্কেট অ্যানালাইসিস এবং আরও অনেক কিছু প্রদান করি।\n\n👇 *শুরু করতে নিচের অপশনগুলো দেখুন:*",
        'plans': "💰 *সাবস্ক্রিপশন প্ল্যান*\n\n🔹 *ফ্রি:* ১টি সিগন্যাল/দিন\n🔹 *বেসিক:* ৩-৪টি সিগন্যাল (SL/TP1) - $১০ / ৭০০⭐\n🔹 *প্রো:* ১২+ সিগন্যাল (ফুল অ্যানালাইসিস) - $৩০-$৬০ / ২১০০⭐\n\nআপগ্রেড করতে /subscribe ব্যবহার করুন!",
        'help': "🆘 *হেল্প সেন্টার*\n\n/signals - সিগন্যাল দেখুন\n/plans - প্ল্যানগুলো দেখুন\n/language - ভাষা পরিবর্তন করুন\n/referral - বন্ধুদের ইনভাইট করে আয় করুন\n\nঅ্যাডমিন সাপোর্ট: @YourAdminUsername",
        'signals': "📈 *মার্কেট সিগন্যাল*\n\n(ফ্রি ইউজার: ০/১ সিগন্যাল বাকি)\n\n⚠️ এই মুহূর্তে কোনো হাই-কনফিডেন্স সিগন্যাল নেই। কিছুক্ষণ পর আবার চেষ্টা করুন!",
        'about': "ℹ️ *CryptoPulse সম্পর্কে*\nআমরা RSI, MACD এবং EMA ইন্ডিকেটর ব্যবহার করে সেরা এন্ট্রি পয়েন্ট খুঁজে বের করি।"
    }
    # (অন্য ভাষাগুলো একইভাবে যোগ করা যাবে)
}

# ৩. মেইন কিবোর্ড মেনু
def get_main_keyboard(lang):
    buttons = [
        [InlineKeyboardButton("📈 Signals", callback_data='cmd_signals'), InlineKeyboardButton("💰 Plans", callback_data='cmd_plans')],
        [InlineKeyboardButton("👥 Referral", callback_data='cmd_ref'), InlineKeyboardButton("🌐 Language", callback_data='cmd_lang')],
        [InlineKeyboardButton("🆘 Help", callback_data='cmd_help')]
    ]
    return InlineKeyboardMarkup(buttons)

# ৪. কমান্ড হ্যান্ডলারসমূহ
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # ইউজার প্রথমবার আসলে ভাষা সিলেক্ট করতে বলা হবে
    keyboard = [
        [InlineKeyboardButton("🇬🇧 English", callback_data='lang_en'), InlineKeyboardButton("🇧🇩 Bangla", callback_data='lang_bn')],
        [InlineKeyboardButton("🇷🇺 Russian", callback_data='lang_ru'), InlineKeyboardButton("🇸🇦 Arabic", callback_data='lang_ar')],
        [InlineKeyboardButton("🇨🇳 Chinese", callback_data='lang_cn')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("🌐 *Select Your Language / ভাষা নির্বাচন করুন:*", reply_markup=reply_markup, parse_mode='Markdown')

async def handle_interaction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # ভাষা সিলেকশন হ্যান্ডলিং
    if data.startswith('lang_'):
        lang = data.split('_')[1]
        context.user_data['lang'] = lang
        msg = MESSAGES.get(lang, MESSAGES['en'])
        await query.edit_message_text(text=msg['welcome'], reply_markup=get_main_keyboard(lang), parse_mode='Markdown')

    # মেনু বাটন হ্যান্ডলিং
    elif data.startswith('cmd_'):
        cmd = data.split('_')[1]
        lang = context.user_data.get('lang', 'en')
        msg = MESSAGES.get(lang, MESSAGES['en'])
        
        if cmd in msg:
            await query.message.reply_text(text=msg[cmd], parse_mode='Markdown')

# ৫. সাধারণ কমান্ডসমূহ
async def show_plans(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get('lang', 'en')
    msg = MESSAGES.get(lang, MESSAGES['en'])
    await update.message.reply_text(msg['plans'], parse_mode='Markdown')

async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get('lang', 'en')
    msg = MESSAGES.get(lang, MESSAGES['en'])
    await update.message.reply_text(msg['help'], parse_mode='Markdown')

# ৬. রেন্ডার পোর্ট সার্ভার
def run_dummy_server():
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        httpd.serve_forever()

if __name__ == '__main__':
    if not TOKEN:
        print("Error: No Token Found!")
    else:
        threading.Thread(target=run_dummy_server, daemon=True).start()
        app = ApplicationBuilder().token(TOKEN).build()
        
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("plans", show_plans))
        app.add_handler(CommandHandler("help", show_help))
        app.add_handler(CommandHandler("language", start))
        app.add_handler(CallbackQueryHandler(handle_interaction))
        
        print("Bot is alive and beautiful!")
        app.run_polling()

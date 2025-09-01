import os
import time
import threading
import asyncio
from flask import Flask
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Global variables
driver = None
playing = False

# === Telegram Handlers ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 হ্যালো! আমি YouTube Auto views Bot.\n\n"
        "ব্যবহার করুন:\n"
        "`/play <url> <watch_time> <amount>`\n"
        "👉 উদাহরণ: `/play https://youtu.be/abc123 120 3`\n\n"
        "স্টপ করতে: `/stop`",
        parse_mode="Markdown"
    )

async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global driver, playing

    if playing:
        await update.message.reply_text("⚠️ আগে `/stop` দিয়ে বন্ধ করুন।")
        return

    if len(context.args) < 3:
        await update.message.reply_text(
            "❌ ফরম্যাট ভুল!\nব্যবহার করুন: `/play <url> <watch_time> <amount>`",
            parse_mode="Markdown"
        )
        return

    url = context.args[0]
    try:
        watch_time = int(context.args[1])
        amount = int(context.args[2])
    except ValueError:
        await update.message.reply_text("❌ Watch time আর amount সংখ্যায় দিন।")
        return

    # Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--mute-audio")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=chrome_options)
    playing = True

    async def play_loop():
        global playing, driver
        try:
            for i in range(amount):
                if not playing:
                    break
                driver.get(url)
                await update.message.reply_text(f"▶ Playing {i+1}/{amount} for {watch_time} sec...")
                for s in range(watch_time):
                    if not playing:
                        break
                    time.sleep(1)
            if playing:
                await update.message.reply_text("✅ Finished!")
        finally:
            try:
                driver.quit()
            except:
                pass
            playing = False

    asyncio.create_task(play_loop())

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global playing, driver
    playing = False
    if driver:
        try:
            driver.quit()
        except:
            pass
    await update.message.reply_text("⏹ Stopped")

# === Function to run the bot ===
def run_bot():
    asyncio.set_event_loop(asyncio.new_event_loop())
    loop = asyncio.get_event_loop()

    TOKEN = os.environ.get("BOT_TOKEN") or "8221850944:AAGkxIVCTg3g5wtksk3csEPjuxyW3SVRnOw"
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("play", play))
    app.add_handler(CommandHandler("stop", stop))

    print("🤖 Telegram Bot চালু হয়েছে...")
    loop.run_until_complete(app.run_polling())

# === Flask app for Render ===
app_flask = Flask(__name__)

@app_flask.route("/")
def home():
    return "✅ Bot is alive!"

if __name__ == "__main__":
    # Run bot in background thread
    threading.Thread(target=run_bot, daemon=True).start()

    # Start Flask server for Render
    port = int(os.environ.get("PORT", 10000))
    print(f"🌐 Flask server running on port {port}...")
    app_flask.run(host="0.0.0.0", port=port)

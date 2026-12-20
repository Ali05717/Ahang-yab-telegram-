import os
import telebot
import yt_dlp
import requests
import subprocess
import tempfile
import logging

BOT_TOKEN = os.getenv("BOT_TOKEN")
AUDD_TOKEN = os.getenv("AUDD_TOKEN")

bot = telebot.TeleBot(BOT_TOKEN)
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN تنظیم نشده است")

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "سلام! لینک ریلز اینستاگرام رو بفرست تا فیلم و آهنگش رو برات پیدا کنم 🎵"
    )


@bot.message_handler(func=lambda m: m.text and "instagram.com" in m.text)
def instagram(message):
    url = message.text.strip()
    status = bot.reply_to(message, "در حال دریافت ویدئو... ⏳")

    try:
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "video.mp4")

            options = {
                "outtmpl": filename,
                "format": "best[ext=mp4]/best",
                "quiet": True,
                "noplaylist": True
            }

            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])

            if not os.path.exists(filename):
                raise Exception("ویدئو دانلود نشد.")

            bot.edit_message_text(
                "ویدئو دریافت شد؛ در حال ارسال... 🎬",
                message.chat.id,
                status.message_id
            )

            with open(filename, "rb") as video:
                bot.send_video(message.chat.id, video)

            if not AUDD_TOKEN:
                bot.send_message(
                    message.chat.id,
                    "ویدئو ارسال شد؛ برای تشخیص آهنگ هنوز کلید سرویس تشخیص موسیقی تنظیم نشده."
                )
                return

            audio = os.path.join(folder, "audio.mp3")

            subprocess.run(
                ["ffmpeg", "-y", "-i", filename, "-vn",
                 "-t", "60", "-ac", "1", "-b:a", "128k", audio],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            with open(audio, "rb") as file:
                result = requests.post(
                    "https://api.audd.io/",
                    data={"api_token": AUDD_TOKEN},
                    files={"file": file},
                    timeout=60
                ).json()

            if result.get("result"):
                song = result["result"]
                bot.send_message(
                    message.chat.id,
                    f"🎵 اسم آهنگ: {song.get('title', 'نامشخص')}\n"
                    f"🎤 خواننده: {song.get('artist', 'نامشخص')}"
                )
            else:
                bot.send_message(message.chat.id, "نتونستم آهنگ این ویدئو رو تشخیص بدم.")

    except Exception as error:
        bot.send_message(
            message.chat.id,
            "مشکلی در دریافت یا پردازش ویدئو پیش اومد. ممکنه لینک خصوصی یا نامعتبر باشه."
        )


@bot.message_handler(func=lambda m: True)
def other(message):
    bot.reply_to(message, "لطفاً لینک ریلز اینستاگرام رو بفرست.")


bot.infinity_polling()cat main.py > /sdcard/main.txt

nano main.py
import tempfile
import logging


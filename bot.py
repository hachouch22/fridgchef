import os
import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes, CommandHandler
import google.generativeai as genai

# إعدادات المفاتيح (يفضل لاحقاً وضعها في متغيرات بيئة)
TELEGRAM_TOKEN = "7936310622:AAFSFYN8jQgg6Woa87Y8vAEQlHdXzT415ps"
GEMINI_KEY = "AIzaSyBQJ8llT7wP7Kul2qpJ_ZMEsfqt8aMn5Tk"

# إعداد الذكاء الاصطناعي
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

# رسالة الترحيب /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في بوت شيف الثلاجة! 🍳\n\n"
        "صور لي محتويات ثلاجتك أو أي مكونات لديك، وسأقترح عليك طبخة لذيذة مع طريقة التحضير."
    )

# معالجة الصور المرسلة
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_chat_action("upload_document") # يظهر للمستخدم أن البوت يحلل
    
    # تحميل الصورة
    photo_file = await update.message.photo[-1].get_file()
    image_path = f"{photo_file.file_id}.jpg"
    await photo_file.download_to_drive(image_path)

    try:
        from PIL import Image
        img = Image.open(image_path)
        
        # الطلب الموجه للذكاء الاصطناعي
        prompt = (
            "حلل هذه الصورة بدقة واستخرج كل المكونات الغذائية الظاهرة. "
            "ثم اقترح وصفة طبخ عربية شهية تعتمد بشكل أساسي على هذه المكونات. "
            "نظم الرد كالتالي: \n"
            "1. المكونات التي وجدتها.\n"
            "2. اسم الطبخة.\n"
            "3. طريقة التحضير خطوة بخطوة."
        )
        
        response = model.generate_content([prompt, img])
        await update.message.reply_text(response.text)
        
    except Exception as e:
        await update.message.reply_text("حدث خطأ أثناء تحليل الصورة، حاول مرة أخرى بوضوح أكبر.")
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)

# تشغيل البوت
if __name__ == '__main__':
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    print("البوت ينبض بالحياة...")

    app.run_polling()

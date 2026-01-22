import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------- إعداد المراحل والمواد ----------------
stages = ["أول متوسط", "ثاني متوسط", "ثالث متوسط"]
subjects = ["الرياضيات","الفيزياء","الكيمياء","الأحياء","الإسلامية","الاجتماعيات","العربي","الانكليزي"]
types = ["ملخصات","الكتاب","الأسئلة"]

# ---------------- مسار مجلد البيانات ----------------
BASE_PATH = "/path/to/bot_student"  # غيره حسب مكان مجلدك
BASE_PATH_BOOKS = os.path.join(BASE_PATH,"Bot_book")
BASE_PATH_ASK = os.path.join(BASE_PATH,"bot_ask")
BASE_PATH_TALKIS = os.path.join(BASE_PATH,"bot_talkis")

# ---------------- تتبع حالة كل طالب ----------------
user_state = {}  # يمكن أن تكون القيمة stage فقط أو (stage, subject)

# ---------------- وظائف البوت ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "👋 مرحبا بك في بوت الدراسة\n\n"
        "📚 من هنا تستطيع الحصول على:\n"
        "• الكتب\n"
        "• الملخصات\n"
        "• الأسئلة\n\n"
        "👨‍💻 مبرمج البوت ----> @TIY_J1\n\n"
        "⬇️ اختر مرحلتك الدراسية:"
    )
    keyboard = [[InlineKeyboardButton(stage, callback_data=f"stage:{stage}")] for stage in stages]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await query.answer()
        user_id = query.from_user.id
        data = query.data

        # ---------------- زر الرجوع للمراحل ----------------
        if data == "back_to_stages":
            user_state.pop(user_id, None)
            keyboard = [[InlineKeyboardButton(stage, callback_data=f"stage:{stage}")] for stage in stages]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text("اختر مرحلتك:", reply_markup=reply_markup)
            return

        # ---------------- زر الرجوع للمواد ----------------
        if data == "back_to_subjects":
            state = user_state.get(user_id)
            if isinstance(state, tuple):
                user_state[user_id] = state[0]  # احتفظ بالمرحلة فقط
            keyboard = [[InlineKeyboardButton(sub, callback_data=f"subject:{sub}")] for sub in subjects]
            keyboard.append([InlineKeyboardButton("رجوع للمراحل", callback_data="back_to_stages")])
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text("اختر المادة:", reply_markup=reply_markup)
            return

        # ---------------- زر الرجوع لقائمة الكتاب ----------------
        if data == "back_to_book_list":
            state = user_state.get(user_id)
            if isinstance(state, tuple):
                stage, subject = state
                user_state[user_id] = (stage, subject)
            keyboard = [[InlineKeyboardButton(t, callback_data=f"type:{t}")] for t in types]
            keyboard.append([InlineKeyboardButton("رجوع للمواد", callback_data="back_to_subjects")])
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text("اختر القسم:", reply_markup=reply_markup)
            return

        # ---------------- اختيار المرحلة ----------------
        if data.startswith("stage:"):
            stage = data.split(":",1)[1]
            user_state[user_id] = stage
            keyboard = [[InlineKeyboardButton(sub, callback_data=f"subject:{sub}")] for sub in subjects]
            keyboard.append([InlineKeyboardButton("رجوع للمراحل", callback_data="back_to_stages")])
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text("اختر المادة:", reply_markup=reply_markup)
            return

        # ---------------- اختيار المادة ----------------
        if data.startswith("subject:"):
            subject = data.split(":",1)[1]
            stage = user_state.get(user_id)
            if not stage:
                return
            user_state[user_id] = (stage, subject)
            keyboard = [[InlineKeyboardButton(t, callback_data=f"type:{t}")] for t in types]
            keyboard.append([InlineKeyboardButton("رجوع للمواد", callback_data="back_to_subjects")])
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text("اختر القسم:", reply_markup=reply_markup)
            return

        # ---------------- اختيار نوع المحتوى ----------------
        if data.startswith("type:"):
            type_choice = data.split(":",1)[1]
            state = user_state.get(user_id)
            if not isinstance(state, tuple):
                return
            stage, subject = state

            # تحديد كود المرحلة
            stage_map = {
                "أول متوسط": "100",
                "ثاني متوسط": "200",
                "ثالث متوسط": "300"
            }
            stage_code = stage_map.get(stage,"100")

            if type_choice == "الكتاب":
                # العربي والإنكليزي لديهم ملفات فرعية
                if subject == "العربي":
                    keyboard = [
                        [InlineKeyboardButton("الجزء الأول", callback_data="arabic_part1")],
                        [InlineKeyboardButton("الجزء الثاني", callback_data="arabic_part2")],
                        [InlineKeyboardButton("رجوع للقائمة", callback_data="back_to_book_list")]
                    ]
                    reply_markup = InlineKeyboardMarkup(keyboard)
                    await query.edit_message_text("اختر الكتاب:", reply_markup=reply_markup)
                    return
                elif subject == "الانكليزي":
                    keyboard = [
                        [InlineKeyboardButton("الملون", callback_data="english_colored")],
                        [InlineKeyboardButton("النشاط", callback_data="english_activity")],
                        [InlineKeyboardButton("رجوع للقائمة", callback_data="back_to_book_list")]
                    ]
                    reply_markup = InlineKeyboardMarkup(keyboard)
                    await query.edit_message_text("اختر الكتاب:", reply_markup=reply_markup)
                    return
                else:
                    # الكتب الأخرى
                    file_path = os.path.join(BASE_PATH_BOOKS,subject,f"{stage_code}.pdf")
                    if os.path.exists(file_path):
                        await context.bot.send_document(chat_id=query.message.chat_id, document=open(file_path,"rb"))
                    else:
                        await query.edit_message_text("ملف الكتاب غير موجود.")
                    return
            else:
                await query.edit_message_text(f"قسم {type_choice} فارغ مؤقتًا.")
                return

        # ---------------- ملفات العربي والإنكليزي الفرعية ----------------
        if data in ["arabic_part1","arabic_part2","english_colored","english_activity"]:
            state = user_state.get(user_id)
            if not isinstance(state, tuple):
                return
            stage, subject = state
            stage_map = {"أول متوسط":"100","ثاني متوسط":"200","ثالث متوسط":"300"}
            stage_code = stage_map.get(stage,"100")

            if data == "arabic_part1":
                file_path = os.path.join(BASE_PATH_BOOKS,"Arabic",f"{stage_code}_part1.pdf")
            elif data == "arabic_part2":
                file_path = os.path.join(BASE_PATH_BOOKS,"Arabic",f"{stage_code}_part2.pdf")
            elif data == "english_colored":
                file_path = os.path.join(BASE_PATH_BOOKS,"English",f"{stage_code}_colored.pdf")
            elif data == "english_activity":
                file_path = os.path.join(BASE_PATH_BOOKS,"English",f"{stage_code}_activity.pdf")

            if os.path.exists(file_path):
                await context.bot.send_document(chat_id=query.message.chat_id, document=open(file_path,"rb"))
            else:
                await query.edit_message_text("ملف غير موجود.")

            keyboard = [[InlineKeyboardButton("رجوع للقائمة", callback_data="back_to_book_list")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text("اختر القسم:", reply_markup=reply_markup)
            return

    except Exception as e:
        logger.error("Error in button handler", exc_info=e)
        if hasattr(update,'message') and update.message:
            await update.message.reply_text("حدث خطأ أثناء اختيارك، حاول مرة أخرى.")

# ---------------- Error Handler ----------------
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(msg="Exception while handling an update:", exc_info=context.error)
    if update and hasattr(update,'message') and update.message:
        await update.message.reply_text("حدث خطأ غير متوقع، حاول مرة أخرى.")

# ---------------- تشغيل البوت ----------------
app = ApplicationBuilder().token("YOUR_BOT_TOKEN_HERE").build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_error_handler(error_handler)
if __name__ == "__main__":
    app = ApplicationBuilder().token(os.environ["BOT_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_error_handler(error_handler)
    app.run_polling()
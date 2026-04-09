# bot/handlers.py
from telegram import Update
from telegram.ext import CallbackContext, ContextTypes # Added ContextTypes for consistency
from keyboards import get_start_keyboard, get_paths_keyboard, get_day_one_confirmation_keyboard, get_task_keyboard, get_purity_keyboard, get_nightly_evaluation_keyboard
from bot.messages import get_daily_message, MOTIVATIONAL_RESPONSE, TRACKS_DATA, CLOSING_MESSAGE, NIGHTLY_EVALUATION_PROMPT, NIGHTLY_EVALUATION_RESPONSES
from database.db_handler import db_handler # Import the actual db_handler
from datetime import datetime

async def start_command(update: Update, context: CallbackContext) -> None:
    """
    Handles the /start command.
    Sends a welcome message and displays the start keyboard.
    """
    # Welcome message from the document (placeholder used as document not provided)
    welcome_message = (
        "أهلاً بكِ في وصال\! أنا هنا لمساعدتكِ في رحلتكِ الروحانية\.\n"
        "هل أنت مستعدة للبدء أم تودين معرفة المزيد؟"
    )

    await update.message.reply_text(
        welcome_message, reply_markup=get_start_keyboard(),
        parse_mode='MarkdownV2'
    )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None: # Use ContextTypes.DEFAULT_TYPE for consistency
    """
    Handles button clicks (callback queries).
    Transitions the UI based on the callback_data.
    """
    query = update.callback_query
    data = query.data # Use data for clarity

    # Acknowledge the callback to remove the loading state on the button
    await query.answer()

    if data == "start_journey_yes":
        await query.edit_message_text(
            text="*اختاري المسار الذي تفضلين البدء به:*",
            reply_markup=get_paths_keyboard(),
            parse_mode='MarkdownV2'
        )
    
    elif data == "learn_more":
        await query.edit_message_text(
            text="وصال هو بوت يرافقكِ في رحلتكِ الروحانية أثناء فترة العذر الشرعي، ليحافظ على صلتكِ بالله من خلال أوراد ومهام يومية تناسب حالتكِ\. اضغطي على /start للبدء\.",
            parse_mode='MarkdownV2'
        )
        
    elif data.startswith('path_'):
        # Store selection in context
        context.user_data['selected_track'] = data
        
        # Get display name safely
        track_info = TRACKS_DATA.get(data, {"display_name": "المختار"})
        display_name = track_info['display_name']

        # Save the selection to the database (placeholder)
        db_handler.save_user(
            user_id=query.from_user.id,
            username=query.from_user.username,
            track=data,
            start_date=datetime.now() # Set start_date here
        ) # Removed extra parenthesis
        
        # Success message and prompt for Day 1 schedule
        success_msg = f"تم تسجيلكِ في مسار *{display_name}* بنجاح\.\n" \
                      f"هل أنت مستعدة لاستقبال مهام اليوم الأول؟"
        await query.edit_message_text(
            text=success_msg,
            reply_markup=get_day_one_confirmation_keyboard(),
            parse_mode='MarkdownV2'
        )
        
    elif data == "confirm_start":
        # 1. جلب المسار من السياق أو قاعدة البيانات
        selected_track = context.user_data.get('selected_track', 'path_sadad_medium')
        user_id = query.from_user.id
        
        # Update user's current_day and start_date in DB
        db_handler.update_user(user_id, current_day=1, start_date=datetime.now())
        
        # 2. توليد نص رسالة اليوم الأول
        day_one_schedule_text = get_daily_message(selected_track, day_index=0) # day_index is 0 for Day 1

        # 3. إرسال الجدول (نعدل الرسالة الحالية ونضيف الأزرار)
        await query.edit_message_text(
            text=day_one_schedule_text,
            reply_markup=get_task_keyboard(),
            parse_mode='MarkdownV2'
        )

    elif data == "task_remind_later":
        await query.edit_message_text(
            text="تم تذكيركِ لاحقاً\. لا تنسي أن كل خطوة نحو الله هي تقدم\.",
            parse_mode='MarkdownV2'
        )

    elif data == "task_done":
        # إرسال الرد التحفيزي مع زر الطهر
        await query.edit_message_text(
            text=MOTIVATIONAL_RESPONSE,
            reply_markup=get_purity_keyboard(),
            parse_mode='MarkdownV2'
        )

    elif data == "task_pure_prayer_time":
        user_id = query.from_user.id
        db_handler.set_user_inactive(user_id) # Set user status to inactive
        
        await query.edit_message_text(
            text=CLOSING_MESSAGE,
            parse_mode='MarkdownV2',
            disable_web_page_preview=False # Allow preview for the form link
        )

    elif data.startswith("evaluation_"):
        user_id = query.from_user.id
        evaluation_type = data.split('_')[1] # 'done', 'some', 'failed'
        
        response_message = NIGHTLY_EVALUATION_RESPONSES.get(data, "شكراً لمشاركتكِ\.")
        
        # Store evaluation response in DB (optional, but good for analytics)
        db_handler.update_user(user_id, evaluation_responses={"$push": {"timestamp": datetime.now(), "response": evaluation_type}})

        await query.edit_message_text(
            text=response_message,
            parse_mode='MarkdownV2'
        )
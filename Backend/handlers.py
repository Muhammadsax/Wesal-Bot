# bot/handlers.py
from telegram import Update
from telegram.ext import CallbackContext, ContextTypes # Added ContextTypes for consistency
from keyboards import get_start_keyboard, get_paths_keyboard, get_day_one_confirmation_keyboard, get_task_keyboard, get_purity_keyboard
from bot.messages import get_daily_message, MOTIVATIONAL_RESPONSE

# Placeholder for database handler, as it's not provided in the context
# In a real application, you would import it from database.db_handler
def save_user(user_id: int, username: str, track: str):
    print(f"Saving user {username} ({user_id}) with track: {track}")
    # Here you would implement your database saving logic
    pass
async def start_command(update: Update, context: CallbackContext) -> None:
    """
    Handles the /start command.
    Sends a welcome message and displays the start keyboard.
    """
    # Welcome message from the document (placeholder used as document not provided)
    welcome_message = (
        "أهلاً بك في وصال! أنا هنا لمساعدتك في رحلتك الروحانية.\n"
        "هل أنت مستعدة للبدء أم تودين معرفة المزيد؟"
    )

    await update.message.reply_text(
        welcome_message, reply_markup=get_start_keyboard()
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
            text="اختاري المسار الذي تفضلين البدء به:",
            reply_markup=get_paths_keyboard()
        )
        
    elif data.startswith('path_'): # Changed from 'track_' to 'path_' to match get_paths_keyboard callback_data
        # Extract path name from callback_data
        selected_path = data.split('_')[1] # e.g., 'sumo', 'sadad', 'sakinah'
        
        # Store selection in context to use it in the next step
        context.user_data['selected_track'] = data

        # Save the selection to the database (placeholder)
        save_user(
            user_id=query.from_user.id,
            username=query.from_user.username,
            track=selected_path
        )
        
        # Success message and prompt for Day 1 schedule
        success_msg = f"تم تسجيلك في مسار {selected_path} بنجاح.\n" \
                      f"هل أنت مستعدة لاستقبال مهام اليوم الأول؟"
        await query.edit_message_text(
            text=success_msg,
            reply_markup=get_day_one_confirmation_keyboard() # Offer confirmation for Day 1
        )
        
    elif data == "confirm_start":
        # 1. جلب المسار من السياق أو قاعدة البيانات
        selected_track = context.user_data.get('selected_track', 'path_sadad_medium')
        
        # 2. توليد نص رسالة اليوم الأول
        day_one_schedule_text = get_daily_message(selected_track, day_index=0)

        # 3. إرسال الجدول (نعدل الرسالة الحالية ونضيف الأزرار)
        await query.edit_message_text(
            text=day_one_schedule_text,
            reply_markup=get_task_keyboard(),
            parse_mode='MarkdownV2'
        )

    elif data == "task_done":
        # إرسال الرد التحفيزي مع زر الطهر
        await query.edit_message_text(
            text=MOTIVATIONAL_RESPONSE,
            reply_markup=get_purity_keyboard(),
            parse_mode='MarkdownV2'
        )
# bot/keyboards.py
from telegram import InlineKeyboardMarkup, InlineKeyboardButton

def get_start_keyboard() -> InlineKeyboardMarkup:
    """
    Generates the inline keyboard for the start interface.
    Buttons: "نعم، ابدئي وصالك", "أريد معرفة المزيد"
    """
    keyboard = [
        [
            InlineKeyboardButton("نعم، ابدئي وصالك", callback_data="start_journey_yes"),
            InlineKeyboardButton("أريد معرفة المزيد", callback_data="learn_more")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_paths_keyboard() -> InlineKeyboardMarkup:
    """
    Generates the inline keyboard for choosing paths.
    Buttons: "مسار سمو "مكثف"", "مسار سداد "متوسط"", "مسار سكينة "ميسر""
    """
    keyboard = [
        [InlineKeyboardButton('مسار سمو "مكثف"', callback_data='path_sumo_intensive')],
        [InlineKeyboardButton('مسار سداد "متوسط"', callback_data='path_sadad_medium')],
        [InlineKeyboardButton('مسار سكينة "ميسر"', callback_data='path_sakinah_easy')]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_task_interaction_keyboard() -> InlineKeyboardMarkup:
    """
    Generates the inline keyboard for task interaction.
    Buttons: "تم الإنجاز", "تذكير لاحق", "تم الطهر، وحان وصال الصلاة"
    """
    keyboard = [
        [InlineKeyboardButton("تم الإنجاز", callback_data="task_done")],
        [InlineKeyboardButton("تذكير لاحق", callback_data="task_remind_later")],
        [InlineKeyboardButton("تم الطهر، وحان وصال الصلاة", callback_data="task_pure_prayer_time")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_day_one_confirmation_keyboard() -> InlineKeyboardMarkup:
    """
    Generates the inline keyboard for confirming Day 1 schedule after path selection.
    Buttons: "نعم، ابدئي مهام اليوم"
    """
    keyboard = [
        [InlineKeyboardButton("نعم، ابدئي مهام اليوم", callback_data="confirm_start")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_task_keyboard() -> InlineKeyboardMarkup:
    """
    Generates buttons for daily tasks: Done and Remind later.
    """
    keyboard = [
        [InlineKeyboardButton("تم الإنجاز ✅", callback_data="task_done")],
        [InlineKeyboardButton("تذكير لاحق ⏰", callback_data="task_remind_later")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_purity_keyboard() -> InlineKeyboardMarkup:
    """
    Generates the button for the 'Pure' state.
    """
    keyboard = [
        [InlineKeyboardButton("تم الطهر، وحان وصال الصلاة", callback_data="task_pure_prayer_time")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_nightly_evaluation_keyboard() -> InlineKeyboardMarkup:
    """
    Generates the inline keyboard for nightly evaluation.
    Buttons: "أنجزت", "بعضها", "غلبتني نفسي"
    """
    keyboard = [
        [InlineKeyboardButton("أنجزت", callback_data="evaluation_done")],
        [InlineKeyboardButton("بعضها", callback_data="evaluation_some")],
        [InlineKeyboardButton("غلبتني نفسي", callback_data="evaluation_failed")]
    ]
    return InlineKeyboardMarkup(keyboard)
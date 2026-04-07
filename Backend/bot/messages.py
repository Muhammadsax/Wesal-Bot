# bot/messages.py

DAY_ONE_TASKS = {
    "title": "اليوم الأول: راحة واحتساب",
    "description": "تقديراً للألم الجسدي المعتاد في هذا اليوم، أنتِ معفاة من المهام المتعدية.",
    "spiritual_act": "عبادة الصبر على التعب الجسدي والألم، واحتساب هذا الوقت لله."
}

def get_daily_message(track_key: str, day_number: int = 1) -> str:
    """
    Generates the daily message based on the track and day number.
    Formats the text using professional Markdown.
    """
    tracks_info = {
        "sumo_intensive": {
            "name": "سمو (مكثف)",
            "quran": "ختمة فمي بشوق",
            "dhikr": "الصلاة على النبي: 1000 مرة"
        },
        "sadad_medium": {
            "name": "سداد (متوسط)",
            "quran": "قراءة جزء كامل",
            "dhikr": "الصلاة على النبي: 500 مرة"
        },
        "sakinah_easy": {
            "name": "سكينة (ميسر)",
            "quran": "قراءة نصف جزء",
            "dhikr": "الصلاة على النبي: 100 مرة"
        }
    }

    track = tracks_info.get(track_key, tracks_info["sadad_medium"])

    msg = f"*صباح الوصال*\n\n"
    msg += f"*الخطة اليومية - {track['name']}*\n\n"
    msg += f"*مهمة اليوم المتغيرة: {DAY_ONE_TASKS['title']}*\n"
    msg += f"{DAY_ONE_TASKS['description']}\n\n"
    msg += f"*المهام الثابتة:*\n"
    msg += f"- أذكار الصباح والمساء\n"
    msg += f"- الورد القرآني: {track['quran']}\n"
    msg += f"- {track['dhikr']}\n\n"
    msg += f"*الجانب الروحي:*\n"
    msg += f"{DAY_ONE_TASKS['spiritual_act']}\n\n"
    msg += "_هل تم إنجاز مهام اليوم؟_"
    
    return msg
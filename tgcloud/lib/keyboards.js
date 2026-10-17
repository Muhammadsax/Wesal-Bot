// lib/keyboards.js - Inline keyboards for Wesal Bot

export function getStartKeyboard() {
  return {
    inline_keyboard: [
      [
        { text: 'نعم، ابدئي وصالك 🌿', callback_data: 'start_journey_yes' },
        { text: 'أريد معرفة المزيد 💡', callback_data: 'learn_more' }
      ]
    ]
  };
}

export function getPathsKeyboard() {
  return {
    inline_keyboard: [
      [{ text: 'مسار سُمو "مكثف" 🌟', callback_data: 'path_sumo_intensive' }],
      [{ text: 'مسار سداد "متوسط" 🌿', callback_data: 'path_sadad_medium' }],
      [{ text: 'مسار سكينة "ميسر" 🕊️', callback_data: 'path_sakinah_easy' }],
      [{ text: '⬅️ العودة للبداية', callback_data: 'back_to_start' }]
    ]
  };
}

export function getDayOneConfirmationKeyboard() {
  return {
    inline_keyboard: [
      [{ text: 'نعم، ابدئي مهام اليوم ✨', callback_data: 'confirm_start' }],
      [{ text: '🔄 اختيار مسار آخر', callback_data: 'start_journey_yes' }]
    ]
  };
}

export function getTaskKeyboard(currentDay = 1) {
  const navRow = [];
  if (currentDay > 1) {
    navRow.push({ text: `⬅️ اليوم السابق (${currentDay - 1})`, callback_data: 'prev_day' });
  }
  if (currentDay < 7) {
    navRow.push({ text: `اليوم التالي (${currentDay + 1}) ➡️`, callback_data: 'next_day' });
  }

  const rows = [
    [
      { text: 'تم الإنجاز بنجاح ✅', callback_data: 'task_done' },
      { text: 'تذكير لاحق ⏰', callback_data: 'task_remind_later' }
    ],
    [
      { text: 'تقييم اليوم 🌙', callback_data: 'open_eval' },
      { text: 'تغيير المسار 🔄', callback_data: 'start_journey_yes' }
    ]
  ];

  if (navRow.length > 0) {
    rows.push(navRow);
  }

  rows.push([
    { text: 'تم الطهر، وحان وصال الصلاة 🌸', callback_data: 'task_pure_prayer_time' }
  ]);

  return { inline_keyboard: rows };
}

export function getPurityKeyboard(currentDay = 1) {
  const rows = [
    [
      { text: 'تقييم اليوم 🌙', callback_data: 'open_eval' }
    ]
  ];

  if (currentDay < 7) {
    rows[0].push({ text: `الانتقال لليوم (${currentDay + 1}) ➡️`, callback_data: 'next_day' });
  }

  rows.push([
    { text: 'عرض مهام اليوم 📋', callback_data: 'show_today' }
  ]);

  rows.push([
    { text: 'تم الطهر، وحان وصال الصلاة 🌸', callback_data: 'task_pure_prayer_time' }
  ]);

  return { inline_keyboard: rows };
}

export function getNightlyEvaluationKeyboard() {
  return {
    inline_keyboard: [
      [
        { text: 'أنجزت 🌟', callback_data: 'evaluation_done' },
        { text: 'بعضها 🌿', callback_data: 'evaluation_some' }
      ],
      [
        { text: 'غلبتني نفسي 🤍', callback_data: 'evaluation_failed' }
      ],
      [
        { text: 'العودة لمهام اليوم 📋', callback_data: 'show_today' }
      ]
    ]
  };
}

export function getPostEvaluationKeyboard(currentDay = 1) {
  const rows = [];
  if (currentDay < 7) {
    rows.push([
      { text: `الانتقال لليوم (${currentDay + 1}) ➡️`, callback_data: 'next_day' }
    ]);
  }
  rows.push([
    { text: 'عرض مهام اليوم 📋', callback_data: 'show_today' }
  ]);
  rows.push([
    { text: 'تم الطهر، وحان وصال الصلاة 🌸', callback_data: 'task_pure_prayer_time' }
  ]);
  return { inline_keyboard: rows };
}

export function getRestartKeyboard() {
  return {
    inline_keyboard: [
      [{ text: 'بدء رحلة جديدة مع وصال 🌿', callback_data: 'restart_journey' }]
    ]
  };
}

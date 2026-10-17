// handlers/callback_query.js - Handles inline keyboard button clicks
import { api } from 'sdk';
import {
  WELCOME_MESSAGE,
  LEARN_MORE_MESSAGE,
  MOTIVATIONAL_RESPONSE,
  CLOSING_MESSAGE,
  NIGHTLY_EVALUATION_PROMPT,
  NIGHTLY_EVALUATION_RESPONSES,
  getDailyMessage
} from '../lib/messages.js';
import {
  getStartKeyboard,
  getPathsKeyboard,
  getDayOneConfirmationKeyboard,
  getTaskKeyboard,
  getPurityKeyboard,
  getNightlyEvaluationKeyboard,
  getPostEvaluationKeyboard,
  getRestartKeyboard
} from '../lib/keyboards.js';
import { TRACKS_DATA } from '../lib/tracks.js';
import {
  getUser,
  saveUserTrack,
  updateUserDay,
  setUserInactive,
  recordEvaluation
} from '../lib/db.js';

async function safeEditMessage(chatId, messageId, text, reply_markup) {
  try {
    await api.editMessageText({
      chat_id: chatId,
      message_id: messageId,
      text,
      parse_mode: 'HTML',
      reply_markup,
    });
  } catch (err) {
    if (err.description && err.description.includes('message is not modified')) {
      return;
    }
    try {
      await api.sendMessage({
        chat_id: chatId,
        text,
        parse_mode: 'HTML',
        reply_markup,
      });
    } catch (sendErr) {
      console.error('safeEditMessage send fallback error:', sendErr);
    }
  }
}

export default async function (query, ctx) {
  const data = query.data;
  const chatId = query.message?.chat?.id;
  const messageId = query.message?.message_id;
  const userId = query.from?.id;

  // إزالة حالة التحميل عن الزر فوراً وبأمان
  try {
    await api.answerCallbackQuery({ callback_query_id: query.id });
  } catch (err) {
    // تجاهل خطأ انتهاء وقت الاستجابة
  }

  if (!chatId || !messageId) {
    return;
  }

  // 1. بدء الرحلة / اختيار المسار
  if (data === 'start_journey_yes' || data === 'change_track') {
    await safeEditMessage(
      chatId,
      messageId,
      '<b>اختاري المسار الذي يناسب وقتكِ وطاقتكِ:</b> 🌿',
      getPathsKeyboard()
    );
    return;
  }

  // 2. معرفة المزيد
  if (data === 'learn_more') {
    await safeEditMessage(
      chatId,
      messageId,
      LEARN_MORE_MESSAGE,
      getStartKeyboard()
    );
    return;
  }

  // 3. العودة للبداية / إعادة الرحلة
  if (data === 'back_to_start' || data === 'restart_journey') {
    await safeEditMessage(
      chatId,
      messageId,
      WELCOME_MESSAGE,
      getStartKeyboard()
    );
    return;
  }

  // 4. اختيار مسار معين (سمو / سداد / سكينة)
  if (data.startsWith('path_')) {
    const trackInfo = TRACKS_DATA[data] || TRACKS_DATA.path_sadad_medium;

    if (userId) {
      await saveUserTrack(userId, {
        username: query.from?.username || '',
        firstName: query.from?.first_name || '',
        track: data
      });
    }

    const successMsg = `تم تسجيلكِ في <b>${trackInfo.name}</b> بنجاح ✨\n\n` +
      `<i>${trackInfo.description}</i>\n\n` +
      `📖 <b>القرآن:</b> ${trackInfo.quran}\n` +
      `📿 <b>الذكر:</b> ${trackInfo.dhikr}\n\n` +
      `هل أنتِ مستعدة لاستقبال مهام اليوم الأول؟`;

    await safeEditMessage(
      chatId,
      messageId,
      successMsg,
      getDayOneConfirmationKeyboard()
    );
    return;
  }

  // 5. تأكيد البدء وعرض مهام اليوم الأول
  if (data === 'confirm_start') {
    let user = userId ? await getUser(userId) : null;
    const track = user?.track || 'path_sadad_medium';

    if (userId) {
      await updateUserDay(userId, 1);
    }

    const dailyText = getDailyMessage(track, 1);
    await safeEditMessage(
      chatId,
      messageId,
      dailyText,
      getTaskKeyboard(1)
    );
    return;
  }

  // 6. تم الإنجاز
  if (data === 'task_done') {
    const user = userId ? await getUser(userId) : null;
    const currentDay = user?.currentDay || 1;

    await safeEditMessage(
      chatId,
      messageId,
      MOTIVATIONAL_RESPONSE,
      getPurityKeyboard(currentDay)
    );
    return;
  }

  // 7. تذكير لاحق
  if (data === 'task_remind_later') {
    const user = userId ? await getUser(userId) : null;
    const currentDay = user?.currentDay || 1;

    const reminderText = `⏰ <b>تم تسجيل طلب التذكير!</b>\n\n` +
      `لا تنسي أن كل خطوة نحو الله هي تقدم وقربة.. بارك الله في سعيكِ ووقتكِ.\n` +
      `يمكنكِ العودة لمهامكِ في أي وقت بالضغط على الزر أدناه:`;

    await safeEditMessage(
      chatId,
      messageId,
      reminderText,
      getTaskKeyboard(currentDay)
    );
    return;
  }

  // 8. فتح نافذة التقييم الليلي
  if (data === 'open_eval') {
    await safeEditMessage(
      chatId,
      messageId,
      NIGHTLY_EVALUATION_PROMPT,
      getNightlyEvaluationKeyboard()
    );
    return;
  }

  // 9. استجابة التقييم (أنجزت / بعضها / غلبتني نفسي)
  if (data.startsWith('evaluation_')) {
    const user = userId ? await getUser(userId) : null;
    const currentDay = user?.currentDay || 1;
    const evalType = data.replace('evaluation_', '');

    if (userId) {
      await recordEvaluation(userId, currentDay, evalType);
    }

    const responseMsg = NIGHTLY_EVALUATION_RESPONSES[data] || 'شكراً لمشاركتكِ 🤍';

    await safeEditMessage(
      chatId,
      messageId,
      responseMsg,
      getPostEvaluationKeyboard(currentDay)
    );
    return;
  }

  // 10. الانتقال لليوم التالي
  if (data === 'next_day') {
    const user = userId ? await getUser(userId) : null;
    const track = user?.track || 'path_sadad_medium';
    const nextDay = Math.min((user?.currentDay || 1) + 1, 7);

    if (userId) {
      await updateUserDay(userId, nextDay);
    }

    const dailyText = getDailyMessage(track, nextDay);
    await safeEditMessage(
      chatId,
      messageId,
      dailyText,
      getTaskKeyboard(nextDay)
    );
    return;
  }

  // 11. الرجوع لليوم السابق
  if (data === 'prev_day') {
    const user = userId ? await getUser(userId) : null;
    const track = user?.track || 'path_sadad_medium';
    const prevDay = Math.max((user?.currentDay || 1) - 1, 1);

    if (userId) {
      await updateUserDay(userId, prevDay);
    }

    const dailyText = getDailyMessage(track, prevDay);
    await safeEditMessage(
      chatId,
      messageId,
      dailyText,
      getTaskKeyboard(prevDay)
    );
    return;
  }

  // 12. عرض مهام اليوم
  if (data === 'show_today') {
    const user = userId ? await getUser(userId) : null;
    const track = user?.track || 'path_sadad_medium';
    const currentDay = user?.currentDay || 1;

    const dailyText = getDailyMessage(track, currentDay);
    await safeEditMessage(
      chatId,
      messageId,
      dailyText,
      getTaskKeyboard(currentDay)
    );
    return;
  }

  // 13. تم الطهر وحان وصال الصلاة
  if (data === 'task_pure_prayer_time') {
    if (userId) {
      await setUserInactive(userId);
    }

    await safeEditMessage(
      chatId,
      messageId,
      CLOSING_MESSAGE,
      getRestartKeyboard()
    );
    return;
  }
}

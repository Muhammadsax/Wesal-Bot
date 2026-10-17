// handlers/message.js - Handles incoming message updates (commands and text)
import { api } from 'sdk';
import {
  WELCOME_MESSAGE,
  HELP_MESSAGE,
  NIGHTLY_EVALUATION_PROMPT,
  CLOSING_MESSAGE,
  getDailyMessage
} from '../lib/messages.js';
import {
  getStartKeyboard,
  getPathsKeyboard,
  getNightlyEvaluationKeyboard,
  getTaskKeyboard,
  getRestartKeyboard
} from '../lib/keyboards.js';
import { getUser, setUserInactive } from '../lib/db.js';

export default async function (message, ctx) {
  const chatId = message.chat?.id;
  if (!chatId) return;

  const text = (message.text || '').trim();
  const userId = message.from?.id;

  // 1. أمر البداية /start
  if (text.startsWith('/start')) {
    await api.sendMessage({
      chat_id: chatId,
      text: WELCOME_MESSAGE,
      parse_mode: 'HTML',
      reply_markup: getStartKeyboard()
    });
    return;
  }

  // 2. أمر عرض مهام اليوم /today أو /tasks
  if (text === '/today' || text === '/tasks') {
    const user = await getUser(userId);
    if (!user || !user.track) {
      await api.sendMessage({
        chat_id: chatId,
        text: 'لم يتم تحديد مساركِ بعد! 🌿\nاضغطي على /start للبدء واختيار المسار المناسب.',
        parse_mode: 'HTML',
        reply_markup: getStartKeyboard()
      });
      return;
    }

    const currentDay = user.currentDay || 1;
    const dailyText = getDailyMessage(user.track, currentDay);
    await api.sendMessage({
      chat_id: chatId,
      text: dailyText,
      parse_mode: 'HTML',
      reply_markup: getTaskKeyboard(currentDay)
    });
    return;
  }

  // 3. أمر تغيير المسار /track
  if (text === '/track') {
    await api.sendMessage({
      chat_id: chatId,
      text: '<b>اختاري المسار الذي تفضلين:</b> 🌿',
      parse_mode: 'HTML',
      reply_markup: getPathsKeyboard()
    });
    return;
  }

  // 4. أمر التقييم /eval أو /review
  if (text === '/eval' || text === '/review') {
    await api.sendMessage({
      chat_id: chatId,
      text: NIGHTLY_EVALUATION_PROMPT,
      parse_mode: 'HTML',
      reply_markup: getNightlyEvaluationKeyboard()
    });
    return;
  }

  // 5. أمر الطهر /pure أو /finish
  if (text === '/pure' || text === '/finish') {
    if (userId) {
      await setUserInactive(userId);
    }
    await api.sendMessage({
      chat_id: chatId,
      text: CLOSING_MESSAGE,
      parse_mode: 'HTML',
      reply_markup: getRestartKeyboard()
    });
    return;
  }

  // 6. أمر المساعدة /help
  if (text === '/help') {
    await api.sendMessage({
      chat_id: chatId,
      text: HELP_MESSAGE,
      parse_mode: 'HTML'
    });
    return;
  }

  // رد افتراضي لأي نص آخر
  await api.sendMessage({
    chat_id: chatId,
    text: `أهلاً بكِ 🌿\nيمكنكِ الضغط على /start للبدء، أو /today لعرض مهام اليوم، أو /help لمعرفة الأوامر المتاحة.`,
    parse_mode: 'HTML',
    reply_markup: getStartKeyboard()
  });
}

// lib/db.js - Database helper functions using tgcloud sdk/db
import { db } from 'sdk';
import { eq } from 'sdk/db';
import { users, evaluations } from '../schema.js';

export async function getUser(telegramId) {
  if (!telegramId) return null;
  try {
    return await db.select().from(users).where(eq(users.telegramId, telegramId)).get();
  } catch (err) {
    console.error('getUser error:', err);
    return null;
  }
}

export async function saveUserTrack(telegramId, { username = '', firstName = '', track = 'path_sadad_medium' }) {
  if (!telegramId) return null;
  const now = new Date();

  try {
    const existing = await getUser(telegramId);
    if (existing) {
      await db.update(users)
        .set({
          username: username || existing.username || '',
          firstName: firstName || existing.firstName || '',
          track,
          status: 'active',
          currentDay: 1,
          updatedAt: now,
        })
        .where(eq(users.telegramId, telegramId))
        .run();
    } else {
      await db.insert(users).values({
        telegramId,
        username: username || '',
        firstName: firstName || '',
        track,
        status: 'active',
        currentDay: 1,
        createdAt: now,
        updatedAt: now,
      }).run();
    }
    return await getUser(telegramId);
  } catch (err) {
    console.error('saveUserTrack error:', err);
    return null;
  }
}

export async function updateUserDay(telegramId, currentDay) {
  if (!telegramId) return;
  const safeDay = Math.min(Math.max(Number(currentDay) || 1, 1), 7);
  const now = new Date();
  try {
    await db.update(users)
      .set({
        currentDay: safeDay,
        updatedAt: now,
      })
      .where(eq(users.telegramId, telegramId))
      .run();
  } catch (err) {
    console.error('updateUserDay error:', err);
  }
}

export async function setUserInactive(telegramId) {
  if (!telegramId) return;
  const now = new Date();
  try {
    await db.update(users)
      .set({
        status: 'inactive',
        updatedAt: now,
      })
      .where(eq(users.telegramId, telegramId))
      .run();
  } catch (err) {
    console.error('setUserInactive error:', err);
  }
}

export async function recordEvaluation(telegramId, dayNumber, response) {
  if (!telegramId) return;
  const now = new Date();
  try {
    await db.insert(evaluations).values({
      telegramId,
      dayNumber: Number(dayNumber) || 1,
      response,
      createdAt: now,
    }).run();
  } catch (err) {
    console.error('recordEvaluation error:', err);
  }
}

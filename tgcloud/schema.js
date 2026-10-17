import { table, integer, text, index, sql } from 'sdk/db';

export const users = table('users', {
  id: integer('id').primaryKey({ autoIncrement: true }),
  telegramId: integer('telegram_id').unique().notNull(),
  username: text('username'),
  firstName: text('first_name'),
  track: text('track').default('path_sadad_medium'),
  status: text('status').default('active'),
  currentDay: integer('current_day').default(1),
  createdAt: integer('created_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
  updatedAt: integer('updated_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
}, (t) => ({
  tgIdIdx: index('idx_users_tg_id').on(t.telegramId),
  statusIdx: index('idx_users_status').on(t.status),
}));

export const evaluations = table('evaluations', {
  id: integer('id').primaryKey({ autoIncrement: true }),
  telegramId: integer('telegram_id').notNull(),
  dayNumber: integer('day_number').default(1),
  response: text('response').notNull(),
  createdAt: integer('created_at', { mode: 'timestamp' }).default(sql`(unixepoch())`),
}, (t) => ({
  evalTgIdIdx: index('idx_evaluations_tg_id').on(t.telegramId),
}));

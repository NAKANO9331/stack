import { z } from 'zod';
import { attemptSchema, noteSchema } from './model';

/** 單次請求的筆數上限；超過時分批送出 */
export const BATCH = 500;

/** POST /api/journal：送出本地尚未同步的變動，取回其他裝置的變動 */
export const syncRequestSchema = z.object({
  /** 上次回應給的位置；null 表示取回全部 */
  cursor: z.iso.datetime().nullable(),
  attempts: z.array(attemptSchema).max(BATCH),
  notes: z.array(noteSchema).max(BATCH),
});
export type SyncRequest = z.infer<typeof syncRequestSchema>;

export const syncResponseSchema = z.object({
  cursor: z.iso.datetime(),
  attempts: z.array(attemptSchema),
  notes: z.array(noteSchema),
});
export type SyncResponse = z.infer<typeof syncResponseSchema>;

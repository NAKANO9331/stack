import { z } from 'zod';

/** 公開網址用的名稱，規則與 GitHub 使用者名稱相同 */
export const handleSchema = z
  .string()
  .trim()
  .toLowerCase()
  .regex(/^[a-z0-9]+(-[a-z0-9]+)*$/, '只能使用英文字母、數字與連字號')
  .min(3, '至少 3 個字元')
  .max(39, '最多 39 個字元');

const isTimeZone = (timeZone: string) => {
  try {
    new Intl.DateTimeFormat('en', { timeZone });
    return true;
  } catch {
    return false;
  }
};

export const publishSchema = z.object({ handle: handleSchema, timeZone: z.string().min(1).max(64).refine(isTimeZone) });
export type PublishRequest = z.infer<typeof publishSchema>;

/** 貼到 GitHub README 的內容 */
export const cardMarkdown = (origin: string, handle: string) =>
  `[![Stack 刷題歷程](${origin}/u/${handle}/card.svg)](${origin}/u/${handle})`;

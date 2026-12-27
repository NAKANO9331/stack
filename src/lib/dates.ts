/** 使用者所在時區的日期（YYYY-MM-DD）。不可用 toISOString()，那是 UTC，臺灣早上 8 點前會變成前一天 */
export function localDay(value: Date | string): string {
  const d = typeof value === 'string' ? new Date(value) : value;
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** 日期加減天數；以日曆日計算，不受日光節約時間影響 */
export function shiftDay(day: string, delta: number): string {
  const [y, m, d] = day.split('-').map(Number);
  return localDay(new Date(y, m - 1, d + delta));
}

/** 截至 today（含）的最近 count 天，由舊到新 */
export function lastDays(count: number, today: Date = new Date()): string[] {
  const end = localDay(today);
  return Array.from({ length: count }, (_, i) => shiftDay(end, i - count + 1));
}

/** 指定時區的日期（YYYY-MM-DD）；伺服器在 UTC，不能用 localDay */
export function dayIn(timeZone: string): (value: Date | string) => string {
  const format = new Intl.DateTimeFormat('en-CA', { timeZone, year: 'numeric', month: '2-digit', day: '2-digit' });
  return (value) => {
    const part = Object.fromEntries(format.formatToParts(new Date(value)).map((p) => [p.type, p.value]));
    return `${part.year}-${part.month}-${part.day}`;
  };
}

/** 連續天數；今天還沒做題時，從昨天算起，不會一到午夜就歸零 */
export function streaksOfDays(days: ReadonlySet<string>, today: string): { current: number; longest: number } {
  let longest = 0;
  for (const day of days) {
    if (days.has(shiftDay(day, -1))) continue;
    let length = 1;
    while (days.has(shiftDay(day, length))) length++;
    longest = Math.max(longest, length);
  }
  let cursor = days.has(today) ? today : shiftDay(today, -1);
  let current = 0;
  while (days.has(cursor)) {
    current++;
    cursor = shiftDay(cursor, -1);
  }
  return { current, longest };
}

export function streaks(completedAt: string[], today: Date = new Date()): { current: number; longest: number } {
  return streaksOfDays(new Set(completedAt.filter((t) => !Number.isNaN(Date.parse(t))).map(localDay)), localDay(today));
}

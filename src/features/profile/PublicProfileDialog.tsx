"use client";

import { useEffect, useState } from 'react';
import { Alert, Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, InputAdornment, Link, TextField, Typography } from '@mui/material';
import { cardMarkdown, handleSchema } from './protocol';

/** undefined：載入中；null：沒有公開 */
type Handle = string | null | undefined;

async function request(method: 'GET' | 'PUT' | 'DELETE', body?: object): Promise<string | null> {
  const res = await fetch('/api/profile', { method, ...(body && { body: JSON.stringify(body) }) });
  const data = (await res.json().catch(() => null)) as { handle?: string | null; error?: string } | null;
  if (!res.ok) throw new Error(data?.error ?? '暫時無法處理，請稍後再試');
  return data?.handle ?? null;
}

/** 開啟或停止公開歷程，並提供貼到 GitHub 的 Markdown */
export default function PublicProfileDialog({ onClose }: { onClose: () => void }) {
  const [handle, setHandle] = useState<Handle>();
  const [input, setInput] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState(false);

  const run = async (method: 'GET' | 'PUT' | 'DELETE', body?: object) => {
    setBusy(true);
    setError('');
    try {
      setHandle(await request(method, body));
      setCopied(false);
    } catch (e) {
      setError(e instanceof TypeError ? '目前無法連線，請稍後再試' : (e as Error).message);
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    let active = true;
    request('GET').then(
      (h) => active && setHandle(h),
      () => active && setError('目前無法連線，請稍後再試')
    );
    return () => {
      active = false;
    };
  }, []);

  const publish = () => {
    const parsed = handleSchema.safeParse(input);
    if (!parsed.success) return setError(parsed.error.issues[0].message);
    void run('PUT', { handle: parsed.data, timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone });
  };
  const copy = (text: string) =>
    navigator.clipboard.writeText(text).then(() => setCopied(true), () => setError('無法複製，請手動選取文字'));

  const { origin, host } = window.location;

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm" aria-labelledby="profile-title">
      <DialogTitle id="profile-title" sx={{ fontWeight: 700 }}>公開歷程</DialogTitle>
      <DialogContent>
        {error && <Alert severity="error" sx={{ mb: 2, border: 'none' }}>{error}</Alert>}
        {handle === null && (
          <Box component="form" id="publish" onSubmit={(e) => { e.preventDefault(); publish(); }}>
            <Typography sx={{ mb: 2.5 }}>建立一個任何人都能看的頁面，並取得可以放在 GitHub 的進度卡片。</Typography>
            <TextField
              autoFocus
              fullWidth
              label="網址名稱"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              slotProps={{ input: { startAdornment: <InputAdornment position="start">{host}/u/</InputAdornment> }, htmlInput: { autoCapitalize: 'none', spellCheck: false, maxLength: 39 } }}
            />
            <Typography sx={{ mt: 2, fontSize: '0.85rem', color: 'text.secondary' }}>
              會公開：完成題數、複習次數、每日題數、各主題進度、最近完成的題目。不會公開：筆記、信箱，以及哪些題看了提示或沒寫出來。
            </Typography>
          </Box>
        )}
        {handle && (
          <>
            {/* eslint-disable-next-line @next/next/no-img-element -- 動態產生的 SVG，不需要最佳化 */}
            <img src={`/u/${handle}/card.svg`} alt="進度卡片預覽" width={480} height={236} style={{ display: 'block', maxWidth: '100%', height: 'auto' }} />
            <Typography sx={{ mt: 2 }}>
              <Link href={`/u/${handle}`} target="_blank" rel="noopener">{host}/u/{handle}</Link>
            </Typography>
            <Typography sx={{ mt: 1, fontSize: '0.85rem', color: 'text.secondary' }}>
              複製後貼到 GitHub 個人首頁的 README。GitHub 會快取圖片，更新會晚一些。
            </Typography>
            <Box component="code" sx={{ display: 'block', mt: 1.5, p: 1.5, borderRadius: 2, bgcolor: '#f5f5f7', fontSize: '0.8rem', overflowWrap: 'anywhere' }}>{cardMarkdown(origin, handle)}</Box>
          </>
        )}
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2.5 }}>
        {handle && <Button color="error" disabled={busy} onClick={() => run('DELETE')} sx={{ mr: 'auto' }}>停止公開</Button>}
        <Button color="inherit" onClick={onClose}>關閉</Button>
        {handle === null && <Button type="submit" form="publish" variant="contained" disabled={busy || !input.trim()}>公開</Button>}
        {handle && <Button variant="contained" onClick={() => copy(cardMarkdown(origin, handle))}>{copied ? '已複製' : '複製 Markdown'}</Button>}
      </DialogActions>
    </Dialog>
  );
}

'use client';

import { useState } from 'react';
import { Divider, IconButton, ListItemText, Menu, MenuItem } from '@mui/material';
import { CheckCircle, RadioButtonUnchecked, Replay } from '@mui/icons-material';
import { RESULTS, RESULT_LABEL, type ProblemRecord } from '@/features/journal/model';
import { voidAttempt } from '@/features/journal/store';
import { openNote, record as saveRecord, type ProblemRef } from './ui';

/**
 * 題目前面的圓圈。還沒做過：按一下就記錄（下方提示列可更正）；做過：開啟選單。
 * 綠色是自己寫出來，橘色是看了提示，紅色箭頭是上次沒寫出來。
 */
export default function RecordButton({ problem, record, due = false }: { problem: ProblemRef; record?: ProblemRecord; due?: boolean }) {
  const [anchor, setAnchor] = useState<HTMLElement | null>(null);
  // 等待複習的題目還沒做，和新題一樣按一下就記錄
  const last = due ? undefined : record?.last.result;
  const close = () => setAnchor(null);
  const act = (action: () => void) => () => {
    close();
    action();
  };

  return (
    <>
      <IconButton
        size="small"
        aria-label={last ? `${problem.title}：${RESULT_LABEL[last]}，更多動作` : `${problem.title}：標記為完成`}
        aria-haspopup={last ? 'menu' : undefined}
        aria-expanded={last ? !!anchor : undefined}
        onClick={(e) => (last ? setAnchor(e.currentTarget) : saveRecord(problem, 'solved'))}
        sx={{
          color: last === 'solved' ? 'success.main' : last === 'hinted' ? 'warning.main' : last === 'failed' ? 'error.main' : 'var(--line-strong)',
          '&:hover': { color: last ? undefined : 'success.main' },
        }}
      >
        {last === 'failed' ? <Replay fontSize="small" /> : last ? <CheckCircle fontSize="small" /> : <RadioButtonUnchecked fontSize="small" />}
      </IconButton>
      <Menu anchorEl={anchor} open={!!anchor} onClose={close} slotProps={{ list: { dense: true, 'aria-label': `${problem.title} 的動作` } }}>
        {RESULTS.map((r) => (
          <MenuItem key={r} onClick={act(() => saveRecord(problem, r))}>
            <ListItemText>再做一次：{RESULT_LABEL[r]}</ListItemText>
          </MenuItem>
        ))}
        <Divider />
        <MenuItem onClick={act(() => openNote(problem))}>筆記</MenuItem>
        <MenuItem onClick={act(() => record && voidAttempt(record.last))}>移除最近一次紀錄</MenuItem>
      </Menu>
    </>
  );
}

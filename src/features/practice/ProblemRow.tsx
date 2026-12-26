'use client';

import { useState } from 'react';
import { Box, Button, Link } from '@mui/material';
import { RESULTS, RESULT_LABEL } from '@/features/journal/model';
import { useNote, useProblemRecords } from '@/features/journal/useJournal';
import { levelMeta, problemLevel } from '@/lib/problemCategories';
import { problemListTags } from '@/lib/problemLists';
import { numeric } from '@/theme';
import RecordButton from './RecordButton';
import { clearOpened, markOpened, record, usePracticeUi } from './ui';

export interface RowProblem {
  id: string;
  number: string | number;
  title: string;
  url: string;
  isPremium?: boolean;
  difficulty?: number;
}

const quiet = { fontSize: '0.75rem', color: 'text.secondary', whiteSpace: 'nowrap' } as const;

interface ProblemRowProps {
  problem: RowProblem;
  /** 題名下方的一句說明 */
  hint?: string;
  /** 等待複習：顯示為未完成，筆記標示為「看筆記」提醒先想過 */
  recall?: boolean;
}

/** 一題一行：狀態、題號、題名、難度。點開 LeetCode 後，回來時就在這一行詢問結果 */
export default function ProblemRow({ problem, hint, recall = false }: ProblemRowProps) {
  const state = useProblemRecords().get(problem.id);
  const note = useNote(problem.id);
  const [noteOpen, setNoteOpen] = useState(false);
  const opened = usePracticeUi((ui) => ui.opened === problem.id);
  const level = levelMeta(problemLevel(problem.number));
  const tags = problemListTags(problem.number);
  const ref = { id: problem.id, title: problem.title };

  return (
    <Box
      component="li"
      id={`problem-${problem.id}`}
      sx={{ listStyle: 'none', borderBottom: '1px solid var(--line)', '&:last-of-type': { borderBottom: 0 }, py: 0.75, borderRadius: 1 }}
    >
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
        <RecordButton problem={ref} record={state} due={recall} />
        <Box component="span" sx={{ ...quiet, ...numeric, minWidth: 34, display: { xs: 'none', sm: 'inline' } }}>
          {problem.number}
        </Box>
        <Link
          href={problem.url}
          target="_blank"
          rel="noopener noreferrer"
          underline="hover"
          onClick={() => markOpened(problem.id)}
          sx={{ flexGrow: 1, minWidth: 0, fontSize: '0.95rem', lineHeight: 1.5, color: state?.completed && !recall ? 'text.secondary' : 'text.primary' }}
        >
          {problem.title}
        </Link>
        {note && (
          <Button size="small" onClick={() => setNoteOpen((v) => !v)} aria-expanded={noteOpen} sx={{ ...quiet, minWidth: 0, px: 1, py: 0 }}>
            {noteOpen ? '收起筆記' : recall ? '看筆記' : '筆記'}
          </Button>
        )}
        <Box component="span" sx={{ ...quiet, display: { xs: 'none', md: 'inline' } }}>
          {tags.map((t) => t.label).join('・')}
        </Box>
        {problem.isPremium && <Box component="span" sx={quiet}>付費</Box>}
        <Box
          component="span"
          title={problem.difficulty ? `競賽難度分數 ${Math.round(problem.difficulty)}` : undefined}
          sx={{ ...quiet, color: level?.color, width: 28, textAlign: 'right', flexShrink: 0 }}
        >
          {level?.label}
        </Box>
      </Box>
      {(hint || noteOpen || opened) && (
        <Box sx={{ pl: { xs: 5, sm: 10.25 }, pr: 1 }}>
          {hint && <Box sx={{ fontSize: '0.85rem', color: 'text.secondary', lineHeight: 1.6 }}>{hint}</Box>}
          {noteOpen && note && (
            <Box sx={{ my: 0.5, px: 1.5, py: 1, borderRadius: 2, bgcolor: 'var(--bg-subtle)', fontSize: '0.9rem', whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>
              {note}
            </Box>
          )}
          {opened && (
            <Box role="group" aria-label={`${problem.title} 做得怎麼樣？`} sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 0.75, py: 0.75 }}>
              {RESULTS.map((r) => (
                <Button key={r} size="small" variant="outlined" color={r === 'solved' ? 'primary' : 'inherit'} onClick={() => record(ref, r)} sx={r === 'solved' ? undefined : { borderColor: 'var(--line-strong)' }}>
                  {RESULT_LABEL[r]}
                </Button>
              ))}
              <Button size="small" onClick={clearOpened} sx={{ color: 'text.secondary' }}>先不記錄</Button>
            </Box>
          )}
        </Box>
      )}
    </Box>
  );
}

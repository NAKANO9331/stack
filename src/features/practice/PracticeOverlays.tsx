'use client';

import { useState } from 'react';
import { Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, Snackbar, TextField } from '@mui/material';
import { NOTE_MAX, RESULTS, RESULT_LABEL } from '@/features/journal/model';
import { saveNote } from '@/features/journal/store';
import { useNote, useProblemRecords } from '@/features/journal/useJournal';
import { nextReviewDay } from '@/features/review/schedule';
import { closeNote, correct, dismissRecorded, openNote, undo, usePracticeUi, type ProblemRef } from './ui';

/** 記錄後的提示列與筆記視窗；整個網站只掛載一次 */
export default function PracticeOverlays() {
  const note = usePracticeUi((ui) => ui.note);
  return (
    <>
      <RecordedBar />
      {note && <NoteDialog key={note.id} problem={note} />}
    </>
  );
}

function RecordedBar() {
  const recorded = usePracticeUi((ui) => ui.recorded);
  const records = useProblemRecords();
  const record = recorded && records.get(recorded.problem.id);
  if (!recorded || !record) return null;
  const { problem, attempt } = recorded;
  const next = nextReviewDay(record).slice(5).replace('-', '/');

  return (
    <Snackbar
      key={attempt.id}
      open
      autoHideDuration={8000}
      onClose={(_e, reason) => reason !== 'clickaway' && dismissRecorded()}
      anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
    >
      <Box
        sx={{ px: 2.5, py: 1.5, borderRadius: 4, bgcolor: 'background.paper', border: '1px solid var(--line)', boxShadow: '0 8px 30px rgba(0, 0, 0, 0.12)', maxWidth: 520 }}
      >
        <Box role="status" sx={{ fontSize: '0.9rem' }}>
          <Box component="span" sx={{ fontWeight: 600 }}>{problem.title}</Box>
          <Box component="span" sx={{ color: 'text.secondary' }}>　{RESULT_LABEL[attempt.result]}，{next} 複習</Box>
        </Box>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 0.5, ml: -1 }}>
          {RESULTS.filter((r) => r !== attempt.result).map((r) => (
            <Button key={r} size="small" onClick={() => correct(r)} sx={{ px: 1 }}>改成{RESULT_LABEL[r]}</Button>
          ))}
          <Button size="small" onClick={() => openNote(problem)} sx={{ px: 1 }}>寫筆記</Button>
          <Button size="small" onClick={undo} sx={{ px: 1, color: 'text.secondary' }}>復原</Button>
        </Box>
      </Box>
    </Snackbar>
  );
}

function NoteDialog({ problem }: { problem: ProblemRef }) {
  const saved = useNote(problem.id);
  const [text, setText] = useState(saved);
  const save = () => {
    if (text.trim() !== saved) saveNote(problem.id, text.trim());
    closeNote();
  };
  return (
    <Dialog open onClose={closeNote} fullWidth maxWidth="sm" aria-labelledby="note-title">
      <DialogTitle id="note-title" sx={{ fontSize: '1.05rem' }}>{problem.title}</DialogTitle>
      <DialogContent>
        <TextField
          autoFocus
          fullWidth
          multiline
          minRows={3}
          maxRows={12}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="這題的關鍵是什麼？"
          slotProps={{ htmlInput: { 'aria-label': '筆記', maxLength: NOTE_MAX } }}
        />
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2 }}>
        <Button onClick={closeNote} sx={{ color: 'text.secondary' }}>取消</Button>
        <Button onClick={save} variant="contained">儲存</Button>
      </DialogActions>
    </Dialog>
  );
}

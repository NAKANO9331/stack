import { Box, CircularProgress } from '@mui/material';

export default function Loading() {
  return (
    <Box role="status" aria-label="載入中" sx={{ display: 'grid', placeItems: 'center', minHeight: 240 }}>
      <CircularProgress size={28} />
    </Box>
  );
}

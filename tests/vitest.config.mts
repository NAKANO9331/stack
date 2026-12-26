import path from 'node:path';
import { defineConfig } from 'vitest/config';

const root = path.resolve(import.meta.dirname, '..');
const resolve = { alias: { '@': path.join(root, 'src') } };

export default defineConfig({
  root,
  test: {
    projects: [
      { root, resolve, test: { name: 'unit', env: { TZ: 'Asia/Taipei' }, include: ['tests/unit/**/*.test.ts'] } },
      { root, resolve, test: { name: 'db', include: ['tests/db/**/*.test.ts'], fileParallelism: false } },
    ],
  },
});

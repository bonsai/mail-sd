import { readFile, writeFile, appendFile, access, mkdir } from 'fs/promises';
import { join } from 'path';
import { homedir } from 'os';
import { Memo } from '../types/memo.js';

const DB_PATH = join(homedir(), '.memoapp', 'data.jsonl');
const LOCK_PATH = join(homedir(), '.memoapp', 'data.jsonl.lock');

export async function ensureDB(): Promise<void> {
  try {
    await access(DB_PATH);
  } catch {
    await mkdir(join(homedir(), '.memoapp'), { recursive: true });
    await writeFile(DB_PATH, '');
  }
}

async function acquireLock(): Promise<() => void> {
  const lockContent = Date.now().toString();
  
  while (true) {
    try {
      await writeFile(LOCK_PATH, lockContent, { flag: 'wx' });
      break;
    } catch {
      await new Promise(r => setTimeout(r, 10));
    }
  }
  
  return async () => {
    try {
      await writeFile(LOCK_PATH, '');
    } catch {}
  };
}

export async function loadAll(): Promise<Record<string, any>[]> {
  await ensureDB();
  const release = await acquireLock();
  
  try {
    const content = await readFile(DB_PATH, 'utf-8');
    return content
      .split('\n')
      .filter(line => line.trim())
      .map(line => JSON.parse(line));
  } finally {
    release();
  }
}

export async function loadMemos(): Promise<Memo[]> {
  const records = await loadAll();
  return records.filter(r => r.type === 'memo') as Memo[];
}

export async function saveMemo(memo: Memo): Promise<void> {
  await ensureDB();
  const release = await acquireLock();
  
  try {
    const line = JSON.stringify(memo) + '\n';
    await appendFile(DB_PATH, line);
  } finally {
    release();
  }
}

async function writeAll(records: Record<string, any>[]): Promise<void> {
  const content = records.map(r => JSON.stringify(r)).join('\n') + '\n';
  await writeFile(DB_PATH, content);
}

export async function updateMemo(id: string, updates: Partial<Memo>): Promise<void> {
  const release = await acquireLock();
  
  try {
    const records = await loadAll();
    const updated = records.map(r => {
      if (r.type === 'memo' && r.id === id) {
        return { ...r, ...updates, updatedAt: new Date().toISOString() };
      }
      return r;
    });
    await writeAll(updated);
  } finally {
    release();
  }
}

export async function deleteMemo(id: string): Promise<void> {
  const release = await acquireLock();
  
  try {
    const records = await loadAll();
    const filtered = records.filter(r => !(r.type === 'memo' && r.id === id));
    await writeAll(filtered);
  } finally {
    release();
  }
}

export async function getMemoById(id: string): Promise<Memo | undefined> {
  const memos = await loadMemos();
  return memos.find(m => m.id === id);
}

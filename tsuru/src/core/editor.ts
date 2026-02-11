import { spawn } from 'child_process';
import { writeFile, readFile, unlink, mkdtemp } from 'fs/promises';
import { join } from 'path';
import { homedir, tmpdir } from 'os';

export async function openEditor(initialContent: string = ''): Promise<string> {
  const editor = process.env.EDITOR || 'vi';
  const tmpDir = await mkdtemp(join(tmpdir(), 'tsuru-'));
  const tmpFile = join(tmpDir, 'memo.md');
  
  await writeFile(tmpFile, initialContent);
  
  return new Promise((resolve, reject) => {
    const child = spawn(editor, [tmpFile], {
      stdio: 'inherit',
      detached: false
    });
    
    child.on('close', async () => {
      try {
        const content = await readFile(tmpFile, 'utf-8');
        await unlink(tmpFile);
        resolve(content);
      } catch (err) {
        reject(err);
      }
    });
    
    child.on('error', reject);
  });
}

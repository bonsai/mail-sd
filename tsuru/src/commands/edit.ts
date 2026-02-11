import { Command } from 'commander';
import chalk from 'chalk';
import { openEditor } from '../core/editor.js';
import { getMemoById, updateMemo } from '../core/jsonl.js';

export const editCommand = new Command('edit')
  .alias('e')
  .description('Edit memo')
  .argument('<id>', 'Memo ID')
  .action(async (id: string) => {
    const memo = await getMemoById(id);
    
    if (!memo) {
      console.log(chalk.red(`Memo not found: ${id}`));
      return;
    }
    
    const content = await openEditor(memo.content);
    await updateMemo(id, { content });
    console.log(chalk.green(`✓ Updated memo: ${memo.title}`));
  });

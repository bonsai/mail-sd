import { Command } from 'commander';
import chalk from 'chalk';
import { deleteMemo, getMemoById } from '../core/jsonl.js';

export const deleteCommand = new Command('delete')
  .alias('rm')
  .alias('d')
  .description('Delete memo')
  .argument('<id>', 'Memo ID')
  .action(async (id: string) => {
    const memo = await getMemoById(id);
    
    if (!memo) {
      console.log(chalk.red(`Memo not found: ${id}`));
      return;
    }
    
    await deleteMemo(id);
    console.log(chalk.green(`✓ Deleted memo: ${memo.title}`));
  });

import { Command } from 'commander';
import chalk from 'chalk';
import { getMemoById } from '../core/jsonl.js';

export const showCommand = new Command('show')
  .alias('s')
  .alias('cat')
  .description('Display memo content')
  .argument('<id>', 'Memo ID')
  .action(async (id: string) => {
    const memo = await getMemoById(id);
    
    if (!memo) {
      console.log(chalk.red(`Memo not found: ${id}`));
      return;
    }
    
    console.log(chalk.bold(memo.title));
    console.log(chalk.gray('─'.repeat(40)));
    console.log(memo.content);
  });

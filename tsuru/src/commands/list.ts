import { Command } from 'commander';
import chalk from 'chalk';
import Table from 'cli-table3';
import { loadMemos } from '../core/jsonl.js';

export const listCommand = new Command('list')
  .alias('ls')
  .alias('l')
  .description('List all memos')
  .option('-a, --all', 'Include archived memos')
  .option('-n, --limit <number>', 'Limit number of results', '20')
  .action(async (options) => {
    const memos = await loadMemos();
    
    if (memos.length === 0) {
      console.log(chalk.gray('No memos found'));
      return;
    }
    
    const filtered = options.all 
      ? memos 
      : memos.filter(m => !m.isArchived);
    
    const limited = filtered.slice(0, parseInt(options.limit));
    
    const table = new Table({
      head: [chalk.bold('ID'), chalk.bold('Title'), chalk.bold('Updated'), chalk.bold('Tags')],
      colWidths: [10, 40, 12, 20]
    });
    
    for (const memo of limited) {
      const id = memo.isPinned 
        ? chalk.yellow(`📌 ${memo.id}`) 
        : memo.id;
      const title = memo.isArchived 
        ? chalk.gray(memo.title) 
        : memo.title;
      const updated = memo.updatedAt.slice(0, 10);
      const tags = memo.tags.join(', ');
      
      table.push([id, title, updated, tags]);
    }
    
    console.log(table.toString());
  });

import { Command } from 'commander';
import chalk from 'chalk';
import { loadMemos } from '../core/jsonl.js';

export const searchCommand = new Command('search')
  .alias('f')
  .alias('find')
  .description('Search memos')
  .argument('<query>', 'Search query')
  .action(async (query: string) => {
    const memos = await loadMemos();
    const queryLower = query.toLowerCase();
    
    const results = memos.filter(m => 
      m.title.toLowerCase().includes(queryLower) ||
      m.content.toLowerCase().includes(queryLower)
    );
    
    console.log(chalk.bold(`Found ${results.length} results for '${query}':\n`));
    
    for (const memo of results) {
      console.log(`[${chalk.cyan(memo.id)}] ${memo.title}`);
    }
  });

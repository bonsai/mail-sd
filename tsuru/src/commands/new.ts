import { Command } from 'commander';
import chalk from 'chalk';
import { v4 as uuidv4 } from 'uuid';
import { openEditor } from '../core/editor.js';
import { saveMemo } from '../core/jsonl.js';
import { Memo } from '../types/memo.js';

export const newCommand = new Command('new')
  .alias('n')
  .description('Create a new memo')
  .argument('[title]', 'Memo title')
  .action(async (title?: string) => {
    const content = await openEditor();
    
    if (!title) {
      const firstLine = content.split('\n')[0].trim();
      title = firstLine.replace(/^#+\s*/, '') || 'Untitled';
    }
    
    const memo: Memo = {
      type: 'memo',
      id: uuidv4().slice(0, 8),
      title,
      content,
      tags: [],
      isPinned: false,
      isArchived: false,
      color: 'default',
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      source: 'tsuru'
    };
    
    await saveMemo(memo);
    console.log(chalk.green(`✓ Created memo: ${title} (${memo.id})`));
  });

#!/usr/bin/env node
import { Command } from 'commander';
import { newCommand } from './commands/new.js';
import { listCommand } from './commands/list.js';
import { showCommand } from './commands/show.js';
import { editCommand } from './commands/edit.js';
import { deleteCommand } from './commands/delete.js';
import { searchCommand } from './commands/search.js';

const program = new Command();

program
  .name('tsuru')
  .description('TypeScript CLI for memo management')
  .version('0.1.0');

program.addCommand(newCommand);
program.addCommand(listCommand);
program.addCommand(showCommand);
program.addCommand(editCommand);
program.addCommand(deleteCommand);
program.addCommand(searchCommand);

program.parse();

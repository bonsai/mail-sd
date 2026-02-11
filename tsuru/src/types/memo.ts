export interface Memo {
  type: 'memo';
  id: string;
  title: string;
  content: string;
  htmlContent?: string;
  tags: string[];
  isPinned: boolean;
  isArchived: boolean;
  color: string;
  createdAt: string;
  updatedAt: string;
  source: string;
}

export interface Config {
  editor: string;
  pager: string;
  theme: 'light' | 'dark';
  autoSync: boolean;
}

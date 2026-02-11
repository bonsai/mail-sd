# Tsuru

TypeScript CLI for memo management using shared JSONL database.

## Installation

```bash
npm install
npm run build
npm link
```

## Usage

```bash
# Create new memo
tsuru new "Title"
tsuru new

# List memos
tsuru list
tsuru ls

# Show memo
tsuru show <id>

# Edit memo
tsuru edit <id>

# Delete memo
tsuru delete <id>

# Search
tsuru search "query"
```

## Database

Uses shared JSONL database at `~/.memoapp/data.jsonl`.

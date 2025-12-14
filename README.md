# Claude Code Session Backup Tools

Save and view your Claude Code session conversations for future reference.

## What's Included

- **`/backup-session`** - Save the current Claude Code session with a descriptive topic name
- **`/view-backup-session`** - Launch a web-based viewer to browse your saved sessions

## Installation

```bash
git clone https://github.com/madeinglasgow/cc-session-backup.git
cd cc-session-backup
./install.sh
```

This installs the slash commands and supporting files to `~/.claude/`.

## Usage

### Backing Up a Session

In any Claude Code session, run:

```
/backup-session
```

Claude will ask for a topic name (e.g., "api-refactoring", "auth-bug-fix") and save the full conversation to `session-backups/` in your project directory.

### Viewing Backups

To browse your saved sessions:

```
/view-backup-session
```

This starts a local web server. Open http://localhost:8000/viewer.html in your browser to:

- Browse all session backups in the current project
- View the full conversation timeline with expandable tool calls
- Collapse internal "thinking" turns for cleaner reading
- Add notes and comments to sessions

To stop the viewer server:
```bash
pkill -f "python3 server.py"
```

## Backup Format

Backups are JSON files containing:

```json
{
  "metadata": {
    "topic": "your-topic-name",
    "sessionId": "...",
    "backupDate": "...",
    "cwd": "/path/to/project"
  },
  "summary": "Auto-generated summary of the session",
  "conversation": [ /* full message history */ ]
}
```

Files are named: `{topic}-{date}-{session-id}.json`

## Restoring Context

While you can't restore an exact session state, you can provide context from a backup to a new session:

1. Start a new Claude Code session
2. Ask Claude to read the backup file: `"Read session-backups/my-backup.json"`
3. Ask Claude to summarize key decisions: `"What did we decide about X?"`

Claude can reference the backup's conversation history to provide continuity.

## Requirements

- Python 3.x (for the backup script and viewer server)
- Claude Code CLI

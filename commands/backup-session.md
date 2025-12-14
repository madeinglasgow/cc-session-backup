---
description: Backup the current Claude Code session with a topical name
---

You are being asked to backup the current Claude Code session for permanent storage.

Please follow these steps:

1. Ask the user for a topical name/description for this session. Explain that this will be used in the filename and should be descriptive (e.g., "context-management-discussion", "api-refactoring-planning").

2. Once you have the topic, run the session backup script:
   ```bash
   python3 ~/.claude/session_backup.py --topic "<topic-name>" --cwd "$PWD"
   ```

3. Report the results to the user, including:
   - Whether the backup was successful
   - The location of the backup file
   - The session ID that was backed up

Important notes:
- This will backup the most recent session in the current working directory
- The backup includes full conversation history with all tool internals
- The backup also includes auto-generated summary and metadata
- Backups are stored in `session-backups/` within the current project directory

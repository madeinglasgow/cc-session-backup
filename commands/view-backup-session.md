---
description: View Claude Code session backups in a web-based viewer
---

You are being asked to start the session backup viewer so the user can browse their backed-up Claude Code sessions.

Please follow these steps:

1. Check if `server.py` and `viewer.html` exist in the current working directory:
   ```bash
   ls server.py viewer.html 2>/dev/null
   ```

2. If either file is missing, copy both from the installed location:
   ```bash
   cp ~/.claude/viewer/server.py ~/.claude/viewer/viewer.html .
   ```

3. Start the viewer server in the background:
   ```bash
   python3 server.py &
   ```

4. Tell the user:
   - The server is running at http://localhost:8000/viewer.html
   - They can open this URL in their browser to view session backups
   - The viewer will show all `.json` backup files in the current directory and `session-backups/` subdirectory
   - To stop the server later, they can run: `pkill -f "python3 server.py"`

Important notes:
- This viewer works with backups created by `/backup-session`
- The viewer supports adding notes/comments to sessions
- Backups are typically stored in `session-backups/` within each project

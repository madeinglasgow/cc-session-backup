#!/bin/bash

# Claude Code Session Backup Tools - Installer
# Installs slash commands and supporting files to ~/.claude/

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing Claude Code session backup tools..."

# Create directories
mkdir -p ~/.claude/commands
mkdir -p ~/.claude/viewer

# Copy slash commands
cp "$SCRIPT_DIR/commands/backup-session.md" ~/.claude/commands/
cp "$SCRIPT_DIR/commands/view-backup-session.md" ~/.claude/commands/
echo "  Installed /backup-session command"
echo "  Installed /view-backup-session command"

# Copy backup script
cp "$SCRIPT_DIR/session_backup.py" ~/.claude/
echo "  Installed session_backup.py"

# Copy viewer files
cp "$SCRIPT_DIR/viewer/server.py" ~/.claude/viewer/
cp "$SCRIPT_DIR/viewer/viewer.html" ~/.claude/viewer/
echo "  Installed viewer files"

echo ""
echo "Installation complete!"
echo ""
echo "Available commands in Claude Code:"
echo "  /backup-session       - Save the current session with a topic name"
echo "  /view-backup-session  - Start the web viewer for browsing backups"

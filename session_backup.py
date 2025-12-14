#!/usr/bin/env python3
"""
Claude Code Session Backup Tool

Backs up Claude Code session conversations to permanent storage with topical names.

USAGE:
    python3 ~/.claude/session_backup.py --topic "your-topic-name" --cwd "$PWD"

The backup includes:
- Full conversation history with all tool calls and results
- Auto-generated summary (message counts, tools used, topics)
- Metadata (session ID, working directory, timestamp, etc.)

QUASI-RESTORE (Context Injection):
    While true session restoration is not supported, you can provide context from a
    backup to a new Claude Code session using this approach:

    1. Start a new Claude Code session in your project directory

    2. Use the Read tool to load the backup file:
       "Please read the backup file at session-backups/[backup-filename].json"

    3. Ask Claude to extract relevant context:
       "Can you review this previous conversation and summarize the key decisions
       and context so we can continue from where we left off?"

    4. Claude can then reference the backup's summary, metadata, and full
       conversation history to provide continuity

    This approach gives you access to all prior context without needing to restore
    the exact session state. Claude can read the JSON structure and understand:
    - What was discussed (via summary and conversation array)
    - What files were modified (via tool results)
    - What decisions were made (via conversation content)

    Example workflow:
        User: "Read session-backups/context-management-2025-11-04-dd3dd28e.json
               and tell me what we decided about backup storage location"
        Claude: [Reads backup, finds relevant decisions, provides summary]
"""

import json
import sys
import os
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


def find_project_sessions_dir(cwd: str) -> Path:
    """Find the project sessions directory for the given working directory."""
    claude_dir = Path.home() / ".claude" / "projects"

    # Convert path to Claude's naming format (replaces / and _ with -)
    # Example: /Users/tommy/Projects/my_project -> -Users-tommy-Projects-my-project
    normalized_path = cwd.replace("/", "-").replace("_", "-")
    project_dir = claude_dir / normalized_path

    if not project_dir.exists():
        raise FileNotFoundError(f"No Claude sessions found for directory: {cwd}")

    return project_dir


def find_latest_session(project_dir: Path) -> tuple[Path, str]:
    """Find the most recent main session file (not agent sessions)."""
    session_files = [
        f for f in project_dir.glob("*.jsonl")
        if not f.name.startswith("agent-")
    ]

    if not session_files:
        raise FileNotFoundError(f"No session files found in {project_dir}")

    # Sort by modification time, get most recent
    latest = max(session_files, key=lambda f: f.stat().st_mtime)
    session_id = latest.stem  # filename without extension

    return latest, session_id


def parse_session(session_file: Path) -> List[Dict[str, Any]]:
    """Parse JSONL session file into list of messages."""
    messages = []
    with open(session_file, 'r') as f:
        for line in f:
            if line.strip():
                messages.append(json.loads(line))
    return messages


def generate_summary(messages: List[Dict[str, Any]]) -> str:
    """Generate a high-level summary of the conversation."""
    user_messages = []
    assistant_messages = []
    tools_used = set()
    files_modified = set()

    for msg in messages:
        if msg.get("type") == "user":
            content = msg.get("message", {}).get("content", [])
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict):
                        # User text message
                        if item.get("type") == "text":
                            user_messages.append(item.get("text", ""))
                        # Tool result - extract file paths if present
                        elif item.get("type") == "tool_result":
                            pass  # Could extract file info here
            elif isinstance(content, str):
                user_messages.append(content)

        elif msg.get("type") == "assistant":
            content = msg.get("message", {}).get("content", [])
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict):
                        # Tool use
                        if item.get("type") == "tool_use":
                            tool_name = item.get("name", "")
                            if tool_name:
                                tools_used.add(tool_name)

                            # Track file modifications
                            if tool_name in ["Edit", "Write"]:
                                tool_input = item.get("input", {})
                                if "file_path" in tool_input:
                                    files_modified.add(tool_input["file_path"])

    # Build summary
    summary_parts = [
        f"Session with {len(user_messages)} user messages and {len([m for m in messages if m.get('type') == 'assistant'])} assistant responses."
    ]

    if tools_used:
        summary_parts.append(f"Tools used: {', '.join(sorted(tools_used))}")

    if files_modified:
        summary_parts.append(f"Files modified: {len(files_modified)} file(s)")

    # Include first few user messages as topics
    if user_messages:
        topics = [msg[:100] + "..." if len(msg) > 100 else msg
                 for msg in user_messages[:3] if msg.strip()]
        if topics:
            summary_parts.append(f"\nMain topics:\n" + "\n".join(f"- {t}" for t in topics))

    return "\n".join(summary_parts)


def extract_metadata(messages: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Extract metadata from the first message."""
    if not messages:
        return {}

    first_msg = messages[0]
    return {
        "sessionId": first_msg.get("sessionId", ""),
        "cwd": first_msg.get("cwd", ""),
        "gitBranch": first_msg.get("gitBranch", ""),
        "version": first_msg.get("version", ""),
        "timestamp": first_msg.get("timestamp", ""),
    }


def create_backup(session_file: Path, session_id: str, topic: str, output_dir: Path) -> Path:
    """Create a backup of the session with metadata and summary."""

    # Parse session
    messages = parse_session(session_file)

    # Generate summary
    summary = generate_summary(messages)

    # Extract metadata
    metadata = extract_metadata(messages)

    # Create backup object
    backup = {
        "metadata": {
            **metadata,
            "topic": topic,
            "backupDate": datetime.now().isoformat(),
            "originalFile": str(session_file),
        },
        "summary": summary,
        "conversation": messages
    }

    # Create filename: topic-date-sessionid.json
    date_str = datetime.now().strftime("%Y-%m-%d")
    safe_topic = topic.replace(" ", "-").replace("/", "-").lower()
    safe_topic = "".join(c for c in safe_topic if c.isalnum() or c == "-")
    filename = f"{safe_topic}-{date_str}-{session_id[:8]}.json"

    output_file = output_dir / filename

    # Save backup
    with open(output_file, 'w') as f:
        json.dump(backup, f, indent=2)

    return output_file


def main():
    parser = argparse.ArgumentParser(
        description="Backup a Claude Code session with a topical name"
    )
    parser.add_argument(
        "--session-id",
        help="Session ID to backup (defaults to most recent session in current directory)"
    )
    parser.add_argument(
        "--cwd",
        default=os.getcwd(),
        help="Working directory for the session (defaults to current directory)"
    )
    parser.add_argument(
        "--topic",
        required=True,
        help="Topical name/description for this session"
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory for backups (defaults to session-backups in project directory)"
    )

    args = parser.parse_args()

    try:
        # Set default output directory to project-local if not specified
        if args.output_dir is None:
            args.output_dir = str(Path(args.cwd) / "session-backups")

        # Find project sessions directory
        project_dir = find_project_sessions_dir(args.cwd)

        # Find session file
        if args.session_id:
            session_file = project_dir / f"{args.session_id}.jsonl"
            if not session_file.exists():
                print(f"Error: Session file not found: {session_file}", file=sys.stderr)
                sys.exit(1)
            session_id = args.session_id
        else:
            session_file, session_id = find_latest_session(project_dir)

        # Create backup
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        backup_file = create_backup(session_file, session_id, args.topic, output_dir)

        print(f"✓ Session backed up successfully!")
        print(f"  Topic: {args.topic}")
        print(f"  Session ID: {session_id}")
        print(f"  Backup saved to: {backup_file}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

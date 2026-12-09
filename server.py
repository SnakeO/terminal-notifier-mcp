# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=2,<3"]
# ///
"""terminal-notifier-mcp: macOS notifications for any MCP client, through terminal-notifier.

Tools:
  notify  post a notification (title, message, optional subtitle, sound, click-to-open URL, app to activate, group)
  clear   remove the notifications posted with a group id
  list    show the notifications still on screen for a group id (or ALL)

Run it with `uv run --script server.py` (stdio). Needs terminal-notifier on the Mac: `brew install terminal-notifier`.
The first notification makes macOS ask whether terminal-notifier may send notifications: allow it in that prompt or in
System Settings > Notifications.

Settings (environment, all optional):
  TERMINAL_NOTIFIER     path to the terminal-notifier binary (default: found on PATH or in Homebrew's bin folders)
  NOTIFY_DEFAULT_TITLE  title used when a call gives none (default "Needs your attention")
  NOTIFY_DEFAULT_SOUND  sound used when a call gives none (default "default"; "none" for silent)
  NOTIFY_SENDER         bundle id whose icon the notifications show (e.g. com.apple.Terminal)

terminal-notifier's -execute option (run a shell command on click) is deliberately not exposed.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from urllib.parse import urlparse

from mcp.server.mcpserver import MCPServer

DEFAULT_TITLE = os.environ.get("NOTIFY_DEFAULT_TITLE", "Needs your attention")
DEFAULT_SOUND = os.environ.get("NOTIFY_DEFAULT_SOUND", "default")
SENDER = os.environ.get("NOTIFY_SENDER") or None
SEARCH = ("/opt/homebrew/bin/terminal-notifier", "/usr/local/bin/terminal-notifier")
MAX_TEXT = 1000

mcp = MCPServer("terminal-notifier")


def binary() -> str:
    """Where terminal-notifier is, or an error saying how to get it."""
    given = os.environ.get("TERMINAL_NOTIFIER")
    if given:
        if os.access(given, os.X_OK):
            return given
        raise RuntimeError(f"TERMINAL_NOTIFIER={given} is not an executable file")
    found = shutil.which("terminal-notifier") or next((p for p in SEARCH if os.access(p, os.X_OK)), None)
    if not found:
        raise RuntimeError("terminal-notifier not found: install it with `brew install terminal-notifier`")
    return found


def _text(value: str, name: str) -> str:
    value = (value or "").strip()
    if not value:
        raise ValueError(f"{name} is empty")
    # terminal-notifier reads a leading "[" or "-" as an option or escape; a leading space keeps it literal
    if value[0] in "[-":
        value = "\\" + value if value[0] == "[" else " " + value
    return value[:MAX_TEXT]


def build_args(message: str, title: str | None = None, subtitle: str | None = None, sound: str | None = None,
               open_url: str | None = None, activate: str | None = None, group: str | None = None,
               ignore_dnd: bool = False, sender: str | None = None) -> list[str]:
    """The terminal-notifier arguments for one notification (no binary path), checked."""
    args = ["-message", _text(message, "message"), "-title", _text(title or DEFAULT_TITLE, "title")]
    if subtitle:
        args += ["-subtitle", _text(subtitle, "subtitle")]
    sound = DEFAULT_SOUND if sound is None else sound
    if sound and sound.lower() != "none":
        args += ["-sound", sound]
    if open_url:
        scheme = urlparse(open_url).scheme.lower()
        if scheme not in ("http", "https"):
            raise ValueError("open_url must be an http or https URL")
        args += ["-open", open_url]
    if activate:
        args += ["-activate", activate]
    if group:
        args += ["-group", group]
    if sender or SENDER:
        args += ["-sender", sender or SENDER]
    if ignore_dnd:
        args.append("-ignoreDnD")
    return args


def run(args: list[str]) -> str:
    proc = subprocess.run([binary(), *args], capture_output=True, text=True, timeout=15)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or f"exit {proc.returncode}").strip())
    return proc.stdout.strip()


@mcp.tool()
def notify(message: str, title: str | None = None, subtitle: str | None = None, sound: str | None = None,
           open_url: str | None = None, activate: str | None = None, group: str | None = None,
           ignore_dnd: bool = False) -> str:
    """Post a macOS notification to get the person's attention.

    Use it when you need their input or a decision, or when something they're waiting on has finished or failed.
    Keep the message to one or two plain sentences that say what you need.

    Args:
        message: the notification text.
        title: its title (default: NOTIFY_DEFAULT_TITLE, "Needs your attention").
        subtitle: an optional second line, e.g. the project or task.
        sound: a sound name from Sound settings, "default", or "none" for silent (default: NOTIFY_DEFAULT_SOUND).
        open_url: an http(s) URL to open when the notification is clicked.
        activate: bundle id of the app to bring forward when it's clicked (e.g. com.googlecode.iterm2).
        group: an id; a new notification with the same group replaces the old one, and `clear` removes it.
        ignore_dnd: post even when Do Not Disturb or a Focus is on.
    """
    run(build_args(message, title, subtitle, sound, open_url, activate, group, ignore_dnd))
    return "notification posted" + (f" (group {group})" if group else "")


@mcp.tool()
def clear(group: str) -> str:
    """Remove the notifications posted with this group id (or "ALL")."""
    run(["-remove", _text(group, "group")])
    return f"cleared {group}"


@mcp.tool(name="list")
def list_notifications(group: str = "ALL") -> str:
    """List the notifications still shown for a group id, or "ALL" (tab-separated, as terminal-notifier prints it)."""
    out = run(["-list", _text(group, "group")])
    return out or "none"


if __name__ == "__main__":
    mcp.run()

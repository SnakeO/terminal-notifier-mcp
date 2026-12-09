# terminal-notifier-mcp

An [MCP](https://modelcontextprotocol.io) server that posts macOS notifications through
[terminal-notifier](https://github.com/julienXX/terminal-notifier). Give it to an agent or tool that runs in a
terminal, and it can tap you on the shoulder when it needs a decision, an answer, or your eyes on something,
instead of waiting silently in a window you aren't looking at.

One file, no install step: [uv](https://docs.astral.sh/uv/) fetches the one dependency the first time it runs.

## Tools

| Tool | What it does |
| --- | --- |
| `notify` | Posts a notification: `message`, plus optional `title`, `subtitle`, `sound`, `open_url` (opened on click, http/https only), `activate` (bundle id of the app to bring forward on click), `group` (a newer notification with the same group replaces the old one) and `ignore_dnd`. |
| `clear` | Removes the notifications posted with a `group` id, or `ALL`. |
| `list` | Lists the notifications still on screen for a `group` id, or `ALL`. |

terminal-notifier's `-execute` option (run a shell command when the notification is clicked) is deliberately left out.

## Setup

1. Install the two tools:

   ```sh
   brew install terminal-notifier uv
   ```

2. Get the server:

   ```sh
   git clone https://github.com/SnakeO/terminal-notifier-mcp.git
   ```

3. Add it to your MCP client as a stdio server. The command is `uv`, with arguments
   `run --script /path/to/terminal-notifier-mcp/server.py`. In a JSON config:

   ```json
   {
     "mcpServers": {
       "notify": {
         "command": "uv",
         "args": ["run", "--script", "/path/to/terminal-notifier-mcp/server.py"]
       }
     }
   }
   ```

   Use the full path to `uv` (`which uv`) if your client doesn't inherit your shell's PATH.

4. The first notification makes macOS ask whether terminal-notifier may send notifications. Allow it there, or later
   in System Settings > Notifications > terminal-notifier (set the style to Alerts if you want them to stay on screen
   until dismissed).

## Settings

All optional, as environment variables on the server:

| Variable | Default | |
| --- | --- | --- |
| `TERMINAL_NOTIFIER` | found on PATH or in Homebrew's bin folders | path to the terminal-notifier binary |
| `NOTIFY_DEFAULT_TITLE` | `Needs your attention` | title when a call gives none |
| `NOTIFY_DEFAULT_SOUND` | `default` | sound when a call gives none; `none` for silent |
| `NOTIFY_SENDER` | (terminal-notifier's own) | bundle id whose icon the notifications show, e.g. `com.apple.Terminal` |

## Tests

```sh
uv run --script test_server.py
```

They check the arguments the server builds; no notification is posted.

## License

MIT. terminal-notifier itself is a separate project with its own MIT license.

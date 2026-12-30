# claude

Installs Claude Desktop (`claude-desktop-extra`, AUR) and Claude Code, and
applies the Claude Desktop settings kept in these dotfiles.

## Claude Desktop settings

Claude Desktop keeps its settings in `~/.config/Claude/claude_desktop_config.json`,
mixed with state the app writes itself (window layout, session presets, account
ids). So the role never copies that file whole: it only replaces the settings
listed in `files/claude_desktop/managed_paths.json`, with the values in
`files/claude_desktop/config.json`, and keeps everything else.

Each managed path is replaced as a whole. For example, the shortcuts in the
app become exactly the ones in the dotfiles. The role fails if Claude Desktop
is open, because the app would write its old settings back over the new ones.

Managed now:

| Path | What |
|---|---|
| `preferences.epitaxyPrefs.customShortcuts` | Keyboard shortcuts (`cmd` is Ctrl on Linux) |

### Change a setting

1. Change it in Claude Desktop (Settings).
2. Copy the managed settings from the app into the dotfiles:
   ```sh
   bash roles/claude/defaults/export_desktop_config.sh --diff   # only show what changed
   bash roles/claude/defaults/export_desktop_config.sh          # write it
   ```
3. Commit `files/claude_desktop/config.json`.

On another machine, close Claude Desktop and run `ansible-playbook main.yml --tags claude`.

### Manage a new setting

1. Find its path in the live config, for example:
   ```sh
   jq '.preferences | keys' ~/.config/Claude/claude_desktop_config.json
   ```
2. Add the path, as a list of keys, to `files/claude_desktop/managed_paths.json`.
3. Run the export script.

# Linux Terminal Alias Manager

A native GTK3 desktop app for managing terminal aliases on Linux.
Add, edit, delete and run your shell aliases through a clean dark/light UI — no terminal required.

![Alias Manager screenshot](screenshot.png)

---

## Features

- **Add aliases** — enter a name and command, click *Add* (or press Enter). Saved to `~/.bash_aliases`.
- **List all aliases** — reads from `~/.bash_aliases`, `~/.bashrc` *and* `~/.zshrc`. A colored badge shows the source file.
- **Search & filter** — live search by name or command; filter chips to show one source at a time.
- **Info** — shows the full command and a `whatis` description of the base program.
- **Run** — executes the command and shows its output in a scrollable window.
- **Edit** — update the command of any alias. Aliases from `.bashrc`/`.zshrc` are automatically migrated to `.bash_aliases`.
- **Delete** — removes the alias from its source file, with a confirmation dialog.
- **Apply** — validates `~/.bash_aliases` for syntax errors, then copies `source ~/.bashrc` to your clipboard so you can activate changes in any open terminal instantly.
- **Language toggle** — switch between Dutch (🇳🇱) and English (🇬🇧). Preference is saved.
- **Dark / light theme** — Catppuccin Mocha (dark ☀) and Catppuccin Latte (light 🌙). Preference is saved.

---

## Requirements

| Dependency | Package (Ubuntu/Debian) |
|------------|------------------------|
| Python 3.10+ | `python3` |
| PyGObject (GTK3 bindings) | `python3-gi python3-gi-cairo gir1.2-gtk-3.0` |
| `whatis` (optional, for Info descriptions) | `man-db` |

Install dependencies:

```bash
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0
```

---

## Installation

### Option 1 — run directly

```bash
git clone https://github.com/mjeppo/Linux-Terminal-Alias-Manager.git
cd Linux-Terminal-Alias-Manager
python3 alias_manager.py
```

### Option 2 — install system-wide (adds a desktop launcher)

```bash
git clone https://github.com/mjeppo/Linux-Terminal-Alias-Manager.git
cd Linux-Terminal-Alias-Manager
bash install.sh
```

After installation the app appears in your application launcher as **Alias Manager** and is available on the command line as `alias-manager`.

---

## How aliases are stored

New aliases and edits are always written to `~/.bash_aliases`.
The installer (and the app itself) automatically adds the following block to `~/.bashrc` and `~/.zshrc` if it is not already present:

```bash
if [ -f ~/.bash_aliases ]; then
    . ~/.bash_aliases
fi
```

### Activating changes in an open terminal

Shell aliases are loaded when a terminal session starts. To apply new aliases **without opening a new terminal**:

1. Click the **Apply** button at the bottom of the app — it validates your aliases file and copies the command to your clipboard.
2. Paste `source ~/.bashrc` into your terminal and press Enter.

---

## Settings

User preferences (language and theme) are stored in:

```
~/.config/alias-manager/config.json
```

---

## Project structure

```
alias_manager.py   Main application (single-file, ~700 lines)
install.sh         Optional system-wide installer
```

---

## License

MIT — see [LICENSE](LICENSE) for details.

#!/usr/bin/env python3
"""Alias Manager — Beheer je terminal aliassen via een native GTK3 interface."""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib
import json
import os
import re
import subprocess

ALIASES_FILE = os.path.expanduser('~/.bash_aliases')
BASHRC_FILE  = os.path.expanduser('~/.bashrc')
ZSHRC_FILE   = os.path.expanduser('~/.zshrc')
CONFIG_FILE  = os.path.expanduser('~/.config/alias-manager/config.json')

SOURCE_FILES  = [ZSHRC_FILE, BASHRC_FILE, ALIASES_FILE]
ALIAS_NAME_RE = re.compile(r'^[\w\-\.]+$')

SOURCE_META = {
	ALIASES_FILE: ('.bash_aliases', 'badge-managed'),
	BASHRC_FILE:  ('.bashrc',       'badge-bashrc'),
	ZSHRC_FILE:   ('.zshrc',        'badge-zshrc'),
}

# ─────────────────────────────────────────────────────────────────
#  Settings persistence
# ─────────────────────────────────────────────────────────────────

def load_config() -> dict:
	if os.path.exists(CONFIG_FILE):
		try:
			with open(CONFIG_FILE, 'r') as fh:
				return json.load(fh)
		except Exception:
			pass
	return {'lang': 'nl', 'theme': 'dark'}


def save_config(cfg: dict) -> None:
	os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
	with open(CONFIG_FILE, 'w') as fh:
		json.dump(cfg, fh)


_cfg  = load_config()
LANG  = _cfg.get('lang',  'nl')
THEME = _cfg.get('theme', 'dark')

# ─────────────────────────────────────────────────────────────────
#  Translations
# ─────────────────────────────────────────────────────────────────

STRINGS: dict[str, dict[str, str]] = {
	'nl': {
		# Header
		'app_subtitle':       'Beheer je terminal aliassen',
		# Form
		'form_section':       'NIEUWE ALIAS',
		'name_placeholder':   'Naam  (bijv. ll)',
		'cmd_placeholder':    'Commando  (bijv. ls -lah --color=auto)',
		'add_button':         '  Toevoegen  ',
		# Search / filter
		'search_placeholder': 'Zoek op naam of commando...',
		'filter_all':         'Alle',
		# Row buttons
		'btn_info':           'Info',
		'btn_run':            'Uitvoeren',
		'btn_edit':           'Bewerken',
		'btn_delete':         'Verwijderen',
		# Dialog buttons
		'btn_cancel':         'Annuleren',
		'btn_save':           'Opslaan',
		'btn_close':          'Sluiten',
		'btn_delete_confirm': 'Verwijderen',
		# Status
		'status_fill_name':   'Vul een aliasnaam in.',
		'status_invalid_name':'Naam mag alleen letters, cijfers, _ - . bevatten.',
		'status_name_exists': 'Alias "{name}" bestaat al — opslaan overschrijft hem.',
		'status_invalid_chars':'Ongeldige naam.',
		'status_fill_cmd':    'Vul een commando in.',
		'status_created':     'Alias "{name}" aangemaakt in .bash_aliases.',
		'status_updated_in':  'Alias "{name}" bijgewerkt in {dest}.',
		'status_deleted':     'Alias "{name}" verwijderd uit {src}.',
		'status_cmd_empty':   'Commando mag niet leeg zijn.',
		# Empty / count
		'empty_no_results':   'Geen aliassen gevonden.',
		'empty_no_aliases':   'Nog geen aliassen — voeg er een toe hierboven.',
		'count_filtered':     '{shown} van {total} alias{s}',
		'count_total':        '{total} alias{s}',
		'count_s':            'sen',
		# Bottom bar
		'apply_btn':          'Toepassen',
		'apply_ok':           'Gekopieerd! Plak  source ~/.bashrc  in je terminal.',
		'apply_err':          'Fout in ~/.bash_aliases: {err}',
		# Edit dialog
		'edit_title':         'Alias bewerken',
		'edit_alias_lbl':     'Alias',
		'edit_cmd_lbl':       'Commando',
		'edit_migrate':       'Deze alias staat in {src} en wordt na opslaan\nverplaatst naar .bash_aliases.',
		# Info dialog
		'info_file_lbl':      'Bestand',
		'info_cmd_lbl':       'Commando',
		'info_desc_lbl':      'Beschrijving',
		# Run dialog
		'run_no_output':      '(geen uitvoer)',
		'run_done':           'Klaar  (exitcode {code})',
		'run_error':          'Fout  (exitcode {code})',
		'run_busy':           'Bezig...',
		# Delete dialog
		'del_title':          'Alias "{name}" verwijderen?',
		'del_secondary':      'De alias wordt verwijderd uit {src}.\nDeze actie kan niet ongedaan worden gemaakt.',
		# Header icon buttons  (toon het doel, niet de huidige staat)
		'lang_btn':           '\U0001f1ec\U0001f1e7',   # 🇬🇧  — klik om naar EN te wisselen
		'theme_btn_dark':     '\u2600',                  # ☀    — klik om naar licht te wisselen
		'theme_btn_light':    '\U0001f319',              # 🌙   — klik om naar donker te wisselen
		'help_btn':           '?',
		# Help dialog
		'help_title':         'Hulp',
		'help_s1_title':      'Alias toevoegen',
		'help_s1_body':       'Vul een naam (zonder spaties) en het bijbehorende commando in.\n'
		                      'Klik Toevoegen of druk Enter. De alias wordt opgeslagen in\n~/.bash_aliases.',
		'help_s2_title':      'Lijst & zoeken',
		'help_s2_body':       'Alle aliassen uit ~/.bash_aliases, ~/.bashrc en ~/.zshrc worden\n'
		                      'getoond. Een gekleurde badge geeft het bronbestand aan.\n'
		                      'Zoek op naam of commando, of filter op bron via de chips.',
		'help_s3_title':      'Info',
		'help_s3_body':       'Toont het volledige commando en — indien beschikbaar — een\n'
		                      'korte beschrijving van het basisprogramma (via whatis).',
		'help_s4_title':      'Uitvoeren',
		'help_s4_body':       'Voert het commando direct uit en toont de uitvoer in een\n'
		                      'venster. Handig om te controleren of een alias correct werkt.',
		'help_s5_title':      'Bewerken',
		'help_s5_body':       'Pas het commando van een bestaande alias aan. Aliassen uit\n'
		                      '.bashrc of .zshrc worden automatisch naar .bash_aliases verplaatst.',
		'help_s6_title':      'Verwijderen',
		'help_s6_body':       'Verwijdert de alias permanent uit het bronbestand.\n'
		                      'Je krijgt eerst een bevestigingsvraag.',
		'help_s7_title':      'Toepassen',
		'help_s7_body':       'Valideert ~/.bash_aliases op syntaxfouten en kopieert het\n'
		                      'commando  source ~/.bashrc  naar het klembord.\n'
		                      'Plak dit in een bestaand terminalvenster om aliassen direct\n'
		                      'beschikbaar te maken zonder een nieuw venster te openen.',
		'help_s8_title':      'Taal & thema',
		'help_s8_body':       'De knoppen rechtsboven wisselen taal (\U0001f1f3\U0001f1f1\u00a0/\u00a0\U0001f1ec\U0001f1e7) en\n'
		                      'kleurthema (\u2600\u00a0licht\u00a0/\u00a0\U0001f319\u00a0donker).\n'
		                      'Voorkeuren worden automatisch opgeslagen.',
	},
	'en': {
		# Header
		'app_subtitle':       'Manage your terminal aliases',
		# Form
		'form_section':       'NEW ALIAS',
		'name_placeholder':   'Name  (e.g. ll)',
		'cmd_placeholder':    'Command  (e.g. ls -lah --color=auto)',
		'add_button':         '  Add  ',
		# Search / filter
		'search_placeholder': 'Search by name or command...',
		'filter_all':         'All',
		# Row buttons
		'btn_info':           'Info',
		'btn_run':            'Run',
		'btn_edit':           'Edit',
		'btn_delete':         'Delete',
		# Dialog buttons
		'btn_cancel':         'Cancel',
		'btn_save':           'Save',
		'btn_close':          'Close',
		'btn_delete_confirm': 'Delete',
		# Status
		'status_fill_name':   'Please enter an alias name.',
		'status_invalid_name':'Name may only contain letters, digits, _ - .',
		'status_name_exists': 'Alias "{name}" already exists — saving will overwrite it.',
		'status_invalid_chars':'Invalid name.',
		'status_fill_cmd':    'Please enter a command.',
		'status_created':     'Alias "{name}" created in .bash_aliases.',
		'status_updated_in':  'Alias "{name}" updated in {dest}.',
		'status_deleted':     'Alias "{name}" deleted from {src}.',
		'status_cmd_empty':   'Command must not be empty.',
		# Empty / count
		'empty_no_results':   'No aliases found.',
		'empty_no_aliases':   'No aliases yet — add one above.',
		'count_filtered':     '{shown} of {total} alias{s}',
		'count_total':        '{total} alias{s}',
		'count_s':            'es',
		# Bottom bar
		'apply_btn':          'Apply',
		'apply_ok':           'Copied! Paste  source ~/.bashrc  in your terminal.',
		'apply_err':          'Error in ~/.bash_aliases: {err}',
		# Edit dialog
		'edit_title':         'Edit alias',
		'edit_alias_lbl':     'Alias',
		'edit_cmd_lbl':       'Command',
		'edit_migrate':       'This alias is in {src} and will be\nmoved to .bash_aliases after saving.',
		# Info dialog
		'info_file_lbl':      'File',
		'info_cmd_lbl':       'Command',
		'info_desc_lbl':      'Description',
		# Run dialog
		'run_no_output':      '(no output)',
		'run_done':           'Done  (exit code {code})',
		'run_error':          'Error  (exit code {code})',
		'run_busy':           'Running...',
		# Delete dialog
		'del_title':          'Delete alias "{name}"?',
		'del_secondary':      'The alias will be removed from {src}.\nThis action cannot be undone.',
		# Header icon buttons
		'lang_btn':           '\U0001f1f3\U0001f1f1',   # 🇳🇱  — click to switch to NL
		'theme_btn_dark':     '\u2600',                  # ☀    — click to switch to light
		'theme_btn_light':    '\U0001f319',              # 🌙   — click to switch to dark
		'help_btn':           '?',
		# Help dialog
		'help_title':         'Help',
		'help_s1_title':      'Add alias',
		'help_s1_body':       'Enter a name (no spaces) and the command.\n'
		                      'Click Add or press Enter. The alias is saved to ~/.bash_aliases.',
		'help_s2_title':      'List & search',
		'help_s2_body':       'All aliases from ~/.bash_aliases, ~/.bashrc and ~/.zshrc are shown.\n'
		                      'A colored badge indicates the source file.\n'
		                      'Search by name or command, or filter by source using the chips.',
		'help_s3_title':      'Info',
		'help_s3_body':       'Shows the full command and — if available — a short description\n'
		                      'of the base program (via whatis).',
		'help_s4_title':      'Run',
		'help_s4_body':       'Runs the command directly and shows the output in a window.\n'
		                      'Useful for quickly checking whether an alias works correctly.',
		'help_s5_title':      'Edit',
		'help_s5_body':       'Edit the command of an existing alias. Aliases from .bashrc\n'
		                      'or .zshrc are automatically moved to .bash_aliases.',
		'help_s6_title':      'Delete',
		'help_s6_body':       'Permanently removes the alias from its source file.\n'
		                      'A confirmation dialog is shown first.',
		'help_s7_title':      'Apply',
		'help_s7_body':       'Validates ~/.bash_aliases for syntax errors and copies the\n'
		                      'command  source ~/.bashrc  to clipboard.\n'
		                      'Paste it in an existing terminal window to make the aliases\n'
		                      'available immediately without opening a new window.',
		'help_s8_title':      'Language & theme',
		'help_s8_body':       'The buttons top-right switch language (\U0001f1f3\U0001f1f1\u00a0/\u00a0\U0001f1ec\U0001f1e7) and\n'
		                      'color theme (\u2600\u00a0light\u00a0/\u00a0\U0001f319\u00a0dark).\n'
		                      'Preferences are saved automatically.',
	},
}

# Help sections: list of (title_key, body_key) pairs — same for both langs
HELP_SECTIONS = [
	('help_s1_title', 'help_s1_body'),
	('help_s2_title', 'help_s2_body'),
	('help_s3_title', 'help_s3_body'),
	('help_s4_title', 'help_s4_body'),
	('help_s5_title', 'help_s5_body'),
	('help_s6_title', 'help_s6_body'),
	('help_s7_title', 'help_s7_body'),
	('help_s8_title', 'help_s8_body'),
]


def t(key: str, **kwargs) -> str:
	text = STRINGS.get(LANG, STRINGS['nl']).get(key, STRINGS['nl'].get(key, key))
	return text.format(**kwargs) if kwargs else text


# ─────────────────────────────────────────────────────────────────
#  CSS / theming
# ─────────────────────────────────────────────────────────────────

def make_css(dark: bool) -> str:
	if dark:
		bg     = '#1e1e2e'; surf = '#181825'; ov = '#313244'; bd  = '#45475a'
		text   = '#cdd6f4'; sub  = '#6c7086'
		blue   = '#89b4fa'; bl_h = '#b4d0ff'; bl_a = '#74a9e8'
		gcmd   = '#cfffc8'; gbtn = '#a6e3a1'
		red    = '#f38ba8'; yel  = '#f9e2af'
		peach  = '#fab387'; mauve = '#cba6f7'; teal = '#89dceb'
		bm_bg  = 'rgba(186,194,222,0.15)'; bm_fg = '#bac2de'; bm_bd = 'rgba(186,194,222,0.35)'
		out_bg = '#11111b'; add_fg = '#1e1e2e'; fc_act = '#2a2b3d'
	else:
		bg     = '#eff1f5'; surf = '#e6e9ef'; ov = '#ccd0da'; bd  = '#bcc0cc'
		text   = '#4c4f69'; sub  = '#8c8fa1'
		blue   = '#1e66f5'; bl_h = '#3a7dff'; bl_a = '#1654d4'
		gcmd   = '#357a22'; gbtn = '#40a02b'
		red    = '#d20f39'; yel  = '#df8e1d'
		peach  = '#fe640b'; mauve = '#8839ef'; teal = '#179299'
		bm_bg  = 'rgba(140,143,161,0.2)'; bm_fg = '#5c5f77'; bm_bd = 'rgba(140,143,161,0.4)'
		out_bg = '#dce0e8'; add_fg = '#eff1f5'; fc_act = '#dce0e8'

	return f"""
window {{ background-color: {bg}; }}
headerbar, .titlebar {{
	background-color: {surf};
	border-bottom: 1px solid {ov};
	color: {text};
}}
headerbar label {{ color: {text}; }}

.form-card {{
	background-color: {surf};
	border-radius: 12px;
	border: 1px solid {ov};
	padding: 18px 20px;
	margin: 16px 16px 8px 16px;
}}
.section-title {{
	font-size: 13px; font-weight: bold;
	color: {blue}; letter-spacing: 1px;
}}
.help-section-title {{
	font-size: 13px; font-weight: bold; color: {blue};
}}
.help-section-body {{
	font-size: 13px; color: {text};
}}

entry {{
	background-color: {ov}; color: {text};
	border: 1px solid {bd}; border-radius: 8px;
	padding: 8px 12px;
	font-family: "JetBrains Mono", "Fira Code", monospace;
	font-size: 13px; caret-color: {blue};
}}
entry:focus {{ border-color: {blue}; background-color: {surf}; }}
entry.error {{ border-color: {red}; }}

.btn-add {{
	background-color: {blue}; color: {add_fg};
	border: none; border-radius: 8px;
	padding: 0 20px; font-weight: bold;
	font-size: 13px; min-height: 36px;
}}
.btn-add:hover  {{ background-color: {bl_h}; }}
.btn-add:active {{ background-color: {bl_a}; }}

.btn-apply {{
	background-color: transparent;
	border: 1px solid {bd}; border-radius: 6px;
	color: {blue}; padding: 4px 16px;
	font-size: 12px; min-height: 30px;
}}
.btn-apply:hover {{ background-color: {ov}; border-color: {blue}; }}

.btn-info {{
	background-color: transparent; border: 1px solid {bd};
	border-radius: 6px; color: {teal};
	padding: 3px 10px; font-size: 12px; min-height: 28px;
}}
.btn-info:hover {{ background-color: rgba(23,146,153,0.12); border-color: {teal}; }}

.btn-run {{
	background-color: transparent; border: 1px solid {bd};
	border-radius: 6px; color: {gbtn};
	padding: 3px 10px; font-size: 12px; min-height: 28px;
}}
.btn-run:hover {{ background-color: rgba(64,160,43,0.12); border-color: {gbtn}; }}

.btn-edit {{
	background-color: transparent; border: 1px solid {bd};
	border-radius: 6px; color: {text};
	padding: 3px 10px; font-size: 12px; min-height: 28px;
}}
.btn-edit:hover {{ background-color: {ov}; border-color: {blue}; color: {blue}; }}

.btn-delete {{
	background-color: transparent; border: 1px solid {bd};
	border-radius: 6px; color: {red};
	padding: 3px 10px; font-size: 12px; min-height: 28px;
}}
.btn-delete:hover {{ background-color: rgba(210,15,57,0.1); border-color: {red}; }}

/* Header icon buttons — larger font for emoji rendering */
.btn-header {{
	background-color: transparent; border: 1px solid {bd};
	border-radius: 6px; color: {sub};
	padding: 1px 8px; font-size: 17px; min-height: 32px; min-width: 36px;
	margin-left: 4px;
}}
.btn-header:hover {{ background-color: {ov}; color: {text}; border-color: {text}; }}

.filter-row {{ margin: 4px 16px 2px 16px; }}
.filter-chip {{
	background-color: transparent; border: 1px solid {ov};
	border-radius: 20px; color: {sub};
	padding: 2px 14px; font-size: 12px; min-height: 26px;
}}
.filter-chip:hover {{ border-color: {bd}; color: {text}; }}
.filter-chip-active {{ background-color: {fc_act}; border-color: {blue}; color: {blue}; }}

.search-row {{ margin: 6px 16px 4px 16px; }}

.alias-row {{
	background-color: {surf}; border-radius: 8px;
	border: 1px solid {ov}; padding: 10px 14px; margin: 3px 16px;
}}
.alias-row:hover {{ border-color: {bd}; background-color: {bg}; }}
.alias-name {{
	font-family: "JetBrains Mono", "Fira Code", monospace;
	font-size: 14px; font-weight: bold; color: {text};
}}
.alias-command {{
	font-family: "JetBrains Mono", "Fira Code", monospace;
	font-size: 12px; color: {gcmd};
}}

.badge {{ font-size: 10px; border-radius: 4px; padding: 1px 6px; }}
.badge-managed {{ background-color: {bm_bg}; color: {bm_fg}; border: 1px solid {bm_bd}; }}
.badge-bashrc  {{
	background-color: rgba(254,100,11,0.15); color: {peach};
	border: 1px solid rgba(254,100,11,0.35);
}}
.badge-zshrc   {{
	background-color: rgba(136,57,239,0.15); color: {mauve};
	border: 1px solid rgba(136,57,239,0.35);
}}

.status-ok    {{ color: {gbtn}; font-size: 12px; }}
.status-warn  {{ color: {yel};  font-size: 12px; }}
.status-error {{ color: {red};  font-size: 12px; }}
.count-label  {{ color: {sub};  font-size: 12px; }}
.empty-label  {{ color: {sub};  font-size: 14px; }}

.bottom-bar {{ border-top: 1px solid {ov}; padding: 6px 16px; }}

.output-view {{
	background-color: {out_bg}; color: {text};
	font-family: "JetBrains Mono", "Fira Code", monospace;
	font-size: 12px; padding: 10px;
}}

scrolledwindow {{ background-color: transparent; }}
viewport       {{ background-color: transparent; }}
"""


_css_provider: Gtk.CssProvider | None = None


def apply_theme_css() -> None:
	global _css_provider
	if _css_provider is None:
		_css_provider = Gtk.CssProvider()
		Gtk.StyleContext.add_provider_for_screen(
			Gdk.Screen.get_default(), _css_provider,
			Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
		)
	_css_provider.load_from_data(make_css(THEME == 'dark').encode())


# ─────────────────────────────────────────────────────────────────
#  Backend
# ─────────────────────────────────────────────────────────────────

def _parse_file(filepath: str) -> dict[str, str]:
	if not os.path.exists(filepath):
		return {}
	result: dict[str, str] = {}
	with open(filepath, 'r') as fh:
		for line in fh:
			line = line.strip()
			if not line.startswith('alias '):
				continue
			m = re.match(r"^alias\s+([\w\-\.]+)=(.+)$", line)
			if not m:
				continue
			name, cmd = m.group(1), m.group(2)
			if len(cmd) >= 2 and cmd[0] == cmd[-1] and cmd[0] in ('"', "'"):
				cmd = cmd[1:-1]
			cmd = cmd.replace("'\\''", "'")
			result[name] = cmd
	return result


def read_all_aliases() -> dict[str, tuple[str, str]]:
	"""Geeft {name: (command, bronbestand)}. .bash_aliases wint bij duplicaten."""
	combined: dict[str, tuple[str, str]] = {}
	for fp in SOURCE_FILES:
		for name, cmd in _parse_file(fp).items():
			combined[name] = (cmd, fp)
	return combined


def _ensure_sourced() -> None:
	block = (
		'\n# Alias Manager — automatisch toegevoegd\n'
		'if [ -f ~/.bash_aliases ]; then\n'
		'    . ~/.bash_aliases\nfi\n'
	)
	for rc in (BASHRC_FILE, ZSHRC_FILE):
		if os.path.exists(rc):
			with open(rc, 'r') as fh:
				content = fh.read()
			if '.bash_aliases' not in content:
				with open(rc, 'a') as fh:
					fh.write(block)


def _write_bash_aliases(aliases: dict[str, str]) -> None:
	with open(ALIASES_FILE, 'w') as fh:
		fh.write('# Beheerd door Alias Manager\n')
		for name in sorted(aliases):
			escaped = aliases[name].replace("'", "'\\''")
			fh.write(f"alias {name}='{escaped}'\n")
	_ensure_sourced()


def _remove_alias_line(filepath: str, name: str) -> None:
	if not os.path.exists(filepath):
		return
	with open(filepath, 'r') as fh:
		lines = fh.readlines()
	pattern = re.compile(rf'^\s*alias\s+{re.escape(name)}\s*=')
	with open(filepath, 'w') as fh:
		fh.writelines(l for l in lines if not pattern.match(l))


def save_to_bash_aliases(name: str, command: str) -> None:
	existing = _parse_file(ALIASES_FILE)
	existing[name] = command
	_write_bash_aliases(existing)


def delete_alias(name: str, source_file: str) -> None:
	if source_file == ALIASES_FILE:
		existing = _parse_file(ALIASES_FILE)
		existing.pop(name, None)
		_write_bash_aliases(existing)
	else:
		_remove_alias_line(source_file, name)


def update_alias(name: str, new_command: str, source_file: str) -> None:
	if source_file == ALIASES_FILE:
		existing = _parse_file(ALIASES_FILE)
		existing[name] = new_command
		_write_bash_aliases(existing)
	else:
		_remove_alias_line(source_file, name)
		save_to_bash_aliases(name, new_command)


def run_command(command: str) -> tuple[str, str, int]:
	try:
		r = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=15)
		return r.stdout, r.stderr, r.returncode
	except subprocess.TimeoutExpired:
		return '', 'Timeout (15s)', -1
	except Exception as exc:
		return '', str(exc), -1


def get_whatis(command: str) -> str:
	first = os.path.basename(command.strip().split()[0]) if command.strip() else ''
	if not first or first.startswith('-'):
		return ''
	try:
		r = subprocess.run(['whatis', first], capture_output=True, text=True, timeout=4)
		out = r.stdout.strip()
		if r.returncode == 0 and out and 'nothing appropriate' not in out:
			return out
	except Exception:
		pass
	return ''


def validate_aliases() -> tuple[bool, str]:
	"""
	Valideer ~/.bash_aliases met een lege bash-omgeving.
	Geeft (succes, foutmelding) terug.
	"""
	if not os.path.exists(ALIASES_FILE):
		return True, ''
	try:
		r = subprocess.run(
			['bash', '--norc', '--noprofile', '-c', f'. {ALIASES_FILE}'],
			capture_output=True, text=True, timeout=5,
		)
		return r.returncode == 0, r.stderr.strip()
	except Exception as exc:
		return False, str(exc)


# ─────────────────────────────────────────────────────────────────
#  Help dialog
# ─────────────────────────────────────────────────────────────────

class HelpDialog(Gtk.Dialog):
	def __init__(self, parent: Gtk.Window):
		super().__init__(
			title=t('help_title'),
			transient_for=parent,
			flags=Gtk.DialogFlags.MODAL | Gtk.DialogFlags.DESTROY_WITH_PARENT,
		)
		self.set_default_size(540, 520)
		self.add_button(t('btn_close'), Gtk.ResponseType.CLOSE)
		self.set_default_response(Gtk.ResponseType.CLOSE)

		# Scrollable content
		scroll = Gtk.ScrolledWindow()
		scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
		scroll.set_vexpand(True)

		wrapper = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
		wrapper.set_border_width(24)

		for title_key, body_key in HELP_SECTIONS:
			section = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)

			title_lbl = Gtk.Label(label=t(title_key), xalign=0)
			title_lbl.get_style_context().add_class('help-section-title')

			body_lbl = Gtk.Label(label=t(body_key), xalign=0)
			body_lbl.get_style_context().add_class('help-section-body')
			body_lbl.set_line_wrap(True)
			body_lbl.set_max_width_chars(58)

			section.pack_start(title_lbl, False, False, 0)
			section.pack_start(body_lbl,  False, False, 0)
			wrapper.pack_start(section, False, False, 0)

			# Separator between sections (not after last)
			if (title_key, body_key) != HELP_SECTIONS[-1]:
				wrapper.pack_start(
					Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 0
				)

		scroll.add(wrapper)
		self.get_content_area().pack_start(scroll, True, True, 0)
		self.show_all()


# ─────────────────────────────────────────────────────────────────
#  Info dialog
# ─────────────────────────────────────────────────────────────────

class InfoDialog(Gtk.Dialog):
	def __init__(self, parent: Gtk.Window, name: str, command: str, source: str):
		super().__init__(
			title=f'Info: {name}',
			transient_for=parent,
			flags=Gtk.DialogFlags.MODAL | Gtk.DialogFlags.DESTROY_WITH_PARENT,
		)
		self.set_default_size(520, 1)
		self.add_button(t('btn_close'), Gtk.ResponseType.CLOSE)
		self.set_default_response(Gtk.ResponseType.CLOSE)

		wrapper = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
		wrapper.set_border_width(20)
		self.get_content_area().pack_start(wrapper, True, True, 0)

		self._field(wrapper, 'Alias', name, mono=True)
		self._field(wrapper, t('info_file_lbl'),
		            SOURCE_META.get(source, (os.path.basename(source),))[0])
		self._field(wrapper, t('info_cmd_lbl'), command, mono=True, wrap=True)

		desc = get_whatis(command)
		if desc:
			wrapper.pack_start(
				Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 0
			)
			self._field(wrapper, t('info_desc_lbl'), desc)

		self.show_all()

	def _field(self, box, label, value, mono=False, wrap=False):
		row = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
		lbl = Gtk.Label(label=label.upper(), xalign=0)
		lbl.get_style_context().add_class('section-title')
		val = Gtk.Label(label=value, xalign=0)
		val.get_style_context().add_class('alias-command' if mono else 'count-label')
		if wrap:
			val.set_line_wrap(True)
			val.set_max_width_chars(60)
		val.set_selectable(True)
		row.pack_start(lbl, False, False, 0)
		row.pack_start(val, False, False, 0)
		box.pack_start(row, False, False, 0)


# ─────────────────────────────────────────────────────────────────
#  Run dialog
# ─────────────────────────────────────────────────────────────────

class RunDialog(Gtk.Dialog):
	def __init__(self, parent: Gtk.Window, name: str, command: str):
		super().__init__(
			title=f'{t("btn_run")}: {name}',
			transient_for=parent,
			flags=Gtk.DialogFlags.MODAL | Gtk.DialogFlags.DESTROY_WITH_PARENT,
		)
		self.set_default_size(640, 400)
		self.add_button(t('btn_close'), Gtk.ResponseType.CLOSE)

		wrapper = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
		wrapper.set_border_width(16)
		self.get_content_area().pack_start(wrapper, True, True, 0)

		cmd_lbl = Gtk.Label(label=f'$ {command}', xalign=0)
		cmd_lbl.get_style_context().add_class('alias-command')
		wrapper.pack_start(cmd_lbl, False, False, 0)
		wrapper.pack_start(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 0)

		scroll = Gtk.ScrolledWindow()
		scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
		scroll.set_vexpand(True)
		self._buf = Gtk.TextBuffer()
		tv = Gtk.TextView(buffer=self._buf)
		tv.set_editable(False)
		tv.set_cursor_visible(False)
		tv.get_style_context().add_class('output-view')
		scroll.add(tv)
		wrapper.pack_start(scroll, True, True, 0)

		self._status_lbl = Gtk.Label(label=t('run_busy'), xalign=0)
		self._status_lbl.get_style_context().add_class('count-label')
		wrapper.pack_start(self._status_lbl, False, False, 0)

		self.show_all()
		GLib.idle_add(self._run, command)

	def _run(self, command: str):
		stdout, stderr, code = run_command(command)
		output = stdout + ('\n' + stderr if stderr else '')
		self._buf.set_text(output.rstrip() if output.strip() else t('run_no_output'))
		if code == 0:
			self._status_lbl.set_text(t('run_done', code=code))
			self._status_lbl.get_style_context().remove_class('status-error')
			self._status_lbl.get_style_context().add_class('status-ok')
		else:
			self._status_lbl.set_text(t('run_error', code=code))
			self._status_lbl.get_style_context().remove_class('status-ok')
			self._status_lbl.get_style_context().add_class('status-error')
		return False


# ─────────────────────────────────────────────────────────────────
#  Edit dialog
# ─────────────────────────────────────────────────────────────────

class EditDialog(Gtk.Dialog):
	def __init__(self, parent: Gtk.Window, name: str, command: str, source_file: str):
		super().__init__(
			title=t('edit_title'),
			transient_for=parent,
			flags=Gtk.DialogFlags.MODAL | Gtk.DialogFlags.DESTROY_WITH_PARENT,
		)
		self.set_default_size(500, 1)
		self.add_button(t('btn_cancel'), Gtk.ResponseType.CANCEL)
		save_btn = self.add_button(t('btn_save'), Gtk.ResponseType.OK)
		save_btn.get_style_context().add_class('btn-add')
		self.set_default_response(Gtk.ResponseType.OK)

		wrapper = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
		wrapper.set_border_width(20)
		self.get_content_area().pack_start(wrapper, True, True, 0)

		wrapper.pack_start(self._row(t('edit_alias_lbl'), name, editable=False), False, False, 0)
		cmd_row, self._cmd_entry = self._entry_row(t('edit_cmd_lbl'), command)
		self._cmd_entry.set_activates_default(True)
		wrapper.pack_start(cmd_row, False, False, 0)

		if source_file != ALIASES_FILE:
			src = SOURCE_META[source_file][0]
			note = Gtk.Label(label=t('edit_migrate', src=src), xalign=0)
			note.get_style_context().add_class('status-warn')
			wrapper.pack_start(note, False, False, 0)

		self.show_all()

	def _row(self, lbl_text, value, editable=True):
		box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
		lbl = Gtk.Label(label=lbl_text + ':', xalign=0)
		lbl.set_width_chars(10)
		lbl.get_style_context().add_class('count-label')
		entry = Gtk.Entry()
		entry.set_text(value)
		entry.set_sensitive(editable)
		box.pack_start(lbl, False, False, 0)
		box.pack_start(entry, True, True, 0)
		return box

	def _entry_row(self, lbl_text, value):
		box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
		lbl = Gtk.Label(label=lbl_text + ':', xalign=0)
		lbl.set_width_chars(10)
		lbl.get_style_context().add_class('count-label')
		entry = Gtk.Entry()
		entry.set_text(value)
		box.pack_start(lbl, False, False, 0)
		box.pack_start(entry, True, True, 0)
		return box, entry

	@property
	def new_command(self) -> str:
		return self._cmd_entry.get_text().strip()


# ─────────────────────────────────────────────────────────────────
#  Main window
# ─────────────────────────────────────────────────────────────────

class AliasManager(Gtk.ApplicationWindow):
	def __init__(self, app: Gtk.Application):
		super().__init__(application=app, title='Alias Manager')
		self.set_default_size(980, 660)
		self.set_icon_name('utilities-terminal')

		self._active_filter: str | None = None
		self._filter_buttons: dict      = {}
		self._trans: list[tuple]        = []

		apply_theme_css()
		self._build_ui()
		self._refresh_list()

	# ── UI construction ───────────────────────────────────────────

	def _build_ui(self):
		hb = Gtk.HeaderBar()
		hb.set_title('Alias Manager')
		hb.set_show_close_button(True)
		self.set_titlebar(hb)

		self._hb_subtitle = Gtk.Label()
		self._hb_subtitle.get_style_context().add_class('count-label')
		hb.set_custom_title(self._hb_subtitle)
		self._reg(self._hb_subtitle.set_text, 'app_subtitle')

		# Right-side header buttons: help · lang · theme
		for attr, key, handler in [
			('_help_btn',  'help_btn',  self._on_help_clicked),
			('_lang_btn',  'lang_btn',  self._toggle_lang),
			('_theme_btn', 'theme_btn_dark', self._toggle_theme),
		]:
			btn = Gtk.Button()
			btn.get_style_context().add_class('btn-header')
			btn.connect('clicked', handler)
			hb.pack_end(btn)
			setattr(self, attr, btn)

		self._update_header_btn_labels()

		# Root layout
		root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
		self.add(root)

		# ── Form card ─────────────────────────────────────────────
		form_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
		form_card.get_style_context().add_class('form-card')

		form_title = Gtk.Label(xalign=0)
		form_title.get_style_context().add_class('section-title')
		self._reg(form_title.set_text, 'form_section')
		form_card.pack_start(form_title, False, False, 0)

		input_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

		self._name_entry = Gtk.Entry()
		self._name_entry.set_width_chars(18)
		self._name_entry.connect('changed', self._on_name_changed)
		self._name_entry.connect('activate', lambda _: self._cmd_entry.grab_focus())
		self._reg(self._name_entry.set_placeholder_text, 'name_placeholder')

		self._cmd_entry = Gtk.Entry()
		self._cmd_entry.set_hexpand(True)
		self._cmd_entry.connect('activate', self._on_add_clicked)
		self._reg(self._cmd_entry.set_placeholder_text, 'cmd_placeholder')

		self._add_btn = Gtk.Button()
		self._add_btn.get_style_context().add_class('btn-add')
		self._add_btn.connect('clicked', self._on_add_clicked)
		self._reg(self._add_btn.set_label, 'add_button')

		input_row.pack_start(self._name_entry, False, False, 0)
		input_row.pack_start(self._cmd_entry,  True,  True,  0)
		input_row.pack_start(self._add_btn,    False, False, 0)
		form_card.pack_start(input_row, False, False, 0)

		self._status_lbl = Gtk.Label(label='', xalign=0)
		form_card.pack_start(self._status_lbl, False, False, 0)
		root.pack_start(form_card, False, False, 0)

		# ── Search row ────────────────────────────────────────────
		search_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
		search_row.get_style_context().add_class('search-row')

		self._search_entry = Gtk.SearchEntry()
		self._search_entry.set_hexpand(True)
		self._search_entry.connect('search-changed', lambda _: self._refresh_list())
		self._reg(self._search_entry.set_placeholder_text, 'search_placeholder')

		self._count_lbl = Gtk.Label(label='')
		self._count_lbl.get_style_context().add_class('count-label')
		search_row.pack_start(self._search_entry, True,  True,  0)
		search_row.pack_start(self._count_lbl,    False, False, 0)
		root.pack_start(search_row, False, False, 0)

		# ── Filter chips ──────────────────────────────────────────
		self._filter_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
		self._filter_row.get_style_context().add_class('filter-row')
		root.pack_start(self._filter_row, False, False, 0)

		# ── Alias list ────────────────────────────────────────────
		scroll = Gtk.ScrolledWindow()
		scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
		scroll.set_vexpand(True)
		self._list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
		scroll.add(self._list_box)
		root.pack_start(scroll, True, True, 0)

		# ── Bottom bar: Apply + status ─────────────────────────────
		bottom = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
		bottom.get_style_context().add_class('bottom-bar')

		self._apply_btn = Gtk.Button()
		self._apply_btn.get_style_context().add_class('btn-apply')
		self._apply_btn.connect('clicked', self._on_apply_clicked)
		self._reg(self._apply_btn.set_label, 'apply_btn')
		bottom.pack_start(self._apply_btn, False, False, 0)

		self._apply_status = Gtk.Label(label='', xalign=0)
		self._apply_status.get_style_context().add_class('count-label')
		self._apply_status.set_hexpand(True)
		bottom.pack_start(self._apply_status, True, True, 0)

		root.pack_start(bottom, False, False, 0)

	# ── Translation helpers ───────────────────────────────────────

	def _reg(self, setter, key: str):
		self._trans.append((setter, key))
		setter(t(key))

	def _apply_language(self):
		for setter, key in self._trans:
			setter(t(key))
		self._update_header_btn_labels()
		self._refresh_list()

	def _update_header_btn_labels(self):
		self._help_btn.set_label(t('help_btn'))
		self._lang_btn.set_label(t('lang_btn'))
		self._theme_btn.set_label(
			t('theme_btn_dark') if THEME == 'dark' else t('theme_btn_light')
		)
		# Tooltips voor duidelijkheid
		nl_tip = 'Schakel naar Nederlands' if LANG == 'en' else 'Switch to English'
		self._lang_btn.set_tooltip_text(nl_tip)
		th_tip = ('Schakel naar lichte modus' if LANG == 'nl' else 'Switch to light mode') \
		         if THEME == 'dark' else \
		         ('Schakel naar donkere modus' if LANG == 'nl' else 'Switch to dark mode')
		self._theme_btn.set_tooltip_text(th_tip)
		self._help_btn.set_tooltip_text('Hulp' if LANG == 'nl' else 'Help')

	# ── Toggles ──────────────────────────────────────────────────

	def _toggle_lang(self, _btn):
		global LANG
		LANG = 'en' if LANG == 'nl' else 'nl'
		save_config({'lang': LANG, 'theme': THEME})
		self._apply_language()

	def _toggle_theme(self, _btn):
		global THEME
		THEME = 'light' if THEME == 'dark' else 'dark'
		save_config({'lang': LANG, 'theme': THEME})
		apply_theme_css()
		self._update_header_btn_labels()

	# ── Status (form) ─────────────────────────────────────────────

	def _set_status(self, text: str, kind: str = 'ok'):
		for cls in ('status-ok', 'status-warn', 'status-error'):
			self._status_lbl.get_style_context().remove_class(cls)
		self._status_lbl.set_text(text)
		self._status_lbl.get_style_context().add_class(f'status-{kind}')

	# ── Status (apply bar) ────────────────────────────────────────

	def _set_apply_status(self, text: str, kind: str = 'ok'):
		for cls in ('status-ok', 'status-warn', 'status-error'):
			self._apply_status.get_style_context().remove_class(cls)
		self._apply_status.set_text(text)
		self._apply_status.get_style_context().add_class(f'status-{kind}')

	# ── Apply ─────────────────────────────────────────────────────

	def _on_apply_clicked(self, _btn):
		ok, err = validate_aliases()
		if not ok:
			self._set_apply_status(t('apply_err', err=err or '?'), 'error')
			return
		cmd = 'source ~/.bashrc'
		clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
		clipboard.set_text(cmd, -1)
		clipboard.store()
		self._set_apply_status(t('apply_ok'), 'ok')

	# ── Help ──────────────────────────────────────────────────────

	def _on_help_clicked(self, _btn):
		dlg = HelpDialog(self)
		dlg.run()
		dlg.destroy()

	# ── Name validation ───────────────────────────────────────────

	def _on_name_changed(self, entry: Gtk.Entry):
		for cls in ('status-ok', 'status-warn', 'status-error'):
			self._status_lbl.get_style_context().remove_class(cls)
		self._status_lbl.set_text('')
		entry.get_style_context().remove_class('error')
		name = entry.get_text().strip()
		if not name:
			return
		if not ALIAS_NAME_RE.match(name):
			entry.get_style_context().add_class('error')
			self._set_status(t('status_invalid_name'), 'error')
		elif name in read_all_aliases():
			self._set_status(t('status_name_exists', name=name), 'warn')

	# ── Add alias ────────────────────────────────────────────────

	def _on_add_clicked(self, _widget=None):
		name    = self._name_entry.get_text().strip()
		command = self._cmd_entry.get_text().strip()
		if not name:
			self._set_status(t('status_fill_name'), 'error')
			self._name_entry.grab_focus()
			return
		if not ALIAS_NAME_RE.match(name):
			self._set_status(t('status_invalid_chars'), 'error')
			self._name_entry.get_style_context().add_class('error')
			return
		if not command:
			self._set_status(t('status_fill_cmd'), 'error')
			self._cmd_entry.grab_focus()
			return
		existing = name in read_all_aliases()
		save_to_bash_aliases(name, command)
		self._set_status(
			t('status_updated_in', name=name, dest='.bash_aliases') if existing
			else t('status_created', name=name), 'ok',
		)
		self._name_entry.set_text('')
		self._cmd_entry.set_text('')
		self._name_entry.get_style_context().remove_class('error')
		self._refresh_list()
		self._name_entry.grab_focus()

	# ── Filter chips ──────────────────────────────────────────────

	def _rebuild_filter_chips(self, available: set[str]):
		for child in self._filter_row.get_children():
			self._filter_row.remove(child)
		self._filter_buttons.clear()

		btn_all = Gtk.Button(label=t('filter_all'))
		btn_all.get_style_context().add_class('filter-chip')
		btn_all.connect('clicked', self._on_filter_clicked, None)
		self._filter_row.pack_start(btn_all, False, False, 0)
		self._filter_buttons[None] = btn_all

		for fp in SOURCE_FILES:
			if fp not in available:
				continue
			label = SOURCE_META.get(fp, (os.path.basename(fp),))[0]
			btn = Gtk.Button(label=label)
			btn.get_style_context().add_class('filter-chip')
			btn.connect('clicked', self._on_filter_clicked, fp)
			self._filter_row.pack_start(btn, False, False, 0)
			self._filter_buttons[fp] = btn

		self._update_chip_styles()
		self._filter_row.show_all()

	def _update_chip_styles(self):
		for key, btn in self._filter_buttons.items():
			ctx = btn.get_style_context()
			if key == self._active_filter:
				ctx.add_class('filter-chip-active')
			else:
				ctx.remove_class('filter-chip-active')

	def _on_filter_clicked(self, _btn, source):
		self._active_filter = source
		self._update_chip_styles()
		self._refresh_list(rebuild_chips=False)

	# ── List ──────────────────────────────────────────────────────

	def _refresh_list(self, rebuild_chips: bool = True):
		for child in self._list_box.get_children():
			self._list_box.remove(child)

		all_aliases = read_all_aliases()
		available   = {v[1] for v in all_aliases.values()}

		if rebuild_chips:
			if self._active_filter not in available:
				self._active_filter = None
			self._rebuild_filter_chips(available)

		query    = self._search_entry.get_text().strip().lower()
		filtered = {
			n: v for n, v in all_aliases.items()
			if (not self._active_filter or v[1] == self._active_filter)
			and (not query or query in n.lower() or query in v[0].lower())
		}

		if not filtered:
			lbl = Gtk.Label(
				label=t('empty_no_results') if (query or self._active_filter)
				      else t('empty_no_aliases')
			)
			lbl.get_style_context().add_class('empty-label')
			lbl.set_margin_top(40)
			self._list_box.pack_start(lbl, False, False, 0)
		else:
			for name in sorted(filtered):
				cmd, src = filtered[name]
				self._list_box.pack_start(self._build_row(name, cmd, src), False, False, 0)

		total = len(all_aliases)
		shown = len(filtered)
		s     = t('count_s') if total != 1 else ''
		self._count_lbl.set_text(
			t('count_filtered', shown=shown, total=total, s=s)
			if (query or self._active_filter)
			else t('count_total', total=total, s=s)
		)
		self._list_box.show_all()

	def _build_row(self, name: str, command: str, source: str) -> Gtk.Box:
		row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
		row.get_style_context().add_class('alias-row')

		text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
		text_box.set_hexpand(True)

		name_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
		name_lbl = Gtk.Label(label=name, xalign=0)
		name_lbl.get_style_context().add_class('alias-name')
		name_row.pack_start(name_lbl, False, False, 0)

		src_label, src_css = SOURCE_META.get(source, (os.path.basename(source), 'badge-managed'))
		badge = Gtk.Label(label=src_label)
		badge.get_style_context().add_class('badge')
		badge.get_style_context().add_class(src_css)
		name_row.pack_start(badge, False, False, 0)

		display_cmd = command if len(command) <= 90 else command[:87] + '...'
		cmd_lbl = Gtk.Label(label=display_cmd, xalign=0)
		cmd_lbl.get_style_context().add_class('alias-command')
		cmd_lbl.set_tooltip_text(command)

		text_box.pack_start(name_row, False, False, 0)
		text_box.pack_start(cmd_lbl,  False, False, 0)

		btn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
		for label, css_cls, handler, args in [
			(t('btn_info'),   'btn-info',   self._on_info_clicked,   (name, command, source)),
			(t('btn_run'),    'btn-run',    self._on_run_clicked,    (name, command)),
			(t('btn_edit'),   'btn-edit',   self._on_edit_clicked,   (name, command, source)),
			(t('btn_delete'), 'btn-delete', self._on_delete_clicked, (name, source)),
		]:
			btn = Gtk.Button(label=label)
			btn.get_style_context().add_class(css_cls)
			btn.connect('clicked', handler, *args)
			btn_box.pack_start(btn, False, False, 0)

		row.pack_start(text_box, True,  True,  0)
		row.pack_start(btn_box,  False, False, 0)
		return row

	# ── Row actions ───────────────────────────────────────────────

	def _on_info_clicked(self, _btn, name, command, source):
		dlg = InfoDialog(self, name, command, source)
		dlg.run()
		dlg.destroy()

	def _on_run_clicked(self, _btn, name, command):
		dlg = RunDialog(self, name, command)
		dlg.run()
		dlg.destroy()

	def _on_edit_clicked(self, _btn, name, command, source):
		dlg = EditDialog(self, name, command, source)
		response = dlg.run()
		new_cmd  = dlg.new_command
		dlg.destroy()
		if response == Gtk.ResponseType.OK:
			if not new_cmd:
				self._set_status(t('status_cmd_empty'), 'error')
				return
			update_alias(name, new_cmd, source)
			dest = '.bash_aliases' if source != ALIASES_FILE else SOURCE_META[source][0]
			self._set_status(t('status_updated_in', name=name, dest=dest), 'ok')
			self._refresh_list()

	def _on_delete_clicked(self, _btn, name, source):
		src_name = SOURCE_META.get(source, (os.path.basename(source),))[0]
		dlg = Gtk.MessageDialog(
			transient_for=self,
			flags=Gtk.DialogFlags.MODAL | Gtk.DialogFlags.DESTROY_WITH_PARENT,
			message_type=Gtk.MessageType.WARNING,
			buttons=Gtk.ButtonsType.CANCEL,
			text=t('del_title', name=name),
		)
		dlg.format_secondary_text(t('del_secondary', src=src_name))
		dlg.add_button(t('btn_delete_confirm'), Gtk.ResponseType.YES)
		dlg.set_default_response(Gtk.ResponseType.CANCEL)
		response = dlg.run()
		dlg.destroy()
		if response == Gtk.ResponseType.YES:
			delete_alias(name, source)
			self._set_status(t('status_deleted', name=name, src=src_name), 'ok')
			self._refresh_list()


# ─────────────────────────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────────────────────────

class App(Gtk.Application):
	def __init__(self):
		super().__init__(application_id='nl.mjeppo.alias-manager')

	def do_activate(self):
		win = AliasManager(self)
		win.show_all()
		win.present()


if __name__ == '__main__':
	App().run(None)

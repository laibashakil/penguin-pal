# Contributing to Penguin Pal

Thanks for wanting to make Pingu better! Bug reports, ideas, new speech lines, pixel art and code are all welcome.

## Ground rules

- **Pingu is kind.** It can be cheeky or (cutely) angry, but never mean, never guilt-tripping, and it always forgives. New lines and behaviours should keep that spirit.
- **Pingu is quiet.** It should never block your work, steal focus, or spam reminders. Anything that nags needs a cooldown and a setting.
- **Standard library only.** Pingu must keep running on a plain Python install from python.org. (Pillow is used only by `tools/make_assets.py` to render README images.)
- **Private by design.** Nothing leaves the computer, and Pingu never reads keystrokes, window contents or files.

## Getting started

```bash
git clone https://github.com/laibashakil/penguin-pal.git
cd penguin-pal
python penguin.pyw --test        # reminders within minutes, a pretend prayer 20 s after launch
python -m unittest discover -s tests -v
```

The tests point Pingu at a temporary home folder, so they never touch your real `~/.penguin-pal`. The tests in `tests/test_penguin.py` open small windows for a moment and need a desktop session.

## Where things live

| File | What's in it |
|---|---|
| `pingu/penguin.py` | The `Penguin` class: state, movement, the 30-fps `think()` loop, drawing, mouse handling, the menu. |
| `pingu/modes.py` | One `_mode_<name>()` method per mode (idle, walk, sleep, chase, ...). `think()` calls the one for the current mode. |
| `pingu/closeness.py` | Petting, tickling, cuddles, eye-following, lonely/loved moods, mornings, gifts, friendship. |
| `pingu/anger.py` | Every way Pingu gets angry, and how it makes up. |
| `pingu/health.py` | Water, stretch and prayer reminders, pomodoro hooks. |
| `pingu/claude.py`, `claude_hook.py`, `claude_connect.py` | Claude Code integration: reacting to events, the hook script, and the installer. |
| `pingu/dialogs.py` | Settings / welcome window and the notes window. |
| `pingu/prayer.py` | Offline prayer time calculation, methods and cities. |
| `pingu/art.py` | All pixel art. Each letter is a palette colour, `.` is transparent. |
| `pingu/lines.py` | Everything Pingu says. |
| `pingu/config.py` | Settings (defaults and `settings.json`) and file locations. |

The `Penguin` class is assembled from small mixins (`ClosenessMixin`, `AngerMixin`, `HealthMixin`, ...), so each feature stays in its own file. Each mixin sets up its own state in an `init_<feature>()` method.

## Common changes

**New speech lines:** add them to `pingu/lines.py`. Use `{name}` for the user's name and `{pet}` for the penguin's. A test checks that every line used in code exists and only uses known placeholders.

**A new mode** (a new animation or behaviour):
1. Add `def _mode_<name>(self):` to the most fitting mixin. Set `self.frame`, `self.hop`, count down `self.mode_ticks`, and call `self.set_mode(...)` when it's done.
2. Give it a duration in `Penguin.set_mode()`.
3. Start it with `self.set_mode("<name>")` (or `self.react("<name>")` if it shouldn't interrupt a drag or fall).

**New pixel art:** frames are 32 characters wide and the same height as `idle`. Run `python tools/make_assets.py` to see your art in `docs/images/`.

**A new setting:** add it to `DEFAULTS` in `pingu/config.py` (it becomes `cfg.YOUR_SETTING`), add it to the README table, and to the settings window in `pingu/dialogs.py` if most people would want to change it.

## Pull requests

- Keep each PR to one change, and explain what it does and how you tried it.
- Run the tests, and try the change by hand with `python penguin.pyw --test`.
- For anything visible, a screenshot or GIF helps a lot.
- Follow the existing style: short functions, comments that explain *why*, plain friendly names.

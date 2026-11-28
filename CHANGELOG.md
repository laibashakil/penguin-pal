# Changelog

All notable changes to Penguin Pal. Dates are YYYY-MM-DD.

## [Unreleased]

### Added
- **Throw physics:** a fling carries the mouse's speed, with gravity, air drag, bounces off the screen edges and bouncy hard landings. Being thrown is playtime now, not a reason to get angry, and counts toward your friendship.
- **Stay in a corner:** right-click ▸ Stay in a corner ▸ Left or Right. It stops wandering and keeps busy in place: ice fishing, building an igloo, knitting, reading, juggling snowballs and sipping cocoa. It waddles back after you play with it, and only you switch it off.
- **Tummy rubs vs head pats:** sliding from its tummy up to its head mid-rub now switches tickles to pats (and back), and patting its head calms a laughing fit.
- **Nap time lasts:** a nap you start from the menu goes on until you wake it. Reminders still show, but nothing else wakes it or makes it cross.

## [4.0.0] - 2026-11-28

### Added
- **Settings window** (also shown as a welcome window on first run): your name, the penguin's name, birthday, size, prayer location and method, and feature switches. Saved to `~/.penguin-pal/settings.json`.
- **Prayer times anywhere:** 8 calculation methods, a list of 36 cities, custom coordinates, and automatic time zones with daylight saving.
- **Almost-over prayer alert:** loud alert when 15 minutes are left and you haven't prayed, repeating every 3 minutes.
- **Getting (cutely) angry:** at poking, tickling past "stop", throwing, waking it too often, knocking it off windows, ignored prayer alerts, missed prayers, staying up too late, ignored water/stretch reminders, no snacks all day, and leaving right after it said something sweet. Making up: snacks, **Say sorry**, gentle pets, or waiting a few minutes. It shakes its fist at Claude after 3 Claude Code errors in a row.
- **Mouse-only play:** tickling, cuddles (rest the mouse on it), waking it up, sleep mumbles.
- **Feeling close:** eyes that follow the mouse, friendship levels, days together and anniversaries, goodnight tuck-ins, good-morning stretches, lonely and extra-loved moods, notes it reminds you of, daily gifts, typing buddy, birthday mode.
- **Start with Windows** menu toggle, **Connect to Claude Code** menu item.
- Only one Pingu runs at a time; a second launch quietly exits.
- Errors are logged to `~/.penguin-pal/pingu.log`.
- Your own speech lines via `~/.penguin-pal/lines.json`.
- `--test`, `--setup` and `--version` options; `python -m pingu`; `pip install`.
- Test suite and Windows CI.

### Changed
- The single 3,300-line `penguin.pyw` is now the `pingu` package, with one module per feature. `penguin.pyw` and `connect_claude_code.pyw` are now small launchers, so existing shortcuts keep working.
- Personal settings moved out of the code into `settings.json`; defaults are now generic.
- Right-click menu organized into submenus.

## [3.0.0]

The original single-file Pingu: taskbar walking, window climbing, speech bubbles, feeding, chase game, water and stretch reminders, pomodoro, Karachi prayer times and Claude Code reactions.

[4.0.0]: https://github.com/laibashakil/penguin-pal/releases/tag/v4.0.0

<div align="center">

<img src="docs/images/hero.gif" alt="Pingu waving, waddling, getting head pats, giggling, getting angry, sulking, forgiving, eating a strawberry and going to sleep" width="560">

# Penguin Pal

**Pingu is a tiny pixel penguin that lives on your Windows desktop.**<br>
It waddles along your taskbar, climbs your windows, follows your mouse with its eyes,<br>
reminds you to drink water, stretch and pray, cheers on your Claude Code sessions,<br>
and gets (cutely) angry if you poke it too much.

[![CI](https://github.com/laibashakil/penguin-pal/actions/workflows/ci.yml/badge.svg)](https://github.com/laibashakil/penguin-pal/actions/workflows/ci.yml)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
[![License: MIT](https://img.shields.io/badge/License-MIT-pink.svg)](LICENSE)

[Install](#install) · [Meet Pingu](#meet-pingu) · [Features](#features) · [Settings](#settings) · [Privacy](#privacy) · [FAQ](#faq) · [Contributing](CONTRIBUTING.md)

</div>

---

## Why Pingu?

Most desktop pets are cute for a day. Pingu is built to stay: it notices when you're working, when you've been sitting too long, when you've stepped away and when you come back. It remembers how you treat it, gets lonely if you ignore it, brings you little gifts once you're friends, and keeps your notes, your prayers and your water intake in mind, all without an internet connection or a single dependency.

- 🐧 **A real little character.** 30 fps pixel animation, 28 animated moods and 300+ one-line reactions that know the time of day.
- 💗 **Built for closeness.** Petting, tickling, cuddles, friendship levels, gifts, notes, birthdays, and moods that depend on how you treat it.
- 🌿 **Quietly looks after you.** Water and stretch reminders based on real activity, a pomodoro timer, and accurate offline prayer times.
- 🤖 **Codes with you.** Types on its tiny laptop while [Claude Code](https://docs.anthropic.com/en/docs/claude-code) works and celebrates when tasks finish.
- 🔒 **Private and light.** One Python package, standard library only, nothing ever leaves your computer.

## Install

**You need:** Windows 10 or 11 and [Python 3.8+](https://www.python.org/downloads/) (keep *tcl/tk and IDLE* ticked in the installer).

1. **Download** this repository: **Code ▸ Download ZIP**, then unzip it somewhere permanent (for example `Documents\penguin-pal`). Or clone it:
   ```bash
   git clone https://github.com/laibashakil/penguin-pal.git
   ```
2. **Double-click `penguin.pyw`.** Pingu appears on your taskbar and says hello.
3. **Fill in the welcome window** (your name, and prayer reminders if you'd like them). That's it.

To have Pingu start when you sign in, right-click it and tick **Start with Windows**.

<details>
<summary>Other ways to run it</summary>

```bash
python penguin.pyw            # from a terminal (shows errors, handy for debugging)
python -m pingu               # same thing, as a module
pip install .                 # install it; then start it with the `pingu` command
python penguin.pyw --test     # test mode: reminders within minutes, a pretend prayer after 20 seconds
python penguin.pyw --setup    # show the welcome / settings window again
```
</details>

## Meet Pingu

<p align="center"><img src="docs/images/moods.png" alt="Pingu's moods: hello, looking at you, petted, cuddling, lonely, angry, sulking, coding with Claude, good morning, asleep, birthday, typing buddy" width="760"></p>

Everything works with just your mouse, and you don't even have to click:

| Do this | Pingu does this |
|---|---|
| **Move your mouse** anywhere | Its eyes follow your cursor around the screen. |
| **Wiggle the mouse over its head** | Head pats! It bounces and floats hearts. |
| **Wiggle the mouse over its tummy** | It giggles and wobbles. Keep going and it laughs so hard it can't breathe. Keep going after *that* and it gets angry. |
| **Rest the mouse on it** | Love-note time: it closes its eyes, floats hearts and whispers a sweet note or an affirmation, with a new one every 10 seconds you stay. Stay 40 seconds and it falls asleep in your hand. |
| **Hover over it while it naps** | It mumbles in its sleep (*"...strawberries..."*). Wiggle to wake it up. |
| **Hover over it late at night** | It says goodnight and tucks itself in under a blanket. |
| **Click** | A happy hop. Five quick clicks make it dizzy. |
| **Drag** | Pick it up and drop it on a window or the taskbar. Fling it and it flies, bounces off the screen edges and bounces on hard landings. It loves being thrown: *"wheeeee!"*, *"again! again!"* |
| **Right-click > Play > Nap time** | Tucks it in under a blanket. It sleeps until you wake it (wiggle or click). Reminders still pop up. |
| **Right-click > Stay in a corner** | Pick left or right. It waddles over and keeps itself busy there while you work. Pick *No, roam around* to set it free. |
| **Right-click** | The menu: feed it, play, pomodoro, notes, friendship, settings. |

## Features

### 🐧 Keeps you company

- **Lives on your desktop:** walks the taskbar leaving a glitter trail, climbs onto windows and walks along their tops, rides along when you drag a window, and falls off when you minimize it.
- **Talks:** one-line speech bubbles that know the time of day, Fridays, what you're doing and how it feels. Most of its chatter is encouragement: affirmations (*"small progress is still progress"*) and little love notes (*"you're the best part of my day"*). Time-of-day lines come up at most every 20 minutes, and no line repeats within 45 minutes.
- **Notices you:** naps when you step away, welcomes you back, stretches and yawns the first time you're active each morning, and says goodnight at night.
- **Remembers you:** every pet, tickle, cuddle and snack counts toward **10 friendship levels**, from *new friends* to *penguin family*. It celebrates level-ups, days together (7, 30, 100, 365...) and says *"missed you!!"* if you've been gone a few days.
- **Has moods:** gets lonely after a long time without affection (it waddles over to your cursor and looks up at you), and is extra bouncy all day after lots of love.
- **Brings gifts:** once you're *pals*, it sometimes shows up holding a flower, a shell or, rarely, a golden fish. Right-click ▸ **Us ▸ My gift collection**.
- **Keeps your notes:** right-click ▸ **Us ▸ Notes for me...** and it brings them up later at random (*"psst, you told me: call mama"*).
- **Typing buddy:** sways along with music notes when you type steadily, and nudges you after a long stretch of scrolling.
- **Birthday mode:** a party hat and confetti all day on your birthday.
- **Stays in its corner when you ask:** right-click ▸ **Stay in a corner ▸ Left** or **Right** and it stops wandering. It goes ice fishing (and eats what it catches), builds an igloo block by block, knits a scarf, reads a tiny book and gasps at the plot twist, juggles snowballs (one sometimes lands on its head) and sips hot cocoa. You can still pet, feed and throw it; afterwards it waddles back. It stays that way until you pick **No, roam around**.
- **Games and snacks:** feed it strawberries, fish or cake (each with its own reaction), or play *Chase my mouse*, where it flies after your cursor.

<p align="center"><img src="docs/images/gifts.png" alt="Gifts Pingu brings: flower, shell, shiny pebble, feather, star, snowflake, heart gem, golden fish" width="760"></p>

### 😤 Gets (cutely) angry

Pingu is never mean and always forgives you, but it has limits:

| If you... | Pingu... |
|---|---|
| keep clicking it while it's dizzy | puffs up red: *"STOP POKING ME!!"* |
| keep tickling after it can't breathe | *"i said STOP hehe... no really. hmph."* |
| wake it up 4 times in 10 minutes | turns its back on you: *"hmph. NOT waking up."* |
| minimize the window it's on 3 times in a minute | *"you did that on purpose!!"* |
| ignore 3 almost-over prayer alerts | stomps: *"i told you 3 times!!"* |
| let a prayer's time run out | sulks quietly: *"we missed Asr... pray it now pls"* |
| stay on the computer past 1am | *"GO. TO. SLEEP."* |
| ignore 3 water or stretch reminders | taps its foot and glares |
| don't feed it all day | gets hangry at 6pm: *"no strawberry ALL day??"* |
| quit right after it said something sweet | *"fine. leave. hmph"*, then *"you left me!! ...jk hi <3"* next time |

While angry it stomps, puffs steam, then sulks with its back to you and ignores pets. **To make up:** give it a snack, right-click ▸ **Say sorry**, or stroke its head *slowly and gently*. Or just wait: it always calms down within a few minutes. Not your thing? Untick *Can get (cutely) angry* in Settings.

Bonus: after 3 Claude Code errors in a row it shakes its fist at its little laptop. That one isn't your fault.

### 🌿 Looks after you

- **Water:** a reminder after every 60 minutes you're *actually* using the computer. Right-click ▸ **I drank water** to log a glass.
- **Stretching:** after 45 minutes of sitting it asks you to stand up, then every 10 minutes until you take a break. Three minutes away from the keyboard and mouse counts as a break.
- **Pomodoro:** a separate, draggable timer pill (25 min focus, 5 min break). Click it to pause, right-click to skip or stop. Water and stretch reminders wait for your break.
- **My day so far:** active time, glasses of water, sitting time and prayers.

### 🕌 Prayer times

Off by default; turn it on in the welcome window or **Settings**.

- **Accurate and offline:** the same astronomy as [PrayTimes.org](http://praytimes.org/), with 8 calculation methods (Muslim World League, Karachi, ISNA, Egypt, Umm al-Qura, Dubai, Singapore, Diyanet), Hanafi or Shafi'i Asr, 36 built-in cities or your own coordinates, automatic time zones and daylight saving, sensible Fajr and Isha in high-latitude summers (the angle-based rule), and per-prayer minute adjustments to match your masjid.
- **Reminds you properly:** an alert when each prayer begins, a gentle *"go prayyyy"* every 15 minutes until you click **I've prayed**, a last call in the final 20 minutes, and a **loud alert when only 15 minutes are left**, repeated every 3 minutes. Missed while you were away? You get it the moment you're back.
- **Jummah** on Fridays, and **Pause till Fajr** when you need quiet.

### 🤖 Works with Claude Code

Right-click ▸ **Connect to Claude Code...** (or double-click `connect_claude_code.pyw`), then start a new Claude Code session in the terminal, VS Code or the Claude app.

**More than one Claude account?** If you keep accounts apart with `CLAUDE_CONFIG_DIR` (for example `~/.claude-work` and `~/.claude-personal`), Pingu finds every `~/.claude*` config folder, plus the one `CLAUDE_CONFIG_DIR` points at, and connects all of them. Once you're connected, each time Pingu starts it also connects any new account folder it finds.

| When Claude... | Pingu... |
|---|---|
| starts a session | waves: *"hi claude! let's work"* |
| is working on your prompt | sits down and types on its tiny laptop |
| edits a file | sparkles, sometimes names the file |
| finishes successfully | throws a confetti party |
| finishes with errors | looks sad (3 in a row: shakes its fist at the laptop) |
| ends with a question or needs permission | jumps and waves to get your attention |
| hits a rate limit | explains, sadly |

It also counts your Claude tasks and celebrates milestones (5th, 10th, 20th... task of the day). The hooks run in the background with `pythonw`, so they never slow Claude down. A backup of your Claude settings is saved before anything changes, and running the connector again updates or removes the hooks.

## Settings

Right-click ▸ **Settings...** covers the things most people change:

<p align="center"><img src="docs/images/welcome.png" alt="The welcome and settings window" width="300"></p>

Everything else lives in `%USERPROFILE%\.penguin-pal\settings.json`. Edit it with any text editor and restart Pingu.

<details>
<summary><b>All settings</b></summary>

| Setting | Default | What it does |
|---|---|---|
| `name` | `"friend"` | What Pingu calls you. |
| `pet_name` | `"Pingu"` | The penguin's name. |
| `birthday` | `""` | Your birthday as `"MM-DD"`, for birthday mode. |
| `pixel_size` | `3` | `2` tiny, `3` normal, `4` big. Scaled for high-DPI screens. |
| `walk_speed` | `1.0` | Walking speed multiplier. |
| `chat_every` | `[40, 100]` | Seconds between random lines (min, max). |
| `away_seconds` | `300` | Seconds without input before it naps. |
| `eyes_follow` | `true` | Eyes follow your mouse. |
| `lonely_after_min` | `90` | Active minutes without affection before it gets lonely. |
| `loved_at` | `10` | Pets, tickles, cuddles and snacks in a day that make it extra bouncy. |
| `note_every_min` | `45` | Minimum minutes between note reminders. |
| `typing_buddy` | `true` | Sway along with typing, nudge after long no-typing stretches. |
| `bored_after_min` | `30` | Active minutes without real typing before the nudge. |
| `can_get_angry` | `true` | Whether Pingu can get angry. |
| `angry_max_min` | `3` | It always calms down on its own after this many minutes. |
| `bedtime_hour` | `1` | On the computer after this hour (until 5am) for 15 minutes = *"GO. TO. SLEEP."* |
| `water_every_min` | `60` | Active minutes between water reminders. |
| `stand_every_min` | `45` | Minutes of sitting before the first stretch reminder. |
| `stand_again_min` | `10` | Minutes between follow-up stretch reminders. |
| `break_seconds` | `180` | Seconds without input that count as a break. |
| `pomo_focus_min` / `pomo_break_min` | `25` / `5` | Pomodoro lengths. |
| `pomo_sound` | `true` | Chime when a pomodoro phase changes. |
| `prayer_reminders` | `false` | Prayer reminders on or off. |
| `prayer_city` | `"Makkah"` | The city picked in Settings (just a label). |
| `prayer_lat` / `prayer_lng` | Makkah | Your location in decimal degrees. |
| `prayer_tz` | `"auto"` | `"auto"` uses this computer's time zone; or hours from UTC, like `5` or `5.5`. |
| `prayer_method` | `"makkah"` | `mwl`, `karachi`, `isna`, `egypt`, `makkah`, `dubai`, `singapore` or `turkey`. |
| `asr_hanafi` | `false` | `true` for Hanafi Asr (later), `false` for Shafi'i, Maliki, Hanbali. |
| `prayer_offsets` | all `0` | Minutes to add per prayer, e.g. `{"Maghrib": 2}`. |
| `prayer_nag_min` | `15` | Minutes between "go pray" reminders. |
| `prayer_urgent_min` | `15` | Minutes before the end when the loud alert starts. |
| `prayer_urgent_nag_min` | `3` | Minutes between loud alerts. |
| `prayer_sound` | `true` | Windows chime with prayer reminders. |
</details>

<details>
<summary><b>Teach Pingu your own lines</b></summary>

Create `%USERPROFILE%\.penguin-pal\lines.json`. Each key replaces one of Pingu's built-in lists of lines (see [`pingu/lines.py`](pingu/lines.py) for all of them). `{name}` and `{pet}` are filled in for you.

```json
{
  "any": ["you're doing great {name}", "have you called your mom today?"],
  "morning": ["rise and shine, {name}!", "coffee first, code second"]
}
```
</details>

## Privacy

- **Fully offline.** No network requests, ever. Prayer times are calculated on your PC.
- **Nothing leaves your computer.** Everything Pingu remembers is plain JSON in `%USERPROFILE%\.penguin-pal\`.
- **No keylogging, no screen reading.** Pingu asks Windows *how long ago* the last keyboard or mouse input happened, and where the mouse pointer is right now (for eye-following, cuddles and the typing buddy). It never reads which keys you press, never records the pointer's path, and never looks at window contents or takes screenshots.
- **Claude Code events** are stored locally and contain the event type, tool name, file *name* (never contents) and the end of Claude's final reply, used only to tell whether a task went well.

<details>
<summary><b>Files Pingu keeps</b></summary>

All in `%USERPROFILE%\.penguin-pal\`:

| File | What's in it |
|---|---|
| `settings.json` | Your settings. |
| `stats.json` | Friendship, gifts, today's water and active time, Claude task counts. |
| `prayers.json` | Prayers marked as prayed (last 3 days) and any pause. |
| `notes.json` | Your notes. |
| `lines.json` | Your own speech lines (optional, you create it). |
| `events.jsonl` | Notes from Claude Code (cleared automatically past 200 KB). |
| `penguin_hook.py` | The Claude Code hook script (only if you connected Claude Code). |
| `pingu.log` | Error log, for bug reports (kept under 512 KB). |
</details>

## FAQ

<details>
<summary><b>Double-clicking <code>penguin.pyw</code> does nothing</b></summary>

Make sure Python is installed and `.pyw` files open with `pythonw.exe`. Run `python penguin.pyw` in a terminal to see any error, and check `%USERPROFILE%\.penguin-pal\pingu.log`. If Pingu is already running (look at your taskbar), a second launch quietly does nothing.
</details>

<details>
<summary><b>"No module named tkinter"</b></summary>

Reinstall Python from python.org and keep **tcl/tk and IDLE** ticked.
</details>

<details>
<summary><b>Pingu has a pink box around it</b></summary>

Your graphics driver doesn't support transparent windows for that colour. Updating the driver usually fixes it.
</details>

<details>
<summary><b>Prayer times are a few minutes off from my masjid</b></summary>

Masjid timetables often add a few precautionary minutes. Pick the method your community uses in Settings and fine-tune with `prayer_offsets` in `settings.json`. If you chose a nearby city, entering your exact coordinates helps too.
</details>

<details>
<summary><b>Does it know when I'm reading or watching a video?</b></summary>

Activity is judged from keyboard and mouse input, so a long video without touching anything counts as a break (and Pingu may doze off). Increase `break_seconds` and `away_seconds` if that happens often.
</details>

<details>
<summary><b>Pingu doesn't react to Claude Code</b></summary>

Run **Connect to Claude Code** again and check that every account you use has a ✓, then start a *new* Claude Code session. If your account's config folder isn't under your user folder, start Pingu (or the connector) from a terminal where `CLAUDE_CONFIG_DIR` is set so it can find it. Check that `%USERPROFILE%\.penguin-pal\events.jsonl` is being written.
</details>

<details>
<summary><b>How do I uninstall it?</b></summary>

1. Right-click Pingu, untick **Start with Windows**, and choose **Say bye to Pingu (quit)**.
2. If you connected Claude Code, run **Connect to Claude Code** and choose **No** to disconnect every account. Your other Claude settings are untouched.
3. Delete the project folder and, if you like, `%USERPROFILE%\.penguin-pal\`.
</details>

**Known limitations:** Windows only (window climbing, idle detection and sounds use Windows APIs). Reminders need Pingu to be running. The pomodoro timer isn't saved when you quit.

## Development

```bash
python -m unittest discover -s tests -v    # the test suite (uses a temporary home folder)
python penguin.pyw --test                  # try everything within minutes
python tools/make_assets.py                # re-render the README images (needs Pillow)
```

```
penguin-pal/
├── penguin.pyw               double-click to start
├── connect_claude_code.pyw   double-click to connect Claude Code
├── pingu/
│   ├── app.py                start-up: settings, logging, one instance at a time
│   ├── penguin.py            the Penguin: state, movement, drawing, mouse, menu
│   ├── modes.py              one method per mode (idle, walk, sleep, chase, ...)
│   ├── closeness.py          petting, tickling, cuddles, eyes, moods, gifts, friendship
│   ├── anger.py              getting (cutely) angry, and making up
│   ├── corner.py             staying in a corner and keeping busy there
│   ├── health.py             water, stretch and prayer reminders, pomodoro hooks
│   ├── claude.py             reacting to Claude Code
│   ├── claude_hook.py        the tiny script Claude Code runs
│   ├── claude_connect.py     adds / removes the Claude Code hooks
│   ├── dialogs.py            settings and notes windows
│   ├── prayer.py             prayer time calculation
│   ├── art.py                every pixel
│   ├── lines.py              every word
│   ├── config.py             settings and file locations
│   ├── bubble.py             the speech bubble window
│   ├── pomodoro.py           the pomodoro timer window
│   └── winapi.py             Windows helpers
├── tests/                    unit tests and live tests that drive a real Pingu
├── tools/make_assets.py      renders docs/images from the pixel art
└── docs/images/
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for how the pieces fit together and how to add moods, lines and settings.

## Contributing

Ideas, bug reports, new lines and pixel art are all welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first; the short version: keep Pingu kind, quiet, private and dependency-free.

## Acknowledgements

- Prayer time astronomy follows the [PrayTimes.org](http://praytimes.org/) calculator.
- Built with Python's standard library and a lot of love for small pixel creatures.

## License

[MIT](LICENSE)

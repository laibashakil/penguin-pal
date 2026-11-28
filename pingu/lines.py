"""Everything Pingu says. Each key is a moment, each value a list of lines to pick from."""

import json


LINES = {
    "start":     ["hi {name}! {pet} is here!", "hello hello! *{pet} waddles in*", "it's me, {pet}! hi {name}!"],
    "morning":   ["good morning {name}!", "breakfast first, ok?", "new day, new glitter"],
    "afternoon": ["afternoon slump? i got u", "snack o'clock?", "you're doing amazing"],
    "evening":   ["cozy evening vibes", "how was your day?", "almost done for today!"],
    "night":     ["it's so late... sleep?", "*yawn*", "{name}... bedtime pls"],
    "friday":    ["it's FRIDAY!!", "weekend is SO close"],
    "any":       ["drink some water pls", "you got this <3", "remember to stretch!",
                  "glitter break?", "*waddle waddle*", "pink is the best color",
                  "can i have a strawberry?", "i believe in you {name}", "hehe hi",
                  "you're my favorite human", "{pet} loves you <3", "{pet} reporting for duty!",
                  "psst... my tummy is ticklish", "rest your mouse on me for a cuddle?"],
    "window":    ["nice view from up here", "this window is comfy", "i'm the queen of this tab"],
    "climb":     ["hop!", "up we go!", "ooh what's up here?"],
    "ride":      ["wheee! road trip!", "faster faster!", "wheee!"],
    "vanished":  ["hey! where'd it go?", "the floor disappeared!!", "eek!"],
    "jumpoff":   ["bye bye window!", "wheee!", "cannonball!"],
    "dropped":   ["again! again!", "that was fun!", "hehe"],
    "pet":       ["hehe that's nice", "<3 <3 <3", "more pets pls", "head pats!!"],
    "tickle":    ["hehehe stop!!", "nooo not the tummy hehe", "*giggles*", "hahaha {name}!!",
                  "ticklish ticklish!", "hehe that tickles"],
    "tickle_max": ["i can't breathe hehehe", "ok ok you win!! hehe", "*falls over laughing*"],
    "stir":      ["mmm... 5 more minutes", "*snore*... strawberries...", "mmhm... zzz",
                  "*sleepy mumble*", "...{name}?... zzz"],
    "woke":      ["huh?! i'm up! i'm up!", "oh! hi {name}!", "*yawn* you woke me hehe",
                  "wha- oh it's you <3"],
    "woke_grumpy": ["{name}!! let me sleep :(", "so sleepy... pls", "five. more. minutes."],
    "cuddle":    ["*snuggles*", "warm hands <3", "this is nice", "*happy penguin noises*"],
    "cuddle_long": ["i love you {name}", "can we stay like this?", "you're my favorite human"],
    "cuddle_sleep": ["*falls asleep in your hand*", "so cozy... zzz"],
    "cuddle_end": ["aww come back", "that was nice <3", "more cuddles later?"],
    "met":       ["nice to meet you {name}! i'm {pet}", "hi {name}! i'm {pet}, let's be friends!"],
    "missed":    ["missed you!! it's been {n} days", "you're back!! {n} days without you :("],
    "anniv":     ["{n} days together today!!", "happy {n} days, {name}!!"],
    "levelup":   ["we're {title} now!!", "friendship level {lvl}! {title}!"],
    "goodnight": ["goodnight {name} <3", "night night! sleep well", "sweet dreams {name}",
                  "tucking in... night!"],
    "good_morning": ["good morning {name}!! *streeetch*", "*yaaawn* morning {name}!",
                     "rise and shine {name}!", "morning! did u sleep well?"],
    "lonely":    ["pet me? :(", "i missed you... pat?", "it's been a while... cuddle?",
                  "hi... remember me? :("],
    "lonely_chat": ["kinda lonely today...", "*looks at you hopefully*", "a strawberry would be nice..."],
    "unlonely":  ["yay!! i missed that", "*happy sigh* thank you", "that's all i needed <3"],
    "loved":     ["best day ever!!", "i feel so loved <3", "*happy wiggle*", "you're the best {name}!!"],
    "note":      ["psst, you told me: {note}", "note from you: {note}", "remember: {note}",
                  "{name}! {note}"],
    "note_saved": ["got it! i'll remind you", "saved! i won't forget", "noted <3"],
    "gift":      ["i found this for you! a {gift}", "a {gift} for you {name}!", "look! a {gift}! it's yours"],
    "groove":    ["typing so fast!!", "*bops along*", "clack clack clack!", "you're on fire {name}!"],
    "bored":     ["lots of scrolling... i'm bored", "*yawn* wanna do something fun?",
                  "psst... stretch break?", "scroll scroll scroll... hi?"],
    "bday_start": ["HAPPY cfg.BIRTHDAY {name}!!!", "it's your birthday!! *party hat on*"],
    "bday":      ["happy birthday {name}!!", "it's your day {name}!!", "cake later? it's your birthday!",
                  "best day of the year!!", "{name} is a year more amazing"],
    "dizzy":     ["too much spinning...", "@_@", "everything is sparkly..."],
    "eat":       ["nom nom nom", "yummy!!", "best strawberry ever"],
    "back":      ["you're back!!", "missed you!", "welcome back {name}!"],
    "sleepy":    ["you're away... nap time", "*zzz*"],
    "eat_fish":  ["so fishy!! yum", "best fish ever", "fish fish fish!"],
    "eat_cake":  ["cake!! so sweet", "is it my birthday?", "cake is the best"],
    "pomo_start":  ["pomodoro on! {min} min focus, go!", "focus time! you got this", "timer's on! let's go {name}"],
    "pomo_break":  ["break time! {min} min, stretch!", "focus #{n} done!! take a break", "you earned {min} min off!"],
    "pomo_focus":  ["break's over! focus time", "back to it! {min} min", "ok focus mode again!"],
    "pomo_stop":   ["pomodoro stopped", "timer off! good work"],
    "chase_start": ["run! i'll catch you!", "ready... move your mouse!", "3, 2, 1... run!"],
    "chase_win":   ["got you!!", "caught it!", "gotcha!"],
    "chase_lose":  ["too fast for me~", "that mouse is quick!"],

    # ---- health ----
    "water":       ["water time! drink a glass pls", "sip sip! time for water", "hydrate {name}!! one glass",
                    "glug glug, water break!"],
    "water_done":  ["glass #{n} today! yay", "{n} glasses today, good job!", "hydration hero! #{n} today"],
    "stand":       ["{min} min of sitting! stand up?", "stretch time! you've sat {min} min", "up up up! stretch a little"],
    "stand_again": ["still sitting... pls stand up {name}", "stretch break pls! {min} min now",
                    "your back says hi. stand up!"],
    "stand_done":  ["yay you took a break!", "nice stretch! feel better?", "good job moving around!"],

    # ---- prayer ----
    "prayer_start": ["{p} time! go prayyyyyyy", "it's {p} time {name}! go pray", "{p} time!! go prayyyy"],
    "prayer_late":  ["{p} started at {at}, prayed yet?", "{p} time since {at}! go prayyyy"],
    "prayer_nag":   ["go prayyyyyyy ({p})", "{name}!! {p}!! go prayyyyyy", "did u pray {p}? go prayyyy",
                     "{p} is waiting! go prayyyyyyy"],
    "prayer_last":  ["only {left} min left for {p}!! go prayyyy", "{p} ends in {left} min!! hurry!!"],
    "prayer_urgent": ["{name}!!! only {left} min left for {p}!!! go prayyyyyyyy",
                      "ALERTTTTT!!! {p} ends in {left} min!!! GO PRAYYYYYY",
                      "{name} {name} {name}!!! {p}!!! {left} min left!!!",
                      "{p} is almost over!!! {left} min!!! prayyyyyyyy"],
    "prayer_done":  ["yay! may Allah accept it <3", "{p} done! proud of u", "prayed! you're the best <3"],

    # ---- Claude Code reactions ----
    "cc_hello":    ["hi claude! let's work", "new claude session!", "claude's here! yay"],
    "cc_start":    ["ooh new task!", "go go claude!", "let's cook", "typing typing...",
                    "i'll help! *types*", "big brain time"],
    "cc_edit":     ["claude edited {file}", "ooh {file} got changed", "{file}! nice"],
    "cc_bash":     ["running commands...", "beep boop terminal stuff"],
    "cc_oops":     ["oops, a tool tripped", "hmm that didn't work", "retrying i think..."],
    "cc_good":     ["claude did it!! yay", "done! you two rock", "it works!! *confetti*",
                    "task complete <3", "teamwork!!"],
    "cc_bad":      ["uh oh... something broke", "errors again? we got this", "hmm not quite yet"],
    "cc_question": ["claude has a question!", "claude needs your answer", "your turn {name}!"],
    "cc_done":     ["claude's done!", "reply's ready!", "all done, go look!"],
    "cc_slow":     ["finally!! that took {min} min", "phew, {min} minutes of work"],
    "cc_permission": ["claude needs your ok!", "permission please!", "hey! claude is asking"],
    "cc_waiting":  ["claude's waiting for you~", "psst, claude replied"],
    "cc_limit":    ["claude hit a limit :(", "claude needs a little break"],
    "cc_error":    ["claude had a hiccup", "something went wrong :("],
    "cc_milestone": ["{n} tasks today!!", "{n} claude tasks today! wow", "task #{n} today!"],

    # ---- getting (cutely) angry, and making up ----
    "angry_poke":  ["STOP POKING ME!!", "ow ow OW! stop it!!", "i'm not a button!!"],
    "angry_tickle": ["i said STOP hehe... no really. hmph.", "ENOUGH tickles!! hmph"],
    "angry_thrown": ["i'm not a toy!!", "stop throwing me around!!", "put me DOWN. gently. hmph"],
    "sulk_woken":  ["hmph. NOT waking up.", "let. me. sleep. hmph", "*turns over grumpily*"],
    "angry_knocked": ["you did that on purpose!!", "stop knocking me off!!", "hey!! that's the 3rd time!!"],
    "angry_prayer": ["{name}!!! {p}!!! i told you 3 times!! {left} min!!",
                     "why aren't you praying {p}?? only {left} min left >:("],
    "sulk_prayer_missed": ["{p} time ended... pray qaza ok?", "we missed {p}... pray it now pls"],
    "angry_late":  ["GO. TO. SLEEP. {name}!!", "it's {time}!!! bed. NOW.", "why are you still up?? >:("],
    "angry_water": ["3 water reminders ignored!! DRINK.", "*glares* water. now."],
    "angry_stand": ["you've been sitting forever!! STAND UP", "*taps foot* stretch. now."],
    "angry_hangry": ["no strawberry ALL day??", "i'm HANGRY {name}!!", "feed me or else >:("],
    "angry_not_now": ["NOT NOW", "no tickles. i'm mad.", "hmph!! not funny"],
    "sulk":        ["hmph", "i'm still mad", "...", "*pouts*", "not talking to you"],
    "hmph":        ["hmph!", "hmph.", "nope.", "*looks away*"],
    "too_rough":   ["too rough! hmph", "gentle pls..."],
    "softening":   ["...", "...a little better", "hmph... keep going"],
    "forgive":     ["...ok fine. i forgive you <3", "ok ok, not mad anymore <3", "hmph... love you anyway"],
    "forgive_food": ["...fine. food fixes everything <3", "bribery works. forgiven <3"],
    "sorry":       ["apology accepted <3", "...ok. i forgive you <3"],
    "sorry_none":  ["sorry for what? hehe", "i'm not mad! <3"],
    "calm_down":   ["hmph... ok i'm not mad anymore", "*sigh* fine. friends again?"],
    "claude_mad":  ["CLAUDE!!! >:(", "fix it claude!!", "3 errors?? come ON"],
    "leave_angry": ["fine. leave. hmph", "oh so you're just leaving?? fine."],
    "came_back":   ["you left me!! ...jk hi <3", "hmph, you left... but i missed you"],
    "bye":         ["bye bye {name}! <3", "see you soon!"],
    "settings_saved": ["saved! restarting...", "ooh new me! one sec..."],
}


def load_custom_lines(path):
    """Merge your own lines from a JSON file: {"any": ["my own line", ...], ...}.
    Keys replace the built-in lists of the same name; unknown keys are ignored."""
    try:
        with open(path, encoding="utf-8") as f:
            custom = json.load(f)
    except (OSError, ValueError):
        return 0
    changed = 0
    for key, lines in custom.items() if isinstance(custom, dict) else ():
        if key in LINES and isinstance(lines, list) and lines and all(isinstance(x, str) for x in lines):
            LINES[key] = lines
            changed += 1
    return changed

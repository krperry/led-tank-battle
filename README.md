# LED Tank Battle

Mattel's Armor Battle of 1978, made again for blind and sighted players. You
can play it entirely by ear. Sighted players get a field made of lights. Both
play the same game by the same rules.

Find a way through hidden mines and hit as many enemy tanks as you can in 99
seconds.

Play starts the original. To play the newer games, set Game type in the main
menu to extended.

## Start

On Windows, download the installer from the [latest
release](https://github.com/krperry/led-tank-battle/releases/latest) and run
it. You do not need Python or an administrator password. The installer is not
signed, so Windows may warn about it.

To run from the source code instead, install [uv](https://docs.astral.sh/uv/)
and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Help, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## How to play

The field has 5 columns and 4 rows. You start in a corner. The enemy stands
somewhere else. There are 4 mines, and nobody can see them.

Press Space to start the clock. Each press of an arrow is one step. Your steps
have a note for the row, low at the bottom and high at the top, and you hear
the column from left to right.

The buzzer sounds when a mine is right beside you: above, below, left or
right. It does not say on which side. Try another way.

On a mine your tank blows up and goes back to its corner. The mines stay where
they are, so remember them. After 10 mines the game ends.

The enemy is a double beep about once a second. Its note is that of its row,
and it comes from the left or right, as seen from your tank.

Two bells mean that you are beside the enemy. Hold Space and press the arrow
toward it to fire. Be quick! After three warning beeps it fires at you, and
you are back in your corner.

Each hit is a point, and the clock stops. Then there is a new field with new
mines. Press Space to go on.

To ask: E for the way to the enemy, W for your place, F for the mines that you
know and where the buzzer sounded, S for the score and time, and G for
everything.

| Key | What it does |
|---|---|
| Space bar | Start the clock, also after each hit |
| Arrows | One step for each press |
| Hold Space bar and press an arrow | Fire that way |
| E | The way to the enemy |
| W | Your place |
| F | The mines you know, and where the buzzer sounded |
| S | Score and time |
| G | Everything about the game |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the game and open the game menu |

## Choose a game

The main menu has these lines, in this order:

1. **Play** starts the chosen game at once.
2. **Game type** is original or extended. Original is the game of the
   handheld. Extended has the newer games.
3. **Extended game** chooses one of the newer games. This line is there only
   when Game type is extended.
4. **Options** has the options of that type.
5. **High scores**, **Settings** and **Help** come last.

The game remembers what you chose, also the next time you start it.

## Options of the original

- **Speed:** regular, half speed, 50 percent faster or super fast
- **Mines:** 4, 2, 3 or 6
- **The enemy fires back:** on or off

Only games with the original's own choices, which are named first, count for
its high scores.

The sounds and speech for blind players are on at first. Turn them off in
Settings, under Sounds for blind players, and only the sounds of the handheld
are left.

[RESEARCH.md](RESEARCH.md) says how the original was studied and what is not
known.

## How to play the extended games

Set Game type to extended, and choose one under Extended game. Their practice
is in Options, under Practice.

1. Press the Space bar to start.
2. Drive with the arrow keys. You face the way you drive.
3. Listen for a rival, or look for it. Get into the same row or column.
4. When its sound has a bell in it, or the lights in front of you turn yellow,
   press the Space bar.
5. When you hear three quick chirps, or see a rival with an exclamation mark,
   get out of its line.

## Keys of the extended games

| Key | What it does |
|---|---|
| Arrows | Drive. Up is north and right is east. Hold one to keep moving. |
| Space bar | Start. Then: send a pulse the way you face. |
| Z and X | Turn left or right on the spot |
| G | The way you face |
| D | Where the rivals are |
| F | What is around you: the first wall, edge or hazard each way |
| E | Shields |
| W | Where you are |
| S | Score and time |
| K | Numbers of this round |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the game and open the game menu |

The question keys never change the game.

## Rules of the extended games

- The field has 9 by 9 squares. You start in the middle of the south side and
  the rivals start in the north. Turned around, the field is the same, so
  neither end is better.
- A pulse flies straight until it meets a wall, the edge or a rival. The next
  one is ready after 0.6 seconds.
- Everyone has three shields. A tag takes one and is worth 1 point. Taking the
  last shield is worth 2 more. Then that rover sits out for about two seconds
  and comes back with three shields. Nothing can tag it for the next second
  and a half.
- A rival drives around, comes after you, or runs away. Before it sends a
  pulse it stops and warns you. Its pulses fly slower than yours, so you can
  dodge.
- Hazards burn a shield when you drive onto one, and another every 1.2 seconds
  that you stay. Rivals avoid them.
- Every so often a shield appears somewhere. Drive onto it to pick it up,
  unless a rival gets there first.
- A round ends when time is up, or when a side reaches the goal, if there is
  one.

| Difficulty | A rival moves every | It warns you for |
|---|---|---|
| Easy | 0.95 seconds | 1 second |
| Standard | 0.7 seconds | 0.75 seconds |
| Challenging | 0.5 seconds | 0.55 seconds |

## The extended games

- **Timed round:** two rivals and 2 minutes. Get as many points as you can.
- **Race to 10 points:** the first side with 10 points wins. The high score is
  the time you had left out of 5 minutes.
- **Challenge round:** three quick rivals, more hazards, 2 minutes.
- **Custom round:** choose the difficulty, rivals, time, goal, walls and
  hazards.
- **Practice:** driving, hazards, a rival standing still, a rival that only
  drives, and dodging. There is no clock and nothing takes your shields.

## Options of the extended games

The Custom round uses these. The other rounds have settings of their own.

- **Difficulty:** easy; standard; challenging. At first standard.
- **Rivals:** 1, 2 or 3. At first 2.
- **Seconds to play:** 60, 120, 180 or 300. At first 120.
- **First to:** no goal; 5 points; 10 points; 20 points. At first no goal.
- **Walls:** few; some; many. At first some.
- **Hazards:** on at first
- **Practice:** Driving; Hazards practice; A rival standing still; A moving
  rival; Dodging; Practice guide.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### The original game

| Control | What it does |
| --- | --- |
| Directional pad or left stick | One step for each press. |
| A | Start the clock, also after each hit. |
| B | Everything about the game. |
| X | Your place. |
| Y | The way to the enemy. |
| Left bumper | The mines you know, and where the buzzer sounded. |
| Right bumper | Score and time. |

### The extended games

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Drive. Up is north and right is east. Hold one to keep moving. |
| A | Start. Then: send a pulse the way you face. |
| B | Where you are. |
| X | Where the rivals are. |
| Y | What is around you: the first wall, edge or hazard each way. |
| Left bumper | Turn left on the spot. |
| Right bumper | Turn right on the spot. |
| Left trigger | Shields. |
| Right trigger | Score and time. |
| Right stick, up and down | Choose one of these, and press the stick to do it: The way you face; Numbers of this round. |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices and high scores in
`%APPDATA%\LED Tank Battle`.

- Sounds for blind players: on or off. When off, a game has only the game
  sounds and no speech.
- Game sounds: on or off. These are all the other sounds in a game. When off,
  the sounds for blind players and the opening announcement do not change.
- Announcements: full, short or off
- Speakers: stereo or mono. Mono replaces left and right with ticks that you
  can count.

- Volumes: a master volume and one for each kind of sound. Each can be turned
  off.
- Display: brightness, high contrast, full screen. The window can be any size.
- Opening announcement: on, off, or play it now
- Try the sound device again: if it did not open at the start
- Restore the default settings: asks first

Settings change what you hear and see. They never make the game easier. Your
screen reader sets the volume of the speech.

## Menus

Use Up and Down Arrow or Tab, then Enter or Right Arrow. Left Arrow or Escape
goes back. The mouse also works, but is never needed. Leaving the window stops
the game. When you go on, three ticks count you in.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it, and it
can be turned off or played again in Settings. The words are in
`assets/announcement.txt`. This makes `assets/welcome.wav` from them:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and the last
line as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call shout.wav

The other sounds in it are made by `sounds.py`. There is no music. If the file
is missing, the game's own speech welcomes you.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDTankBattleSetup-<version>.exe` with Inno Setup 6. The installer
needs no administrator password, and players do not need Python. If Inno Setup
is not in `C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer, and publishes it on GitHub with the
changelog's part as the notes. You need the [GitHub command
line](https://cli.github.com/).

## Files

- `classic.py`: the rules of the original, with no sound, picture or keys
- `handheld.py`: the keys, words and sounds of the original
- `original.py`: starts the original or an extended game
- `game.py`: the rules of the extended games

- `engine.py`: the steady clock under the rules
- `gamemenu.py`: the main menu, with the games and their options
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
- `main.py`: this game's keys, words and use of sounds
- `shell.py`: menus, speech, settings and the window
- `sounds.py` and `waves.py`: every sound, made from arithmetic
- `picture.py` and `panel.py`: the drawing
- `make_announcement.py`, `make_icon.py` and `make_help.py`: make the files in
  `assets`
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md),
[TESTING.md](TESTING.md), [CHECKLIST.md](CHECKLIST.md),
[CHANGELOG.md](CHANGELOG.md) and [ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

LED Tank Battle is open source under the [MIT License](LICENSE). It is by Ken
Perry and builds on [LED Baseball](https://github.com/krperry/led-baseball)
and [LED Football](https://github.com/krperry/mattal-football).

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

This is a fan-made game. It is not connected with Mattel, and contains no part
of its programs, manuals, recordings or artwork.

# Architecture

The design follows LED Baseball: a few flat files, with the rules apart from
everything else.

| File | Job | Knows about |
|---|---|---|
| `engine.py` | equal steps of time, and the list of events | nothing else |
| `classic.py` | rules of the original | `engine.py` |
| `original.py` | starts the original or an extended game, and what all originals share | `shell.py` |
| `handheld.py` | keys, words and sounds of the original | `classic.py`, `original.py` |
| `game.py` | rules of the extended games | `engine.py` |
| `waves.py` | tools for making sounds | nothing else |
| `sounds.py` | this game's sounds | `waves.py` |
| `panel.py` | lights, digits, menus and captions | nothing else |
| `picture.py` | the pictures of all kinds | `classic.py`, `game.py`, `panel.py` |
| `gamemenu.py` | the main menu: games and options by type | nothing else |
| `shell.py` | menus, speech, settings, sound channels, main loop | `sounds.py`, `panel.py` |
| `together.py` | what the game shares with the pack: settings, reports, updates |
| `crashlog.py`, `speech.py`, `dialog.py`, `updates.py` | the log, safe speech, questions with buttons, new versions |
| `main.py` | this game's keys, words, menus and use of sounds | all of them |

`engine.py`, `waves.py`, `panel.py` and `shell.py` are the same in LED
Basketball, LED Sub Chase, LED Tank Battle, LED Bowling and LED Auto Race.
Each game has its own copy, so each stands alone.

## The original and the extended games

Play starts the game chosen in the main menu, which is the original at first.
`gamemenu.py` makes that menu, and it is the same in all games that have it.
While the original is played, `App.original` is a `Handheld`. Methods of `App`
marked `or_original` pass their work to it. Menus, settings, speech and sound
are shared. `original.py` is the same in all games that have it.

The channels in `App.ALWAYS` are the sounds of the handheld. The
option Game sounds turns them off. All other channels are for blind players
and have their own option.

The rest of this page is about the extended games.

## The game's state

    ready -> live -> show -> live
               |
               +-----------> over

- `ready` waits for the player.
- `live` is the round.
- `show` is a pause of 2.2 seconds after the player's last shield. The clock
  stops too.

`Rules` holds everything a kind of round may change, and `Level` holds a
difficulty. All times are at the top of `game.py`.

## One step of time

The order settles anything that happens at once:

1. The player drives.
2. The rivals act, in order.
3. Pulses fly, oldest first, and tag what they reach.
4. Hazards burn, and shields are picked up. The player comes first.
5. The goal is checked, then the clock.

## The field

`Arena.make` picks walls and hazards on one half and turns them around for the
other. It tries again until every free square can be reached without touching
a hazard. The rows where rovers start stay free. The dice come from the
round's seed, so a seed always gives the same field.

## Sight

`sees()` follows a straight line between two squares, in both directions. If
either is free of walls, they see each other. `visible()`, `lined_up()`,
`side_of()` and `pickup_seen` are the only answers that the picture, the
sounds and the words use. So a hidden rival cannot be given away by one of
them.

A test moves a hidden rival about and checks that the picture, the sounds and
the words all stay the same.

## Rivals

Each beat a rival acts once. If it has a clear line to the player it may
charge: it stops, faces the player, warns, and then sends its pulse. Otherwise
it takes one step of the shortest path that avoids walls, hazards and others.
Where it goes depends on its mood, which changes every few beats:

- **Patrol:** to a random square.
- **Pursue:** to the nearest square with a clear line to the player.
- **Retreat:** to a shield if there is one, or else out of sight. This mood
  comes after a tag, and more often with one shield left.

## Time

`update(seconds)` cuts time into steps of a hundredth of a second and calls
`tick()` for each. The rules never look at a clock, a key or a sound device.
So the same presses at the same steps with the same seed always give the same
game. A test plays one game at several frame rates and compares them.

The main loop uses `time.perf_counter`, runs several hundred times a second,
and never catches up by more than a tenth of a second. The picture is drawn at
most 60 times a second, and only when something has changed.

## Events

The rules add to `events` when something happens. `main.py` reads them after
each step. Events make sounds and words, and never change the rules. A test
plays the same game with sounds on, in mono and off, and checks that nothing
differs.

## Sound

Each kind of sound has its own channel. A new sound takes the place of the old
one in its channel, and nothing is ever queued, so no sound comes late. The
mixer's buffer is 256 samples, about 6 thousandths of a second. The delay of a
real sound card has not been measured.

`play(..., side=)` places a sound. In stereo that is a place between the ears.
In mono, `with_ticks()` adds ticks that can be counted.

If the sound device does not open, the game says so, goes on in silence and
offers to try again.

## Speech

`make_speaker()` is LED Football's, using accessible_output2. `announce()`
waits until a result's sounds are over. Questions are answered at once, and
`duck` makes the game softer while they are.

## Stopping

Losing the window, Escape and F1 open the game menu. No time passes there, and
held keys are let go. Going on counts in for just over a second.

## Settings and high scores

`PAGES` lists the menu pages and `OPTIONS` lists every choice with its values
and default. Settings and high scores are two JSON files. They are written to
a new file which then replaces the old one. Values that make no sense are
ignored when they are read.

## The picture and the help page

The picture is made of lights, seven-segment digits and simple shapes. Each
kind of thing has its own shape as well as its own colour. `assets/help.html`
is made from README.md and ACCESSIBILITY.md by `make_help.py`.

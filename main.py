"""LED Tank Battle, for blind and sighted players. Run: uv run main.py"""
import pygame

import handheld
import shell
from game import (EAST, LEVELS, LIVE, NORTH, OVER, READY, SHIELDS, SHOW,
                  SIZE, SOUTH, WAY_NAMES, WAYS, WEST, Game, Rules, distance)
from gamemenu import (DRILLS, EXTENDED, HOW_EXTENDED, ORIGINAL,
                      THE_ORIGINAL, choices)
from original import (SPEED_OPTION, OriginalFirst, lessons, newer,
                      or_original)
from picture import Field
from shell import LEARN, ON_OFF, QUIZ, VOLUMES, Shell, plural

ARROWS = {pygame.K_UP: NORTH, pygame.K_DOWN: SOUTH, pygame.K_LEFT: WEST,
          pygame.K_RIGHT: EAST}
MIDDLE = SIZE // 2
FAR = SIZE - 1

HELP = [
    "You drive a training rover on a field of 9 by 9 squares, and tag your "
    "rivals with harmless pulses of light. They try to tag you. Walls give "
    "cover, and hazards burn.",
    "Press the Space bar to start. Drive with the arrow keys. Up is north "
    "and right is east. You face the way you drive. Z and X turn you on the "
    "spot: Z to the left and X to the right.",
    "Each step is two motor pips. They are higher farther north, and you "
    "hear them on the left or right where you are on the field.",
    "Press the Space bar to send a pulse the way you face. It flies until it "
    "meets a wall, a rival or the edge. You hear it go, and how it ends.",
    "Each rival has its own sound. Rival 1 hums, rival 2 beeps twice, and "
    "rival 3 warbles. A higher sound means it is north of you, and the side "
    "tells west or east. It comes quicker when the rival is near.",
    "When a rival's sound has a bell in it, you are lined up. A pulse sent "
    "now goes its way.",
    "A rival behind a wall is hidden. You hear only a dull thud on its side. "
    "Sighted players see only a light for that side.",
    "Three quick rising chirps mean that a rival is about to send a pulse at "
    "you. Get out of its line, or behind a wall.",
    "You have 3 shields. A tag or a burn takes one. When all are gone you "
    "sit out for a moment and come back with 3. A tag is 1 point, and "
    "taking the last shield is 2 more. A chime tells where a new shield can "
    "be picked up.",
    "A crackle means that a hazard is on the next square, on that side, or "
    "north if it is high and south if it is low. Do not drive onto it.",
    "To ask: G for your heading, D for the rivals, E for shields, F for what "
    "is around you, W for where you are, S for score and time, K for numbers. "
    "Backspace or Grave, the key above Tab, says the last message again. "
    "Escape stops the game. F1 tells you what to do now.",
]
GUIDE = [
    "Start with Learn the sounds.",
    "In Driving, there are walls but no rivals. Drive around. Press F to hear "
    "what is north, east, south and west of you.",
    "In Hazards, listen for the crackle. Try to cross the field without a "
    "burn. Nothing takes your shields in practice.",
    "In A rival standing still, find the rival by its sound, line up until "
    "you hear the bell, and tag it. Turn with Z and X, or just drive.",
    "In A moving rival, it drives around but never sends pulses.",
    "In Dodging, there are no walls. When you hear the chirps, step out of "
    "the line. If the rival is north or south of you, go east or west.",
]


class App(OriginalFirst, Shell):
    NAME = "LED Tank Battle"
    VERSION = "1.6.0"                    # keep the same as pyproject.toml
    CHANNELS = {
        "ticking": "Clock volume",
        "danger": "Danger volume", "rival 0": "Rival volume",
        "rival 1": "Rival volume", "rival 2": "Rival volume",
        "rover": "Rover volume", "heading": "Rover volume",
        "pulse": "Pulse volume", "hazard": "Hazard volume",
        "pickup": "Pickup volume", "clock": "Clock volume",
        "arcade": "Score volume"}
    ALWAYS = ("arcade", "ticking",)       # what the original sounds like
    VOLUME_LINES = ("Danger volume", "Rival volume", "Rover volume",
                    "Pulse volume", "Hazard volume", "Pickup volume",
                    "Clock volume", "Score volume")
    HANDHELD = handheld.Handheld
    GAMES = {
        ORIGINAL: (THE_ORIGINAL,),
        EXTENDED: ("Timed round", "Race to 10 points", "Challenge round",
                   "Custom round")}
    GAME_OPTIONS = {
        ORIGINAL: [*SPEED_OPTION, *handheld.OPTIONS],
        EXTENDED: ["Difficulty", "Rivals", "Seconds to play", "First to",
                   "Walls", "Hazards", DRILLS]}
    AGAIN = ("Start this round again",)
    OPTIONS = {
        **choices(GAMES), **SPEED_OPTION,
        **handheld.OPTIONS,
        "Difficulty": (tuple(LEVELS), "standard"),
        "Rivals": (("1", "2", "3"), "2"),
        "Seconds to play": (("60", "120", "180", "300"), "120"),
        "First to": (("no goal", "5 points", "10 points", "20 points"),
                     "no goal"),
        "Walls": (("few", "some", "many"), "some"),
        "Hazards": (ON_OFF, "on"),
        "Danger volume": (VOLUMES, "100"),
        "Rival volume": (VOLUMES, "80"),
        "Rover volume": (VOLUMES, "60"),
        "Pulse volume": (VOLUMES, "80"),
        "Hazard volume": (VOLUMES, "80"),
        "Pickup volume": (VOLUMES, "60"),
        "Clock volume": (VOLUMES, "40"),
        "Score volume": (VOLUMES, "80")}
    PAGES = {
        DRILLS: [
            "Driving", "Hazards practice", "A rival standing still",
            "A moving rival", "Dodging", "Practice guide"],
        "Help": [
            LEARN, QUIZ, "How to play", HOW_EXTENDED,
            "Full help page", "About"],
        "Game menu": ["Go on with the game", "Start this round again",
                      "Settings", "Help", "Leave the game"]}
    TEXTS = {
        "How to play": handheld.HELP, HOW_EXTENDED: HELP,
        "Practice guide": GUIDE,
        "About": [f"{NAME}, version {VERSION}. It plays like Mattel "
                  "Electronics Armor Battle of 1978, made again from its "
                  "manual and videos, and has newer rounds too. It is "
                  "fan-made and is not connected with its makers. The "
                  "source code is at github.com/krperry/led-tank-battle."]}
    RECORDS = {
        **handheld.RECORDS,
        "timed": "Timed round: {} points",
        "race": "Race to 10 points: won with {} seconds left",
        "challenge": "Challenge round: {} points"}
    HINT = ("Arrows: drive   Space: pulse   Z, X: turn   D: rivals   "
            "F: map   F1: help   Esc: menu")
    game: Game | None

    def __init__(self, **more):
        self.held: list[int] = []        # arrow keys that are down
        self.later: list[list] = []      # [seconds left, how to play]
        self.radar = [0.0, 0.0, 0.0]     # until each rival is heard
        self.radar_gap = self.chime = 0.0
        self.record = ""
        self.restart = (Rules(), "", "")
        super().__init__(panel=Field, **more)

    # ---- starting --------------------------------------------------------
    def newer_actions(self):
        c = self.chosen

        def practice(words, **rules):
            return lambda: self.start(Rules(
                "easy", **{"endless": True, "pickups": False, "hazards": 0,
                           "tame": True, **rules}), words)
        goal = c["First to"].split()[0]
        return {
            "Timed round": lambda: self.start(
                Rules(), "Timed round. ", "timed"),
            "Race to 10 points": lambda: self.start(
                Rules(goal=10, seconds=300), "First to 10 points wins. ",
                "race"),
            "Challenge round": lambda: self.start(
                Rules("challenging", 3, hazards=3), "Challenge round. ",
                "challenge"),
            "Custom round": lambda: self.start(Rules(
                c["Difficulty"], int(c["Rivals"]),
                float(c["Seconds to play"]),
                int(goal) if goal.isdigit() else 0,
                {"few": 3, "some": 6, "many": 9}[c["Walls"]],
                2 if c["Hazards"] == "on" else 0), "Custom round. "),
            "Driving": practice("Driving. ", rivals=0),
            "Hazards practice": practice("Hazards. ", rivals=0, walls=3,
                                         hazards=5),
            "A rival standing still": practice(
                "A rival standing still. ", rivals=1, walls=3, still=True),
            "A moving rival": practice("A moving rival. ", rivals=1),
            "Dodging": practice("Dodging. ", rivals=1, walls=0, tame=False),
            "Start this round again": lambda: self.start(*self.restart)}

    @newer
    def start(self, rules, words="", record="", seed=None):
        self.restart = (rules, words, record)
        self.record, self.later = record, []
        self.game = Game(rules, self.rng.randrange(10 ** 9) if seed is None
                         else seed)
        self.begin(f"{words}You face north. Press Space to start.")

    def try_newer(self):
        self.start(Rules(), seed=1)
        self.game.begin()

    # ---- keys ------------------------------------------------------------
    @or_original
    def game_key(self, key):
        g = self.game
        ask = {pygame.K_s: self.score_text, pygame.K_e: self.shields_text,
               pygame.K_h: self.shields_text,
               pygame.K_w: self.place_text,
               pygame.K_l: self.place_text, pygame.K_g: self.heading_text,
               pygame.K_d: self.rivals_text, pygame.K_f: self.map_text,
               pygame.K_m: self.map_text,
               pygame.K_k: self.numbers_text}
        if key in ask:
            if key == pygame.K_g:
                self.on_turn(g.player.facing)
            self.say(ask[key]())
        elif g.state == OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.leave_game()
        elif g.state == READY:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.be_quiet()
                g.begin()
            elif key in (*ARROWS, pygame.K_z, pygame.K_x):
                self.play("rover", "not_now")
        elif key in ARROWS:
            if key not in self.held:
                self.held.append(key)
            g.hold(ARROWS[key])
        elif key == pygame.K_SPACE:
            g.fire()
        elif key in (pygame.K_z, pygame.K_x):
            g.turn(key == pygame.K_x)
        self.show_events()

    @or_original
    def game_key_up(self, key):
        if key in self.held:
            self.held.remove(key)
            self.game.hold(ARROWS[self.held[-1]] if self.held else None)
        self.show_events()

    @or_original
    def let_go(self):
        self.held = []
        if self.game:
            self.game.held = self.game.tapped = None

    # ---- time ------------------------------------------------------------
    @or_original
    def busy(self):
        return self.game is not None and self.game.state in (LIVE, SHOW)

    @or_original
    def advance(self, seconds):
        g = self.game
        for item in list(self.later):
            item[0] -= seconds
            if item[0] <= 0:
                self.later.remove(item)
                self.play(*item[1], **item[2])
        g.update(seconds)
        self.show_events()
        if g.state == LIVE:
            self.listen_around(seconds)

    def listen_around(self, seconds):
        """The sounds that go on by themselves: rivals and the pickup."""
        g = self.game
        self.radar_gap -= seconds
        for number, rival in enumerate(g.rivals):
            self.radar[number] -= seconds
            if self.radar[number] <= 0 and self.radar_gap <= 0 \
                    and rival.here:
                self.radar_gap = 0.12    # never two at the same moment
                if g.visible(rival):
                    self.radar[number] = 0.25 + 0.09 * distance(
                        rival.place, g.player.place)
                    dx, dy = self.from_you(rival.place)
                    self.play(f"rival {number}", "rival", number, dy,
                              g.lined_up(rival), side=dx, reach=FAR)
                else:
                    self.radar[number] = 1.4
                    self.play(f"rival {number}", "hidden", number,
                              side=g.side_of(rival), reach=1)
        self.chime -= seconds
        if self.chime <= 0 and g.pickup_seen:
            self.chime = 1.6
            dx, dy = self.from_you(g.pickup)
            self.play("pickup", "pickup", dy, side=dx, reach=FAR)

    def from_you(self, place):
        return (place[0] - self.game.player.place[0],
                place[1] - self.game.player.place[1])

    def seen(self, place):
        return self.game.arena.sees(self.game.player.place, place)

    # ---- what happened ---------------------------------------------------
    @or_original
    def show_events(self):
        for kind, *details in self.game.take_events() if self.game else ():
            handler = getattr(self, "on_" + kind.replace(" ", "_"), None)
            if handler:
                handler(*details)

    def on_start(self):
        self.message = "Go!"
        self.radar, self.chime = [0.5, 0.7, 0.9], 0.0
        self.play("arcade", "start")

    def on_step(self, place):
        self.play("rover", "step", place[1], side=place[0] - MIDDLE,
                  reach=MIDDLE)

    def on_turn(self, way):
        self.play("heading", "heading", way[1], side=way[0], reach=1)

    def on_bump(self, what):
        self.play("rover", "bump" if what == "wall" else "bump_rival")

    def on_hazard_near(self, way):
        sound = ("hazard", "hazard_near", way[1])
        if self.channels["hazard"].get_busy():     # hazards on two sides
            self.later.append([0.16, sound, {"side": way[0], "reach": 1}])
        else:
            self.play(*sound, side=way[0], reach=1)

    def on_fire(self):
        self.play("pulse", "fire")

    def on_not_ready(self):
        self.play("rover", "not_ready")

    def on_pulse(self, owner, place):
        dx, dy = self.from_you(place)
        away = min(8, abs(dx) + abs(dy))
        if owner < 0:
            self.play("pulse", "flying", away, side=dx, reach=FAR)
        elif self.seen(place):
            self.play("danger", "incoming", away, side=dx, reach=FAR)

    def on_wall_hit(self, owner, place):
        if owner < 0:
            self.play("pulse", "wall_hit",
                      side=self.from_you(place)[0], reach=FAR + 1)

    def on_tag(self, number, shields):
        self.play("pulse", "tag")
        self.message = (f"You tagged rival {number + 1}. "
                        f"{plural(shields, 'shield')} left.")

    def on_knockout(self, number):
        self.play("pulse", "knockout")
        self.message = f"You took rival {number + 1}'s last shield!"

    def on_no_effect(self, number):
        self.play("pulse" if number >= 0 else "danger", "no_effect")

    def on_rival_moves(self, number):
        if self.game.visible(self.game.rivals[number]):
            self.radar[number] = 0.0     # heard as soon as it moves

    def on_rival_back(self, number):
        self.play(f"rival {number}", "rival_back")

    def on_charge(self, number):
        dx, _ = self.from_you(self.game.rivals[number].place)
        self.play("danger", "charge", number, side=dx, reach=FAR)

    def on_tagged(self, shields):
        self.play("danger", "tagged")
        self.message = f"You were tagged. {self.shields_text()}"

    def on_burned(self, shields):
        self.play("danger", "burned")
        self.message = f"The hazard burned you. {self.shields_text()}"

    def on_out(self):
        self.later = []
        self.play("arcade", "out")
        self.announce(0.8, "Your shields are gone. " + self.points_text())

    def on_back(self):
        self.play("arcade", "start")
        x, y = self.game.player.place    # then where you are, as a step
        self.later.append([0.5, ("rover", "step", y),
                           {"side": x - MIDDLE, "reach": MIDDLE}])
        self.message = "You are back with full shields. " + self.place_text()

    def on_pickup_here(self):
        self.chime = 0.0

    def on_pickup(self, shields):
        self.play("pickup", "pickup_taken")
        self.message = f"A new shield. {self.shields_text()}"

    def on_pickup_gone(self):
        self.play("pickup", "pickup_gone")

    def on_time(self, left):
        self.play("clock", "time_left")

    def on_game_over(self):
        self.later = []
        self.play("arcade", "over")
        g = self.game
        you, rivals = g.scores
        result = ("You win!" if you > rivals else "The rivals win."
                  if rivals > you else "It is a tie.")
        extra = ""
        if self.record == "race":
            if you > rivals and g.why == "goal":
                extra = self.keep_record("race", int(g.clock))
        elif self.record:
            extra = self.keep_record(self.record, you)
        self.announce(1.4, f"{'Time is up.' if g.why == 'time' else ''} "
                      f"{result} {self.points_text()}{extra} "
                      "Press Enter for the menu.".strip(), needed=True)

    # ---- words -----------------------------------------------------------
    def points_text(self):
        g = self.game
        if g.rules.endless:
            return f"{plural(g.tally.tags, 'tag')}."
        return f"You {g.scores[0]}, rivals {g.scores[1]}."

    def time_text(self):
        minutes, seconds = divmod(int(self.game.clock + 0.99), 60)
        left = [plural(minutes, "minute")] if minutes else []
        if seconds or not minutes:
            left.append(plural(seconds, "second"))
        return f"{' '.join(left)} left."

    def score_text(self):
        if self.game.rules.endless:
            return self.points_text()
        goal = self.game.rules.goal
        return (f"{self.points_text()} {self.time_text()}"
                + (f" First to {goal}." if goal else ""))

    def shields_text(self):
        if self.game.rules.endless:
            return "In practice your shields last forever."
        return f"{self.game.player.shields} of {plural(SHIELDS, 'shield')}."

    def heading_text(self):
        return f"Facing {WAY_NAMES[self.game.player.facing]}."

    def place_text(self):
        x, y = self.game.player.place
        return (f"Column {x + 1} from the west, row {y + 1} from the south. "
                + self.heading_text())

    def way_text(self, place):
        dx, dy = self.from_you(place)
        parts = [f"{abs(dy)} {'north' if dy > 0 else 'south'}"] if dy else []
        if dx:
            parts.append(f"{abs(dx)} {'east' if dx > 0 else 'west'}")
        return ", ".join(parts) or "right here"

    def rivals_text(self):
        """Only what the picture shows: a hidden rival's side, no more."""
        g, texts = self.game, []
        for number, rival in enumerate(g.rivals):
            if not rival.here:
                text = "out for a moment"
            elif g.visible(rival):
                text = (f"{self.way_text(rival.place)}, "
                        f"{plural(rival.shields, 'shield')}"
                        + (", lined up" if g.lined_up(rival) else ""))
            else:
                text = "hidden, " + {
                    -1: "to the west", 0: "straight north or south",
                    1: "to the east"}[g.side_of(rival)]
            texts.append(f"Rival {number + 1}: {text}.")
        return " ".join(texts) or "No rivals."

    def map_text(self):
        """What is in each direction, and a pickup if it is in sight."""
        g = self.game
        texts = []
        for way in WAYS:
            what, count = g.look(way)
            texts.append(f"{WAY_NAMES[way].capitalize()}: {what} in {count}.")
        if g.pickup_seen:
            texts.append(f"Shield: {self.way_text(g.pickup)}.")
        return " ".join(texts)

    def numbers_text(self):
        t = self.game.tally
        return (f"{plural(t.pulses, 'pulse')} sent, {plural(t.tags, 'tag')}, "
                f"{plural(t.knockouts, 'last shield')} taken. Tagged "
                f"{plural(t.tagged, 'time')}. "
                f"{plural(t.pickups, 'shield')} picked up.")

    @or_original
    def go_on_text(self):
        return ("Press Enter for the menu." if self.game.state == OVER
                else "Press Space to start.")

    @or_original
    def score_line(self):
        if self.game.rules.endless:
            return f"{self.points_text()}   {self.heading_text()}"
        return (f"{self.score_text()}   {self.shields_text()}   "
                f"{self.heading_text()}")

    @or_original
    def prompt(self):
        g = self.game
        if g.state in (OVER, READY):
            return "Enter: menu" if g.state == OVER else "Space: start"
        if any(rival.charge > 0 and g.visible(rival) for rival in g.rivals):
            return "Get out of its line!"
        if any(map(g.lined_up, g.rivals)):
            return "Lined up: press Space"
        return "You sit out for a moment" if g.state == SHOW else ""

    @or_original
    def what_to_do(self):
        g = self.game
        if g.state == OVER:
            return "The round is over. Press Enter for the menu."
        if g.state == READY:
            return "Press the Space bar to start."
        if not g.rivals:
            return ("Drive with the arrow keys. Press F to hear what is "
                    "around you.")
        return ("Drive with the arrow keys until a rival's sound has a bell "
                "in it. Then press the Space bar. When you hear three quick "
                "chirps, get out of the way.")

    # ---- the sound lessons -----------------------------------------------
    @lessons
    def learn_items(self):
        """Every sound: its name, channel, maker, details and side."""
        items = [(f"You face {WAY_NAMES[way]}", "heading", "heading",
                  (way[1],), (way[0], 1)) for way in WAYS]
        items += [
            ("Your rover in the southmost row", "rover", "step", (0,), 0),
            ("Your rover in the northmost row", "rover", "step", (8,), 0),
            ("Your rover far in the west", "rover", "step", (4,), (-4, 4)),
            ("Your rover far in the east", "rover", "step", (4,), (4, 4)),
            ("You bump into a wall", "rover", "bump", (), 0),
            ("You bump into a rival", "rover", "bump_rival", (), 0)]
        for number in range(3):
            for words, north, east, line in (
                    ("4 squares north", 4, 0, False),
                    ("4 squares south", -4, 0, False),
                    ("4 squares west", 0, -4, False),
                    ("4 squares east", 0, 4, False),
                    ("north, and lined up", 2, 0, True)):
                items.append((f"Rival {number + 1}, {words}",
                              f"rival {number}", "rival",
                              (number, north, line), (east, FAR)))
            items.append((f"Rival {number + 1}, hidden to the west",
                          f"rival {number}", "hidden", (number,), (-1, 1)))
            items.append((f"Rival {number + 1} is about to send a pulse",
                          "danger", "charge", (number,), 0))
        return items + [
            ("A rival comes back", "rival 0", "rival_back", (), 0),
            ("A rival's pulse, far away", "danger", "incoming", (6,), 0),
            ("A rival's pulse, next to you", "danger", "incoming", (1,), 0),
            ("You are tagged", "danger", "tagged", (), 0),
            ("Your last shield is gone", "arcade", "out", (), 0),
            ("You send a pulse", "pulse", "fire", (), 0),
            ("Your pulse, 5 squares away", "pulse", "flying", (5,), 0),
            ("Your pulse hits a wall", "pulse", "wall_hit", (), 0),
            ("You tag a rival", "pulse", "tag", (), 0),
            ("You take a rival's last shield", "pulse", "knockout", (), 0),
            ("A pulse has no effect", "pulse", "no_effect", (), 0),
            ("Your next pulse is not ready", "rover", "not_ready", (), 0),
            ("A hazard on the next square north", "hazard", "hazard_near",
             (1,), 0),
            ("A hazard on the next square south", "hazard", "hazard_near",
             (-1,), 0),
            ("A hazard on the next square west", "hazard", "hazard_near",
             (0,), (-1, 1)),
            ("A hazard on the next square east", "hazard", "hazard_near",
             (0,), (1, 1)),
            ("The hazard burns you", "danger", "burned", (), 0),
            ("A shield to pick up, straight ahead", "pickup", "pickup", (0,),
             0),
            ("You pick up a shield", "pickup", "pickup_taken", (), 0),
            ("A rival takes the shield", "pickup", "pickup_gone", (), 0),
            ("The clock: 30 and 10 seconds left, and the last 5", "clock",
             "time_left", (), 0),
            ("The round starts, or you come back", "arcade", "start", (), 0),
            ("The round is over", "arcade", "over", (), 0)]

    # ---- picture ---------------------------------------------------------
    @or_original
    def board_view(self):
        g = self.game
        rivals = tuple(
            (r.place, r.facing, r.shields, r.charge > 0, r.safe > 0)
            if g.visible(r) else (r.here and g.side_of(r))
            for r in g.rivals)
        return (g.state, g.player.place, g.player.facing, g.player.shields,
                g.player.safe > 0, rivals, tuple(p.place for p in g.pulses
                                                 if self.seen(p.place)),
                g.pickup if g.pickup_seen else None, tuple(g.scores),
                int(g.clock + 0.99), g.reload > 0)

    @or_original
    def draw_board(self, surface):
        self.panel.draw(surface, self.game)


if __name__ == "__main__":
    shell.main(App)

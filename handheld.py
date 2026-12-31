"""Keys, words and sounds of the original Armor Battle. See classic.py."""
import pygame

from classic import (COLUMNS, DOWN, LEFT, LIVE, MOST_MINES, OVER, READY,
                     RIGHT, ROWS, SECONDS, UP, WAYS, Original, Rules, step)
from original import Base
from shell import INDICATORS, ON_OFF, plural

ARROWS = {pygame.K_UP: UP, pygame.K_DOWN: DOWN, pygame.K_LEFT: LEFT,
          pygame.K_RIGHT: RIGHT}
WORDS = {UP: "Up", DOWN: "Down", LEFT: "Left", RIGHT: "Right"}
MINES, ENEMY = "Mines", "The enemy fires back"
OPTIONS = {MINES: (("4", "2", "3", "6"), "4"), ENEMY: (ON_OFF, "on")}
RECORDS = {"original": "The original: {} targets"}
HELP = [
    "This plays like Mattel's Armor Battle of 1978. Drive your tank through "
    "a field of hidden mines, and hit as many enemy tanks as you can in 99 "
    "seconds.",
    "The field has 5 columns and 4 rows. You start in a corner. The enemy "
    "stands somewhere else. There are 4 mines, and nobody can see them.",
    "Press Space to start the clock. Each press of an arrow is one step. "
    "Your steps have a note for the row, low at the bottom and high at the "
    "top, and you hear the column from left to right.",
    "The buzzer sounds when a mine is right beside you: above, below, left "
    "or right. It does not say on which side. Try another way.",
    "On a mine your tank blows up and goes back to its corner. The mines "
    "stay where they are, so remember them. After 10 mines the game ends.",
    "The enemy is a double beep about once a second. Its note is that of its "
    "row, and it comes from the left or right, as seen from your tank.",
    "Two bells mean that you are beside the enemy. Hold Space and press the "
    "arrow toward it to fire. Be quick! After three warning beeps it fires "
    "at you, and you are back in your corner.",
    "Each hit is a point, and the clock stops. Then there is a new field "
    "with new mines. Press Space to go on.",
    "To ask: E for the way to the enemy, W for your place, F for the mines "
    "that you know and where the buzzer sounded, S for the score and time, "
    "and G for everything.",
    "Options changes the speed, the mines and the enemy. Game type has "
    f"the newer rounds. {INDICATORS}, in Settings, turns the added sounds and "
    "speech off.",
]


class Handheld(Base):
    """The part of the app that plays the original game."""
    HINT = ("Arrows: move   Hold Space + arrow: fire   E: enemy   "
            "F: mines   S: score   F1: help")
    BUSY, PLAIN = (LIVE,), Rules()

    def __init__(self, app, seed: int) -> None:
        super().__init__(app, Original(Rules(
            int(app.chosen[MINES]), app.is_on(ENEMY)), seed))
        self.game.take_events()
        self.trigger = False             # Space is down
        self.beacon = 0.4

    # ---- keys ------------------------------------------------------------
    def questions(self) -> dict:
        return {pygame.K_s: self.score_text, pygame.K_w: self.place_text,
                pygame.K_l: self.place_text,
                pygame.K_e: self.enemy_text, pygame.K_f: self.mines_text,
                pygame.K_m: self.mines_text,
                pygame.K_g: lambda: " ".join((
                    self.score_text(), self.place_text(), self.enemy_text(),
                    self.mines_text()))}

    def press(self, key: int) -> None:
        g = self.game
        if g.state == READY:
            if key in (pygame.K_SPACE, pygame.K_RETURN):
                self.app.be_quiet()
                g.begin()
        elif key == pygame.K_SPACE:
            self.trigger = True
        elif key in ARROWS:
            if self.trigger:
                g.fire(ARROWS[key])
            else:
                g.move(ARROWS[key])

    def release(self, key: int) -> None:
        if key == pygame.K_SPACE:
            self.trigger = False

    def let_go(self) -> None:
        self.trigger = False

    # ---- time ------------------------------------------------------------
    def listen(self, seconds: float) -> None:
        g = self.game
        self.beacon -= seconds
        if g.state == LIVE and self.beacon <= 0:
            self.beacon = 0.9
            self.app.play("rival 0", "enemy_tank", g.target[1],
                          side=g.target[0] - g.tank[0], reach=COLUMNS - 1)

    def at(self, group: str, name: str, place: tuple) -> None:
        self.app.play(group, name, place[1], side=place[0] - 2, reach=2)

    # ---- what happened ---------------------------------------------------
    def on_new_field(self):
        self.app.announce(0.9, self.ready_text(), needed=True)
        self.trigger = False

    def on_start(self):
        self.app.message = ""
        self.beacon = 0.35

    def on_step(self, place):
        self.at("rover", "tank_step", place)

    def on_edge(self):
        self.app.play("rover", "no_way")

    def on_bump(self):
        self.app.play("rover", "no_way")

    def on_buzzer(self):
        self.app.play("arcade", "mine_near")

    def on_mine(self, place):
        self.app.play("arcade", "mine_blows")
        left = MOST_MINES - self.game.blown_up
        self.app.message = (f"A mine! {left} more would end the game."
                            if left else "A mine!")

    def on_back(self, place):
        self.at("heading", "back_home", place)

    def on_in_range(self):
        self.app.play("pickup", "in_range")

    def on_missed(self):
        self.app.play("arcade", "shot_misses")
        self.app.message = "Missed."

    def on_hit(self):
        self.app.play("arcade", "target_tune")

    def on_warning(self):
        self.app.play("arcade", "enemy_warns")

    def on_shot(self):
        self.app.play("arcade", "enemy_shot")
        self.app.message = "The enemy hit you."

    def on_tick(self):
        self.app.play("ticking", "clock_tick")

    def on_game_over(self):
        g, app = self.game, self.app
        app.play("arcade", "final_tune")
        why = ("Ten mines hit you. " if g.blown_up == MOST_MINES
               else "The time is over. ")
        text = f"{why}{plural(g.score, 'target')}."
        text += self.keep("original", g.score)
        app.announce(1.6, f"{text} Press Enter for the menu.", needed=True)

    # ---- words -----------------------------------------------------------
    def ready_text(self) -> str:
        g = self.game
        if g.state == LIVE:
            return f"{self.score_text()} {self.place_text()}"
        score = f"A hit! {plural(g.score, 'target')}. " if g.score else ""
        return (f"{score}You are in the {self.corner()} corner. "
                f"{self.enemy_text()} Press Space to start.")

    def corner(self) -> str:
        x, y = self.game.start
        return f"{'top' if y else 'bottom'} {'right' if x else 'left'}"

    def score_text(self) -> str:
        g = self.game
        return (f"{plural(g.score, 'target')}, {SECONDS - g.seconds} seconds "
                f"left, hit by {plural(g.blown_up, 'mine')}.")

    def place_text(self) -> str:
        x, y = self.game.tank
        return f"Column {x + 1} of {COLUMNS}, row {y + 1} of {ROWS}."

    def enemy_text(self) -> str:
        g = self.game
        for way in WAYS:
            if step(g.tank, way) == g.target:
                return f"The enemy is beside you: {WORDS[way].lower()}."
        dx, dy = (a - b for a, b in zip(g.target, g.tank))
        parts = [f"{abs(dy)} {'up' if dy > 0 else 'down'}"] if dy else []
        if dx:
            parts.append(f"{abs(dx)} {'right' if dx > 0 else 'left'}")
        return f"Enemy: {', '.join(parts)}."

    def mines_text(self) -> str:
        g = self.game

        def places(found):
            return "; ".join(f"column {x + 1}, row {y + 1}"
                             for x, y in sorted(found)) or "none"
        return (f"Mines found: {places(g.found)}. The buzzer sounded at: "
                f"{places(g.heard)}.")

    def prompt(self) -> str:
        return {READY: "Space: start the clock", OVER: "Enter: menu"}.get(
            self.game.state, "")

    def what_to_do(self) -> str:
        if self.game.state != LIVE:
            return self.go_on_text()
        return ("Go toward the double beep of the enemy with the arrow keys. "
                "If the buzzer sounds, a mine is beside you. When two bells "
                "sound, hold Space and press the arrow toward the enemy.")

    # ---- lessons and picture ---------------------------------------------
    @staticmethod
    def learn_items() -> list[tuple]:
        items = [(f"Your step in row {row + 1}", "rover", "tank_step",
                  (row,), 0) for row in range(ROWS)]
        items += [(f"The enemy in row {row + 1}", "rival 0", "enemy_tank",
                   (row,), 0) for row in range(ROWS)]
        return items + [
            ("The enemy, 3 columns to your left", "rival 0", "enemy_tank",
             (1,), (-3, 4)),
            ("The enemy, 3 columns to your right", "rival 0", "enemy_tank",
             (1,), (3, 4)),
            ("A mine is beside you", "arcade", "mine_near", (), 0),
            ("You hit a mine", "arcade", "mine_blows", (), 0),
            ("Back in your corner, at the bottom", "heading", "back_home",
             (0,), 0),
            ("You are beside the enemy", "pickup", "in_range", (), 0),
            ("The enemy warns", "arcade", "enemy_warns", (), 0),
            ("The enemy hits you", "arcade", "enemy_shot", (), 0),
            ("You hit the enemy", "arcade", "target_tune", (), 0),
            ("Your shot misses", "arcade", "shot_misses", (), 0),
            ("No way on that side", "rover", "no_way", (), 0),
            ("The clock", "ticking", "clock_tick", (), 0),
            ("The end of the game", "arcade", "final_tune", (), 0)]

    def board_view(self) -> tuple:
        g = self.game
        return (g.state, g.tank, g.target, g.digits, g.score, g.blown_up,
                int(g.ticks / 25) % 2)

    def try_out(self) -> None:
        self.game.begin()

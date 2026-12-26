"""The original Mattel Armor Battle, 1978. No sound, picture or keys here.

A field of 5 columns and 4 rows. Column 0 is on the left, and row 0 at the
bottom. RESEARCH.md says where each number comes from.
"""
import random
from dataclasses import dataclass

from engine import TICK, Engine, ran_out

COLUMNS, ROWS = 5, 4
READY, LIVE, OVER = "ready", "live", "over"
UP, DOWN, LEFT, RIGHT = (0, 1), (0, -1), (-1, 0), (1, 0)
WAYS = (UP, DOWN, LEFT, RIGHT)
CORNERS = tuple((x, y) for x in (0, COLUMNS - 1) for y in (0, ROWS - 1))
FIELD = tuple((x, y) for x in range(COLUMNS) for y in range(ROWS))
SECONDS = 99
MOST_MINES = 10              # after so many hits by mines the game ends
WARNINGS, BETWEEN = 3, 0.5   # beeps before the enemy fires, and their pace


@dataclass(frozen=True)
class Rules:
    mines: int = 4
    fires_back: bool = True


def step(place: tuple, way: tuple) -> tuple:
    return place[0] + way[0], place[1] + way[1]


def beside(a: tuple, b: tuple) -> bool:
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


class Original(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.dice = rules, random.Random(seed)
        self.clock, self.score, self.blown_up = 0.0, 0, 0
        self.shot_down = 0
        self.new_field()

    def new_field(self) -> None:
        """New places for all. There is always a way to the target."""
        dice, self.state = self.dice, READY
        self.start = self.tank = dice.choice(CORNERS)
        self.target = dice.choice([place for place in FIELD if abs(
            place[0] - self.start[0]) + abs(place[1] - self.start[1]) > 2])
        free = [place for place in FIELD
                if place not in (self.start, self.target)]
        while True:
            self.mines = set(dice.sample(free, self.rules.mines))
            if self.way_through():
                break
        self.heard: set[tuple] = set()   # where the buzzer sounded
        self.found: set[tuple] = set()   # mines that blew up under you
        self.warned, self.warning = 0, BETWEEN
        self.tell("new field")

    def way_through(self) -> bool:
        seen, todo = {self.start}, [self.start]
        while todo:
            place = todo.pop()
            if beside(place, self.target):
                return True
            for way in WAYS:
                there = step(place, way)
                if there in FIELD and there not in seen | self.mines:
                    seen.add(there)
                    todo.append(there)
        return False

    # ---- what the player does --------------------------------------------
    def begin(self) -> None:
        if self.state == READY:
            self.state = LIVE
            self.tell("start")
            self.arrive()

    def move(self, way: tuple) -> None:
        if self.state != LIVE:
            return
        there = step(self.tank, way)
        if there not in FIELD:
            self.tell("edge")
        elif there == self.target:
            self.tell("bump")
        else:
            self.tank = there
            self.warned, self.warning = 0, BETWEEN
            if there in self.mines:
                self.found.add(there)
                self.blown_up += 1
                self.tell("mine", there)
                if self.blown_up == MOST_MINES:
                    self.end()
                else:
                    self.back()
            else:
                self.tell("step", there)
                self.arrive()

    def fire(self, way: tuple) -> None:
        if self.state != LIVE:
            return
        if step(self.tank, way) == self.target:
            self.score += 1
            self.tell("hit")
            self.new_field()             # the clock stops until you go on
        else:
            self.tell("missed")

    # ---- what happens ----------------------------------------------------
    def arrive(self) -> None:
        if any(beside(self.tank, mine) for mine in self.mines):
            self.heard.add(self.tank)
            self.tell("buzzer")
        if beside(self.tank, self.target):
            self.tell("in range")

    def back(self) -> None:
        self.tank = self.start
        self.warned, self.warning = 0, BETWEEN
        self.tell("back", self.start)
        self.arrive()

    def end(self) -> None:
        self.state = OVER
        self.tell("game over")

    def tick(self) -> None:
        if self.state != LIVE:
            return
        before = self.seconds
        self.clock += TICK
        if self.seconds != before:
            self.tell("tick")
        if self.clock >= SECONDS - 1e-6:
            self.end()
            return
        if self.rules.fires_back and beside(self.tank, self.target):
            self.warning -= TICK
            if ran_out(self.warning):
                self.warning += BETWEEN
                self.warned += 1
                if self.warned <= WARNINGS:
                    self.tell("warning")
                else:
                    self.shot_down += 1
                    self.tell("shot")
                    self.back()

    @property
    def seconds(self) -> int:
        return int(self.clock + 1e-6)

    @property
    def digits(self) -> int:
        """The time, and between two targets and at the end the score."""
        if self.state == OVER or self.state == READY and self.score:
            return self.score
        return self.seconds

"""Rules of LED Tank Battle. No sound, picture or keys here.

Training rovers play tag with harmless pulses of light on a field of 9 by 9
squares. Walls give cover. A rival behind a wall is hidden: the rules then
give out only which side it is on, to the eyes and the ears alike.
"""
import random
from collections import deque
from dataclasses import dataclass, field

from engine import TICK, Engine, ran_out

SIZE = 9
NORTH, EAST, SOUTH, WEST = (0, 1), (1, 0), (0, -1), (-1, 0)
WAYS = (NORTH, EAST, SOUTH, WEST)        # clockwise
WAY_NAMES = dict(zip(WAYS, ("north", "east", "south", "west")))
PLAYER_START = (4, 0)
RIVAL_STARTS = ((4, 8), (1, 8), (7, 8))
STARTS = (PLAYER_START, (1, 0), (7, 0), *RIVAL_STARTS)

READY, LIVE, SHOW, OVER = "ready", "live", "show", "over"
PATROL, PURSUE, RETREAT = "patrol", "pursue", "retreat"

# ---- times, in seconds ---------------------------------------------------
STEP = 0.24                    # between the player's steps
RELOAD = 0.6                   # between the player's pulses
FLY = 0.07                     # the player's pulse crosses one square
RIVAL_FLY = 0.12               # theirs is slower, so you can dodge
BURN = 1.2                     # staying on a hazard costs a shield each time
AWAY = 2.0                     # out of the game after losing all shields
SAFE = 1.5                     # nothing can tag a rover that just came back
PICKUP_EVERY = 14.0
PAUSE = 2.2                    # after your last shield is gone
SHIELDS = 3
TAG, KNOCKOUT = 1, 2           # points for a tag, and more for the last one


@dataclass(frozen=True)
class Level:
    """A difficulty. It changes the rivals, never what you can hear."""
    beat: float                # seconds between a rival's steps
    charge: float              # its warning before a pulse
    eager: float               # chance to charge when you are in its line
    rest: float                # after a pulse


LEVELS = {"easy": Level(0.95, 1.0, 0.4, 2.4),
          "standard": Level(0.7, 0.75, 0.6, 1.7),
          "challenging": Level(0.5, 0.55, 0.8, 1.1)}


@dataclass(frozen=True)
class Rules:
    level: str = "standard"
    rivals: int = 2
    seconds: float = 120.0
    goal: int = 0              # first to this many points; 0 for no goal
    walls: int = 6             # pairs of wall squares
    hazards: int = 2           # pairs of hazard squares
    pickups: bool = True
    # practice
    endless: bool = False
    still: bool = False        # rivals do not move
    tame: bool = False         # rivals never send pulses


@dataclass
class Rover:
    place: tuple[int, int]
    facing: tuple[int, int]
    shields: int = SHIELDS
    away: float = 0.0          # out of the game for this long
    safe: float = 0.0
    burn: float = 0.0          # until a hazard costs another shield

    @property
    def here(self) -> bool:
        return self.away <= 0


@dataclass
class Rival(Rover):
    mood: str = PATROL
    beats: int = 0             # steps left in this mood
    wait: float = 0.0          # until the next step
    charge: float = 0.0        # a pulse is coming when above 0
    rest: float = 0.0
    goal: tuple | None = None


@dataclass
class Pulse:
    place: tuple[int, int]
    way: tuple[int, int]
    owner: int                 # -1 for the player, or a rival's number
    wait: float = 0.0


@dataclass
class Tally:
    pulses: int = 0
    tags: int = 0
    knockouts: int = 0
    tagged: int = 0            # by rivals
    pickups: int = 0


def add(a: tuple, b: tuple) -> tuple[int, int]:
    return a[0] + b[0], a[1] + b[1]


def inside(place: tuple) -> bool:
    return 0 <= place[0] < SIZE and 0 <= place[1] < SIZE


def distance(a: tuple, b: tuple) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def line(a: tuple, b: tuple) -> list[tuple[int, int]]:
    """The squares that a straight line from a to b crosses in between."""
    count = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
    return [(int(a[0] + (b[0] - a[0]) * i / count + 0.5),
             int(a[1] + (b[1] - a[1]) * i / count + 0.5))
            for i in range(1, count)]


@dataclass
class Arena:
    """Walls and hazards. Turning the field around gives the same field, so
    neither end is better."""
    walls: set = field(default_factory=set)
    hazards: set = field(default_factory=set)

    @classmethod
    def make(cls, rules: Rules, dice: random.Random) -> "Arena":
        # The rows where rovers start stay free.
        free = [(x, y) for x in range(SIZE) for y in range(1, SIZE - 1)
                if (y, x) < (SIZE // 2, SIZE // 2)]
        while True:
            spots = dice.sample(free, rules.walls + rules.hazards)
            both = [(a, (SIZE - 1 - a[0], SIZE - 1 - a[1])) for a in spots]
            arena = cls({s for pair in both[:rules.walls] for s in pair},
                        {s for pair in both[rules.walls:] for s in pair})
            if arena.connected():
                return arena

    def connected(self) -> bool:
        """Can every free square be reached without touching a hazard?"""
        reached = self.reach(PLAYER_START, self.walls | self.hazards)
        return len(reached) == SIZE * SIZE - len(self.walls) \
            - len(self.hazards)

    @staticmethod
    def reach(start: tuple, blocked: set) -> dict:
        """Every square that can be reached, with the one before it."""
        before, queue = {start: None}, deque([start])
        while queue:
            place = queue.popleft()
            for way in WAYS:
                other = add(place, way)
                if inside(other) and other not in blocked \
                        and other not in before:
                    before[other] = place
                    queue.append(other)
        return before

    def sees(self, a: tuple, b: tuple) -> bool:
        """Is there no wall on the straight line between two squares?"""
        return (not any(spot in self.walls for spot in line(a, b))
                or not any(spot in self.walls for spot in line(b, a)))

    def clear_run(self, a: tuple, b: tuple) -> tuple | None:
        """The way a pulse must go from a to reach b, if it can."""
        if a == b or (a[0] != b[0] and a[1] != b[1]):
            return None
        if any(spot in self.walls for spot in line(a, b)):
            return None
        return ((b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1]))


class Game(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.level = rules, LEVELS[rules.level]
        self.dice = random.Random(seed)
        self.arena = Arena.make(rules, self.dice)
        self.player = Rover(PLAYER_START, NORTH)
        self.rivals = [
            Rival(place, SOUTH, wait=self.level.beat * (1 + i / 3))
            for i, place in enumerate(RIVAL_STARTS[:rules.rivals])]
        self.pulses: list[Pulse] = []
        self.pickup: tuple | None = None
        self.pickup_wait = PICKUP_EVERY / 2
        self.held: tuple | None = None
        self.tapped: tuple | None = None     # a tap that came too soon
        self.step_wait = self.reload = 0.0
        self.scores = [0, 0]                 # you, and all rivals
        self.tally = Tally()
        self.clock = rules.seconds
        self.state, self.timer = READY, 0.0
        self.why = ""

    # ---- what can be known -----------------------------------------------
    def visible(self, rival: Rival) -> bool:
        return rival.here and self.arena.sees(self.player.place, rival.place)

    def side_of(self, rival: Rival) -> int:
        """All that is told about a hidden rival: west, neither or east."""
        x, mine = rival.place[0], self.player.place[0]
        return (x > mine) - (x < mine)

    def lined_up(self, rival: Rival) -> bool:
        """Would a pulse sent now go toward this rival?"""
        return rival.here and self.arena.clear_run(
            self.player.place, rival.place) == self.player.facing

    @property
    def pickup_seen(self) -> bool:
        return self.pickup is not None and self.arena.sees(
            self.player.place, self.pickup)

    # ---- the player ------------------------------------------------------
    def begin(self) -> None:
        if self.state == READY:
            self.state = LIVE
            self.tell("start")

    def hold(self, way: tuple | None) -> None:
        self.held = way
        if way and self.state == LIVE:
            self.tapped = way
            self.move_player()

    def move_player(self) -> None:
        way = self.tapped or self.held
        if not way or not ran_out(self.step_wait):
            return
        self.tapped, self.step_wait = None, STEP
        rover = self.player
        rover.facing = way
        place = add(rover.place, way)
        if not inside(place) or place in self.arena.walls:
            self.tell("bump", "wall")
        elif any(r.here and r.place == place for r in self.rivals):
            self.tell("bump", "rival")
        else:
            rover.place = place
            rover.burn = 0.0
            self.tell("step", place)
            self.notice_hazards()

    def turn(self, clockwise: bool) -> None:
        """Turn on the spot."""
        if self.state != LIVE:
            return
        number = WAYS.index(self.player.facing) + (1 if clockwise else -1)
        self.player.facing = WAYS[number % 4]
        self.tell("turn", self.player.facing)

    def notice_hazards(self) -> None:
        """A warning when a hazard is on the next square, any way."""
        for way in WAYS:
            if add(self.player.place, way) in self.arena.hazards:
                self.tell("hazard near", way)

    def fire(self) -> None:
        if self.state != LIVE:
            return
        if not ran_out(self.reload):
            self.tell("not ready")
            return
        self.reload = RELOAD
        self.tally.pulses += 1
        self.tell("fire")
        self.pulses.append(Pulse(self.player.place, self.player.facing, -1))

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        """One step. The order settles ties: the player, the rivals, the
        pulses, hazards and pickups, then the goal and the clock."""
        if self.state == SHOW:
            self.timer -= TICK
            if ran_out(self.timer):
                self.come_back(self.player, [PLAYER_START, (1, 0), (7, 0)])
                self.state = LIVE
                self.tell("back")
            return
        if self.state != LIVE:
            return
        self.step_wait = max(0.0, self.step_wait - TICK)
        self.reload = max(0.0, self.reload - TICK)
        self.player.safe = max(0.0, self.player.safe - TICK)
        self.move_player()
        for number, rival in enumerate(self.rivals):
            self.move_rival(number, rival)
        self.move_pulses()
        if self.state == LIVE:
            self.squares()
        self.run_clock()

    def run_clock(self) -> None:
        if self.rules.endless:
            return
        goal = self.rules.goal
        if goal and max(self.scores) >= goal:
            self.end("goal")
            return
        if self.state != LIVE:
            return
        before = int(self.clock - 1e-6)
        self.clock = max(0.0, self.clock - TICK)
        left = int(self.clock - 1e-6)
        if ran_out(self.clock):
            self.end("time")
        elif left < before and before in (30, 10, 5, 4, 3, 2, 1):
            self.tell("time", before)

    def end(self, why: str) -> None:
        self.state, self.why = OVER, why
        self.held = self.tapped = None
        self.tell("game over")

    # ---- pulses and shields ----------------------------------------------
    def move_pulses(self) -> None:
        for pulse in list(self.pulses):
            pulse.wait -= TICK
            if not ran_out(pulse.wait):
                continue
            pulse.wait = FLY if pulse.owner < 0 else RIVAL_FLY
            pulse.place = add(pulse.place, pulse.way)
            if not inside(pulse.place) or pulse.place in self.arena.walls:
                self.pulses.remove(pulse)
                self.tell("wall hit", pulse.owner, pulse.place)
                continue
            self.tell("pulse", pulse.owner, pulse.place)
            if pulse.owner < 0:
                for number, rival in enumerate(self.rivals):
                    if rival.here and rival.place == pulse.place:
                        self.pulses.remove(pulse)
                        self.tag_rival(number, rival)
                        break
            elif pulse.place == self.player.place:
                self.pulses.remove(pulse)
                self.tag_player()
                if self.state != LIVE:
                    return

    def tag_rival(self, number: int, rival: Rival) -> None:
        if rival.safe > 0:
            self.tell("no effect", number)
            return
        rival.shields -= 1
        rival.charge = 0.0
        self.tally.tags += 1
        self.scores[0] += TAG
        if rival.shields:
            rival.mood, rival.beats = RETREAT, 3
            self.tell("tag", number, rival.shields)
            return
        self.scores[0] += KNOCKOUT
        self.tally.knockouts += 1
        rival.away = AWAY
        self.tell("knockout", number)

    def tag_player(self) -> None:
        if self.player.safe > 0:
            self.tell("no effect", -1)
            return
        self.tally.tagged += 1
        self.scores[1] += TAG
        self.lose_shield("tagged")

    def lose_shield(self, how: str) -> None:
        if self.rules.endless:
            self.tell(how, self.player.shields)
            return
        self.player.shields -= 1
        self.tell(how, self.player.shields)
        if self.player.shields <= 0:
            if how == "tagged":
                self.scores[1] += KNOCKOUT
            self.state, self.timer = SHOW, PAUSE
            self.held = self.tapped = None
            self.pulses = []
            for rival in self.rivals:
                rival.charge = 0.0
            self.tell("out")

    def come_back(self, rover: Rover, starts: list) -> None:
        """Return with full shields, as far from the others as can be."""
        others = [r.place for r in [self.player, *self.rivals]
                  if r is not rover and r.here]
        free = [spot for spot in starts if spot not in others]
        rover.place = max(free or [s for s in STARTS if s not in others],
                          key=lambda s: min(
                              [distance(s, other) for other in others],
                              default=0))
        rover.shields, rover.away, rover.safe = SHIELDS, 0.0, SAFE
        rover.burn = 0.0

    # ---- hazards and pickups ---------------------------------------------
    def squares(self) -> None:
        rover = self.player
        if rover.place in self.arena.hazards:
            rover.burn -= TICK
            if ran_out(rover.burn):
                rover.burn = BURN
                self.lose_shield("burned")
                if self.state != LIVE:
                    return
        if self.pickup == rover.place:
            self.pickup, self.pickup_wait = None, PICKUP_EVERY
            rover.shields = min(SHIELDS, rover.shields + 1)
            self.tally.pickups += 1
            self.tell("pickup", rover.shields)
        for rival in self.rivals:
            if rival.here and rival.place == self.pickup:
                self.pickup, self.pickup_wait = None, PICKUP_EVERY
                rival.shields = min(SHIELDS, rival.shields + 1)
                self.tell("pickup gone")
        if self.pickup or not self.rules.pickups:
            return
        self.pickup_wait -= TICK
        if ran_out(self.pickup_wait):
            taken = {self.player.place, *(r.place for r in self.rivals)}
            self.pickup = self.dice.choice([
                (x, y) for x in range(SIZE) for y in range(1, SIZE - 1)
                if (x, y) not in
                self.arena.walls | self.arena.hazards | taken])
            self.tell("pickup here")

    # ---- the rivals ------------------------------------------------------
    def move_rival(self, number: int, rival: Rival) -> None:
        if not rival.here:
            rival.away -= TICK
            if ran_out(rival.away):
                rival.wait = self.level.beat
                rival.mood, rival.beats = PATROL, 4
                self.come_back(rival, list(RIVAL_STARTS))
                self.tell("rival back", number)
            return
        rival.safe = max(0.0, rival.safe - TICK)
        rival.rest = max(0.0, rival.rest - TICK)
        if rival.charge > 0:
            rival.charge -= TICK
            if ran_out(rival.charge):
                rival.charge, rival.rest = 0.0, self.level.rest
                rival.wait = self.level.beat
                self.pulses.append(Pulse(rival.place, rival.facing, number))
                self.tell("rival fires", number)
            return
        rival.wait -= TICK
        if not ran_out(rival.wait):
            return
        rival.wait = self.level.beat
        if self.may_charge(rival):
            rival.facing = self.arena.clear_run(rival.place,
                                                self.player.place)
            rival.charge = self.level.charge
            self.tell("charge", number)
        elif not self.rules.still:
            self.choose_mood(rival)
            self.step_rival(number, rival)

    def may_charge(self, rival: Rival) -> bool:
        return (not self.rules.tame and ran_out(rival.rest)
                and self.player.safe <= 0
                and self.arena.clear_run(rival.place, self.player.place)
                is not None and self.dice.random() < self.level.eager)

    def choose_mood(self, rival: Rival) -> None:
        rival.beats -= 1
        if rival.beats > 0:
            return
        rival.beats, rival.goal = self.dice.randrange(4, 8), None
        if rival.shields == 1 and self.dice.random() < 0.6:
            rival.mood = RETREAT
        elif self.arena.sees(rival.place, self.player.place) \
                or self.dice.random() < 0.35:
            rival.mood = PURSUE
        else:
            rival.mood = PATROL

    def step_rival(self, number: int, rival: Rival) -> None:
        """One step along the shortest safe path to where it wants to be."""
        taken = {self.player.place, *(
            r.place for r in self.rivals if r is not rival and r.here)}
        blocked = self.arena.walls | self.arena.hazards | taken
        paths = Arena.reach(rival.place, blocked)
        goal = self.goal_of(rival, paths)
        if goal is None or goal == rival.place:
            return
        while paths[goal] != rival.place:
            goal = paths[goal]
        rival.facing = (goal[0] - rival.place[0], goal[1] - rival.place[1])
        rival.place = goal
        self.tell("rival moves", number)

    def goal_of(self, rival: Rival, paths: dict) -> tuple | None:
        you = self.player.place
        if rival.mood == PURSUE:         # a square with a clear line to you
            lines = [spot for spot in paths
                     if self.arena.clear_run(spot, you)
                     and distance(spot, you) >= 2]
            if lines:
                return min(lines, key=lambda s: (
                    distance(s, rival.place), distance(s, you), s))
        if rival.mood == RETREAT:
            if self.pickup in paths:
                return self.pickup
            return max(paths, key=lambda s: (
                not self.arena.sees(s, you), distance(s, you)
                - distance(s, rival.place), s))
        if rival.goal not in paths or rival.goal == rival.place:
            rival.goal = self.dice.choice(sorted(paths))
        return rival.goal

    # ---- looking around --------------------------------------------------
    def look(self, way: tuple) -> tuple[str, int]:
        """The first wall, edge or hazard one way, and steps to it."""
        place, count = self.player.place, 0
        while True:
            place, count = add(place, way), count + 1
            if not inside(place):
                return "edge", count
            if place in self.arena.walls:
                return "wall", count
            if place in self.arena.hazards:
                return "hazard", count

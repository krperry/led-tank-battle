"""Draws the training field, its lights and its numbers."""
import pygame

import classic
from game import EAST, NORTH, SIZE, SOUTH, WEST, add
from panel import BLACK, OFF, RED, WHITE, YELLOW, Panel

BLUE, GREEN, PURPLE = (90, 170, 255), (80, 230, 140), (230, 130, 255)
ORANGE = (255, 140, 40)
RIVALS = (("frame", BLUE), ("ring", GREEN), ("open diamond", PURPLE))
STEP = 60
X0, Y0 = 330, 655                            # the bottom left square
FACING = {NORTH: "up", SOUTH: "down", WEST: "left", EAST: "right"}


def spot(place: tuple) -> tuple[int, int]:
    return X0 + place[0] * STEP, Y0 - place[1] * STEP


class Field(Panel):
    CASE = (66, 72, 40)
    TRIM = (190, 200, 130)

    def draw(self, surface, game) -> None:
        """Rivals are drawn only when no wall hides them."""
        self.numbers(surface, game)
        for x in range(SIZE):
            for y in range(SIZE):
                self.square(surface, game, (x, y))
        self.sight(surface, game)
        if game.pickup and game.pickup_seen:
            x, y = spot(game.pickup)
            pygame.draw.rect(surface, self.lit(YELLOW), (x - 5, y - 17, 10,
                                                         34))
            pygame.draw.rect(surface, self.lit(YELLOW), (x - 17, y - 5, 34,
                                                         10))
        for number, rival in enumerate(game.rivals):
            if game.visible(rival):
                self.rival(surface, number, rival)
        for pulse in game.pulses:
            if game.arena.sees(game.player.place, pulse.place):
                self.light(surface, spot(pulse.place), "dot",
                           YELLOW if pulse.owner < 0 else ORANGE, 9)
        if game.player.shields > 0:
            shape = FACING[game.player.facing]
            self.light(surface, spot(game.player.place), shape, RED, 20)
            if game.player.safe > 0:
                pygame.draw.circle(surface, WHITE, spot(game.player.place),
                                   28, 2)
        self.radar(surface, game)
        self.shields(surface, game)

    def numbers(self, surface, game) -> None:
        if game.rules.endless:
            self.text(surface, "PRACTICE", (600, 72), 46)
            return
        left = int(game.clock + 0.99)
        self.window(surface, (300, 24), "YOU", f"{game.scores[0]:2d}", 28)
        self.window(surface, (600, 24), "TIME",
                    f"{left // 60}:{left % 60:02d}", 28)
        self.window(surface, (900, 24), "RIVALS", f"{game.scores[1]:2d}",
                    28)

    def square(self, surface, game, place) -> None:
        x, y = spot(place)
        if place in game.arena.walls:
            box = pygame.Rect(0, 0, STEP - 8, STEP - 8)
            box.center = x, y
            pygame.draw.rect(surface, BLACK if self.contrast
                             else (120, 126, 100), box, border_radius=6)
            pygame.draw.rect(surface, WHITE, box, 3, border_radius=6)
        elif place in game.arena.hazards:
            self.light(surface, (x, y), "bars", ORANGE, 16)
        else:
            self.light(surface, (x, y), "off")

    def sight(self, surface, game) -> None:
        """Small lights along the way you face, to the first wall."""
        place = add(game.player.place, game.player.facing)
        locked = any(game.lined_up(rival) for rival in game.rivals)
        while 0 <= place[0] < SIZE and 0 <= place[1] < SIZE \
                and place not in game.arena.walls:
            x, y = spot(place)
            pygame.draw.circle(surface, YELLOW if locked else (150, 60, 60),
                               (x, y), 7 if locked else 4)
            place = add(place, game.player.facing)

    def rival(self, surface, number, rival) -> None:
        shape, color = RIVALS[number]
        x, y = spot(rival.place)
        self.light(surface, (x, y), shape, color, 20)
        dx, dy = rival.facing
        pygame.draw.line(surface, self.lit(color), (x + dx * 14, y - dy * 14),
                         (x + dx * 28, y - dy * 28), 6)
        if rival.charge > 0:
            self.text(surface, "!", (x, y), 38, YELLOW)
        elif rival.safe > 0:
            pygame.draw.circle(surface, WHITE, (x, y), 28, 2)
        else:
            self.text(surface, str(rival.shields), (x, y), 18)

    def radar(self, surface, game) -> None:
        """For each hidden rival only its side: left, middle or right."""
        self.text(surface, "HIDDEN RIVALS", (1010, 200), 20)
        for number, rival in enumerate(game.rivals):
            y = 250 + number * 56
            shape, color = RIVALS[number]
            for side in (-1, 0, 1):
                lit = (rival.here and not game.visible(rival)
                       and game.side_of(rival) == side)
                self.light(surface, (1010 + side * 60, y),
                           shape if lit else "off", color, 16)

    def shields(self, surface, game) -> None:
        self.text(surface, "SHIELDS", (165, 200), 20)
        for i in range(3):
            pygame.draw.rect(surface, self.lit(RED)
                             if i < game.player.shields else OFF,
                             (115 + i * 36, 220, 28, 28))
        self.text(surface, "READY" if game.reload <= 0 else "RELOADING",
                  (165, 300), 20, YELLOW if game.reload <= 0 else WHITE)

    # ---- the original game -----------------------------------------------
    def original(self, surface, game) -> None:
        """Five columns by four rows, and two digits."""
        def place(where):
            return 600 + (where[0] - 2) * 130, 590 - where[1] * 120

        self.window(surface, (600, 24), "", f"{game.digits:2d}", 28)
        pygame.draw.rect(surface, WHITE, (270, 165, 660, 485), 3)
        for row in range(classic.ROWS):
            for column in range(classic.COLUMNS):
                self.light(surface, place((column, row)), "off")
        if game.ticks // 25 % 2 == 0 or game.state == classic.OVER:
            self.light(surface, place(game.target), "diamond", YELLOW, 24)
        self.light(surface, place(game.tank), "dot", RED, 26)
        for y, name, value in ((300, "TARGETS", game.score),
                               (420, "MINES HIT", game.blown_up)):
            self.text(surface, name, (1040, y), 20)
            self.text(surface, str(value), (1040, y + 36), 34)


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (66, 72, 40), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (100, 100, 824, 824), border_radius=80)
    pygame.draw.polygon(big, RED, ((512, 480), (720, 860), (304, 860)))
    pygame.draw.rect(big, YELLOW, (482, 330, 60, 120))
    pygame.draw.rect(big, BLUE, (400, 140, 224, 160), 44)

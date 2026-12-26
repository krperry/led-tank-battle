"""The sounds of LED Tank Battle, all made from arithmetic.

North is high or rising, south is low or falling, everywhere in the game.
"""
import numpy as np

from waves import (RATE, bell, fall_off, join, mix, noise, pulse, silence,
                   slide, soft)

ROW_NOTES = tuple(147 * 2 ** (row / 6) for row in range(9))


# ---- your rover ----------------------------------------------------------
def step(row: int) -> np.ndarray:
    """Two motor pips, higher farther north."""
    part = pulse(ROW_NOTES[row], 0.03, 0.5, 0.5)
    return join(part, silence(0.015), part)


def heading(north: int) -> np.ndarray:
    """The way you face: rising north, falling south, level east or west."""
    if north:
        return slide(*((300, 600) if north > 0 else (300, 150)), 0.12, 0.6)
    return soft(300, 0.12, 0.6)


def bump() -> np.ndarray:
    return mix(soft(80, 0.1, 0.7), noise(0.05, 0.3, 0.005, 20))


def bump_rival() -> np.ndarray:
    return mix(pulse(110, 0.12, 0.5, 0.4), noise(0.08, 0.5, 0.005, 5))


def not_ready() -> np.ndarray:
    return soft(140, 0.04, 0.4)


# ---- rivals --------------------------------------------------------------
def rival(number: int, north: int, lined_up: bool) -> np.ndarray:
    """A rival you can see. north is how many rows above you it is.

    A bell in it means that a pulse sent now would go toward it.
    """
    if number == 0:                              # a low hum
        note = 165 * 2 ** (north / 8)
        wave = mix(pulse(note, 0.1, 0.45, 0.5),
                   pulse(note * 1.015, 0.1, 0.35, 0.5))
    elif number == 1:                            # a double beep
        part = pulse(392 * 2 ** (north / 8), 0.035, 0.45, 0.2)
        wave = join(part, silence(0.02), part)
    else:                                        # a high warble
        t = np.arange(int(RATE * 0.1)) / RATE
        wave = soft(830 * 2 ** (north / 8), 0.1, 0.45) * (
            0.6 + 0.4 * np.sin(2 * np.pi * 45 * t))
    if lined_up:
        wave = mix(wave, bell(2100, 0.12, 0.7))
    return wave


def hidden(number: int) -> np.ndarray:
    """A rival behind a wall: dull, and only its side is told."""
    return mix(soft((98, 123, 156)[number], 0.12, 0.6, 0.04),
               noise(0.12, 0.15, 0.04, 60))


def charge(number: int) -> np.ndarray:
    """A rival is about to send a pulse at you. Get out of its line!"""
    top = (1000, 1300, 1700)[number]
    part = slide(top / 2, top, 0.07, 0.6)
    return join(part, silence(0.02), part, silence(0.02), part)


def rival_back() -> np.ndarray:
    return slide(150, 450, 0.25, 0.4, 0.03)


# ---- pulses --------------------------------------------------------------
def fire() -> np.ndarray:
    return slide(1800, 900, 0.06, 0.5)


def flying(squares: int) -> np.ndarray:
    """Your pulse, one square farther each time."""
    return soft(1500 * 2 ** (-squares / 8), 0.04, 0.4)


def incoming(squares: int) -> np.ndarray:
    """A rival's pulse. It is higher as it gets nearer to you."""
    return pulse(1100 * 2 ** (-squares / 6), 0.06, 0.6, 0.5)


def wall_hit() -> np.ndarray:
    """A pulse ends at a wall."""
    return fall_off(noise(0.1, 0.45, 0.002, 30))


def tag() -> np.ndarray:
    """You tagged a rival."""
    return join(bell(784, 0.1, 0.8), bell(1175, 0.2, 0.8))


def knockout() -> np.ndarray:
    """A rival lost its last shield."""
    return join(bell(784, 0.09, 0.8), bell(988, 0.09, 0.8),
                bell(1175, 0.09, 0.8), bell(1568, 0.3, 0.8))


def no_effect() -> np.ndarray:
    return join(bell(300, 0.05, 0.5), bell(300, 0.08, 0.5))


def tagged() -> np.ndarray:
    """You were tagged."""
    return mix(slide(500, 120, 0.3, 0.7), fall_off(noise(0.2, 0.5, 0.003,
                                                         8)))


def out() -> np.ndarray:
    """Your last shield is gone."""
    return join(pulse(330, 0.14, 0.5, 0.3), pulse(247, 0.14, 0.5, 0.3),
                pulse(165, 0.35, 0.5, 0.3))


# ---- hazards and pickups -------------------------------------------------
def hazard_near(north: int) -> np.ndarray:
    """A hazard is on the next square. A crackle, higher to the north."""
    t = np.arange(int(RATE * 0.12)) / RATE
    return pulse(420 * 2 ** (north / 2), 0.12, 0.5, 0.1) * (
        np.sin(2 * np.pi * 33 * t) > 0)


def burned() -> np.ndarray:
    """You are on a hazard and lost a shield."""
    t = np.arange(int(RATE * 0.35)) / RATE
    return noise(0.35, 0.6, 0.01, 3) * (np.sin(2 * np.pi * 33 * t) > 0)


def pickup(north: int) -> np.ndarray:
    """A shield to pick up. Higher to the north."""
    note = 1047 * 2 ** (north / 8)
    return join(bell(note, 0.07, 0.5), bell(note * 1.5, 0.12, 0.5))


def pickup_taken() -> np.ndarray:
    return join(*(bell(note, 0.07, 0.7) for note in (1047, 1319, 1568,
                                                     2093)))


def pickup_gone() -> np.ndarray:
    """A rival took it."""
    return join(bell(1568, 0.07, 0.4), bell(1047, 0.12, 0.4))


# ---- the round -----------------------------------------------------------
def time_left() -> np.ndarray:
    return pulse(2100, 0.025, 0.5, 0.1)


def start() -> np.ndarray:
    return join(*(part for note in (262, 262, 523)
                  for part in (pulse(note, 0.1, 0.5, 0.3), silence(0.06))))


def over() -> np.ndarray:
    return join(pulse(262, 0.2, 0.5, 0.3), silence(0.05),
                pulse(262, 0.2, 0.5, 0.3), silence(0.05),
                pulse(196, 0.7, 0.55, 0.4, 0.03))


# ---- the original game ---------------------------------------------------
FOUR_ROWS = (220, 330, 494, 740)         # from the bottom to the top


def tank_step(row: int) -> np.ndarray:
    return mix(soft(FOUR_ROWS[row], 0.08, 0.6), noise(0.05, 0.25, 0.005, 12))


def enemy_tank(row: int) -> np.ndarray:
    part = pulse(FOUR_ROWS[row], 0.05, 0.45, 0.2)
    return join(part, silence(0.04), part)


def in_range() -> np.ndarray:
    return join(bell(1568, 0.05, 0.8), bell(2093, 0.09, 0.8))


def back_home(row: int) -> np.ndarray:
    return join(silence(0.4), tank_step(row), silence(0.05), tank_step(row))


def no_way() -> np.ndarray:
    return join(soft(75, 0.05, 0.8), silence(0.02), soft(75, 0.05, 0.8))


# These stand for the sounds of 1978. The manual tells what they were like.
def clock_tick() -> np.ndarray:
    return pulse(1900, 0.007, 0.35, 0.5)


def mine_near() -> np.ndarray:
    """The warning buzzer."""
    return pulse(140, 0.3, 0.45, 0.5)


def mine_blows() -> np.ndarray:
    """A sharp buzz."""
    turn = [pulse(note, 0.012, 0.5, 0.5) for note in (1900, 640)]
    return join(*(turn * 16))


def enemy_warns() -> np.ndarray:
    return pulse(1000, 0.1, 0.45, 0.5)


def enemy_shot() -> np.ndarray:
    """A sharp, high beep."""
    return pulse(2600, 0.35, 0.4, 0.5)


def shot_misses() -> np.ndarray:
    return pulse(400, 0.09, 0.4, 0.5)


def target_tune() -> np.ndarray:
    return join(*(pulse(note, 0.1, 0.4, 0.5)
                  for note in (1047, 1319, 1568, 2093, 1568, 2093)))


def final_tune() -> np.ndarray:
    return join(*(pulse(note, 0.16, 0.4, 0.5)
                  for note in (1568, 1319, 1047, 1319, 1047, 784)))


# ---- the opening announcement --------------------------------------------
def intro_start() -> np.ndarray:
    """A rover starts up and drives closer."""
    motor = [wave * (0.3 + i * 0.07) for i in range(10)
             for wave in (step(i // 3), silence(0.17))]
    return join(slide(60, 200, 0.7, 0.5, 0.05), silence(0.15), *motor)


def intro_end() -> np.ndarray:
    """A rival appears, lines up, and is tagged."""
    return join(silence(0.2), rival(0, 2, False), silence(0.3),
                rival(0, 1, False), silence(0.25), rival(0, 0, True),
                silence(0.15), fire(), *(flying(i) for i in range(1, 6)),
                tag(), silence(0.15), start(), silence(0.2))

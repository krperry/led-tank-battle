"""The rules of LED Tank Battle, with no window, sound or real clock."""
import random

import pytest
from helpers import ROOT                                       # noqa: F401

from engine import TICK
from game import (AWAY, BURN, EAST, FLY, LEVELS, LIVE, NORTH, OVER,
                  PLAYER_START, PURSUE, READY, RELOAD, RETREAT, RIVAL_FLY,
                  SAFE, SHIELDS, SHOW, SIZE, SOUTH, STARTS, STEP, WAYS, WEST,
                  Arena, Game, Pulse, Rules, add, distance, inside)


def field(**rules):
    """A round that has started, on an empty field, with quiet rivals."""
    game = Game(Rules(**{"walls": 0, "hazards": 0, "pickups": False,
                         "still": True, "tame": True, "rivals": 1, **rules}),
                7)
    game.begin()
    game.take_events()
    return game


def kinds(game):
    return [event[0] for event in game.take_events()]


# ---- the field -----------------------------------------------------------
def test_every_field_is_fair_and_open():
    for seed in range(60):
        game = Game(Rules("challenging", 3, walls=9, hazards=3), seed)
        arena = game.arena
        assert len(arena.walls) == 18 and len(arena.hazards) == 6
        assert not arena.walls & arena.hazards
        for squares in (arena.walls, arena.hazards):
            assert {(8 - x, 8 - y) for x, y in squares} == squares
        assert not (arena.walls | arena.hazards) & set(STARTS)
        assert arena.connected()


def test_sight_is_blocked_by_walls_and_works_both_ways():
    arena = Arena({(4, 4)})
    assert not arena.sees((4, 2), (4, 6)) and arena.sees((4, 2), (5, 6))
    assert arena.sees((4, 3), (4, 5)) is False
    dice = random.Random(2)
    arena = Game(Rules(), 3).arena
    for _ in range(500):
        a, b = ((dice.randrange(9), dice.randrange(9)) for _ in range(2))
        assert arena.sees(a, b) == arena.sees(b, a)


def test_a_clear_run_needs_a_straight_open_line():
    arena = Arena({(4, 4)})
    assert arena.clear_run((4, 0), (4, 3)) == NORTH
    assert arena.clear_run((4, 0), (4, 6)) is None
    assert arena.clear_run((6, 2), (1, 2)) == WEST
    assert arena.clear_run((6, 2), (5, 3)) is None
    assert arena.clear_run((6, 2), (6, 2)) is None


# ---- driving -------------------------------------------------------------
def test_driving_changes_facing_and_has_a_cooldown():
    game = field()
    game.hold(EAST)
    game.hold(EAST)
    game.hold(None)
    assert game.player.place == (5, 0) and game.player.facing == EAST
    game.update(STEP + TICK)             # the second tap was kept
    assert game.player.place == (6, 0)
    game.update(1)
    assert game.player.place == (6, 0)


def test_turning_does_not_move():
    game = field()
    seen = []
    for _ in range(4):
        game.turn(True)
        seen.append(game.player.facing)
    assert seen == [EAST, SOUTH, WEST, NORTH]
    game.turn(False)
    assert game.player.facing == WEST
    assert game.player.place == PLAYER_START


@pytest.mark.parametrize("way", WAYS)
def test_edges_walls_and_rivals_stop_the_rover(way):
    game = field()
    game.hold(way)
    game.update(4)
    assert inside(game.player.place) and "bump" in kinds(game)
    game = field()
    game.player.place = (4, 4)
    game.arena.walls = {add((4, 4), way)}
    game.hold(way)
    assert game.player.place == (4, 4)
    assert game.events == [("bump", "wall")]
    game = field()
    game.player.place = (4, 4)
    game.rivals[0].place = add((4, 4), way)
    game.hold(way)
    assert game.player.place == (4, 4)
    assert game.events == [("bump", "rival")]


def test_nothing_happens_before_the_start():
    game = Game(Rules(), 1)
    game.hold(NORTH)
    game.fire()
    game.turn(True)
    game.update(5)
    assert game.state == READY and game.player.place == PLAYER_START
    assert game.clock == 120 and not game.pulses and not game.events


# ---- pulses --------------------------------------------------------------
def test_a_pulse_flies_square_by_square_and_tags():
    game = field()
    game.rivals[0].place = (4, 3)
    game.fire()
    game.update(TICK)
    assert game.pulses[0].place == (4, 1)
    game.update(FLY * 2)
    assert game.rivals[0].shields == SHIELDS - 1
    assert game.scores == [1, 0] and not game.pulses
    assert [e for e in game.events if e[0] == "tag"] == [("tag", 0, 2)]


def test_walls_stop_pulses():
    game = field()
    game.rivals[0].place, game.arena.walls = (4, 5), {(4, 3)}
    game.fire()
    game.update(1)
    assert game.scores == [0, 0]
    assert ("wall hit", -1, (4, 3)) in game.events


def test_the_next_pulse_must_load():
    game = field()
    game.fire()
    game.fire()
    assert len(game.pulses) == 1 and "not ready" in kinds(game)
    game.update(RELOAD + TICK)
    game.fire()
    assert game.tally.pulses == 2


def test_the_last_shield_gives_more_points_and_a_rest():
    game = field()
    rival = game.rivals[0]
    rival.place, rival.shields = (4, 2), 1
    game.fire()
    game.update(0.2)
    assert game.scores == [3, 0] and not rival.here
    assert not game.visible(rival) and not game.lined_up(rival)
    game.update(AWAY + TICK)
    assert rival.here and rival.shields == SHIELDS and rival.safe > 0
    assert rival.place in STARTS and rival.place[1] == SIZE - 1


def test_a_rover_that_just_came_back_is_safe():
    game = field()
    game.rivals[0].place, game.rivals[0].safe = (4, 2), SAFE
    game.fire()
    game.update(0.2)
    assert game.scores == [0, 0] and "no effect" in kinds(game)


def test_lined_up_only_when_facing_with_nothing_between():
    game = field()
    rival = game.rivals[0]
    rival.place = (4, 6)
    assert game.lined_up(rival)
    game.turn(True)
    assert not game.lined_up(rival)
    game.turn(False)
    game.arena.walls = {(4, 3)}
    assert not game.lined_up(rival) and not game.visible(rival)


# ---- rivals --------------------------------------------------------------
def aimed(**rules):
    """A rival that is just starting to charge at the player."""
    game = field(tame=False, **rules)
    rival = game.rivals[0]
    rival.place, rival.wait = (4, 5), TICK
    game.dice.random = lambda: 0.0
    game.update(TICK)
    return game, rival


def test_a_rival_warns_before_its_pulse():
    game, rival = aimed()
    assert kinds(game) == ["charge"] and rival.facing == SOUTH
    game.update(LEVELS["standard"].charge - 2 * TICK)
    assert not game.pulses
    game.update(3 * TICK)
    assert "rival fires" in kinds(game)
    game.update(RIVAL_FLY * 5)
    assert game.player.shields == 2 and game.scores == [0, 1]


def test_stepping_out_of_the_line_dodges_the_pulse():
    game, _ = aimed()
    game.hold(EAST)
    game.hold(None)
    game.update(1.6)
    assert game.player.shields == SHIELDS and game.scores == [0, 0]


def test_a_tag_stops_a_charge_and_makes_the_rival_retreat():
    game, rival = aimed()
    game.fire()
    game.update(0.5)
    assert rival.charge == 0 and rival.mood == RETREAT
    game.update(0.8)
    assert game.player.shields == SHIELDS


def test_rivals_go_after_you_or_away_from_you():
    for mood, closer in ((PURSUE, True), (RETREAT, False)):
        game = field(still=False)
        rival, game.player.place = game.rivals[0], (4, 4)
        rival.place, rival.mood, rival.beats = (6, 6), mood, 99
        before = distance(rival.place, (4, 4))
        game.update(4)
        after = distance(rival.place, (4, 4))
        assert (after < before) == closer
        if mood == PURSUE:
            assert 4 in rival.place      # in line with the player


def test_rivals_stay_on_the_field_and_off_hazards():
    game = Game(Rules("challenging", 3), 5)
    game.begin()
    for _ in range(6000):
        game.update(TICK)
        places = [r.place for r in game.rivals if r.here]
        assert len(set(places)) == len(places)
        for place in places:
            assert inside(place) and place not in game.arena.walls
            assert place not in game.arena.hazards


def test_harder_rivals_warn_for_less_time():
    levels = [LEVELS[n] for n in ("easy", "standard", "challenging")]
    for name in ("beat", "charge", "rest"):
        values = [getattr(level, name) for level in levels]
        assert values == sorted(values, reverse=True)


# ---- shields, hazards and pickups ----------------------------------------
def test_losing_all_shields_brings_a_pause_and_a_new_start():
    game = field()
    game.player.shields = 1
    game.pulses = [Pulse((4, 1), SOUTH, 0)]
    game.update(TICK)
    assert game.state == SHOW and game.scores == [0, 3]
    game.update(3)
    assert game.state == LIVE and game.player.shields == SHIELDS
    assert game.player.place in STARTS and game.player.place[1] == 0
    assert game.player.safe > 0 or game.clock < 120


def test_hazards_are_told_in_advance_and_burn():
    game = field()
    game.arena.hazards = {(4, 2)}
    game.hold(NORTH)
    assert ("hazard near", NORTH) in game.events
    game.update(STEP + TICK)
    game.hold(None)
    assert game.player.place == (4, 2) and game.player.shields == 2
    game.update(BURN + TICK)
    assert game.player.shields == 1
    game.hold(NORTH)
    game.hold(None)
    game.update(BURN * 2)
    assert game.player.shields == 1


def test_a_pickup_gives_a_shield_but_never_more_than_three():
    for before, after in ((1, 2), (3, 3)):
        game = field()
        game.player.shields, game.pickup = before, game.player.place
        game.update(TICK)
        assert game.player.shields == after and game.pickup is None


def test_pickups_appear_on_free_squares():
    game = Game(Rules(tame=True), 3)
    game.begin()
    game.update(8)
    assert game.pickup and game.pickup not in (
        game.arena.walls | game.arena.hazards)


# ---- the round -----------------------------------------------------------
def test_the_clock_ends_the_round_with_warnings():
    game = field(seconds=12)
    game.update(12.1)
    assert [e[1] for e in game.events if e[0] == "time"] == [
        10, 5, 4, 3, 2, 1]
    assert game.state == OVER and game.why == "time"


def test_a_goal_ends_the_round_at_once():
    game = field(goal=5)
    game.scores, game.rivals[0].place = [4, 0], (4, 2)
    game.fire()
    game.update(0.2)
    assert game.state == OVER and game.why == "goal"
    game = field(goal=5)
    game.scores, game.player.shields = [0, 4], 1
    game.pulses = [Pulse((4, 1), SOUTH, 0)]
    game.update(0.1)
    assert game.state == OVER and game.scores[1] == 7


def test_practice_never_ends_and_never_hurts():
    game = field(endless=True)
    game.pulses = [Pulse((4, 1), SOUTH, 0)]
    game.update(300)
    assert game.state == LIVE and game.player.shields == SHIELDS


def test_the_map_names_the_first_thing_each_way():
    game = field()
    game.player.place = (4, 4)
    game.arena.walls, game.arena.hazards = {(4, 6)}, {(1, 4)}
    assert game.look(NORTH) == ("wall", 2)
    assert game.look(WEST) == ("hazard", 3)
    assert game.look(EAST) == ("edge", 5)


def test_the_same_presses_give_the_same_game_at_any_frame_rate():
    def play(seed, step):
        game, log, dice = Game(Rules(), seed), [], random.Random(seed)
        game.begin()
        for _ in range(200):
            act = dice.randrange(6)
            if act < 4:
                game.hold(WAYS[act])
                game.hold(None)
            elif act == 4:
                game.fire()
            else:
                game.turn(True)
            for _ in range(round(0.3 / step)):
                game.update(step)
            log += game.take_events()
        return log, game.scores, game.player.place, game.clock
    assert play(4, 0.01) == play(4, 0.05) == play(4, 0.002)
    assert play(4, 0.01) != play(5, 0.01)

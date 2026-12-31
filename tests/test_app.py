"""Keys, sounds and words of LED Tank Battle."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import main
from game import (EAST, LIVE, NORTH, OVER, READY, SOUTH, WEST, Pulse, Rules)

QUIET = {"walls": 0, "hazards": 0, "pickups": False, "still": True,
         "tame": True, "rivals": 1}


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start(Rules(**QUIET), seed=1)
    return app


def press(app, *keys):
    for key in keys:
        app.key(key)
        app.key_up(key)


def test_a_round_by_keyboard(app):
    assert "Press Space to start" in app.spoken[-1]
    press(app, pygame.K_UP)
    assert app.game.state == READY and heard(app, "not_now")
    press(app, pygame.K_SPACE)
    assert app.game.state == LIVE and not app.game.pulses
    press(app, pygame.K_RIGHT)
    assert app.game.player.place == (5, 0) and heard(app, "step")
    press(app, pygame.K_z)
    assert app.game.player.facing == NORTH
    assert heard(app, "heading") == [("heading", "heading", 1)]
    app.game.rivals[0].place = (5, 3)
    press(app, pygame.K_SPACE)
    run_for(app, 0.4)
    assert heard(app, "fire") and heard(app, "flying") and heard(app, "tag")
    assert "You tagged rival 1. 2 shields left." == app.message


def test_stopping_lets_go_of_the_keys(app):
    press(app, pygame.K_SPACE)
    app.key(pygame.K_UP)
    app.handle(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert app.page == "Game menu" and app.game.held is None
    before = app.game.player.place
    app.key(pygame.K_ESCAPE)
    run_for(app, 2)
    assert app.game.player.place == before


def test_asking_never_changes_the_game(app):
    app.start(Rules(**{**QUIET, "rivals": 3}), seed=1)
    press(app, pygame.K_SPACE)
    g = app.game
    g.player.place, g.player.shields = (4, 4), 2
    g.arena.walls, g.arena.hazards = {(2, 4)}, {(4, 2)}
    for rival, place in zip(g.rivals, ((4, 7), (0, 4), (6, 5))):
        rival.place = place
    g.scores, g.clock, g.pickup = [4, 2], 61, (5, 5)
    for key, words in (
            (pygame.K_s, "You 4, rivals 2. 1 minute 1 second left."),
            (pygame.K_e, "2 of 3 shields."),
            (pygame.K_h, "2 of 3 shields."), (pygame.K_g, "Facing north."),
            (pygame.K_w, "Column 5 from the west, row 5 from the south."),
            (pygame.K_l, "Column 5 from the west, row 5 from the south."),
            (pygame.K_d, "Rival 1: 3 north, 3 shields, lined up. Rival 2: "
                         "hidden, to the west. Rival 3: 1 north, 2 east, 3 "
                         "shields."),
            (pygame.K_f, "North: edge in 5. East: edge in 5. South: hazard "
                         "in 2. West: wall in 2. Shield: 1 north, 1 east."),
            (pygame.K_m, "North: edge in 5. East: edge in 5. South: hazard "
                         "in 2. West: wall in 2. Shield: 1 north, 1 east."),
            (pygame.K_k, "0 pulses sent")):
        before = (g.state, g.player.place, g.player.facing, g.clock, g.ticks)
        app.key(key)
        assert app.spoken[-1].startswith(words)
        assert (g.state, g.player.place, g.player.facing, g.clock,
                g.ticks) == before


# ---- sound tells what the picture tells ----------------------------------
def test_a_rival_in_sight_is_heard_where_it_is(app):
    press(app, pygame.K_SPACE)
    app.game.rivals[0].place = (6, 5)
    run_for(app, 2)
    assert {r[2:] for r in heard(app, "rival")} == {(0, 5, False)}
    app.game.rivals[0].place = (4, 5)
    app.played.clear()
    run_for(app, 2)
    assert {r[2:] for r in heard(app, "rival")} == {(0, 5, True)}


def test_a_nearer_rival_is_heard_more_often(app):
    press(app, pygame.K_SPACE)
    counts = []
    for place in ((8, 8), (5, 1)):
        app.game.rivals[0].place = place
        app.played.clear()
        run_for(app, 5)
        counts.append(len(heard(app, "rival")))
    assert counts[1] > 2 * counts[0]


def test_a_hidden_rival_gives_only_its_side(app):
    """Where it is behind the wall changes nothing to see, hear or read."""
    press(app, pygame.K_SPACE)
    app.game.arena.walls = {(x, 3) for x in range(9)}
    app.game.pickup = (4, 6)
    seen = set()
    for place in ((6, 5), (7, 8), (5, 6)):
        app.game.rivals[0].place = place
        app.radar, app.radar_gap = [0.0] * 3, 0.0
        app.played.clear()
        run_for(app, 0.5)
        app.drawn = None
        app.draw()
        app.key(pygame.K_m)
        text = app.spoken[-1]
        seen.add((tuple(app.played), app.rivals_text(), text,
                  pygame.image.tobytes(app.screen.subsurface(
                      (0, 130, 1200, 570)), "RGB")))
    assert len(seen) == 1
    assert "hidden, to the east" in app.rivals_text()
    assert "Shield" not in text


def test_a_pulse_behind_a_wall_is_neither_seen_nor_heard(app):
    press(app, pygame.K_SPACE)
    app.game.arena.walls = {(x, 3) for x in range(9)}
    app.game.pulses = [Pulse((0, 6), EAST, 0)]
    app.drawn = None
    run_for(app, 0.4)
    assert app.game.pulses and not heard(app, "incoming")
    assert app.board_view()[6] == ()


def test_the_warning_and_the_pulse_are_heard(app):
    press(app, pygame.K_SPACE)
    rival = app.game.rivals[0]
    rival.place, rival.facing, rival.charge = (4, 4), SOUTH, 0.02
    app.on_charge(0)
    run_for(app, 0.8)
    assert heard(app, "charge") == [("danger", "charge", 0)]
    assert [n[2] for n in heard(app, "incoming")] == [3, 2, 1, 0]
    assert heard(app, "tagged") and "You were tagged" in app.message


def test_hazards_on_two_sides_are_both_heard(app):
    press(app, pygame.K_SPACE)
    app.game.arena.hazards = {(4, 2), (5, 1)}
    press(app, pygame.K_UP)
    run_for(app, 0.3)
    assert [h[2] for h in heard(app, "hazard_near")] == [1, 0]


def test_places_and_sides_differ_in_mono(app):
    app.chosen["Speakers"] = "mono"
    for number in range(3):
        made = {pygame.sndarray.array(app.sound(
            "rival", number, north, line, side=east, reach=8)).tobytes()
            for north in range(-8, 9) for east in (-8, -4, -1, 0, 1, 4, 8)
            for line in (False, True)}
        assert len(made) == 17 * 7 * 2
    sides = {pygame.sndarray.array(app.sound(
        "hazard_near", way[1], side=way[0], reach=1)).tobytes()
        for way in (NORTH, EAST, SOUTH, WEST)}
    assert len(sides) == 4


def play_by_ear(app, seconds):
    """Hunt and dodge with nothing but the sounds."""
    notes = []
    really_play = app.play

    def listen(group, name, *details, **how):
        notes.append((name, details, how.get("side", 0)))
        really_play(group, name, *details, **how)
    app.play = listen
    dice, wait, bumped = random.Random(1), 0, 0
    way = pygame.K_UP
    press(app, pygame.K_SPACE)
    for _ in range(round(seconds * 100)):
        app.update(0.01)
        wait -= 1
        new, notes[:] = list(notes), []
        for name, details, side in new:
            if name == "charge":
                press(app, dice.choice((pygame.K_LEFT, pygame.K_RIGHT))
                      if side == 0 else
                      dice.choice((pygame.K_UP, pygame.K_DOWN)))
                wait = 40
            elif name == "bump" and wait < 25:
                bumped = 3
            elif name == "rival" and wait < 0:
                _, north, lined_up = details
                if lined_up:
                    press(app, pygame.K_SPACE)
                    wait = 20
                    continue
                # Go along the shorter way first, to get in line.
                ways = []
                if side:
                    ways.append((abs(side), pygame.K_RIGHT if side > 0
                                 else pygame.K_LEFT))
                if north:
                    ways.append((abs(north), pygame.K_UP if north > 0
                                 else pygame.K_DOWN))
                way = min(ways)[1] if ways else way
                if bumped:
                    bumped -= 1
                    way = dice.choice((pygame.K_UP, pygame.K_LEFT,
                                       pygame.K_RIGHT, pygame.K_DOWN))
                press(app, way)
                wait = 26
            elif name == "hidden" and wait < 0:
                press(app, dice.choice((pygame.K_UP, pygame.K_LEFT,
                                        pygame.K_RIGHT, pygame.K_DOWN)))
                wait = 26
    return app.game


def test_rivals_can_be_tagged_by_ear_alone(tmp_path):
    tags = 0
    for seed in range(4):
        app = make_app(tmp_path)
        app.welcoming = False
        app.draw = lambda: pytest.fail("no looking")
        app.start(Rules("easy"), seed=seed)
        tags += play_by_ear(app, 60).tally.tags
    assert tags >= 12


def test_sounds_and_speech_never_change_the_game(tmp_path):
    logs = []
    for choices in ({}, {"Speakers": "mono", "Announcements": "short"},
                    {"Sounds for blind players": "off"}):
        app = make_app(tmp_path)
        app.chosen.update(choices)
        app.welcoming, log, dice = False, [], random.Random(5)
        app.start(Rules(), seed=9)
        press(app, pygame.K_SPACE)
        for _ in range(500):
            press(app, dice.choice((pygame.K_UP, pygame.K_LEFT, pygame.K_x,
                                    pygame.K_RIGHT, pygame.K_DOWN,
                                    pygame.K_SPACE, pygame.K_d)))
            run_for(app, 0.2)
            g = app.game
            if g.state == OVER:
                break
            log.append((g.state, g.player.place, tuple(g.scores), g.clock,
                        tuple(r.place for r in g.rivals)))
        logs.append(log)
    assert logs[0] == logs[1] == logs[2] and len(logs[0]) > 400


# ---- words and pages -----------------------------------------------------
def test_the_end_of_a_round_and_the_high_score(app):
    app.start(Rules(**QUIET), "", "timed", seed=4)
    press(app, pygame.K_SPACE)
    app.game.scores, app.game.clock = [12, 5], 0.02
    run_for(app, 2)
    assert app.game.state == OVER
    assert app.spoken[-1] == (
        "Time is up. You win! You 12, rivals 5. A new high score! Press "
        "Enter for the menu.")
    assert app.records == {"timed": 12}
    app.draw()
    press(app, pygame.K_RETURN)
    assert app.page == "Main menu"


def test_a_race_keeps_the_time_left(app):
    app.start(Rules(**QUIET, goal=10, seconds=300), "", "race", seed=4)
    press(app, pygame.K_SPACE)
    app.game.clock, app.game.scores = 77.5, [10, 3]
    run_for(app, 2)
    assert app.records == {"race": 77}
    app.leave_game()
    app.open_page("High scores")
    assert "won with 77 seconds left" in app.page_items()[0]


def test_sitting_out_is_told(app):
    press(app, pygame.K_SPACE)
    app.game.player.shields = 1
    app.game.pulses = [Pulse((4, 1), SOUTH, 0)]
    run_for(app, 1.2)
    assert "Your shields are gone. You 0, rivals 3." == app.spoken[-1]
    app.draw()
    run_for(app, 2)
    assert app.game.state == LIVE and "You are back" in app.message
    assert heard(app, "step")[-1][2] == app.game.player.place[1]


ALL_GAMES = [*(name for names in main.App.GAMES.values()
               for name in names), *main.App.PAGES[main.DRILLS]]


def test_every_kind_of_round_starts_and_draws(app):
    for line in ALL_GAMES:
        if line in app.actions():
            app.leave_game()
            app.actions()[line]()
            assert app.page == "game", line
            press(app, pygame.K_SPACE)
            run_for(app, 3)
            press(app, pygame.K_SPACE)
            app.draw()

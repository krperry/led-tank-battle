"""The original Armor Battle, checked against its manual."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import handheld
import main
import shell
from classic import (BETWEEN, COLUMNS, CORNERS, DOWN, FIELD, LEFT, LIVE,
                     OVER, READY, RIGHT, ROWS, UP, WAYS, Original, Rules,
                     beside, step)
from gamemenu import TYPE
from original import SPEED


def field(mines=(), tank=(0, 0), target=(4, 3)):
    """A game in play on a field that we know."""
    game = Original()
    game.start = game.tank = tank
    game.target, game.mines = target, set(mines)
    game.begin()
    game.take_events()
    return game


def kinds(game):
    return [event[0] for event in game.take_events()]


def test_every_field_can_be_crossed():
    for seed in range(300):
        game = Original(seed=seed)
        assert game.start in CORNERS and len(game.mines) == 4
        assert not game.mines & {game.start, game.target}
        assert game.way_through() and not beside(game.start, game.target)


def test_the_clock_waits_for_the_fire_button():
    game = Original()
    game.move(UP)
    game.update(5)
    assert (game.state, game.clock, game.tank) == (READY, 0, game.start)
    game.begin()
    game.update(2.5)
    assert game.digits == 2 and kinds(game).count("tick") == 2


def test_the_buzzer_sounds_beside_a_mine_and_not_diagonally():
    game = field([(2, 1)])
    for way, buzz in ((RIGHT, False), (UP, True), (LEFT, False),
                      (DOWN, False), (RIGHT, False), (RIGHT, True)):
        game.move(way)
        assert ("buzzer" in kinds(game)) == buzz, game.tank


def test_a_mine_sends_you_back_and_the_time_goes_on():
    game = field([(1, 0)])
    game.move(RIGHT)
    assert game.tank == game.start and game.blown_up == 1
    assert (1, 0) in game.mines and game.state == LIVE


def test_ten_mines_end_the_game():
    game = field([(1, 0)])
    for _ in range(10):
        assert game.state == LIVE
        game.move(RIGHT)
    assert game.state == OVER


@pytest.mark.parametrize("way", WAYS)
def test_you_hit_only_what_is_beside_you(way):
    game = field(tank=(2, 1), target=step((2, 1), way))
    other = next(w for w in WAYS if w != way)
    game.fire(other)
    assert game.score == 0
    game.move(way)                       # you cannot drive onto it
    assert game.tank == (2, 1)
    game.fire(way)
    assert game.score == 1 and game.state == READY


def test_a_hit_stops_the_clock_and_makes_a_new_field():
    game = field([(1, 1)], (3, 3))
    game.update(10)
    game.shot_down = 0
    game.tank = (3, 3)
    game.fire(RIGHT)
    clock = game.clock
    game.update(5)
    assert game.clock == clock and game.digits == 1
    game.begin()
    game.update(1)
    assert game.clock == pytest.approx(clock + 1)


def test_the_enemy_fires_after_three_warnings():
    game = field(tank=(0, 0), target=(2, 0))
    game.move(RIGHT)
    game.take_events()
    game.update(3 * BETWEEN + 0.01)
    assert kinds(game).count("warning") == 3 and game.tank == (1, 0)
    game.update(BETWEEN)
    assert "shot" in kinds(game) and game.tank == (0, 0)
    game.move(RIGHT)
    game.update(2 * BETWEEN)
    game.move(UP)                        # out of its reach
    game.update(5)
    assert game.tank == (1, 1)


def test_the_game_ends_after_99_seconds():
    game = field()
    game.update(98.9)
    assert game.state == LIVE
    game.update(0.2)
    assert game.state == OVER and game.digits == 0


def test_the_same_presses_give_the_same_game():
    ends = []
    for size in (0.01, 0.1):
        game, dice = Original(seed=5), random.Random(5)
        for _ in range(300):
            game.begin()
            dice.choice((game.move, game.fire))(dice.choice(WAYS))
            for _ in range(round(0.3 / size)):
                game.update(size)
        ends.append((game.score, game.tank, game.clock, game.blown_up))
    assert ends[0] == ends[1]


# ---- the app ---------------------------------------------------------------
@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start_original(seed=2)
    return app


def test_play_starts_the_original_unless_extended_is_chosen(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.key(pygame.K_RETURN)
    assert app.original and app.game.rules == Rules()
    app.leave_game()
    app.chosen[TYPE] = main.EXTENDED
    app.actions()["Play"]()
    assert app.original is None and app.HINT == main.App.HINT


def test_fire_needs_space_and_an_arrow_together(app):
    app.key(pygame.K_SPACE)
    app.key_up(pygame.K_SPACE)
    g = app.game
    g.tank, g.target, g.mines = (1, 1), (2, 1), set()
    app.key(pygame.K_LEFT)
    assert g.tank == (0, 1)
    app.key(pygame.K_RIGHT)
    app.key(pygame.K_SPACE)
    app.key(pygame.K_LEFT)
    assert g.tank == (1, 1) and g.score == 0
    app.key(pygame.K_RIGHT)
    assert g.score == 1
    run_for(app, 2)
    assert app.spoken[-1].startswith("A hit! 1 target. You are in the ")
    app.key_up(pygame.K_SPACE)
    app.key(pygame.K_SPACE)
    assert g.state == LIVE


def test_the_options(app):
    app.chosen.update({handheld.MINES: "2", handheld.ENEMY: "off",
                       SPEED: "half speed"})
    app.start_original()
    assert app.game.rules == Rules(2, False) and not app.original.counts
    app.key(pygame.K_SPACE)
    app.game.tank, app.game.target = (0, 0), (1, 0)
    run_for(app, 4)
    assert app.game.shot_down == 0
    assert app.game.clock == pytest.approx(2, abs=0.02)


def test_asking_changes_nothing(app):
    app.key(pygame.K_SPACE)
    app.key_up(pygame.K_SPACE)
    before = app.board_view()
    for key in "slemg":
        app.key(ord(key))
        assert app.spoken[-1].endswith(".")
    assert app.board_view() == before
    app.key(pygame.K_F1)
    assert "hold Space" in app.tip


def test_without_the_added_sounds_only_those_of_the_handheld_are_left(app):
    app.chosen[shell.INDICATORS] = "off"
    made, really = set(), app.sound
    app.sound = lambda name, *a, **k: made.add(name) or really(name, *a, **k)
    said, dice, g = len(app.spoken), random.Random(1), app.game
    while g.state != OVER:
        app.key(pygame.K_SPACE)
        app.key_up(pygame.K_SPACE)
        way = next((w for w in WAYS if step(g.tank, w) == g.target), None)
        if way and dice.random() < 0.3:
            app.key(pygame.K_SPACE)
            app.key({v: k for k, v in handheld.ARROWS.items()}[way])
            app.key_up(pygame.K_SPACE)
        elif not way:
            app.key(dice.choice(list(handheld.ARROWS)))
        run_for(app, 0.3, 0.05)
    assert len(app.spoken) == said
    assert made <= {"clock_tick", "mine_near", "mine_blows", "enemy_warns",
                    "enemy_shot", "shot_misses", "target_tune", "final_tune"}
    assert {"clock_tick", "mine_near", "target_tune", "final_tune"} <= made


def test_a_blind_player_can_find_the_enemy(tmp_path):
    """Knows only the start and the enemy's place, and hears the rest."""
    points = 0
    for seed in range(4):
        app = make_app(tmp_path)
        app.welcoming = False
        app.draw = lambda: pytest.fail("no looking")
        app.start_original(seed=seed)
        g, dice = app.game, random.Random(seed)
        keys = {way: key for key, way in handheld.ARROWS.items()}
        while g.state != OVER:
            app.key(pygame.K_SPACE)
            app.key_up(pygame.K_SPACE)
            here, target, bad = g.start, g.target, set()
            for _ in range(80):
                app.played.clear()
                ways = [w for w in WAYS if step(here, w) in FIELD
                        and step(here, w) not in bad]
                way = (min(ways, key=lambda w: abs(
                    step(here, w)[0] - target[0]) + abs(
                    step(here, w)[1] - target[1]) + dice.random())
                    if dice.random() < 0.7 else dice.choice(ways))
                if step(here, way) == target:
                    app.key(pygame.K_SPACE)
                    app.key(keys[way])
                    app.key_up(pygame.K_SPACE)
                    break
                app.key(keys[way])
                if heard(app, "mine_blows"):
                    bad.add(step(here, way))
                    here = g.start
                else:
                    here = step(here, way)
                run_for(app, 0.6, 0.05)
                if g.state == OVER:
                    break
        points += g.score
    assert points >= 20


def test_the_end_and_the_high_score(app):
    app.key(pygame.K_SPACE)
    app.game.score, app.game.clock = 7, 98.98
    run_for(app, 3)
    assert ("The time is over. 7 targets. A new high score!"
            in app.spoken[-1])
    app.draw()
    app.key(pygame.K_RETURN)
    assert app.page == "Main menu" and app.records == {"original": 7}


def test_the_menu_stops_the_original(app):
    app.key(pygame.K_SPACE)
    app.key(pygame.K_ESCAPE)
    clock = app.game.clock
    run_for(app, 2)
    assert app.page == "Game menu" and app.game.clock == clock
    app.actions()[main.App.AGAIN[0]]()
    assert app.original and app.game.state == READY
    assert COLUMNS * ROWS == len(FIELD)


def test_every_lesson_plays(app):
    app.leave_game()
    app.open_page(shell.LEARN)
    for item in app.learn_items():
        app.play_item(item)

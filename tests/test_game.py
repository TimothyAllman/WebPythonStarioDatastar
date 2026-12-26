from laserbikes.features.board.game import Game


def test_join_spawns_a_live_bike():
    game = Game()
    bike = game.join("bike-one", "Nova")
    assert bike.name == "NOVA"
    assert bike.alive
    assert 0 <= bike.x < game.cols
    assert 0 <= bike.y < game.rows


def test_owner_scores_when_an_opponent_hits_a_trail():
    game = Game()
    owner = game.join("owner", "Owner")
    victim = game.join("victim", "Victim")

    owner.x, owner.y = 10, 10
    owner.dx, owner.dy = 1, 0
    victim.x, victim.y = 12, 10
    victim.dx, victim.dy = -1, 0
    game.trails[(11, 10)] = owner.bike_id

    game.tick()

    assert owner.score == 100
    assert not victim.alive


def test_reverse_turn_is_rejected():
    game = Game()
    bike = game.join("bike-one", "Nova")
    bike.dx, bike.dy = 1, 0
    assert not game.turn(bike.bike_id, "left")
    assert game.turn(bike.bike_id, "up")

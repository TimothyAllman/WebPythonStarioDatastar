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

    owner.x, owner.y = 5, 5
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


def test_hitting_the_grid_edge_crashes_the_bike():
    game = Game()
    bike = game.join("bike-one", "Nova")
    bike.x, bike.y = game.cols - 1, game.rows // 2
    bike.dx, bike.dy = 1, 0

    game.tick()

    assert not bike.alive
    assert not any(owner == bike.bike_id for owner in game.trails.values())


def test_computer_bikes_steer_away_from_a_blocked_heading():
    game = Game()
    game.add_computer_bikes()
    bike = game.players["computer-1"]
    bike.x, bike.y = 0, 30
    bike.dx, bike.dy = -1, 0

    game.tick()

    assert bike.alive
    assert (bike.x, bike.y) in ((0, 29), (0, 31))


def test_computer_bike_can_mistakenly_hit_a_human_trail(monkeypatch):
    game = Game()
    owner = game.join("owner", "Owner")
    bike = game.join("computer-one", "CPU-1", computer_controlled=True)
    owner.x, owner.y = 5, 5
    owner.dx, owner.dy = 1, 0
    bike.x, bike.y = 10, 10
    bike.dx, bike.dy = 1, 0
    game.trails[(11, 10)] = owner.bike_id
    monkeypatch.setattr("laserbikes.features.board.game.random.random", lambda: 0.0)

    game.tick()

    assert not bike.alive
    assert owner.score == 100


def test_two_computer_bikes_are_created_at_distinct_spawn_points():
    game = Game()
    game.add_computer_bikes()

    bikes = list(game.players.values())
    assert len(bikes) == 2
    assert all(bike.computer_controlled for bike in bikes)
    assert (bikes[0].x, bikes[0].y) != (bikes[1].x, bikes[1].y)


def test_dead_bike_trails_are_cleared_without_removing_other_trails():
    game = Game()
    owner = game.join("owner", "Owner")
    victim = game.join("victim", "Victim")
    owner.alive = False
    owner.respawn_at = float("inf")
    victim.x, victim.y = 22, 20
    victim.dx, victim.dy = -1, 0
    game.trails[(5, 5)] = owner.bike_id
    game.trails[(20, 20)] = victim.bike_id
    game.trails[(21, 20)] = victim.bike_id

    game.tick()

    assert not victim.alive
    assert game.trails == {(5, 5): owner.bike_id}

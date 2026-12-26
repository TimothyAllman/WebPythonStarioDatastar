from laserbikes.features.board.game import Game


def test_join_spawns_a_live_bike():
    game = Game()
    bike = game.join("bike-one", "Nova")
    assert bike.name == "NOVA"
    assert bike.alive
    assert 0 <= bike.x < game.cols
    assert 0 <= bike.y < game.rows


def test_game_defaults_to_long_trails():
    game = Game()
    assert game.trail_length_preset == "long"
    assert game.max_trail_length == 300


def test_game_uses_instance_grid_dimensions_in_snapshot_and_movement():
    game = Game(80, 50)
    bike = game.join("bike-one", "Nova")

    assert game.snapshot()["cols"] == 80
    assert game.snapshot()["rows"] == 50
    assert 0 <= bike.x < 80
    assert 0 <= bike.y < 50

    bike.x, bike.y, bike.dx, bike.dy = 79, 25, 1, 0
    game.tick()
    assert not bike.alive


def test_trail_off_stops_laying_trail_and_moves_twenty_percent_faster():
    game = Game()
    faster = game.join("faster", "Faster")
    regular = game.join("regular", "Regular")
    faster.x, faster.y, faster.dx, faster.dy = 20, 20, 1, 0
    regular.x, regular.y, regular.dx, regular.dy = 20, 30, 1, 0

    assert game.toggle_trail(faster.bike_id)
    for _ in range(5):
        game.tick()

    assert faster.x == 26
    assert regular.x == 25
    assert not any(owner == faster.bike_id for owner in game.trails.values())

    assert game.toggle_trail(faster.bike_id)
    for _ in range(5):
        game.tick()
    assert faster.x == 31
    assert any(owner == faster.bike_id for owner in game.trails.values())


def test_trail_off_bike_still_crashes_on_existing_trail():
    game = Game()
    owner = game.join("owner", "Owner")
    bike = game.join("bike", "Bike")
    owner.x, owner.y, owner.dx, owner.dy = 5, 5, 1, 0
    bike.x, bike.y, bike.dx, bike.dy = 10, 10, 1, 0
    game.trails[(11, 10)] = owner.bike_id
    assert game.toggle_trail(bike.bike_id)

    game.tick()

    assert not bike.alive
    assert owner.score == 100


def test_respawn_resets_only_the_players_score_and_trail():
    game = Game()
    player = game.join("player", "Player")
    other = game.join("other", "Other")
    player.score = 500
    other.score = 250
    player.alive = False
    game.trails[(20, 20)] = player.bike_id
    game.trails[(30, 30)] = other.bike_id

    assert game.respawn_player(player.bike_id)

    assert player.alive
    assert player.score == 0
    assert other.score == 250
    assert player.bike_id not in game.trails.values()
    assert other.bike_id in game.trails.values()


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


def test_bikes_colliding_at_the_same_destination_both_crash():
    game = Game()
    first = game.join("first", "First")
    second = game.join("second", "Second")
    first.x, first.y, first.dx, first.dy = 50, 50, 1, 0
    second.x, second.y, second.dx, second.dy = 52, 50, -1, 0

    game.tick()

    assert not first.alive
    assert not second.alive


def test_bike_cannot_move_into_another_bikes_current_cell():
    game = Game()
    follower = game.join("follower", "Follower")
    leader = game.join("leader", "Leader")
    follower.x, follower.y, follower.dx, follower.dy = 49, 50, 1, 0
    leader.x, leader.y, leader.dx, leader.dy = 50, 50, 1, 0

    game.tick()

    assert not follower.alive
    assert leader.alive
    assert (leader.x, leader.y) == (51, 50)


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


def test_short_trail_preset_expires_the_oldest_cells():
    game = Game()
    game.configure(0, "short")
    bike = game.join("bike-one", "Nova")
    bike.x, bike.y = 10, 10
    bike.dx, bike.dy = 1, 0

    for _ in range(51):
        game.tick()

    bike_trails = [point for point, owner in game.trails.items() if owner == bike.bike_id]
    assert len(bike_trails) == 50
    assert (10, 10) not in bike_trails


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

import json

import server


def test_load_clubs_returns_all_clubs():
    clubs = server.loadClubs()

    assert len(clubs) == 3
    assert {"name", "email", "points"} <= set(clubs[0])


def test_load_competitions_returns_all_competitions():
    competitions = server.loadCompetitions()

    assert len(competitions) >= 2
    assert {"name", "date", "numberOfPlaces"} <= set(competitions[0])


def test_loaded_data_is_fresh_on_each_call():
    first = server.loadClubs()
    first[0]["points"] = "-999"

    assert server.loadClubs()[0]["points"] != "-999"


def test_loading_works_from_another_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    clubs = server.loadClubs()
    competitions = server.loadCompetitions()

    assert clubs
    assert competitions


def test_clubs_json_is_valid():
    with open(server.BASE_DIR / "clubs.json", encoding="utf-8") as clubs_file:
        data = json.load(clubs_file)

    assert "clubs" in data

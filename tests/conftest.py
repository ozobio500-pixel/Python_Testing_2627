import copy
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from flask import url_for

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import server  # noqa: E402


@pytest.fixture()
def app():
    server.clubs = copy.deepcopy(server.loadClubs())
    server.competitions = copy.deepcopy(server.loadCompetitions())
    server.bookings.clear()
    server.app.config.update(TESTING=True, SECRET_KEY="test-secret")
    yield server.app
    server.bookings.clear()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def make_url(app):
    def _make_url(endpoint, **values):
        with app.test_request_context():
            return url_for(endpoint, **values)

    return _make_url


@pytest.fixture()
def future_competition(app):
    competition = {
        "name": "Future Cup",
        "date": (datetime.now() + timedelta(days=30)).strftime(
            server.DATE_FORMAT
        ),
        "numberOfPlaces": "25",
    }
    server.competitions.append(competition)
    return competition


@pytest.fixture()
def past_competition(app):
    competition = {
        "name": "Past Cup",
        "date": (datetime.now() - timedelta(days=30)).strftime(
            server.DATE_FORMAT
        ),
        "numberOfPlaces": "25",
    }
    server.competitions.append(competition)
    return competition


@pytest.fixture(autouse=True)
def reset_data():
    server.competitions = server.loadCompetitions()
    server.clubs = server.loadClubs()
    server.bookings.clear()
    yield

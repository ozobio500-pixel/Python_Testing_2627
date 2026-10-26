from datetime import datetime, timedelta

import server


def test_find_club_by_email_returns_matching_club(app):
    club = server.find_club_by_email("john@simplylift.co")

    assert club is not None
    assert club["name"] == "Simply Lift"


def test_find_club_by_email_returns_none_for_unknown_email(app):
    assert server.find_club_by_email("nobody@example.com") is None


def test_find_club_by_name_returns_matching_club(app):
    club = server.find_club_by_name("Iron Temple")

    assert club is not None
    assert club["email"] == "admin@irontemple.com"


def test_find_club_by_name_returns_none_for_unknown_club(app):
    assert server.find_club_by_name("Unknown Club") is None


def test_find_competition_returns_matching_competition(app):
    competition = server.find_competition("Fall Classic")

    assert competition is not None
    assert competition["numberOfPlaces"] == "13"


def test_find_competition_returns_none_for_unknown_competition(app):
    assert server.find_competition("Unknown Competition") is None


def test_is_past_returns_true_for_old_competition(past_competition):
    assert server.is_past(past_competition) is True


def test_is_past_returns_false_for_future_competition(future_competition):
    assert server.is_past(future_competition) is False


def test_is_bookable_requires_future_date_and_places(app):
    future = {
        "name": "Open",
        "date": (datetime.now() + timedelta(days=1)).strftime(
            server.DATE_FORMAT
        ),
        "numberOfPlaces": "2",
    }
    sold_out = dict(future, numberOfPlaces="0")
    past = {
        "name": "Closed",
        "date": (datetime.now() - timedelta(days=1)).strftime(
            server.DATE_FORMAT
        ),
        "numberOfPlaces": "2",
    }

    assert server.is_bookable(future) is True
    assert server.is_bookable(sold_out) is False
    assert server.is_bookable(past) is False

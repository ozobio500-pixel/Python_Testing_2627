import pytest

import server


def book_url(make_url, competition, club):
    return make_url("book", competition=competition, club=club)


def test_book_page_opens_for_future_competition_with_places(
    client, make_url, future_competition
):
    response = client.get(
        book_url(make_url, future_competition["name"], "Simply Lift")
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "How many places?" in body
    assert future_competition["name"] in body


def test_book_page_rejects_unknown_club(client, make_url, future_competition):
    response = client.get(
        book_url(make_url, future_competition["name"], "Ghost Club")
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_book_page_handles_unknown_competition(
    client, make_url, future_competition
):
    response = client.get(
        book_url(make_url, "Ghost Competition", "Simply Lift"),
        follow_redirects=True,
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Something went wrong-please try again" in body


def test_book_page_blocks_past_competition(
    client, make_url, past_competition
):
    response = client.get(
        book_url(make_url, past_competition["name"], "Simply Lift")
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "You cannot book places for a past competition." in body
    assert "How many places?" not in body


def test_book_page_blocks_sold_out_competition(
    client, make_url, future_competition
):
    future_competition["numberOfPlaces"] = "0"

    response = client.get(
        book_url(make_url, future_competition["name"], "Simply Lift")
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Sold out" in body
    assert "How many places?" not in body


def test_welcome_page_hides_booking_link_for_past_and_sold_out(
    client, make_url, past_competition, future_competition
):
    future_competition["numberOfPlaces"] = "0"

    response = client.post(
        "/showSummary", data={"email": "john@simplylift.co"}
    )
    body = response.get_data(as_text=True)

    assert "Competition closed" in body
    assert "Sold out" in body
    assert (
        f'href="{book_url(make_url, past_competition["name"], "Simply Lift")}"'
        not in body
    )
    assert (
        f'href="{book_url(make_url, future_competition["name"], "Simply Lift")}"'
        not in body
    )


def test_purchase_places_updates_points_and_places(
    client, future_competition
):
    club = server.find_club_by_name("Simply Lift")

    response = client.post(
        "/purchasePlaces",
        data={
            "competition": future_competition["name"],
            "club": club["name"],
            "places": "3",
        },
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Great-booking complete!" in body
    assert int(club["points"]) == 10
    assert int(future_competition["numberOfPlaces"]) == 22
    assert server.bookings[(future_competition["name"], club["name"])] == 3


def test_purchase_exactly_twelve_places_is_allowed(
    client, future_competition
):
    club = server.find_club_by_name("She Lifts")

    response = client.post(
        "/purchasePlaces",
        data={
            "competition": future_competition["name"],
            "club": club["name"],
            "places": "12",
        },
    )
    body = response.get_data(as_text=True)

    assert "Great-booking complete!" in body
    assert int(club["points"]) == 0
    assert server.bookings[(future_competition["name"], club["name"])] == 12


def test_cumulative_bookings_cannot_exceed_twelve(
    client, future_competition
):
    club = server.find_club_by_name("Simply Lift")
    payload = {
        "competition": future_competition["name"],
        "club": club["name"],
        "places": "8",
    }

    client.post("/purchasePlaces", data=payload)
    response = client.post(
        "/purchasePlaces", data=dict(payload, places="5")
    )
    body = response.get_data(as_text=True)

    assert "You cannot book more than 12 places per competition." in body
    assert int(club["points"]) == 5
    assert int(future_competition["numberOfPlaces"]) == 17
    assert server.bookings[(future_competition["name"], club["name"])] == 8


def test_purchase_more_than_twelve_is_refused(client, future_competition):
    club = server.find_club_by_name("Simply Lift")

    response = client.post(
        "/purchasePlaces",
        data={
            "competition": future_competition["name"],
            "club": club["name"],
            "places": "13",
        },
    )
    body = response.get_data(as_text=True)

    assert "You cannot book more than 12 places per competition." in body
    assert int(club["points"]) == 13
    assert int(future_competition["numberOfPlaces"]) == 25


def test_purchase_with_insufficient_points_is_refused(
    client, future_competition
):
    club = server.find_club_by_name("Iron Temple")

    response = client.post(
        "/purchasePlaces",
        data={
            "competition": future_competition["name"],
            "club": club["name"],
            "places": "5",
        },
    )
    body = response.get_data(as_text=True)

    assert "You do not have enough points." in body
    assert int(club["points"]) == 4
    assert int(future_competition["numberOfPlaces"]) == 25


def test_purchase_more_places_than_available_is_refused(
    client, future_competition
):
    club = server.find_club_by_name("Simply Lift")
    future_competition["numberOfPlaces"] = "3"

    response = client.post(
        "/purchasePlaces",
        data={
            "competition": future_competition["name"],
            "club": club["name"],
            "places": "4",
        },
    )
    body = response.get_data(as_text=True)

    assert "Not enough places available in this competition." in body
    assert int(club["points"]) == 13
    assert int(future_competition["numberOfPlaces"]) == 3


def test_purchase_for_past_competition_is_refused(
    client, past_competition
):
    club = server.find_club_by_name("Simply Lift")

    response = client.post(
        "/purchasePlaces",
        data={
            "competition": past_competition["name"],
            "club": club["name"],
            "places": "1",
        },
    )
    body = response.get_data(as_text=True)

    assert "You cannot book places for a past competition." in body
    assert int(club["points"]) == 13
    assert int(past_competition["numberOfPlaces"]) == 25


@pytest.mark.parametrize(
    "places, expected_message",
    [
        ("", "Please enter a valid number of places."),
        ("abc", "Please enter a valid number of places."),
        ("0", "You must book at least 1 place."),
        ("-2", "You must book at least 1 place."),
    ],
)
def test_purchase_with_invalid_places_is_refused(
    client, future_competition, places, expected_message
):
    club = server.find_club_by_name("Simply Lift")

    response = client.post(
        "/purchasePlaces",
        data={
            "competition": future_competition["name"],
            "club": club["name"],
            "places": places,
        },
    )
    body = response.get_data(as_text=True)

    assert expected_message in body
    assert int(club["points"]) == 13
    assert int(future_competition["numberOfPlaces"]) == 25


@pytest.mark.parametrize(
    "competition, club",
    [
        ("Ghost Competition", "Simply Lift"),
        ("Fall Classic", "Ghost Club"),
        ("Ghost Competition", "Ghost Club"),
    ],
)
def test_purchase_with_unknown_competition_or_club_redirects(
    client, competition, club
):
    response = client.post(
        "/purchasePlaces",
        data={"competition": competition, "club": club, "places": "1"},
        follow_redirects=True,
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Something went wrong-please try again" in body

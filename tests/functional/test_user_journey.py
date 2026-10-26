import server


def test_complete_booking_journey(client, future_competition):
    home = client.get("/")
    assert "Welcome to the GUDLFT Registration Portal!" in home.get_data(
        as_text=True
    )

    welcome = client.post(
        "/showSummary", data={"email": "john@simplylift.co"}
    )
    welcome_body = welcome.get_data(as_text=True)
    assert "Points available: 13" in welcome_body
    assert future_competition["name"] in welcome_body

    booking_page = client.get(
        f"/book/{future_competition['name']}/Simply Lift"
    )
    assert booking_page.status_code == 200
    assert "How many places?" in booking_page.get_data(as_text=True)

    confirmation = client.post(
        "/purchasePlaces",
        data={
            "competition": future_competition["name"],
            "club": "Simply Lift",
            "places": "2",
        },
    )
    confirmation_body = confirmation.get_data(as_text=True)
    assert "Great-booking complete!" in confirmation_body
    assert "Points available: 11" in confirmation_body

    points_board = client.get("/points")
    assert ">11<" in points_board.get_data(as_text=True)
    club = server.find_club_by_name("Simply Lift")
    assert club["points"] == 11

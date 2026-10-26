def test_points_page_is_public(client):
    response = client.get("/points")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Points per club" in body
    assert "Simply Lift" in body
    assert "Iron Temple" in body
    assert "She Lifts" in body


def test_points_page_displays_all_point_balances(client):
    response = client.get("/points")
    body = response.get_data(as_text=True)

    assert ">13<" in body
    assert ">4<" in body
    assert ">12<" in body


def test_points_page_is_sorted_by_points_descending(client):
    response = client.get("/points")
    body = response.get_data(as_text=True)

    assert body.index("Simply Lift") < body.index("She Lifts") < body.index(
        "Iron Temple"
    )


def test_points_page_has_link_back_to_index(client):
    response = client.get("/points")
    body = response.get_data(as_text=True)

    assert 'href="/"' in body


def test_points_page_does_not_require_login(client):
    response = client.get("/points")

    assert response.status_code == 200

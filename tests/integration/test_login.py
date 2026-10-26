def test_index_displays_login_form_and_public_points_link(client):
    response = client.get("/")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'name="email"' in body
    assert 'href="/points"' in body


def test_login_with_known_email_shows_welcome_page(client):
    response = client.post(
        "/showSummary", data={"email": "john@simplylift.co"}
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "john@simplylift.co" in body
    assert "Points available: 13" in body
    assert "Competitions:" in body


def test_login_with_unknown_email_redirects_with_error(client):
    response = client.post(
        "/showSummary",
        data={"email": "unknown@example.com"},
        follow_redirects=True,
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Sorry, that email" in body
    assert "wasn&#39;t found." in body
    assert 'name="email"' in body


def test_login_without_email_shows_error_instead_of_crashing(client):
    response = client.post("/showSummary", data={}, follow_redirects=True)
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Sorry, that email" in body


def test_logout_redirects_to_index(client):
    response = client.get("/logout")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

import pytest
from datetime import datetime

from server import app, loadClubs, loadCompetitions


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture(autouse=True)
def reset_data():
    """Recharge les JSON et vide les bookings avant chaque test."""
    import server
    server.competitions = loadCompetitions()
    server.clubs = loadClubs()
    server.bookings = {}
    yield


def _is_past(comp):
    date_format = "%Y-%m-%d %H:%M:%S"
    return datetime.strptime(comp['date'], date_format) < datetime.now()


# ---------- HAPPY PATHS ----------

def test_index_ok(client):
    r = client.get('/')
    assert r.status_code == 200


def test_login_valid_email(client):
    club = loadClubs()[0]
    r = client.post('/showSummary', data={'email': club['email']})
    assert r.status_code == 200
    assert club['email'].encode() in r.data


def test_purchase_valid(client):
    club = loadClubs()[0]
    comp = next(c for c in loadCompetitions()
                if not _is_past(c) and int(c['numberOfPlaces']) >= 2)
    r = client.post('/purchasePlaces', data={
        'competition': comp['name'],
        'club': club['name'],
        'places': '2',
    })
    assert r.status_code == 200
    assert b'Great-booking complete' in r.data


def test_book_future_competition(client):
    """Un club peut ouvrir le formulaire d'une compétition disponible."""
    comp = next(c for c in loadCompetitions() if not _is_past(c))
    club = loadClubs()[0]

    r = client.get(f'/book/{comp["name"]}/{club["name"]}')

    assert r.status_code == 200
    assert b'How many places?' in r.data


# ---------- SAD PATHS ----------

def test_login_unknown_email(client):
    """Un email inconnu doit renvoyer vers l'accueil avec un message flash."""
    r = client.post('/showSummary', data={'email': 'nope@nope.com'},
                    follow_redirects=True)
    # L'apostrophe est échappée en HTML (&#39;), on teste un fragment
    assert b"email wasn" in r.data
    assert b"t found" in r.data


def test_purchase_zero_places(client):
    club = loadClubs()[0]
    comp = loadCompetitions()[0]
    r = client.post('/purchasePlaces', data={
        'competition': comp['name'],
        'club': club['name'],
        'places': '0',
    })
    assert b'at least 1 place' in r.data


def test_purchase_non_numeric(client):
    club = loadClubs()[0]
    comp = loadCompetitions()[0]
    r = client.post('/purchasePlaces', data={
        'competition': comp['name'],
        'club': club['name'],
        'places': 'abc',
    })
    assert b'valid number' in r.data


def test_purchase_past_competition(client):
    past = [c for c in loadCompetitions() if _is_past(c)]
    if not past:
        pytest.skip("Aucune compétition passée dans le JSON")
    club = loadClubs()[0]
    r = client.post('/purchasePlaces', data={
        'competition': past[0]['name'],
        'club': club['name'],
        'places': '1',
    })
    assert b'past competition' in r.data


def test_purchase_more_than_12(client):
    club = loadClubs()[0]
    comp = next((c for c in loadCompetitions()
                 if not _is_past(c) and int(c['numberOfPlaces']) >= 13), None)
    if comp is None:
        pytest.skip("Pas de compétition avec ≥13 places")
    r = client.post('/purchasePlaces', data={
        'competition': comp['name'],
        'club': club['name'],
        'places': '13',
    })
    assert b'cannot book more than 12' in r.data


# ---------- TESTS COMPLÉMENTAIRES (phase 1 - couverture) ----------

def test_purchase_not_enough_points(client):
    """Un club sans assez de points ne peut pas réserver."""
    clubs = loadClubs()
    comps = [c for c in loadCompetitions() if not _is_past(c)]
    if not comps:
        pytest.skip("Pas de compétition future")
    club = min(clubs, key=lambda c: int(c['points']))
    places = min(int(club['points']) + 1, 12)
    if places > int(club['points']):
        r = client.post('/purchasePlaces', data={
            'competition': comps[0]['name'],
            'club': club['name'],
            'places': str(places),
        })
        assert b'not have enough points' in r.data


def test_book_unknown_competition(client):
    """Réserver sur une compétition inexistante → message d'erreur."""
    club = loadClubs()[0]
    r = client.get(f'/book/UnknownComp/{club["name"]}',
                   follow_redirects=True)
    assert b'Something went wrong' in r.data


def test_book_unknown_club(client):
    """Réserver avec un club inexistant → redirection vers l'accueil."""
    comp = [c for c in loadCompetitions() if not _is_past(c)][0]
    r = client.get(f'/book/{comp["name"]}/UnknownClub',
                   follow_redirects=True)
    assert (
        b'Registration Portal' in r.data
        or b'Something went wrong' in r.data
    )


def test_book_past_competition(client):
    """Un lien direct vers une compétition passée est refusé."""
    past = next(c for c in loadCompetitions() if _is_past(c))
    club = loadClubs()[0]

    r = client.get(
        f'/book/{past["name"]}/{club["name"]}',
        follow_redirects=True,
    )

    assert b'past competition' in r.data


def test_book_sold_out_competition(client):
    """Un lien direct vers une compétition complète est refusé."""
    import server

    comp = next(c for c in server.competitions if not _is_past(c))
    comp['numberOfPlaces'] = '0'
    club = loadClubs()[0]

    r = client.get(f'/book/{comp["name"]}/{club["name"]}')

    assert b'This competition is sold out.' in r.data
    assert b'How many places?' not in r.data


def test_purchase_not_enough_places_in_competition(client):
    """Réserver plus de places que disponibles → message d'erreur."""
    import server

    comp = next(c for c in server.competitions if not _is_past(c))
    comp['numberOfPlaces'] = '1'
    club = loadClubs()[0]

    r = client.post('/purchasePlaces', data={
        'competition': comp['name'],
        'club': club['name'],
        'places': '2',
    })

    assert b'Not enough places' in r.data


def test_points_page(client):
    """La page /points affiche le classement des clubs."""
    r = client.get('/points')
    assert r.status_code == 200
    # Au moins un club doit apparaître
    assert loadClubs()[0]['name'].encode() in r.data


def test_logout(client):
    """La déconnexion redirige vers l'accueil."""
    r = client.get('/logout', follow_redirects=True)
    assert r.status_code == 200
    assert b'Registration Portal' in r.data


@pytest.mark.parametrize(
    ('competition', 'club'),
    [
        ('UnknownComp', 'Simply Lift'),
        ('Spring Festival', 'UnknownClub'),
    ],
)
def test_purchase_unknown_competition_or_club(client, competition, club):
    """Une réservation avec un nom invalide est refusée."""
    r = client.post(
        '/purchasePlaces',
        data={
            'competition': competition,
            'club': club,
            'places': '1',
        },
        follow_redirects=True,
    )

    assert b'Something went wrong' in r.data

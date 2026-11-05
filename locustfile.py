import random
import re

from locust import HttpUser, between, task

CLUB_EMAILS = [
    "john@simplylift.co",
    "admin@irontemple.com",
    "kate@shelifts.co.uk",
]


class GudlftUser(HttpUser):
    host = "http://localhost:5000"
    wait_time = between(1, 2)

    def on_start(self):
        self.email = random.choice(CLUB_EMAILS)
        self.show_summary()

    def show_summary(self):
        return self.client.post(
            "/showSummary",
            data={"email": self.email},
            name="/showSummary",
        )

    @task(4)
    def list_competitions(self):
        self.show_summary()

    @task(2)
    def view_public_points(self):
        self.client.get("/points", name="/points")

    @task(1)
    def book_one_place(self):
        welcome = self.show_summary()
        booking_link = re.search(r'href="(/book/[^"]+)"', welcome.text)
        if booking_link is None:
            return

        booking_page = self.client.get(
            booking_link.group(1),
            name="/book/[competition]/[club]",
        )
        club = re.search(r'name="club" value="([^"]+)"', booking_page.text)
        competition = re.search(
            r'name="competition"\s+value="([^"]+)"', booking_page.text
        )
        if club is None or competition is None:
            return

        self.client.post(
            "/purchasePlaces",
            data={
                "competition": competition.group(1),
                "club": club.group(1),
                "places": "1",
            },
            name="/purchasePlaces",
        )

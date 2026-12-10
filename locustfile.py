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

    def show_summary(self, require_bookable=False):
        with self.client.post(
            "/showSummary",
            data={"email": self.email},
            name="/showSummary",
            catch_response=True,
        ) as response:
            if (
                "Competitions:" not in response.text
                or "Points available:" not in response.text
            ):
                response.failure("Club summary was not displayed")
            elif require_bookable and not re.search(
                r'href="(/book/[^"]+)"', response.text
            ):
                response.failure("No bookable competition was displayed")
        return response

    @task(4)
    def list_competitions(self):
        self.show_summary()

    @task(2)
    def view_public_points(self):
        with self.client.get(
            "/points", name="/points", catch_response=True
        ) as response:
            if "Points per club" not in response.text:
                response.failure("Public points page was not displayed")

    @task(1)
    def book_one_place(self):
        welcome = self.show_summary(require_bookable=True)
        booking_link = re.search(r'href="(/book/[^"]+)"', welcome.text)
        if booking_link is None:
            return

        with self.client.get(
            booking_link.group(1),
            name="/book/[competition]/[club]",
            catch_response=True,
        ) as booking_page:
            club = re.search(r'name="club" value="([^"]+)"', booking_page.text)
            competition = re.search(
                r'name="competition"\s+value="([^"]+)"', booking_page.text
            )
            if club is None or competition is None:
                booking_page.failure("Booking form fields were not displayed")
        if club is None or competition is None:
            return

        with self.client.post(
            "/purchasePlaces",
            data={
                "competition": competition.group(1),
                "club": club.group(1),
                "places": "1",
            },
            name="/purchasePlaces",
            catch_response=True,
        ) as result:
            if "Great-booking complete!" not in result.text:
                result.failure("Booking was not completed")

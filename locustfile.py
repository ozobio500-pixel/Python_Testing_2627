from locust import HttpUser, between, task


class BookingUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def index(self):
        self.client.get("/")

    @task(1)
    def login(self):
        self.client.post(
            "/showSummary",
            data={"email": "john@simplylift.co"},
        )

    @task(1)
    def points(self):
        self.client.get("/points")

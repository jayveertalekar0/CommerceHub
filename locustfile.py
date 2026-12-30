from locust import HttpUser, task, between

class CommerceHubUser(HttpUser):
    wait_time = between(1, 2)

    def on_start(self):
        response = self.client.post("/user/login",
                                    data={
                                        "username": "user1@gmail.com",
                                        "password": "user1"
                                    })
        token = response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {token}"}

    @task
    def get_current_user(self):
        self.client.get("/user/me",
                        headers=self.headers)


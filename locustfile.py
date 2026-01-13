from locust import HttpUser, SequentialTaskSet, task, constant_throughput
from faker import Faker

fake = Faker("ru_RU")

class TestRegisterAndAddToCart(SequentialTaskSet):
    def on_start(self):
        self.email = fake.unique.email()
        self.name = fake.first_name()
        self.surname = fake.last_name()
        self.phone = "7" + str(fake.random_number(digits=10, fix_len=True))
        self.password = "Test123!"

        response = self.client.post("/auth/register", json={
            "surname": self.surname,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "password": self.password,
            "role_id": 2
        })

        self.token = response.json().get("access_token")

    @task(5)
    def get_catalog(self):
        self.client.get(
            "/catalog/products",
            headers={"Authorization": f"Bearer {self.token}"}
        )

    @task
    def add_to_cart(self):
        self.client.post(
            "/cart/cart/add",
            json={"variant_id": 14, "quantity": 1},
            headers={"Authorization": f"Bearer {self.token}"}
        )

    @task
    def delete_cart(self):
        self.client.delete(
            "/cart/cart",
            headers={"Authorization": f"Bearer {self.token}"}
        )

    @task(5)
    def get_cart(self):
        self.client.get(
            "/cart/cart",
            headers={"Authorization": f"Bearer {self.token}"}
        )
        self.interrupt() 

class WebsiteUser(HttpUser):
    wait_time = constant_throughput(2)
    tasks = [TestRegisterAndAddToCart]

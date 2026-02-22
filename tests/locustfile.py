from locust import HttpUser, task, between
import random
import uuid

class FinStreamUser(HttpUser):
    wait_time = between(0.01, 0.1)  # Simulates many rapid users

    @task
    def send_transaction(self):
        payload = {
            "transaction_id": str(uuid.uuid4()),
            "user_id": random.randint(1, 1000),
            "amount": random.uniform(10, 100000),
            "merchant": "Amazon",
            "location": "India",
            "payment_method": "Credit Card"
        }
        self.client.post("/transactions", json=payload)
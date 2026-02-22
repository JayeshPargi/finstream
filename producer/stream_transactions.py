import asyncio
import random
import uuid
import httpx

API_URL = "http://127.0.0.1:8000/transactions"

MERCHANTS = ["Amazon", "Flipkart", "Uber", "Zomato", "Swiggy", "Netflix"]
LOCATIONS = ["Mumbai", "Delhi", "Bangalore", "Udaipur", "Hyderabad"]
PAYMENT_METHODS = ["credit_card", "debit_card", "upi", "net_banking"]

async def generate_transaction(client):
    transaction = {
        "transaction_id": str(uuid.uuid4()),
        "user_id": random.randint(1, 1000),
        "amount": round(random.uniform(10, 100000), 2),
        "merchant": random.choice(MERCHANTS),
        "location": random.choice(LOCATIONS),
        "payment_method": random.choice(PAYMENT_METHODS)
    }

    try:
        response = await client.post(API_URL, json=transaction)
        print(f"Sent: {transaction['amount']} | Status: {response.status_code}")
    except Exception as e:
        print("Error:", e)

async def stream_transactions():
    async with httpx.AsyncClient(timeout=5.0) as client:
        while True:
            tasks = [generate_transaction(client) for _ in range(20)]
            await asyncio.gather(*tasks)
            await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(stream_transactions())
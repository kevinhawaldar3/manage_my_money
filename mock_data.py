import random
from datetime import date, timedelta
 
import database
import categorizer
 
SAMPLE_MERCHANTS = [
    ("Walmart", (40, 120)), ("Costco", (60, 220)), ("Shell Gas Station", (25, 60)),
    ("Chipotle", (9, 18)), ("Starbucks", (4, 9)), ("DoorDash", (15, 35)),
    ("Steam", (10, 60)), ("AMC Theatres", (12, 40)), ("Netflix", (15.49, 15.49)),
    ("Spotify", (10.99, 10.99)), ("Planet Fitness", (24.99, 24.99)),
]
 
 
def seed(days=30):
    database.init_db()
    today = date.today()
    for i in range(days):
        d = today - timedelta(days=i)
        for _ in range(random.randint(0, 2)):
            merchant, (low, high) = random.choice(SAMPLE_MERCHANTS)
            amount = round(random.uniform(low, high), 2)
            result = categorizer.categorize_transaction(merchant, amount)
            database.add_transaction(
                date_str=d.isoformat(), merchant=merchant, amount=amount,
                category=result["category"], subcategory=result["subcategory"],
                is_subscription=result["is_subscription"], source="mock",
            )
    print(f"Seeded {days} days of sample transactions into manage_my_money.db")
 
 
if __name__ == "__main__":
    seed()
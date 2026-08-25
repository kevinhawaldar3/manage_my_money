GROCERIES_KEYWORDS = [
    "walmart", "target", "costco", "sams club", "bj's wholesale",
    "kroger", "safewat", "whole foods", "trader joe's", "aldi", "publix",
    "wegmans", "stop & shop", "food lion", "giant food", "meijer", "heb",
    "winco", "sprouts", "meat farms", "grocery"
]

GAS_KEYWORDS = [
    "shell", "chevron", "exxon", "bp", "mobil", "sunoco", "speedway", "circle k",
    "wawa", "7-eleven", "valero", "citgo", "marathon", "gas station"
]

UTILITY_KEYWORDS = [
    "electric", "power company", "water utility", "gas utility",
    "internet", "comcast", "spectrum", "verizon fios", "con edison",
    "national grid", "pseg"
]

DINING_KEYWORDS = [
    "mcdonald's", "starbucks", "chipotle", "doordash", "uber eats",
    "grubhub", "restaurant", "pizza", "taco bell", "wendy's",
    "burger king", "chick-fil-a", "cafe", "coffee", "bar & grill"
]

ENTERTAINMENT_KEYWORDS = [
    "steam", "playstation", "xbox", "nintendo", "amc theatres",
    "regal cinemas", "ticketmaster", "movie", "arcade", "bowling"
]

SUBSCRIPTION_KEYWORDS = [
    "netflix", "hulu", "disney+", "disney plus", "spotify", "apple music", 
    "hbo max", "max.com", "youtube premium", "amazon prime", "playstation plus", 
    "xbox game pass", "planet fitness", "la fitness", "equinox", "crunch fitness", "gym"
]

def _matches_any(text, keywords):
    text_lower = text.lower()
    return any(k in text_lower for k in keywords)

def categorize_transaction(merchant, amount):
    merchant_lower = (merchant or "").lower()
    if _matches_any(merchant_lower, SUBSCRIPTION_KEYWORDS):
        return {"category": "wants", "subcategory": "subscription", "is_subscription": True}

    if _matches_any(merchant_lower, GROCERIES_KEYWORDS):
        return {"category": "needs", "subcategory": "groceries", "is_subscription": False}
    if _matches_any(merchant_lower, GAS_KEYWORDS):
        return {"category": "needs", "subcategory": "gas", "is_subscription": False}
    if _matches_any(merchant_lower, UTILITY_KEYWORDS):
        return {"category": "needs", "subcategory": "utilities", "is_subscription": False}
    if _matches_any(merchant_lower, DINING_KEYWORDS):
        return {"category": "wants", "subcategory": "dining", "is_subscription": False}
    if _matches_any(merchant_lower, ENTERTAINMENT_KEYWORDS):
        return {"category": "wants", "subcategory": "entertainment", "is_subscription": False}
    return {"category": "wants", "subcategory": "other", "is_subscription": False}
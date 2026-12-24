import json
import os
from datetime import datetime, timezone
import requests

PINCODE = os.getenv("PINCODE", "603210")  # Urapakkam / Vandalur
ITEMS = [x.strip() for x in os.getenv("ITEMS", "Onion 1kg, Tomato 1kg, Milk 500ml, Sunflower Oil 1L").split(",") if x.strip()]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Accept-Language": "en-IN,en;q=0.9"
}

def fetch_store_price(store_name, url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            return {"store": store_name, "price": None, "status": "reachable", "url": url}
        return {"store": store_name, "price": None, "status": f"blocked_{resp.status_code}", "url": url}
    except Exception as e:
        return {"store": store_name, "price": None, "status": "error", "error": str(e), "url": url}

def main():
    results = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "pincode": PINCODE,
        "products": {}
    }

    for item in ITEMS:
        q = requests.utils.quote(item)
        results["products"][item] = [
            fetch_store_price("Blinkit", f"https://blinkit.com/s/?q={q}"),
            fetch_store_price("Zepto", f"https://www.zeptonow.com/search?query={q}"),
            fetch_store_price("Swiggy Instamart", f"https://www.swiggy.com/instamart/search?query={q}"),
            fetch_store_price("BigBasket", f"https://www.bigbasket.com/ps/?q={q}"),
            fetch_store_price("JioMart", f"https://www.jiomart.com/search/{q}"),
            fetch_store_price("Amazon", f"https://www.amazon.in/s?k={q}"),
            fetch_store_price("Flipkart", f"https://www.flipkart.com/search?q={q}")
        ]

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("Saved prices.json successfully.")

if __name__ == "__main__":
    main()

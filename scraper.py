import json
import os
import re
from datetime import datetime
from urllib.parse import quote
import requests
from bs4 import BeautifulSoup

PINCODE = os.getenv("PINCODE", "603210")
ITEMS = [x.strip() for x in os.getenv("ITEMS", "Onion 1kg, Tomato 1kg, Milk 500ml, Sunflower Oil 1L").split(",") if x.strip()]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Accept-Language": "en-IN,en;q=0.9"
}

def extract_price(text):
    if not text:
        return None
    m = re.search(r"₹\s*([0-9,]+(?:\.[0-9]{1,2})?)", text)
    if m:
        return float(m.group(1).replace(",", ""))
    return None

def parse_bigbasket(item):
    url = f"https://www.bigbasket.com/ps/?q={quote(item)}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code == 200:
            price = extract_price(r.text)
            if price:
                return {"store": "BigBasket", "price": price, "status": "live", "url": url}
            return {"store": "BigBasket", "price": None, "status": "live_link_only", "url": url}
        return {"store": "BigBasket", "price": None, "status": f"blocked_{r.status_code}", "url": url}
    except Exception as e:
        return {"store": "BigBasket", "price": None, "status": "error", "error": str(e), "url": url}

def parse_jiomart(item):
    url = f"https://www.jiomart.com/search/{quote(item)}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            price = extract_price(soup.get_text(" ", strip=True))
            if price:
                return {"store": "JioMart", "price": price, "status": "live", "url": url}
            return {"store": "JioMart", "price": None, "status": "live_link_only", "url": url}
        return {"store": "JioMart", "price": None, "status": f"blocked_{r.status_code}", "url": url}
    except Exception as e:
        return {"store": "JioMart", "price": None, "status": "error", "error": str(e), "url": url}

def check_store(store_name, url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            return {"store": store_name, "price": None, "status": "live_link_only", "url": url}
        return {"store": store_name, "price": None, "status": f"blocked_{r.status_code}", "url": url}
    except Exception as e:
        return {"store": store_name, "price": None, "status": "error", "error": str(e), "url": url}

def main():
    results = {
        "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "pincode": PINCODE,
        "products": {}
    }
    for item in ITEMS:
        q = quote(item)
        results["products"][item] = [
            parse_bigbasket(item),
            parse_jiomart(item),
            check_store("Blinkit", f"https://blinkit.com/s/?q={q}"),
            check_store("Zepto", f"https://www.zeptonow.com/search?query={q}"),
            check_store("Swiggy Instamart", f"https://www.swiggy.com/instamart/search?query={q}"),
            check_store("Amazon Fresh", f"https://www.amazon.in/s?k={q}&i=nowstore"),
            check_store("Flipkart Grocery", f"https://www.flipkart.com/search?q={q}&marketplace=GROCERY")
        ]
    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("Saved prices.json successfully.")

if __name__ == "__main__":
    main()

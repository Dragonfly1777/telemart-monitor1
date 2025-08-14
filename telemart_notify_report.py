
import requests
from bs4 import BeautifulSoup
import time

TELEGRAM_TOKEN = "7541003451:AAHmJkkci60ykrhocryzmS11PTDHWmcnEOc"
TELEGRAM_CHAT_ID = "671241242"

URLS = [
    "https://telemart.ua/ua/outlet/powersuply/?sort=price",
    "https://telemart.ua/ua/outlet/motherboard"
]

SEEN_FILE = "seen_items.txt"
CHECK_INTERVAL = 300  # 5 минут

def load_seen_items():
    try:
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return set(f.read().splitlines())
    except FileNotFoundError:
        return set()

def save_seen_items(items):
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(items))

def get_discount_items(url):
    response = requests.get(url, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")
    items = []
    for product in soup.select(".products-list-item"):
        name_tag = product.select_one(".product-name a")
        price_tag = product.select_one(".price")
        if name_tag:
            name = name_tag.get_text(strip=True)
            price = price_tag.get_text(strip=True) if price_tag else "Цена не указана"
            link = name_tag["href"]
            if not link.startswith("http"):
                link = "https://telemart.ua" + link
            items.append((name, price, link))
    return items

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "disable_web_page_preview": True}
    requests.post(url, data=data)

def main():
    seen_items = load_seen_items()
    print("✅ Скрипт запущен, идёт мониторинг товаров...")
    while True:
        try:
            new_items = []
            for url in URLS:
                items = get_discount_items(url)
                for name, price, link in items:
                    if link not in seen_items:
                        new_items.append((name, price, link))
                        seen_items.add(link)
            if new_items:
                for name, price, link in new_items:
                    send_telegram_message(f"🔔 Новый товар:\n{name} — {price}\n{link}")
                    print(f"Отправлено: {name} — {price}")
                save_seen_items(seen_items)
            else:
                send_telegram_message("⏳ Нет новых товаров")
                print("⏳ Нет новых товаров")
            time.sleep(CHECK_INTERVAL)
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()

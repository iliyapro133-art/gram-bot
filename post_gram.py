import os
import time
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()

INTERVAL = 300  # ровно 5 минут
MAX_RUN = 5 * 3600 + 25 * 60  # 5 ч 25 мин


def get_price() -> float:
    try:
        r = requests.get(
            "https://tonapi.io/v2/rates",
            params={"tokens": "ton", "currencies": "usd"},
            timeout=15,
        )
        r.raise_for_status()
        rates = r.json().get("rates") or {}
        item = rates.get("TON") or rates.get("GRAM") or next(iter(rates.values()), None)
        if item:
            price = float(item["prices"]["USD"])
            if price > 0:
                return price
    except Exception as e:
        print("TonAPI error:", e, flush=True)

    try:
        r = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={"ids": "the-open-network", "vs_currencies": "usd"},
            timeout=15,
        )
        r.raise_for_status()
        price = float(r.json()["the-open-network"]["usd"])
        if price > 0:
            return price
    except Exception as e:
        print("CoinGecko error:", e, flush=True)

    try:
        r = requests.get(
            "https://api.coinbase.com/v2/prices/TON-USD/spot",
            timeout=15,
        )
        r.raise_for_status()
        price = float(r.json()["data"]["amount"])
        if price > 0:
            return price
    except Exception as e:
        print("Coinbase error:", e, flush=True)

    raise RuntimeError("Price fetch failed")


def send_price(price: float) -> None:
    r = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={
            "chat_id": CHANNEL_ID,
            "text": f"{price:.2f}$",
            "disable_notification": True,
        },
        timeout=15,
    )
    r.raise_for_status()
    print(f"Sent: {price:.2f}$", flush=True)


def post_with_retry() -> None:
    for attempt in range(3):
        try:
            price = get_price()
            send_price(price)
            return
        except Exception as e:
            print(f"Attempt {attempt + 1} failed:", e, flush=True)
            time.sleep(10)


def sleep_to_next_slot() -> None:
    wait = INTERVAL - (time.time() % INTERVAL)
    if wait < 10:
        wait += INTERVAL
    time.sleep(wait)


if __name__ == "__main__":
    start = time.time()
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        post_with_retry()

    while time.time() - start < MAX_RUN:
        sleep_to_next_slot()
        if time.time() - start >= MAX_RUN:
            break
        post_with_retry()

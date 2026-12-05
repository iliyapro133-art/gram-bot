import os
import time
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()

INTERVAL_SEC = 300  # ровно 5 минут
POSTS_PER_RUN = 12  # 12 постов за цикл (1 час)


def get_price() -> float:
    headers = {"Cache-Control": "no-cache"}
    try:
        r = requests.get(
            "https://tonapi.io/v2/rates?tokens=ton&currencies=usd",
            headers=headers,
            timeout=15,
        )
        r.raise_for_status()
        rates = r.json().get("rates") or {}
        item = rates.get("TON") or rates.get("GRAM") or next(iter(rates.values()), None)
        price = float(item["prices"]["USD"])
        if price > 0:
            return price
    except Exception:
        pass

    try:
        r = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={"ids": "the-open-network", "vs_currencies": "usd"},
            headers=headers,
            timeout=15,
        )
        r.raise_for_status()
        price = float(r.json()["the-open-network"]["usd"])
        if price > 0:
            return price
    except Exception:
        pass

    r = requests.get(
        "https://api.ston.fi/v1/assets/EQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAM9c",
        headers=headers,
        timeout=15,
    )
    r.raise_for_status()
    return float(r.json()["asset"]["dex_price_usd"])


def send_price(price: float) -> None:
    text = f"{price:.2f}$"
    resp = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": CHANNEL_ID, "text": text, "disable_notification": True},
        timeout=15,
    )
    resp.raise_for_status()
    print(f"Sent: {text}", flush=True)


next_tick = time.monotonic()
for i in range(POSTS_PER_RUN):
    try:
        price = get_price()
        send_price(price)
    except Exception as e:
        print(f"Error #{i + 1}: {e}", flush=True)

    if i < POSTS_PER_RUN - 1:
        next_tick += INTERVAL_SEC
        sleep_for = next_tick - time.monotonic()
        if sleep_for > 0:
            time.sleep(sleep_for)

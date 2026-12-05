import os
from datetime import datetime, timedelta, timezone
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()  # например: @my_gram_channel
MESSAGE_ID = os.environ.get("MESSAGE_ID", "").strip()  # необязательно
CONTRACT = "EQC47093oX5Xhb0xuk2lCr2RhS8rj-vul61u4W2UH5ORmG_O"


def fmt_num(value: float, digits: int = 2) -> str:
    return f"{value:,.{digits}f}".replace(",", " ")


def get_gram_data() -> dict:
    r = requests.get(
        f"https://api.dexscreener.com/latest/dex/tokens/{CONTRACT}",
        timeout=15,
    )
    r.raise_for_status()
    pairs = r.json().get("pairs") or []
    if not pairs:
        raise RuntimeError("Торговая пара GRAM не найдена")
    return max(pairs, key=lambda p: float((p.get("liquidity") or {}).get("usd") or 0))


def get_fiat_rates() -> tuple[float | None, float | None]:
    try:
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10)
        r.raise_for_status()
        rates = r.json().get("rates") or {}
        byn = rates.get("BYN")
        rub = rates.get("RUB")
        return (float(byn) if byn else None, float(rub) if rub else None)
    except Exception:
        return None, None


def build_text(pair: dict, byn_rate: float | None, rub_rate: float | None) -> str:
    price_usd = float(pair["priceUsd"])
    change_1h = float((pair.get("priceChange") or {}).get("h1") or 0)
    change_24h = float((pair.get("priceChange") or {}).get("h24") or 0)
    vol_24h = float((pair.get("volume") or {}).get("h24") or 0)
    quote_symbol = (pair.get("quoteToken") or {}).get("symbol", "")
    price_native = pair.get("priceNative")

    arrow_24h = "🟢 ▲" if change_24h >= 0 else "🔴 ▼"
    arrow_1h = "🟢" if change_1h >= 0 else "🔴"

    lines = [
        "💎 <b>Курс GRAM (TON)</b>",
        "",
        f"💵 <b>1 GRAM:</b> <code>${price_usd:.6f}</code>",
    ]

    if quote_symbol == "TON" and price_native:
        lines.append(f"🔷 <b>В TON:</b> <code>{float(price_native):.6f} TON</code>")

    k_usd = price_usd * 1000
    fiat_parts = [f"${fmt_num(k_usd, 2)}"]
    if byn_rate:
        fiat_parts.append(f"{fmt_num(k_usd * byn_rate, 2)} BYN")
    if rub_rate:
        fiat_parts.append(f"{fmt_num(k_usd * rub_rate, 0)} ₽")
    lines.append(f"📦 <b>1 000 GRAM:</b> " + " · ".join(fiat_parts))

    lines.extend([
        "",
        f"⏱ <b>За 1ч:</b> {arrow_1h} <b>{change_1h:+.2f}%</b>",
        f"📊 <b>За 24ч:</b> {arrow_24h} <b>{change_24h:+.2f}%</b>",
        f"💧 <b>Объём 24ч:</b> ${fmt_num(vol_24h, 0)}",
    ])

    now_minsk = datetime.now(timezone(timedelta(hours=3))).strftime("%d.%m.%Y %H:%M")
    lines.extend([
        "",
        f"🕒 Обновлено: {now_minsk} (Минск)",
        "⭐ Поддержи канал звёздочкой, если полезно!",
    ])
    return "\n".join(lines)


def send_or_edit(text: str) -> None:
    base_url = f"https://api.telegram.org/bot{BOT_TOKEN}"
    if MESSAGE_ID:
        resp = requests.post(
            f"{base_url}/editMessageText",
            json={
                "chat_id": CHANNEL_ID,
                "message_id": int(MESSAGE_ID),
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=15,
        )
        if resp.status_code == 400 and "message is not modified" in resp.text:
            print("Цена не изменилась, пропуск.")
            return
        resp.raise_for_status()
        print("Пост обновлён.")
    else:
        resp = requests.post(
            f"{base_url}/sendMessage",
            json={
                "chat_id": CHANNEL_ID,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=15,
        )
        resp.raise_for_status()
        msg_id = resp.json()["result"]["message_id"]
        print(f"Пост отправлен! message_id = {msg_id}")


if __name__ == "__main__":
    pair = get_gram_data()
    byn_rate, rub_rate = get_fiat_rates()
    post_text = build_text(pair, byn_rate, rub_rate)
    send_or_edit(post_text)

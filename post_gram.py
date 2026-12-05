import time

INTERVAL = 300  # ровно 5 минут
MAX_RUN = 5 * 3600 + 25 * 60  # 5 ч 25 мин

def sleep_to_next_slot():
    wait = INTERVAL - (time.time() % INTERVAL)
    if wait < 10:
        wait += INTERVAL
    time.sleep(wait)

def post_with_retry():
    for _ in range(2):
        try:
            price = get_price()
            requests.post(
                f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                json={
                    "chat_id": CHANNEL_ID,
                    "text": f"{price:.2f}$",
                    "disable_notification": True,
                },
                timeout=15,
            ).raise_for_status()
            return
        except Exception as e:
            print("Retry:", e)
            time.sleep(10)

if __name__ == "__main__":
    start = time.time()
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        post_with_retry()

    while time.time() - start < MAX_RUN:
        sleep_to_next_slot()
        if time.time() - start >= MAX_RUN:
            break
        post_with_retry()

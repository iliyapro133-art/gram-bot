name: Update GRAM Price

on:
  schedule:
    # Сейчас: каждый час в :00 минут.
    # Раз в 3 часа: "0 */3 * * *"
    # Каждые 15 минут: "*/15 * * * *"
    - cron: "0 * * * *"
  workflow_dispatch: # кнопка ручного запуска для проверки

jobs:
  post-price:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install requests
        run: pip install requests

      - name: Run bot script
        env:
          BOT_TOKEN: ${{ secrets.BOT_TOKEN }}
          CHANNEL_ID: ${{ secrets.CHANNEL_ID }}
          MESSAGE_ID: ${{ secrets.MESSAGE_ID }}
        run: python post_gram.py

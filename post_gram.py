name: Update Gram Price

on:
  push:
  workflow_dispatch:
  schedule:
    - cron: "0 */4 * * *"

concurrency:
  group: gram-price-loop
  cancel-in-progress: true

jobs:
  post-price:
    runs-on: ubuntu-latest
    timeout-minutes: 340
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install requests
      - name: Run bot
        env:
          BOT_TOKEN: ${{ secrets.BOT_TOKEN }}
          CHANNEL_ID: ${{ secrets.CHANNEL_ID }}
        run: python post_gram.py

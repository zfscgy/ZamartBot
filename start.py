from pathlib import Path
import dotenv
import os

from telegram_bot.run_bot import run_bot

dotenv.load_dotenv()


Path(".data").mkdir(parents=True, exist_ok=True)
Path(".data/chain_analysis").mkdir(parents=True, exist_ok=True)
Path(".data/telegram_bot").mkdir(parents=True, exist_ok=True)


TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if __name__ == "__main__":
    run_bot(TELEGRAM_BOT_TOKEN)

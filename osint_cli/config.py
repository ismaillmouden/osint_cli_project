from pathlib import Path

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36 OSINT-CLI/1.0"
RATE_LIMIT_DELAY = 1.5  # seconds between requests
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
LAST_INVESTIGATION = DATA_DIR / "last_investigation.json"
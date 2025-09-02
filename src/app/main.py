# src/app/main.py
from src.app.logging_setup import setup_logging
from src.app.cli import app

def _load_env():
    try:
        from dotenv import load_dotenv
        load_dotenv()  # загрузит .env из корня проекта
    except Exception:
        pass

def main():
    _load_env()
    setup_logging()
    app()

if __name__ == "__main__":
    main()

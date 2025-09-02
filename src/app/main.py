from src.app.logging_setup import setup_logging
from src.app.cli import app

def main():
    setup_logging()
    app()

if __name__ == "__main__":
    main()

"""
run.py — Start the VideoDrop Flask server.
Usage: python run.py
"""
from app import create_app
from config import Config

app = create_app()

if __name__ == "__main__":
    cfg = Config()
    app.run(
        host  = cfg.HOST,
        port  = cfg.PORT,
        debug = cfg.DEBUG,
    )

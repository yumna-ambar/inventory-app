import os
BASE = os.path.abspath(os.path.dirname(__file__))

def _db_uri():
    url = os.environ.get("DATABASE_URL")
    if url:
        # Render/Heroku style URLs start with postgres://, SQLAlchemy needs postgresql://
        return url.replace("postgres://", "postgresql://", 1)
    return "sqlite:///" + os.path.join(BASE, "inventory.db")

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = _db_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

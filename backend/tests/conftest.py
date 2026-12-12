import os
import shutil
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_svc.db"
os.environ["LLM_PROVIDER"] = "demo"
os.environ["IMAGE_PROVIDER"] = "svg"
os.environ["MEDIA_DIR"] = "test_media"

import pytest
from fastapi.testclient import TestClient

from app.db import Base, SessionLocal, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    shutil.rmtree(Path("test_media"), ignore_errors=True)
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

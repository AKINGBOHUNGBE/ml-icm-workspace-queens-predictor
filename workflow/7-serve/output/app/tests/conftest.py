import sys
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP))


@pytest.fixture(scope="session")
def predictor():
    from serving.main import predictor
    return predictor


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient
    from serving.main import app
    return TestClient(app)

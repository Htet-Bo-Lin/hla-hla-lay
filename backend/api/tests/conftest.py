"""
Pytest Fixtures for Hla Hla Lay Backend Test Suite
"""
import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

# Ensure backend/api is on sys.path
backend_api_path = Path(__file__).resolve().parent.parent
if str(backend_api_path) not in sys.path:
    sys.path.insert(0, str(backend_api_path))

from main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client

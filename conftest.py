import pytest
import requests
from typing import Dict, Any


@pytest.fixture(scope="session")
def base_url() -> str:
    """Base URL for CoinGecko API"""
    return "https://api.coingecko.com/api/v3"


@pytest.fixture(scope="session")
def api_client(base_url: str):
    """API client with session"""
    session = requests.Session()
    session.headers.update({
        "Accept": "application/json",
        "Content-Type": "application/json"
    })

    class APIClient:
        def __init__(self, base_url: str, session: requests.Session):
            self.base_url = base_url
            self.session = session

        def get(self, endpoint: str, params: Dict = None) -> requests.Response:
            """Perform GET request"""
            url = f"{self.base_url}{endpoint}"
            response = self.session.get(url, params=params, timeout=10)
            return response

        def post(self, endpoint: str, data: Dict = None) -> requests.Response:
            """Perform POST request"""
            url = f"{self.base_url}{endpoint}"
            response = self.session.post(url, json=data, timeout=10)
            return response

    client = APIClient(base_url, session)
    yield client
    session.close()


@pytest.fixture
def sample_coin_ids():
    """Common cryptocurrency IDs for testing"""
    return ["bitcoin", "ethereum", "cardano", "solana"]


@pytest.fixture
def valid_currencies():
    """Valid currency codes"""
    return ["usd", "eur", "gbp", "jpy"]


@pytest.fixture
def invalid_coin_id():
    """Invalid coin ID for negative testing"""
    return "this_coin_does_not_exist_123456"
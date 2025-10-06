# CoinGecko API Test Automation

API test automation framework using Pytest and Requests for CoinGecko cryptocurrency API.

## API Information

**API**: CoinGecko API v3  
**Base URL**: https://api.coingecko.com/api/v3  
**Documentation**: https://www.coingecko.com/en/api/documentation  


## GIF

![Test Execution Demo](demo.gif)

## Test Cases

| Test ID | Test Name | Endpoint | Method | Description | Expected Result |
|---------|-----------|----------|--------|-------------|-----------------|
| TC001 | Get Coins List | `/coins/list` | GET | Retrieve list of all available cryptocurrencies | Status 200, valid JSON, non-empty array with id, symbol, name fields |
| TC002 | Get Coin Details | `/coins/{id}` | GET | Get detailed information for specific coins (Bitcoin, Ethereum, Cardano, Solana) | Status 200, correct coin data, market_data present, prices are positive numbers |
| TC003 | Invalid Coin ID | `/coins/{invalid_id}` | GET | Test error handling for non-existent coin | Status 404, error message present |
| TC004 | Get Multiple Prices | `/simple/price` | GET | Get prices for multiple coins in multiple currencies | Status 200, all requested coins and currencies present, prices are positive |
| TC005 | Get Price with Market Data | `/simple/price` | GET | Get price with additional market metrics | Status 200, price, market cap, volume, and 24h change included |
| TC006 | Search Coins | `/search` | GET | Search coins by query string | Status 200, results contain expected coin |
| TC007 | Search Empty Query | `/search?query=` | GET | Test search with empty query | Status 200, proper response structure |

## Repository Structure

```
API_test/
├── helpers/
│   ├── __init__.py
│   └── validators.py          # Validation functions
├── tests/
│   ├── __init__.py
│   └── test_coins_api.py      # Test cases
├── conftest.py                 # Pytest fixtures
├── pytest.ini                  # Pytest configuration
├── requirements.txt            # Dependencies
└── README.md
```

## Installation

1. Clone repository
```bash
git clone https://github.com/FedorGra/coingecko-api-tests.git
cd coingecko-api-tests
```

2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate 
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test
pytest tests/test_coins_api.py::TestCoinDetailsAPI -v

# Generate HTML report
pytest --html=report.html --self-contained-html
```

## Validations Used

### 1. Status Code Validation
**What**: Checks HTTP response status code  
**Why**: Ensures API responds correctly (200 for success, 404 for not found)  
**Where**: All tests

### 2. JSON Response Validation
**What**: Verifies response is valid JSON format  
**Why**: API contract requires JSON responses  
**Where**: All tests

### 3. Response Time Validation
**What**: Checks response time is under 3-5 seconds  
**Why**: Ensures acceptable API performance  
**Where**: TC001, TC002, TC004, TC006

### 4. Required Fields Validation
**What**: Verifies all mandatory fields are present  
**Why**: Ensures complete data in response  
**Where**: TC001, TC002, TC005, TC006

### 5. Data Type Validation
**What**: Checks fields have correct data types (string, number, object)  
**Why**: Type mismatches cause errors in client applications  
**Where**: TC002, TC005

### 6. Positive Number Validation
**What**: Ensures prices and market data are positive numbers  
**Why**: Negative prices are logically impossible, validates data integrity  
**Where**: TC002, TC004, TC005

### 7. Non-Empty Array Validation
**What**: Checks arrays contain at least one element  
**Why**: Empty lists may indicate API issues  
**Where**: TC001, TC006

### 8. JSON Schema Validation
**What**: Validates complete response structure against schema  
**Why**: Comprehensive check of entire response format  
**Where**: TC001

### 9. Error Response Validation
**What**: Checks error responses have proper structure  
**Why**: Ensures consistent error handling  
**Where**: TC003

### 10. Business Logic Validation
**What**: Verifies data correctness (e.g., correct coin returned)  
**Why**: Ensures API returns semantically correct data  
**Where**: TC002, TC004, TC006

## Pytest Parametrize Usage

Parametrize is used to run the same test with different data sets, reducing code duplication while increasing coverage.

**Example from TC002:**
```python
@pytest.mark.parametrize("coin_id,expected_symbol", [
    ("bitcoin", "btc"),
    ("ethereum", "eth"),
    ("cardano", "ada"),
    ("solana", "sol"),
])
def test_get_coin_details_parametrized(self, api_client, coin_id, expected_symbol):
    # Single test function runs 4 times with different parameters
```

**Benefits:**
- One test function → multiple test executions
- Easy to add new test data
- Better test reports (shows each parameter combination)
- Reduces code duplication
- Maintains high test coverage

**Results:**
- 7 test functions
- 15+ actual test executions
- High coverage with minimal code

## Technologies Used

- Python 3.8+
- Pytest 7.4.3
- Requests 2.31.0
- jsonschema 4.19.1

## Notes

- Tests use CoinGecko's API (no authentication required)
- Some tests use parametrization to test multiple scenarios efficiently
- All validations are designed to catch common API issues

---
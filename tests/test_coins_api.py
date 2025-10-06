import pytest
from helpers.validators import APIValidators, SchemaValidators


class TestCoinsListAPI:
    """Test suite for /coins/list endpoint"""

    def test_get_coins_list_success(self, api_client):
        """
        Verify successful retrieval of all coins list

        Validations:
        - Status code is 200
        - Response is valid JSON
        - Response time is acceptable
        - Response is a non-empty array
        - Each coin has required fields: id, symbol, name
        """
        # Act
        response = api_client.get("/coins/list")
        data = response.json()

        # Assert
        APIValidators.validate_status_code(response, 200)
        APIValidators.validate_json_response(response)
        APIValidators.validate_response_time(response, max_time_ms=5000)
        APIValidators.validate_array_not_empty(data, "coins list")

        # Validate first coin structure
        first_coin = data[0]
        APIValidators.validate_required_fields(first_coin, ["id", "symbol", "name"])
        SchemaValidators.validate_schema(first_coin, SchemaValidators.COIN_SCHEMA)

        print(f"\n Successfully retrieved {len(data)} coins")
        print(f"   Sample coin: {first_coin['name']} ({first_coin['symbol'].upper()})")


class TestCoinDetailsAPI:
    """Test suite for /coins/{id} endpoint"""

    @pytest.mark.parametrize("coin_id,expected_symbol", [
        ("bitcoin", "btc"),
        ("ethereum", "eth"),
        ("cardano", "ada"),
        ("solana", "sol"),
    ])
    def test_get_coin_details_parametrized(self, api_client, coin_id, expected_symbol):
        """
        TC002: Verify coin details retrieval for multiple cryptocurrencies

        Validations:
        - Status code is 200
        - Response contains correct coin ID and symbol
        - Market data is present and valid
        - Current price exists and is positive
        - Market cap exists and is positive
        """
        # Act
        response = api_client.get(f"/coins/{coin_id}")
        data = response.json()

        # Assert - Basic validations
        APIValidators.validate_status_code(response, 200)
        APIValidators.validate_json_response(response)
        APIValidators.validate_response_time(response)

        # Assert - Data structure
        APIValidators.validate_required_fields(
            data,
            ["id", "symbol", "name", "market_data"]
        )

        # Assert - Correct coin returned
        assert data["id"] == coin_id, \
            f"Expected coin ID '{coin_id}', got '{data['id']}'"
        assert data["symbol"].lower() == expected_symbol, \
            f"Expected symbol '{expected_symbol}', got '{data['symbol']}'"

        # Assert - Market data validation
        market_data = data["market_data"]
        assert "current_price" in market_data, "current_price missing in market_data"
        assert "market_cap" in market_data, "market_cap missing in market_data"

        # Validate price is positive number
        if "usd" in market_data["current_price"]:
            price_usd = market_data["current_price"]["usd"]
            APIValidators.validate_positive_number(price_usd, "USD price")

        print(f" {data['name']} ({data['symbol'].upper()}) details validated")

    def test_get_coin_details_invalid_id(self, api_client, invalid_coin_id):
        """
        TC003: Verify error handling for non-existent coin ID (Negative Test)

        Validations:
        - Status code is 404
        - Response is valid JSON
        - Error message is present
        """
        # Act
        response = api_client.get(f"/coins/{invalid_coin_id}")

        # Assert
        APIValidators.validate_status_code(response, 404)
        APIValidators.validate_json_response(response)

        data = response.json()
        APIValidators.validate_error_response(data)

        print(f" Correctly handled invalid coin ID: {invalid_coin_id}")


class TestCoinPricesAPI:
    """Test suite for /simple/price endpoint"""

    @pytest.mark.parametrize("coin_ids,currencies", [
        (["bitcoin"], ["usd"]),
        (["ethereum"], ["usd", "eur"]),
        (["bitcoin", "ethereum"], ["usd", "eur", "gbp"]),
        (["cardano", "solana"], ["usd"]),
    ])
    def test_get_multiple_prices_parametrized(self, api_client, coin_ids, currencies):
        """
        TC004: Verify price retrieval for multiple coins and currencies

        Validations:
        - Status code is 200
        - Response contains all requested coins
        - Each coin has all requested currency prices
        - All prices are positive numbers
        - Response time is acceptable
        """
        # Arrange
        params = {
            "ids": ",".join(coin_ids),
            "vs_currencies": ",".join(currencies)
        }

        # Act
        response = api_client.get("/simple/price", params=params)
        data = response.json()

        # Assert - Basic validations
        APIValidators.validate_status_code(response, 200)
        APIValidators.validate_json_response(response)
        APIValidators.validate_response_time(response, max_time_ms=5000)
        APIValidators.validate_non_empty(data)

        # Assert - All requested coins present
        for coin_id in coin_ids:
            assert coin_id in data, f"Coin '{coin_id}' not in response"

            # Assert - All requested currencies present for each coin
            for currency in currencies:
                assert currency in data[coin_id], \
                    f"Currency '{currency}' not found for {coin_id}"

                # Assert - Price is valid positive number
                price = data[coin_id][currency]
                APIValidators.validate_positive_number(
                    price,
                    f"{coin_id} price in {currency.upper()}"
                )

        print(f" Validated prices for {len(coin_ids)} coin(s) in {len(currencies)} currency(ies)")
        for coin_id in coin_ids:
            print(f"   {coin_id}: {data[coin_id]}")

    def test_get_price_with_additional_data(self, api_client):
        """
        TC005: Verify price retrieval with additional market data

        Validations:
        - Status code is 200
        - Response contains price
        - Market cap is included and valid
        - 24h volume is included and valid
        - 24h change percentage is included
        """
        # Arrange
        params = {
            "ids": "bitcoin",
            "vs_currencies": "usd",
            "include_market_cap": "true",
            "include_24hr_vol": "true",
            "include_24hr_change": "true"
        }

        # Act
        response = api_client.get("/simple/price", params=params)
        data = response.json()

        # Assert
        APIValidators.validate_status_code(response, 200)
        APIValidators.validate_json_response(response)

        bitcoin_data = data["bitcoin"]

        # Assert - All additional fields present
        required_fields = [
            "usd",
            "usd_market_cap",
            "usd_24h_vol",
            "usd_24h_change"
        ]
        APIValidators.validate_required_fields(bitcoin_data, required_fields)

        # Assert - All values are numeric
        for field in required_fields:
            assert isinstance(bitcoin_data[field], (int, float)), \
                f"{field} should be numeric, got {type(bitcoin_data[field])}"

        # Assert - Market cap and volume are positive
        APIValidators.validate_positive_number(
            bitcoin_data["usd_market_cap"],
            "market_cap"
        )
        APIValidators.validate_positive_number(
            bitcoin_data["usd_24h_vol"],
            "24h_volume"
        )

        print(f" Bitcoin market data validated:")
        print(f"   Price: ${bitcoin_data['usd']:,.2f}")
        print(f"   Market Cap: ${bitcoin_data['usd_market_cap']:,.0f}")
        print(f"   24h Volume: ${bitcoin_data['usd_24h_vol']:,.0f}")
        print(f"   24h Change: {bitcoin_data['usd_24h_change']:.2f}%")


class TestSearchAPI:
    """Test suite for /search endpoint"""

    @pytest.mark.parametrize("query,expected_in_results", [
        ("bitcoin", "bitcoin"),
        ("eth", "ethereum"),
        ("BTC", "bitcoin"),
        ("cardano", "cardano"),
    ])
    def test_search_coins_parametrized(self, api_client, query, expected_in_results):
        """
        TC006: Verify coin search functionality with various queries

        Validations:
        - Status code is 200
        - Response contains 'coins' array
        - Search results are not empty
        - Expected coin is in results
        - Each result has required fields
        """
        # Arrange
        params = {"query": query}

        # Act
        response = api_client.get("/search", params=params)
        data = response.json()

        # Assert
        APIValidators.validate_status_code(response, 200)
        APIValidators.validate_json_response(response)
        APIValidators.validate_response_time(response)

        # Assert - Response structure
        assert "coins" in data, "Response should contain 'coins' field"
        coins = data["coins"]
        APIValidators.validate_array_not_empty(coins, "search results")

        # Assert - Expected coin in results
        coin_ids = [coin["id"] for coin in coins]
        assert expected_in_results in coin_ids, \
            f"Expected '{expected_in_results}' in search results for query '{query}'"

        # Assert - First result structure
        first_result = coins[0]
        required_fields = ["id", "name", "symbol", "market_cap_rank"]
        APIValidators.validate_required_fields(first_result, required_fields)

        print(f" Search for '{query}' returned {len(coins)} results")
        print(f"   Found '{expected_in_results}' in results")

    def test_search_empty_query(self, api_client):
        """
        TC007: Verify search behavior with empty query (Edge Case)

        Validations:
        - Status code is 200
        - Response is valid JSON
        - Response structure is correct
        """
        # Arrange
        params = {"query": ""}

        # Act
        response = api_client.get("/search", params=params)
        data = response.json()

        # Assert
        APIValidators.validate_status_code(response, 200)
        APIValidators.validate_json_response(response)

        # Response should have proper structure even with empty query
        assert "coins" in data, "Response should contain 'coins' field"

        print(f" Empty query handled correctly")
        print(f"   Returned {len(data.get('coins', []))} results")
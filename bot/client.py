"""
Binance Futures Testnet API client wrapper.
Handles authentication, request signing, and all API interactions.
"""

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot")

# Binance Futures Testnet / Demo Trading base URL
# The new Demo Trading endpoint is: https://testnet.binancefuture.com
# Alternative endpoint: https://demo-fapi.binance.com (used by Binance Demo Trading)
TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Custom exception for Binance API client errors."""

    def __init__(self, status_code: int, error_code: int, message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        super().__init__(f"Binance API Error [{error_code}]: {message} (HTTP {status_code})")


class BinanceClient:
    """
    Wrapper for Binance Futures Testnet REST API.

    Handles HMAC-SHA256 request signing, error handling,
    and provides methods for common API operations.
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = TESTNET_BASE_URL):
        """
        Initialize the Binance API client.

        Args:
            api_key: Binance Testnet API key.
            api_secret: Binance Testnet API secret.
            base_url: API base URL (defaults to testnet).
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret are required. Check your .env file.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

        logger.info(f"BinanceClient initialized (base_url={self.base_url})")

    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """
        Generate HMAC-SHA256 signature for the request.

        Args:
            params: Dictionary of query parameters.

        Returns:
            Hex-encoded signature string.
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        logger.debug(f"Signature generated for query: {query_string[:80]}...")
        return signature

    def _get_timestamp(self) -> int:
        """Get current timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False,
    ) -> Dict[str, Any]:
        """
        Make an authenticated API request.

        Args:
            method: HTTP method ('GET', 'POST', 'DELETE').
            endpoint: API endpoint path (e.g., '/fapi/v1/order').
            params: Query parameters.
            signed: Whether the request requires HMAC signing.

        Returns:
            Parsed JSON response.

        Raises:
            BinanceClientError: On API error responses.
            requests.RequestException: On network failures.
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            params["recvWindow"] = 5000
            params["signature"] = self._generate_signature(params)

        logger.debug(f"API Request: {method} {endpoint}")
        logger.debug(f"Parameters: { {k: v for k, v in params.items() if k != 'signature'} }")

        try:
            response = self.session.request(method, url, params=params, timeout=10)

            logger.debug(f"API Response: HTTP {response.status_code}")
            logger.debug(f"Response Body: {response.text[:500]}")

            if response.status_code >= 400:
                error_data = response.json() if response.text else {}
                error_code = error_data.get("code", -1)
                error_msg = error_data.get("msg", "Unknown error")
                raise BinanceClientError(response.status_code, error_code, error_msg)

            return response.json()

        except requests.exceptions.Timeout:
            logger.error(f"Request timed out: {method} {endpoint}")
            raise
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error: {method} {endpoint}. Check your network.")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {method} {endpoint} — {e}")
            raise

    # ─────────────────────────── Public API Methods ───────────────────────────

    def ping(self) -> bool:
        """
        Test connectivity to the API.

        Returns:
            True if the API is reachable.
        """
        try:
            self._request("GET", "/fapi/v1/ping")
            logger.info("API ping successful — connection is alive.")
            return True
        except Exception as e:
            logger.error(f"API ping failed: {e}")
            return False

    def get_server_time(self) -> int:
        """
        Get the Binance server time.

        Returns:
            Server timestamp in milliseconds.
        """
        data = self._request("GET", "/fapi/v1/time")
        return data.get("serverTime", 0)

    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        """
        Get the latest price for a symbol.

        Args:
            symbol: Trading pair (e.g., 'BTCUSDT').

        Returns:
            Ticker price data.
        """
        data = self._request("GET", "/fapi/v1/ticker/price", params={"symbol": symbol})
        logger.info(f"Current {symbol} price: {data.get('price', 'N/A')}")
        return data

    def get_account_info(self) -> Dict[str, Any]:
        """
        Get current account information.

        Returns:
            Account data including balances and positions.
        """
        return self._request("GET", "/fapi/v2/account", signed=True)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Place a new order on Binance Futures Testnet.

        Args:
            symbol: Trading pair (e.g., 'BTCUSDT').
            side: Order side ('BUY' or 'SELL').
            order_type: Order type ('MARKET', 'LIMIT', 'STOP_LIMIT').
            quantity: Order quantity.
            price: Limit price (required for LIMIT/STOP_LIMIT).
            stop_price: Stop trigger price (required for STOP_LIMIT).
            time_in_force: Time-in-force (default 'GTC' for LIMIT).

        Returns:
            Order response from Binance API.

        Raises:
            BinanceClientError: On API errors.
        """
        # Map STOP_LIMIT to Binance's expected 'STOP' type
        binance_type = "STOP" if order_type == "STOP_LIMIT" else order_type

        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": binance_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force or "GTC"

        elif order_type == "STOP_LIMIT":
            params["price"] = price
            params["stopPrice"] = stop_price
            params["timeInForce"] = time_in_force or "GTC"

        logger.info(
            f"Placing {order_type} {side} order: "
            f"{quantity} {symbol} @ {'MARKET' if order_type == 'MARKET' else price}"
        )

        response = self._request("POST", "/fapi/v1/order", params=params, signed=True)

        logger.info(
            f"Order placed successfully! "
            f"OrderId={response.get('orderId')} "
            f"Status={response.get('status')}"
        )

        return response

    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get all open orders.

        Args:
            symbol: Optional symbol filter.

        Returns:
            List of open orders.
        """
        params = {}
        if symbol:
            params["symbol"] = symbol

        return self._request("GET", "/fapi/v1/openOrders", params=params, signed=True)

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an existing order.

        Args:
            symbol: Trading pair.
            order_id: Order ID to cancel.

        Returns:
            Cancellation response.
        """
        params = {"symbol": symbol, "orderId": order_id}
        response = self._request("DELETE", "/fapi/v1/order", params=params, signed=True)
        logger.info(f"Order {order_id} cancelled successfully.")
        return response

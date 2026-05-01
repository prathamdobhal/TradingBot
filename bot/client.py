import os
import time
import hmac
import hashlib
import requests
from dotenv import load_dotenv
from bot.logging_config import setup_logger

load_dotenv()
logger = setup_logger(__name__)

BASE_URL = "https://testnet.binancefuture.com"  # Testnet URL — hardcoded so it never goes to real Binance


class BinanceClient:
    """
    Makes signed HTTP requests directly to Binance Futures Testnet.
    Bypasses python-binance URL issues entirely.
    """

    def __init__(self):
        self.api_key    = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise EnvironmentError("API keys missing from .env file!")

        # Test connection immediately so we know keys work
        self._test_connection()

    def _sign(self, params: dict) -> dict:
        """
        Adds a signature to request params — required by Binance for all order calls.
        Uses HMAC-SHA256 with your secret key.
        """
        # Add timestamp (Binance requires this)
        params["timestamp"] = int(time.time() * 1000)

        # Build the query string e.g. "symbol=BTCUSDT&side=BUY&..."
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])

        # Create the signature
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

        params["signature"] = signature
        return params

    def _headers(self) -> dict:
        """Returns auth headers with your API key."""
        return {"X-MBX-APIKEY": self.api_key}

    def post(self, endpoint: str, params: dict) -> dict:
        """
        Makes a signed POST request to the testnet.
        Used for placing orders.
        """
        url = BASE_URL + endpoint
        signed_params = self._sign(params)

        logger.debug(f"POST {url} | params={params}")
        response = requests.post(url, params=signed_params, headers=self._headers())

        data = response.json()
        logger.debug(f"Response: {data}")

        # If Binance returns an error code, raise it
        if "code" in data and data["code"] != 200:
            raise Exception(f"Binance error {data['code']}: {data.get('msg', 'Unknown error')}")

        return data

    def _test_connection(self):
        """Pings testnet to confirm keys are valid before placing any order."""
        try:
            url = BASE_URL + "/fapi/v2/account"
            params = self._sign({})
            response = requests.get(url, params=params, headers=self._headers())
            data = response.json()

            if "code" in data:
                raise Exception(f"Auth failed: {data.get('msg')}")

            logger.info("Connected to Binance Futures Testnet ✓")

        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            raise
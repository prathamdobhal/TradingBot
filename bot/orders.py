from typing import Optional
from bot.logging_config import setup_logger

logger = setup_logger(__name__)


class OrderManager:
    """Places orders using direct REST calls via BinanceClient."""

    def __init__(self, client):
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
    ) -> dict:

        logger.info(
            f"Placing order → symbol={symbol} | side={side} | "
            f"type={order_type} | qty={quantity} | price={price}"
        )

        if order_type == "MARKET":
            return self._market_order(symbol, side, quantity)
        elif order_type == "LIMIT":
            return self._limit_order(symbol, side, quantity, price)
        elif order_type == "STOP_MARKET":
            return self._stop_market_order(symbol, side, quantity, stop_price)
        else:
            raise ValueError(f"Unknown order type: {order_type}")

    def _market_order(self, symbol, side, quantity):
        params = {
            "symbol":   symbol,
            "side":     side,
            "type":     "MARKET",
            "quantity": quantity,
        }
        response = self.client.post("/fapi/v1/order", params)
        logger.info(f"MARKET order placed. ID={response.get('orderId')}")
        return response

    def _limit_order(self, symbol, side, quantity, price):
        params = {
            "symbol":      symbol,
            "side":        side,
            "type":        "LIMIT",
            "quantity":    quantity,
            "price":       price,
            "timeInForce": "GTC",   # Good Till Cancelled
        }
        response = self.client.post("/fapi/v1/order", params)
        logger.info(f"LIMIT order placed. ID={response.get('orderId')}")
        return response

    def _stop_market_order(self, symbol, side, quantity, stop_price):
        params = {
            "symbol":    symbol,
            "side":      side,
            "type":      "STOP_MARKET",
            "quantity":  quantity,
            "stopPrice": stop_price,
        }
        response = self.client.post("/fapi/v1/order", params)
        logger.info(f"STOP_MARKET order placed. ID={response.get('orderId')}")
        return response


def format_order_response(response: dict) -> dict:
    return {
        "Order ID":     response.get("orderId", "N/A"),
        "Symbol":       response.get("symbol", "N/A"),
        "Side":         response.get("side", "N/A"),
        "Type":         response.get("type", "N/A"),
        "Status":       response.get("status", "N/A"),
        "Quantity":     response.get("origQty", "N/A"),
        "Executed Qty": response.get("executedQty", "N/A"),
        "Avg Price":    response.get("avgPrice", "N/A"),
        "Price":        response.get("price", "N/A"),
    }
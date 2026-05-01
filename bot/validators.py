import typer
from typing import Optional

# List of symbols the bot supports (you can expand this list)
SUPPORTED_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT",
    "XRPUSDT", "ADAUSDT", "DOGEUSDT", "LTCUSDT"
]

# Valid order sides
VALID_SIDES = ["BUY", "SELL"]

# Valid order types
VALID_ORDER_TYPES = ["MARKET", "LIMIT", "STOP_MARKET"]


def validate_symbol(symbol: str) -> str:
    """
    Checks that the trading pair is valid.
    Converts to uppercase so 'btcusdt' works too.
    
    Raises a typer.BadParameter error if invalid.
    """
    symbol = symbol.upper().strip()

    if symbol not in SUPPORTED_SYMBOLS:
        raise typer.BadParameter(
            f"'{symbol}' is not supported. "
            f"Choose from: {', '.join(SUPPORTED_SYMBOLS)}"
        )
    return symbol


def validate_side(side: str) -> str:
    """
    Checks that the side is either BUY or SELL.
    """
    side = side.upper().strip()

    if side not in VALID_SIDES:
        raise typer.BadParameter(
            f"'{side}' is not valid. Choose: BUY or SELL"
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Checks that the order type is supported.
    """
    order_type = order_type.upper().strip()

    if order_type not in VALID_ORDER_TYPES:
        raise typer.BadParameter(
            f"'{order_type}' is not valid. "
            f"Choose from: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Checks that the quantity is a positive number.
    Binance has minimum order sizes — we enforce > 0 here.
    """
    if quantity <= 0:
        raise typer.BadParameter(
            f"Quantity must be greater than 0. Got: {quantity}"
        )
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Price is REQUIRED for LIMIT and STOP_MARKET orders.
    Price is IGNORED for MARKET orders.
    
    Args:
        price: The price entered by the user (or None if not entered)
        order_type: The type of order being placed
    
    Returns:
        The validated price, or None for MARKET orders
    """
    if order_type == "MARKET":
        # Market orders don't need a price — ignore it even if user provides one
        return None

    if order_type in ["LIMIT", "STOP_MARKET"]:
        if price is None or price <= 0:
            raise typer.BadParameter(
                f"--price is required for {order_type} orders and must be > 0"
            )

    return price
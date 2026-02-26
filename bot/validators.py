"""
Input validation module for the trading bot.
Validates all user inputs before sending to the Binance API.
"""

import logging
from typing import Optional

logger = logging.getLogger("trading_bot")

# Supported trading pairs on Binance Futures Testnet
SUPPORTED_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "ADAUSDT", "XRPUSDT",
    "DOGEUSDT", "SOLUSDT", "DOTUSDT", "MATICUSDT", "LTCUSDT",
    "AVAXUSDT", "LINKUSDT", "UNIUSDT", "ATOMUSDT", "ETCUSDT",
    "XLMUSDT", "TRXUSDT", "NEARUSDT", "ALGOUSDT", "FILUSDT",
]

VALID_SIDES = ["BUY", "SELL"]
VALID_ORDER_TYPES = ["MARKET", "LIMIT", "STOP_LIMIT"]
VALID_TIME_IN_FORCE = ["GTC", "IOC", "FOK"]


class ValidationError(Exception):
    """Custom exception for input validation errors."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize the trading symbol.

    Args:
        symbol: Trading pair symbol (e.g., 'BTCUSDT').

    Returns:
        Normalized uppercase symbol.

    Raises:
        ValidationError: If the symbol is invalid.
    """
    symbol = symbol.strip().upper()

    if not symbol:
        raise ValidationError("Symbol cannot be empty.")

    if not symbol.isalpha():
        raise ValidationError(f"Symbol '{symbol}' contains invalid characters. Use only letters (e.g., BTCUSDT).")

    if symbol not in SUPPORTED_SYMBOLS:
        logger.warning(
            f"Symbol '{symbol}' is not in the known supported list. "
            "Proceeding anyway — Binance API will reject if truly invalid."
        )

    logger.debug(f"Symbol validated: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate the order side (BUY or SELL).

    Args:
        side: Order side string.

    Returns:
        Normalized uppercase side.

    Raises:
        ValidationError: If the side is invalid.
    """
    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )

    logger.debug(f"Side validated: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: Order type string.

    Returns:
        Normalized uppercase order type.

    Raises:
        ValidationError: If the order type is invalid.
    """
    order_type = order_type.strip().upper().replace("-", "_")

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )

    logger.debug(f"Order type validated: {order_type}")
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validate and parse the order quantity.

    Args:
        quantity: Quantity as a string.

    Returns:
        Parsed quantity as float.

    Raises:
        ValidationError: If quantity is invalid.
    """
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")

    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {qty}")

    logger.debug(f"Quantity validated: {qty}")
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate the price based on order type.

    Args:
        price: Price as a string (can be None for MARKET orders).
        order_type: The validated order type.

    Returns:
        Parsed price as float, or None for MARKET orders.

    Raises:
        ValidationError: If price is required but missing/invalid.
    """
    requires_price = order_type in ("LIMIT", "STOP_LIMIT")

    if requires_price:
        if price is None:
            raise ValidationError(
                f"Price is required for {order_type} orders."
            )
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")

        if p <= 0:
            raise ValidationError(f"Price must be greater than 0. Got: {p}")

        logger.debug(f"Price validated: {p}")
        return p

    if price is not None:
        logger.info(f"Price '{price}' provided but ignored for {order_type} order.")

    return None


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate the stop price for STOP_LIMIT orders.

    Args:
        stop_price: Stop price as a string.
        order_type: The validated order type.

    Returns:
        Parsed stop price as float, or None if not applicable.

    Raises:
        ValidationError: If stop price is required but missing/invalid.
    """
    if order_type != "STOP_LIMIT":
        return None

    if stop_price is None:
        raise ValidationError("Stop price is required for STOP_LIMIT orders.")

    try:
        sp = float(stop_price)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid stop price '{stop_price}'. Must be a positive number.")

    if sp <= 0:
        raise ValidationError(f"Stop price must be greater than 0. Got: {sp}")

    logger.debug(f"Stop price validated: {sp}")
    return sp


def validate_time_in_force(tif: str) -> str:
    """
    Validate time-in-force parameter.

    Args:
        tif: Time-in-force string.

    Returns:
        Normalized uppercase time-in-force.

    Raises:
        ValidationError: If the value is invalid.
    """
    tif = tif.strip().upper()

    if tif not in VALID_TIME_IN_FORCE:
        raise ValidationError(
            f"Invalid timeInForce '{tif}'. Must be one of: {', '.join(VALID_TIME_IN_FORCE)}"
        )

    logger.debug(f"Time-in-force validated: {tif}")
    return tif


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
    time_in_force: str = "GTC",
) -> dict:
    """
    Validate all order parameters and return a clean dictionary.

    Args:
        symbol: Trading pair symbol.
        side: Order side (BUY/SELL).
        order_type: Order type (MARKET/LIMIT/STOP_LIMIT).
        quantity: Order quantity.
        price: Limit price (required for LIMIT/STOP_LIMIT).
        stop_price: Stop trigger price (required for STOP_LIMIT).
        time_in_force: Time-in-force for LIMIT orders.

    Returns:
        Dictionary of validated parameters.

    Raises:
        ValidationError: If any parameter is invalid.
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
    }

    validated["price"] = validate_price(price, validated["order_type"])
    validated["stop_price"] = validate_stop_price(stop_price, validated["order_type"])

    if validated["order_type"] in ("LIMIT", "STOP_LIMIT"):
        validated["time_in_force"] = validate_time_in_force(time_in_force)

    logger.info(f"All parameters validated successfully: {validated}")
    return validated

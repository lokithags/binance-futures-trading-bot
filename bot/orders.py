"""
Order placement logic and response formatting.
Bridges the CLI layer with the Binance client.
"""

import logging
from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceClientError
from bot.validators import validate_order_params, ValidationError

logger = logging.getLogger("trading_bot")


def format_order_request(params: dict) -> str:
    """
    Format order parameters into a readable summary.

    Args:
        params: Validated order parameters.

    Returns:
        Formatted string for display.
    """
    lines = [
        "",
        "+----------------------------------------------+",
        "|           ORDER REQUEST SUMMARY               |",
        "+----------------------------------------------+",
        f"|  Symbol     : {params['symbol']:<30} |",
        f"|  Side       : {params['side']:<30} |",
        f"|  Type       : {params['order_type']:<30} |",
        f"|  Quantity   : {str(params['quantity']):<30} |",
    ]

    if params.get("price") is not None:
        lines.append(f"|  Price      : {str(params['price']):<30} |")

    if params.get("stop_price") is not None:
        lines.append(f"|  Stop Price : {str(params['stop_price']):<30} |")

    if params.get("time_in_force"):
        lines.append(f"|  TIF        : {params['time_in_force']:<30} |")

    lines.append("+----------------------------------------------+")

    return "\n".join(lines)


def format_order_response(response: Dict[str, Any]) -> str:
    """
    Format API order response into a readable summary.

    Args:
        response: Raw API response dictionary.

    Returns:
        Formatted string for display.
    """
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "0")
    avg_price = response.get("avgPrice", "N/A")
    cum_quote = response.get("cumQuote", "N/A")
    order_type = response.get("type", "N/A")
    side = response.get("side", "N/A")
    symbol = response.get("symbol", "N/A")
    client_order_id = response.get("clientOrderId", "N/A")
    orig_qty = response.get("origQty", "N/A")
    price = response.get("price", "N/A")
    time_in_force = response.get("timeInForce", "N/A")
    update_time = response.get("updateTime", "N/A")

    lines = [
        "",
        "+----------------------------------------------+",
        "|         ORDER RESPONSE DETAILS [OK]           |",
        "+----------------------------------------------+",
        f"|  Order ID      : {str(order_id):<27} |",
        f"|  Client OID    : {str(client_order_id):<27} |",
        f"|  Symbol        : {str(symbol):<27} |",
        f"|  Side          : {str(side):<27} |",
        f"|  Type          : {str(order_type):<27} |",
        f"|  Status        : {str(status):<27} |",
        f"|  Orig Quantity : {str(orig_qty):<27} |",
        f"|  Executed Qty  : {str(executed_qty):<27} |",
        f"|  Price         : {str(price):<27} |",
        f"|  Avg Price     : {str(avg_price):<27} |",
        f"|  Cum Quote     : {str(cum_quote):<27} |",
        f"|  Time In Force : {str(time_in_force):<27} |",
        f"|  Update Time   : {str(update_time):<27} |",
        "+----------------------------------------------+",
    ]

    return "\n".join(lines)


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Validate inputs, place an order, and return formatted results.

    This function orchestrates the full order flow:
    1. Validate all input parameters
    2. Display the order request summary
    3. Send the order to Binance API
    4. Display and return the order response

    Args:
        client: Initialized BinanceClient instance.
        symbol: Trading pair symbol.
        side: Order side (BUY/SELL).
        order_type: Order type (MARKET/LIMIT/STOP_LIMIT).
        quantity: Order quantity as string.
        price: Limit price as string (optional).
        stop_price: Stop price as string (optional).
        time_in_force: Time-in-force for limit orders.

    Returns:
        Dictionary with 'success', 'request_summary', 'response', and 'response_summary'.

    Raises:
        ValidationError: If input validation fails.
        BinanceClientError: If the API returns an error.
    """
    result = {
        "success": False,
        "request_summary": "",
        "response": None,
        "response_summary": "",
        "error": None,
    }

    try:
        # Step 1: Validate inputs
        logger.info("Validating order parameters...")
        validated = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=time_in_force,
        )

        # Step 2: Display request summary
        request_summary = format_order_request(validated)
        result["request_summary"] = request_summary
        print(request_summary)
        logger.info(f"Order request: {validated}")

        # Step 3: Place the order
        logger.info("Sending order to Binance API...")
        response = client.place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated.get("price"),
            stop_price=validated.get("stop_price"),
            time_in_force=validated.get("time_in_force"),
        )

        # Step 4: Format and display response
        response_summary = format_order_response(response)
        result["response"] = response
        result["response_summary"] = response_summary
        result["success"] = True

        print(response_summary)
        print("\n[OK] Order placed successfully!\n")
        logger.info(f"Order response: {response}")

    except ValidationError as e:
        error_msg = f"[X] Validation Error: {e}"
        result["error"] = str(e)
        print(f"\n{error_msg}\n")
        logger.error(f"Validation failed: {e}")

    except BinanceClientError as e:
        error_msg = f"[X] API Error: {e}"
        result["error"] = str(e)
        print(f"\n{error_msg}\n")
        logger.error(f"Binance API error: {e}")

    except Exception as e:
        error_msg = f"[X] Unexpected Error: {e}"
        result["error"] = str(e)
        print(f"\n{error_msg}\n")
        logger.exception(f"Unexpected error during order placement: {e}")

    return result

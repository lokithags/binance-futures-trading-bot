#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.
Provides a rich command-line interface with menus, prompts, and validation.
"""

import io
import os
import sys

# Fix Windows console encoding for Unicode box-drawing characters
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import click
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from bot.logging_config import setup_logging
from bot.client import BinanceClient, BinanceClientError
from bot.orders import place_order
from bot.validators import (
    SUPPORTED_SYMBOLS,
    VALID_SIDES,
    VALID_ORDER_TYPES,
    ValidationError,
)


# ──────────────────────── Banner ────────────────────────


BANNER = """
+===============================================================+
|                                                               |
|   ######  ##  ###   ##  #####  ###   ##  ###### #######       |
|   ##   ## ## ####  ## ##   ## ####  ## ##     ##              |
|   ######  ## ## ## ## ####### ## ## ## ##     #####           |
|   ##   ## ## ##  #### ##   ## ##  #### ##     ##              |
|   ######  ## ##   ### ##   ## ##   ### ###### #######         |
|                                                               |
|          Futures Testnet Trading Bot v1.0.0                   |
|          -------------------------------------                |
|          USDT-M Perpetual Futures | Testnet                   |
|                                                               |
+===============================================================+
"""


def get_client() -> BinanceClient:
    """
    Initialize and return a Binance client using environment variables.

    Returns:
        Configured BinanceClient instance.

    Raises:
        click.ClickException: If API credentials are missing.
    """
    api_key = os.getenv("BINANCE_TESTNET_API_KEY", "")
    api_secret = os.getenv("BINANCE_TESTNET_API_SECRET", "")

    if not api_key or not api_secret:
        raise click.ClickException(
            "Missing API credentials!\n"
            "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET "
            "in your .env file.\n"
            "See .env.example for reference."
        )

    return BinanceClient(api_key=api_key, api_secret=api_secret)


# ──────────────────────── CLI Group ────────────────────────


@click.group(invoke_without_command=True)
@click.option("--log-level", default="INFO", help="Logging level (DEBUG, INFO, WARNING, ERROR)")
@click.pass_context
def cli(ctx, log_level):
    """
    Binance Futures Testnet Trading Bot

    Place MARKET, LIMIT, and STOP-LIMIT orders on Binance Futures Testnet.

    \b
    Examples:
      python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
      python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000
      python cli.py interactive
      python cli.py ping
    """
    ctx.ensure_object(dict)
    ctx.obj["logger"] = setup_logging(log_level=log_level)

    if ctx.invoked_subcommand is None:
        click.echo(BANNER)
        click.echo(ctx.get_help())


# ──────────────────────── Order Command ────────────────────────


@cli.command()
@click.option("--symbol", "-s", required=True, help="Trading pair (e.g., BTCUSDT)")
@click.option("--side", "-S", required=True, type=click.Choice(["BUY", "SELL"], case_sensitive=False), help="Order side")
@click.option("--type", "-t", "order_type", required=True, type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False), help="Order type")
@click.option("--quantity", "-q", required=True, help="Order quantity")
@click.option("--price", "-p", default=None, help="Limit price (required for LIMIT/STOP_LIMIT)")
@click.option("--stop-price", default=None, help="Stop trigger price (required for STOP_LIMIT)")
@click.option("--tif", default="GTC", help="Time-in-force: GTC, IOC, FOK (default: GTC)")
@click.pass_context
def order(ctx, symbol, side, order_type, quantity, price, stop_price, tif):
    """
    Place a single order on Binance Futures Testnet.

    \b
    Examples:
      # Market buy 0.001 BTC
      python cli.py order -s BTCUSDT -S BUY -t MARKET -q 0.001

      # Limit sell 0.01 ETH at $3000
      python cli.py order -s ETHUSDT -S SELL -t LIMIT -q 0.01 -p 3000

      # Stop-Limit buy 0.001 BTC, trigger at $50000, limit at $50100
      python cli.py order -s BTCUSDT -S BUY -t STOP_LIMIT -q 0.001 -p 50100 --stop-price 50000
    """
    logger = ctx.obj["logger"]
    click.echo(BANNER)
    click.echo("  [*] Connecting to Binance Futures Testnet...\n")

    try:
        client = get_client()

        # Test connectivity first
        if not client.ping():
            raise click.ClickException("Cannot reach Binance API. Check your network connection.")

        # Place the order
        result = place_order(
            client=client,
            symbol=symbol,
            side=side.upper(),
            order_type=order_type.upper(),
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=tif.upper(),
        )

        if not result["success"]:
            sys.exit(1)

    except click.ClickException:
        raise
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        raise click.ClickException(str(e))


# ──────────────────────── Interactive Mode ────────────────────────


@cli.command()
@click.pass_context
def interactive(ctx):
    """
    Launch the interactive trading menu.

    Provides a guided, step-by-step interface for placing orders
    with real-time validation and prompts.
    """
    logger = ctx.obj["logger"]
    click.echo(BANNER)
    click.echo("  >> Interactive Trading Mode\n")

    try:
        client = get_client()

        if not client.ping():
            raise click.ClickException("Cannot reach Binance API. Check your network connection.")

        click.echo("  [OK] Connected to Binance Futures Testnet!\n")

    except click.ClickException:
        raise
    except Exception as e:
        raise click.ClickException(f"Connection failed: {e}")

    while True:
        click.echo("-" * 55)
        click.echo("  >> What would you like to do?\n")
        click.echo("    [1] Place a MARKET order")
        click.echo("    [2] Place a LIMIT order")
        click.echo("    [3] Place a STOP-LIMIT order")
        click.echo("    [4] View current price")
        click.echo("    [5] View open orders")
        click.echo("    [6] View account info")
        click.echo("    [0] Exit\n")

        choice = click.prompt("  Enter choice", type=int, default=0)

        if choice == 0:
            click.echo("\n  Goodbye! Happy trading.\n")
            break

        elif choice in (1, 2, 3):
            _interactive_place_order(client, choice, logger)

        elif choice == 4:
            _interactive_view_price(client)

        elif choice == 5:
            _interactive_view_orders(client)

        elif choice == 6:
            _interactive_view_account(client)

        else:
            click.echo("\n  [!] Invalid choice. Please try again.\n")


def _interactive_place_order(client: BinanceClient, order_choice: int, logger):
    """Handle interactive order placement."""
    order_type_map = {1: "MARKET", 2: "LIMIT", 3: "STOP_LIMIT"}
    order_type = order_type_map[order_choice]

    click.echo(f"\n  >> Placing a {order_type} order\n")

    # Symbol selection
    click.echo(f"  Popular symbols: {', '.join(SUPPORTED_SYMBOLS[:8])}")
    symbol = click.prompt("  Symbol", type=str, default="BTCUSDT").strip().upper()

    # Side selection
    side = click.prompt("  Side (BUY/SELL)", type=click.Choice(["BUY", "SELL"], case_sensitive=False))

    # Quantity
    quantity = click.prompt("  Quantity", type=str)

    # Price (for LIMIT and STOP_LIMIT)
    price = None
    stop_price = None
    tif = "GTC"

    if order_type in ("LIMIT", "STOP_LIMIT"):
        # Show current price for reference
        try:
            ticker = client.get_ticker_price(symbol)
            click.echo(f"  [$] Current {symbol} price: {ticker.get('price', 'N/A')}")
        except Exception:
            pass

        price = click.prompt("  Limit price", type=str)
        tif = click.prompt(
            "  Time-in-force",
            type=click.Choice(["GTC", "IOC", "FOK"], case_sensitive=False),
            default="GTC",
        )

    if order_type == "STOP_LIMIT":
        stop_price = click.prompt("  Stop trigger price", type=str)

    # Confirmation
    click.echo(f"\n  => Confirm: {order_type} {side.upper()} {quantity} {symbol}", nl=False)
    if price:
        click.echo(f" @ {price}", nl=False)
    if stop_price:
        click.echo(f" (stop: {stop_price})", nl=False)
    click.echo()

    if not click.confirm("  Proceed?", default=True):
        click.echo("  [X] Order cancelled.\n")
        return

    # Place the order
    result = place_order(
        client=client,
        symbol=symbol,
        side=side.upper(),
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
        time_in_force=tif.upper(),
    )

    if result["success"]:
        click.echo("  [OK] Order executed successfully!\n")
    else:
        click.echo(f"  [X] Order failed: {result.get('error', 'Unknown error')}\n")


def _interactive_view_price(client: BinanceClient):
    """Show current price for a symbol."""
    symbol = click.prompt("\n  Symbol", type=str, default="BTCUSDT").strip().upper()

    try:
        ticker = client.get_ticker_price(symbol)
        price = ticker.get("price", "N/A")
        click.echo(f"\n  [$] {symbol} Current Price: {price}\n")
    except BinanceClientError as e:
        click.echo(f"\n  [X] Error: {e}\n")
    except Exception as e:
        click.echo(f"\n  [X] Failed to fetch price: {e}\n")


def _interactive_view_orders(client: BinanceClient):
    """Show open orders."""
    symbol = click.prompt("\n  Symbol (or 'all' for all)", type=str, default="all").strip().upper()

    try:
        orders = client.get_open_orders(symbol=None if symbol == "ALL" else symbol)

        if not orders:
            click.echo("\n  [i] No open orders.\n")
            return

        click.echo(f"\n  Open Orders ({len(orders)}):\n")
        for o in orders:
            click.echo(
                f"    * {o.get('symbol')} | {o.get('side')} {o.get('type')} | "
                f"Qty: {o.get('origQty')} | Price: {o.get('price')} | "
                f"Status: {o.get('status')} | ID: {o.get('orderId')}"
            )
        click.echo()

    except BinanceClientError as e:
        click.echo(f"\n  [X] Error: {e}\n")
    except Exception as e:
        click.echo(f"\n  [X] Failed to fetch orders: {e}\n")


def _interactive_view_account(client: BinanceClient):
    """Show account summary."""
    try:
        account = client.get_account_info()

        click.echo("\n  Account Summary:\n")
        click.echo(f"    Total Wallet Balance  : {account.get('totalWalletBalance', 'N/A')} USDT")
        click.echo(f"    Available Balance     : {account.get('availableBalance', 'N/A')} USDT")
        click.echo(f"    Total Unrealized PnL  : {account.get('totalUnrealizedProfit', 'N/A')} USDT")
        click.echo(f"    Total Margin Balance  : {account.get('totalMarginBalance', 'N/A')} USDT")

        # Show non-zero positions
        positions = [
            p for p in account.get("positions", [])
            if float(p.get("positionAmt", 0)) != 0
        ]

        if positions:
            click.echo(f"\n    Open Positions ({len(positions)}):")
            for p in positions:
                click.echo(
                    f"      * {p['symbol']} | Amt: {p['positionAmt']} | "
                    f"Entry: {p.get('entryPrice', 'N/A')} | "
                    f"PnL: {p.get('unrealizedProfit', 'N/A')}"
                )
        else:
            click.echo("\n    No open positions.")

        click.echo()

    except BinanceClientError as e:
        click.echo(f"\n  [X] Error: {e}\n")
    except Exception as e:
        click.echo(f"\n  [X] Failed to fetch account info: {e}\n")


# ──────────────────────── Utility Commands ────────────────────────


@cli.command()
@click.pass_context
def ping(ctx):
    """Test connectivity to Binance Futures Testnet."""
    logger = ctx.obj["logger"]
    click.echo("\n  [*] Pinging Binance Futures Testnet...")

    try:
        client = get_client()
        if client.ping():
            server_time = client.get_server_time()
            click.echo(f"  [OK] API is reachable! Server time: {server_time}\n")
        else:
            click.echo("  [X] API is not reachable.\n")
            sys.exit(1)
    except Exception as e:
        click.echo(f"  [X] Connection failed: {e}\n")
        sys.exit(1)


@cli.command()
@click.option("--symbol", "-s", default="BTCUSDT", help="Trading pair (default: BTCUSDT)")
@click.pass_context
def price(ctx, symbol):
    """Get the current price of a trading pair."""
    logger = ctx.obj["logger"]

    try:
        client = get_client()
        ticker = client.get_ticker_price(symbol.upper())
        click.echo(f"\n  [$] {symbol.upper()} Current Price: {ticker.get('price', 'N/A')}\n")
    except Exception as e:
        click.echo(f"\n  [X] Error: {e}\n")
        sys.exit(1)


@cli.command()
@click.pass_context
def account(ctx):
    """Display account information and balances."""
    logger = ctx.obj["logger"]

    try:
        client = get_client()
        _interactive_view_account(client)
    except Exception as e:
        click.echo(f"\n  [X] Error: {e}\n")
        sys.exit(1)


# ──────────────────────── Entry Point ────────────────────────


if __name__ == "__main__":
    cli()

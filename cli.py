#!/usr/bin/env python3
"""
Binance Futures Testnet Trading Bot — CLI entry point.

Usage examples:
    # Place a MARKET BUY order
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

    # Place a LIMIT SELL order
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000

    # Place a STOP_MARKET order (bonus)
    python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --price 90000

    # Use a custom log level
    python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.1 --log-level DEBUG

    # Interactive guided mode
    python cli.py --interactive
"""

from __future__ import annotations

import argparse
import os
import sys

from bot import (
    BinanceClient,
    BinanceAPIError,
    BinanceNetworkError,
    place_market_order,
    place_limit_order,
    place_stop_market_order,
    setup_logging,
    get_logger,
)
from bot.validators import ValidationError

BANNER = r"""
╔══════════════════════════════════════════════════╗
║   ₿  Binance Futures Testnet  •  Trading Bot    ║
║          USDT-M Perpetual Futures                ║
╚══════════════════════════════════════════════════╝
"""


# -----------------------------------------------------------------------
# Argument parser
# -----------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place Binance Futures Testnet orders from the command line.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY"),
        help="Binance Futures Testnet API key (or set BINANCE_API_KEY env var).",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="Binance Futures Testnet API secret (or set BINANCE_API_SECRET env var).",
    )
    parser.add_argument(
        "--symbol",
        help="Trading pair symbol, e.g. BTCUSDT.",
    )
    parser.add_argument(
        "--side",
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order side: BUY or SELL.",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        type=str.upper,
        help="Order type.",
    )
    parser.add_argument(
        "--quantity",
        type=float,
        help="Order quantity in base asset.",
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Order price (required for LIMIT and STOP_MARKET).",
    )
    parser.add_argument(
        "--tif",
        dest="time_in_force",
        choices=["GTC", "IOC", "FOK"],
        default="GTC",
        help="Time-in-force for LIMIT orders (default: GTC).",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        type=str.upper,
        help="Logging verbosity (default: INFO).",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Launch interactive guided order mode.",
    )

    return parser


# -----------------------------------------------------------------------
# Interactive mode
# -----------------------------------------------------------------------

def prompt(label: str, default: str | None = None, secret: bool = False) -> str:
    suffix = f" [{default}]" if default else ""
    display = f"  {label}{suffix}: "
    if secret:
        import getpass
        value = getpass.getpass(display)
    else:
        value = input(display).strip()
    return value or (default or "")


def interactive_mode(client: BinanceClient) -> None:
    """Guided step-by-step order entry."""
    logger = get_logger("interactive")
    print("\n🔹  Interactive Order Entry")
    print("    (Press Ctrl+C at any time to cancel)\n")

    try:
        symbol = prompt("Symbol (e.g. BTCUSDT)").strip().upper() or "BTCUSDT"

        print("    Sides: BUY | SELL")
        side = prompt("Side").strip().upper()

        print("    Types: MARKET | LIMIT | STOP_MARKET")
        order_type = prompt("Order type").strip().upper()

        quantity_str = prompt("Quantity")
        try:
            quantity = float(quantity_str)
        except ValueError:
            print(f"❌  '{quantity_str}' is not a valid quantity.")
            return

        price = None
        if order_type in ("LIMIT", "STOP_MARKET"):
            price_str = prompt("Price" if order_type == "LIMIT" else "Stop price")
            try:
                price = float(price_str)
            except ValueError:
                print(f"❌  '{price_str}' is not a valid price.")
                return

        _dispatch_order(client, symbol, side, order_type, quantity, price)

    except KeyboardInterrupt:
        print("\n\n⚠️  Order cancelled by user.")
        logger.info("Interactive order cancelled by user.")


# -----------------------------------------------------------------------
# Order dispatcher
# -----------------------------------------------------------------------

def _dispatch_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
) -> None:
    logger = get_logger("cli")

    if order_type == "MARKET":
        result = place_market_order(client, symbol, side, quantity)

    elif order_type == "LIMIT":
        if price is None:
            print("❌  --price is required for LIMIT orders.")
            sys.exit(1)
        result = place_limit_order(client, symbol, side, quantity, price)

    elif order_type == "STOP_MARKET":
        if price is None:
            print("❌  --price (stop price) is required for STOP_MARKET orders.")
            sys.exit(1)
        result = place_stop_market_order(client, symbol, side, quantity, price)

    else:
        print(f"❌  Unknown order type: {order_type}")
        sys.exit(1)

    if not result["success"]:
        sys.exit(1)


# -----------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    print(BANNER)
    setup_logging(args.log_level)
    logger = get_logger("cli")
    logger.info("CLI started | args=%s", {k: v for k, v in vars(args).items() if "secret" not in k})

    # --- Credentials ---
    api_key = args.api_key
    api_secret = args.api_secret

    if not api_key:
        api_key = prompt("Binance API key")
    if not api_secret:
        api_secret = prompt("Binance API secret", secret=True)

    if not api_key or not api_secret:
        print("❌  API key and secret are required.")
        sys.exit(1)

    # --- Build client ---
    try:
        client = BinanceClient(api_key=api_key, api_secret=api_secret)
    except ValueError as exc:
        print(f"❌  Client init failed: {exc}")
        sys.exit(1)

    # --- Test connectivity ---
    try:
        ts = client.get_server_time()
        logger.info("Server time check OK | serverTime=%d", ts)
        print(f"🌐  Connected to Binance Futures Testnet (server time: {ts})\n")
    except BinanceNetworkError as exc:
        print(f"❌  Cannot reach Binance Testnet: {exc}")
        logger.error("Connectivity check failed: %s", exc)
        sys.exit(1)
    except BinanceAPIError as exc:
        print(f"❌  API error during connectivity check: {exc}")
        logger.error("API error during connectivity check: %s", exc)
        sys.exit(1)

    # --- Route to interactive or direct ---
    if args.interactive:
        interactive_mode(client)
        return

    # Validate required args for non-interactive mode
    missing = [f"--{f}" for f, v in [
        ("symbol", args.symbol),
        ("side", args.side),
        ("type / order_type", args.order_type),
        ("quantity", args.quantity),
    ] if v is None]

    if missing:
        print(f"❌  Missing required arguments: {', '.join(missing)}")
        print("    Use --interactive for guided mode, or --help for usage.")
        sys.exit(1)

    _dispatch_order(
        client,
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
    )


if __name__ == "__main__":
    main()

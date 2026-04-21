"""
High-level order placement logic.

Wraps the BinanceClient with richer logging, formatted summaries,
and clean return structures for CLI consumption.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from .client import BinanceClient, BinanceAPIError, BinanceNetworkError
from .logging_config import get_logger
from .validators import validate_all, ValidationError

logger = get_logger("orders")


# -----------------------------------------------------------------------
# Result formatting
# -----------------------------------------------------------------------

def _format_order_summary(params: dict) -> str:
    lines = [
        "┌─ ORDER REQUEST ─────────────────────────────",
        f"│  Symbol     : {params['symbol']}",
        f"│  Side       : {params['side']}",
        f"│  Type       : {params['order_type']}",
        f"│  Quantity   : {params['quantity']}",
    ]
    if params.get("price"):
        lines.append(f"│  Price      : {params['price']}")
    if params.get("stop_price"):
        lines.append(f"│  Stop Price : {params['stop_price']}")
    lines.append("└─────────────────────────────────────────────")
    return "\n".join(lines)


def _format_order_response(resp: dict) -> str:
    order_id    = resp.get("orderId", "N/A")
    status      = resp.get("status", "N/A")
    exec_qty    = resp.get("executedQty", "0")
    avg_price   = resp.get("avgPrice", resp.get("price", "N/A"))
    symbol      = resp.get("symbol", "N/A")
    side        = resp.get("side", "N/A")
    otype       = resp.get("type", "N/A")
    client_id   = resp.get("clientOrderId", "N/A")

    lines = [
        "┌─ ORDER RESPONSE ────────────────────────────",
        f"│  Order ID   : {order_id}",
        f"│  Client OID : {client_id}",
        f"│  Symbol     : {symbol}",
        f"│  Side       : {side}",
        f"│  Type       : {otype}",
        f"│  Status     : {status}",
        f"│  Exec Qty   : {exec_qty}",
        f"│  Avg Price  : {avg_price}",
        "└─────────────────────────────────────────────",
    ]
    return "\n".join(lines)


# -----------------------------------------------------------------------
# Core order functions
# -----------------------------------------------------------------------

def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float | str,
) -> Dict[str, Any]:
    """
    Validate inputs and place a MARKET order.

    Returns:
        dict with keys: success (bool), response (dict), summary (str), error (str|None)
    """
    try:
        params = validate_all(symbol=symbol, side=side, order_type="MARKET", quantity=quantity)
    except ValidationError as exc:
        logger.warning("Validation failed for MARKET order: %s", exc)
        return {"success": False, "response": {}, "summary": "", "error": str(exc)}

    print(_format_order_summary(params))
    logger.info("Submitting MARKET order | %s", params)

    try:
        resp = client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type="MARKET",
            quantity=params["quantity"],
        )
        print(_format_order_response(resp))
        print("✅  MARKET order placed successfully!")
        logger.info("MARKET order success | orderId=%s", resp.get("orderId"))
        return {"success": True, "response": resp, "summary": _format_order_response(resp), "error": None}

    except ValidationError as exc:
        msg = f"Validation error: {exc}"
        logger.warning(msg)
        print(f"❌  {msg}")
        return {"success": False, "response": {}, "summary": "", "error": msg}
    except BinanceAPIError as exc:
        msg = f"API error {exc.code}: {exc.message}"
        logger.error("MARKET order failed — %s", msg)
        print(f"❌  {msg}")
        return {"success": False, "response": {}, "summary": "", "error": msg}
    except BinanceNetworkError as exc:
        msg = f"Network error: {exc}"
        logger.error("MARKET order network failure — %s", msg)
        print(f"❌  {msg}")
        return {"success": False, "response": {}, "summary": "", "error": msg}


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float | str,
    price: float | str,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Validate inputs and place a LIMIT order.

    Returns:
        dict with keys: success (bool), response (dict), summary (str), error (str|None)
    """
    try:
        params = validate_all(symbol=symbol, side=side, order_type="LIMIT", quantity=quantity, price=price)
    except ValidationError as exc:
        logger.warning("Validation failed for LIMIT order: %s", exc)
        return {"success": False, "response": {}, "summary": "", "error": str(exc)}

    print(_format_order_summary(params))
    logger.info("Submitting LIMIT order | %s", params)

    try:
        resp = client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type="LIMIT",
            quantity=params["quantity"],
            price=params["price"],
            time_in_force=time_in_force,
        )
        print(_format_order_response(resp))
        print("✅  LIMIT order placed successfully!")
        logger.info("LIMIT order success | orderId=%s", resp.get("orderId"))
        return {"success": True, "response": resp, "summary": _format_order_response(resp), "error": None}

    except BinanceAPIError as exc:
        msg = f"API error {exc.code}: {exc.message}"
        logger.error("LIMIT order failed — %s", msg)
        print(f"❌  {msg}")
        return {"success": False, "response": {}, "summary": "", "error": msg}
    except BinanceNetworkError as exc:
        msg = f"Network error: {exc}"
        logger.error("LIMIT order network failure — %s", msg)
        print(f"❌  {msg}")
        return {"success": False, "response": {}, "summary": "", "error": msg}


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float | str,
    stop_price: float | str,
) -> Dict[str, Any]:
    """
    Validate inputs and place a STOP_MARKET order (bonus order type).

    Returns:
        dict with keys: success (bool), response (dict), summary (str), error (str|None)
    """
    try:
        params = validate_all(symbol=symbol, side=side, order_type="STOP_MARKET", quantity=quantity, price=stop_price)
        params["stop_price"] = params.pop("price")  # rename for clarity
    except ValidationError as exc:
        logger.warning("Validation failed for STOP_MARKET order: %s", exc)
        return {"success": False, "response": {}, "summary": "", "error": str(exc)}

    print(_format_order_summary(params))
    logger.info("Submitting STOP_MARKET order | %s", params)

    try:
        resp = client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type="STOP_MARKET",
            quantity=params["quantity"],
            stop_price=params["stop_price"],
        )
        print(_format_order_response(resp))
        print("✅  STOP_MARKET order placed successfully!")
        logger.info("STOP_MARKET order success | orderId=%s", resp.get("orderId"))
        return {"success": True, "response": resp, "summary": _format_order_response(resp), "error": None}

    except BinanceAPIError as exc:
        msg = f"API error {exc.code}: {exc.message}"
        logger.error("STOP_MARKET order failed — %s", msg)
        print(f"❌  {msg}")
        return {"success": False, "response": {}, "summary": "", "error": msg}
    except BinanceNetworkError as exc:
        msg = f"Network error: {exc}"
        logger.error("STOP_MARKET order network failure — %s", msg)
        print(f"❌  {msg}")
        return {"success": False, "response": {}, "summary": "", "error": msg}

"""
Input validation for trading bot parameters.
All validation raises ValueError with clear, actionable messages.
"""

from __future__ import annotations

from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}
MIN_QUANTITY = 0.001
MAX_SYMBOL_LEN = 20


class ValidationError(ValueError):
    """Raised when user-supplied trading parameters fail validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise a trading symbol.

    Args:
        symbol: Raw symbol string from user input.

    Returns:
        Upper-cased symbol string.

    Raises:
        ValidationError: If the symbol is empty or too long.
    """
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    if len(symbol) > MAX_SYMBOL_LEN:
        raise ValidationError(
            f"Symbol '{symbol}' is too long (max {MAX_SYMBOL_LEN} characters)."
        )
    if not symbol.isalnum():
        raise ValidationError(
            f"Symbol '{symbol}' contains invalid characters. Use alphanumeric only (e.g. BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL' (case-insensitive).

    Returns:
        Upper-cased side string.

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: Order type string (case-insensitive).

    Returns:
        Upper-cased order type string.

    Raises:
        ValidationError: If order type is not supported.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: float | str) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Quantity as float or string.

    Returns:
        Validated float quantity.

    Raises:
        ValidationError: If quantity is non-numeric, zero, or negative.
    """
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity '{quantity}' is not a valid number.")

    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than zero, got {qty}.")
    if qty < MIN_QUANTITY:
        raise ValidationError(
            f"Quantity {qty} is below the minimum allowed ({MIN_QUANTITY})."
        )
    return qty


def validate_price(price: Optional[float | str], order_type: str) -> Optional[float]:
    """
    Validate order price based on order type.

    Args:
        price: Price as float or string, or None.
        order_type: The validated order type string.

    Returns:
        Validated float price, or None for MARKET orders.

    Raises:
        ValidationError: If price is required but missing, or invalid.
    """
    if order_type == "MARKET":
        if price is not None:
            # Warn but don't fail — just ignore the price
            pass
        return None

    if order_type in ("LIMIT", "STOP_MARKET"):
        if price is None:
            raise ValidationError(
                f"Price is required for {order_type} orders."
            )
        try:
            p = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Price '{price}' is not a valid number.")
        if p <= 0:
            raise ValidationError(f"Price must be greater than zero, got {p}.")
        return p

    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str,
    price: Optional[float | str] = None,
) -> dict:
    """
    Run all validations and return a clean parameter dict.

    Returns:
        dict with keys: symbol, side, order_type, quantity, price
    """
    clean_symbol = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_type = validate_order_type(order_type)
    clean_qty = validate_quantity(quantity)
    clean_price = validate_price(price, clean_type)

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "order_type": clean_type,
        "quantity": clean_qty,
        "price": clean_price,
    }

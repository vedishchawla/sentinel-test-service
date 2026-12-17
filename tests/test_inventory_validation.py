import threading
import pytest
from src.inventory import Inventory

@pytest.fixture
def inventory():
    inv = Inventory()
    # pre‑populate with a known item
    inv.stock['widget'] = 10
    return inv

def test_process_order_rejects_negative_quantity(inventory):
    """should fix the original bug"""
    # Attempt to process a negative quantity
    result = inventory.process_order('widget', -5)
    assert result is False, "Negative quantity should be rejected"
    # Stock must remain unchanged
    assert inventory.stock['widget'] == 10

def test_process_order_zero_quantity_is_no_op(inventory):
    """should handle edge case X"""
    result = inventory.process_order('widget', 0)
    assert result is True, "Zero quantity should be accepted"
    # Stock should stay the same because nothing was deducted
    assert inventory.stock['widget'] == 10

def test_process_order_successful_deduction(inventory):
    """should not regress on Y"""
    result = inventory.process_order('widget', 4)
    assert result is True, "Valid order within stock should succeed"
    assert inventory.stock['widget'] == 6, "Stock should be reduced by the ordered amount"

def test_process_order_exceeds_stock_returns_false(inventory):
    """should handle error case Z"""
    result = inventory.process_order('widget', 15)
    assert result is False, "Order exceeding stock should be rejected"
    # Stock must remain unchanged
    assert inventory.stock['widget'] == 10

"""Beispieltest für die Alert-Logik (pytest)."""
from app.services.alert_engine import _violates


def test_greater_than():
    assert _violates(30.0, ">", 25.0) is True
    assert _violates(20.0, ">", 25.0) is False


def test_less_than():
    assert _violates(5.0, "<", 10.0) is True
    assert _violates(15.0, "<", 10.0) is False


def test_unknown_op():
    assert _violates(99, "??", 1) is False

"""Compatibility shim for google-adk API changes."""
from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

F = TypeVar("F", bound=Callable[..., object])


def tool(func: F) -> F:
    """No-op decorator; ADK wraps callables as FunctionTool automatically."""
    return func

# SPDX-License-Identifier: MIT

"""
This module contains dispatchers for use in project_table.py.
"""

from __future__ import annotations

__lazy_modules__ = {"functools", "re"}

import functools
import re
import typing
from typing import Concatenate, Generic, ParamSpec

if typing.TYPE_CHECKING:
    from collections.abc import Callable

__all__ = [
    "get_name",
    "keydispatch",
]


def __dir__() -> list[str]:
    return __all__


P = ParamSpec("P")
R = typing.TypeVar("R")
T = typing.TypeVar("T")


class KeyDispatcher(Generic[P, R]):
    def __init__(self, func: Callable[Concatenate[str, P], R]) -> None:
        self.default: Callable[Concatenate[str, P], R] = func
        self.registry: dict[re.Pattern[str], Callable[Concatenate[str, P], R]] = {}
        functools.update_wrapper(self, func)

    def register(
        self, value: str
    ) -> Callable[[Callable[Concatenate[str, P], R]], Callable[Concatenate[str, P], R]]:
        """Register a function for an exact value."""

        def decorator(
            func: Callable[Concatenate[str, P], R],
        ) -> Callable[Concatenate[str, P], R]:
            self.registry[re.compile(value, re.ASCII)] = func
            return func

        return decorator

    def dispatch(self, value: str) -> Callable[Concatenate[str, P], R]:
        """Return the registered implementation or the default."""
        for pattern, func in self.registry.items():
            if pattern.fullmatch(value):
                return func
        return self.default

    def __call__(self, value: str, *args: P.args, **kwargs: P.kwargs) -> R:
        impl = self.dispatch(value)
        return impl(value, *args, **kwargs)


def keydispatch(func: Callable[Concatenate[str, P], R]) -> KeyDispatcher[P, R]:
    """Decorate a function into a KeyDispatcher."""
    return KeyDispatcher(func)


def get_name(type_hint: type[object]) -> str:
    """
    Get the name of a type hint as a readable modern Python type.
    """
    if origin := typing.get_origin(type_hint):
        arg_names = ", ".join(
            repr(arg) if origin is typing.Literal else get_name(arg)
            for arg in typing.get_args(type_hint)
        )
        return f"{origin.__name__}[{arg_names}]"
    return type_hint.__name__

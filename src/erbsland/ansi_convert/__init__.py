#  Copyright (c) 2026 Tobias Erbsland - https://erbsland.dev
#  SPDX-License-Identifier: Apache-2.0


"""
ANSI terminal emulation and conversion library.
The main entry point is :class:`Terminal`.
"""

from ._converter import AnsiConverter, Converter, HtmlConverter, TextConverter
from ._model import (
    Character,
    CharacterStyle,
    Cursor,
)
from ._parser import ANSIParser
from ._screen import ScreenBuffer
from ._terminal import Terminal

try:
    from ._version import __version__
except Exception:  # pragma: no cover - fallback for editable/dev workflows
    __version__ = "0.0.0"

__all__ = [
    "ANSIParser",
    "AnsiConverter",
    "Character",
    "CharacterStyle",
    "Converter",
    "Cursor",
    "HtmlConverter",
    "ScreenBuffer",
    "Terminal",
    "TextConverter",
    "__version__",
]

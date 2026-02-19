#  Copyright (c) 2026 Tobias Erbsland - https://erbsland.dev
#  SPDX-License-Identifier: Apache-2.0


"""Module entrypoint for ``python -m erbsland.ansi_convert``."""

from ._cli import main

if __name__ == "__main__":
    raise SystemExit(main())

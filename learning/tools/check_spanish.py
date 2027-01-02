#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["simplemma==2.0.0"]
# ///
"""The Spanish checks of a course (Phase LE, plan §5, checks 1 to 3): check_language.py under its first name.

    uv run learning/tools/check_spanish.py spanish-1                 # every unit that has prose
    uv run learning/tools/check_spanish.py spanish-1 --unit u02-cafe
    uv run learning/tools/check_spanish.py spanish-1 --no-reader     # checks 1 and 2 only (no model)
    uv run learning/tools/check_spanish.py --fixture learning/tools/fixtures/spanish-checks.json

The three checks are described at the top of check_language.py.
"""
import urllib.request  # noqa: F401  (the tests stand in for the reader's HTTP call here)

from check_language import (CONFIG, READER_CACHE, BlindReader, Knowledge, ReaderSilent, _ask,  # noqa: F401
                            accepted_lines, check_unit, main, unit_lines)

if __name__ == "__main__":
    main()

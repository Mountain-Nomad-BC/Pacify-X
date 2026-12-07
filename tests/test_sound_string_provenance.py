"""PX-OS-1067: only *sound* string provenance is admitted.

Two shapes are provable without inferring a receiver's type:

* `bytes.decode(...)` — documented to return `str` for every bytes object, whatever its
  contents or encoding. The receiver must be bytes, but the *result* is str regardless.
* an f-string — always `str`, whatever its interpolated parts are.

Six shapes are deliberately NOT admitted, because each returns `str` only when its receiver
or argument is already `str`. Admitting them would be type inference on an unproven receiver,
which the campaign forbids:

* `casefold`, `lower`, `strip`, `removeprefix`, `removesuffix` — str methods on an unproven
  receiver could be caller-defined methods returning anything.
* `os.path.relpath` — returns str only for str arguments.
* a slice `x[:-3]` — could be a list, tuple or bytes.
* `re.Pattern.sub` — returns str only for a str input.

These tests pin both directions so the recognizer cannot drift into inference.
"""

from __future__ import annotations

import ast

import pytest

from runtime.effect_surface import _pure_string_replace_resolver


def _proven(source: str) -> bool:
    from tests.support.provenance import proven_replace_call

    return proven_replace_call(source)


# --- sound: bytes.decode ---------------------------------------------------


def test_decode_is_proven() -> None:
    source = "def f(raw):\n    return raw.decode('utf-8').replace('a', 'b')\n"
    assert _proven(source)


def test_decode_with_errors_keyword_is_proven() -> None:
    """`errors=` cannot change decode's return type on any bytes object."""
    source = "def f(raw):\n    return raw.decode('utf-8', errors='replace').replace('a', 'b')\n"
    assert _proven(source)


def test_decode_with_starred_argument_is_not_proven() -> None:
    source = "def f(raw, args):\n    return raw.decode(*args).replace('a', 'b')\n"
    assert not _proven(source)


# --- sound: f-string -------------------------------------------------------


def test_fstring_is_proven() -> None:
    source = "def f(d, r):\n    return f'{d}/{r}'.replace('a', 'b')\n"
    assert _proven(source)


def test_fstring_with_no_interpolation_is_proven() -> None:
    source = "def f():\n    return f'plain'.replace('a', 'b')\n"
    assert _proven(source)


# --- unsound: str methods on an unproven receiver --------------------------


@pytest.mark.parametrize(
    "method",
    ["casefold", "lower", "strip", "removeprefix", "removesuffix", "upper", "title"],
)
def test_str_method_on_unproven_receiver_is_not_proven(method: str) -> None:
    source = f"def f(x):\n    return x.{method}('a').replace('a', 'b')\n"
    assert not _proven(source)


def test_relpath_is_not_proven() -> None:
    source = "import os\ndef f(a, b):\n    return os.path.relpath(a, b).replace('a', 'b')\n"
    assert not _proven(source)


def test_slice_is_not_proven() -> None:
    source = "def f(x):\n    return x[:-3].replace('a', 'b')\n"
    assert not _proven(source)


def test_regex_sub_is_not_proven() -> None:
    source = (
        "import re\n"
        "P = re.compile('x')\n"
        "def f(x):\n"
        "    return P.sub('_', x).replace('a', 'b')\n"
    )
    assert not _proven(source)


def test_imported_str_function_is_not_proven() -> None:
    """A cross-module `-> str` function cannot be proven from this file alone."""
    source = (
        "from runtime.numeric_inputs import bounded_text\n"
        "\n"
        "def f(value):\n"
        "    return bounded_text(value, 'x').replace('a', 'b')\n"
    )
    assert not _proven(source)


# --- a real write is still discovered --------------------------------------


def test_real_write_is_still_discovered() -> None:
    from runtime.effect_surface import classify_source_file

    source = "from pathlib import Path\n\ndef f(p):\n    Path(p).write_text('x')\n"
    assert [r["effect"] for r in classify_source_file(source, "scripts/w.py")] == [
        "filesystem_mutation"
    ]

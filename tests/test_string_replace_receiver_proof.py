"""PX-OS-1067: `replace` is a string operation only when the receiver is proven str.

`runtime/helper_mediated_custody.py` was counted as a mutating producer because of
`_text(node).replace("\\\\", "/")`. `_text` is a module-level function annotated
`-> str`, so the call is a string operation, not a filesystem mutation.

The proof is deliberately narrow. These tests pin both directions so the rule cannot
become a blanket suppression:

* a call to a locally defined `-> str` function is proven;
* a call to an unannotated, decorated, multiply defined, rebound, or imported function
  is NOT proven and stays in the census;
* `datetime.replace` and other non-str receivers stay in the census;
* a real filesystem write is still discovered.
"""

from __future__ import annotations

import ast

import pytest

from runtime.effect_surface import (
    _pure_string_replace_resolver,
    classify_source_file,
)


def _proven(source: str) -> bool:
    from tests.support.provenance import proven_replace_call

    return proven_replace_call(source)


def test_local_str_annotated_function_is_proven() -> None:
    source = (
        "def _text(node) -> str:\n"
        "    return str(node)\n"
        "\n"
        "def f(node):\n"
        "    return _text(node).replace('a', 'b')\n"
    )
    assert _proven(source)


@pytest.mark.parametrize("source", [
    "def outer(node):\n    def _text(value) -> str:\n        return value\n    return _text(node).replace('a', 'b')\n",
    "async def _text(node) -> str:\n    return str(node)\ndef f(node):\n    return _text(node).replace('a', 'b')\n",
    "def _text(node) -> str:\n    yield str(node)\ndef f(node):\n    return _text(node).replace('a', 'b')\n",
    "if enabled:\n    def _text(node) -> str:\n        return node\ndef f(node):\n    return _text(node).replace('a', 'b')\n",
], ids=["nested", "async", "generator", "conditional"])
def test_nonordinary_module_helper_is_not_a_proven_string_source(source):
    assert not _proven(source)
    records = classify_source_file(source, "scripts/unproven_helper.py")
    assert any(row["effect"] == "filesystem_mutation" for row in records)


def test_unannotated_local_function_is_not_proven() -> None:
    source = (
        "def _text(node):\n"
        "    return node\n"
        "\n"
        "def f(node):\n"
        "    return _text(node).replace('a', 'b')\n"
    )
    assert not _proven(source)


def test_non_str_return_annotation_is_not_proven() -> None:
    source = (
        "def _text(node) -> bytes:\n"
        "    return b''\n"
        "\n"
        "def f(node):\n"
        "    return _text(node).replace('a', 'b')\n"
    )
    assert not _proven(source)


def test_decorated_function_is_not_proven() -> None:
    source = (
        "def deco(fn):\n"
        "    return fn\n"
        "\n"
        "@deco\n"
        "def _text(node) -> str:\n"
        "    return str(node)\n"
        "\n"
        "def f(node):\n"
        "    return _text(node).replace('a', 'b')\n"
    )
    assert not _proven(source)


def test_multiply_defined_function_is_not_proven() -> None:
    source = (
        "def _text(node) -> str:\n"
        "    return str(node)\n"
        "\n"
        "def _text(node) -> str:\n"
        "    return str(node)\n"
        "\n"
        "def f(node):\n"
        "    return _text(node).replace('a', 'b')\n"
    )
    assert not _proven(source)


def test_rebound_name_is_not_proven() -> None:
    source = (
        "def _text(node) -> str:\n"
        "    return str(node)\n"
        "\n"
        "def f(node):\n"
        "    _text = object()\n"
        "    return _text(node).replace('a', 'b')\n"
    )
    assert not _proven(source)


def test_imported_name_is_not_proven() -> None:
    source = (
        "from somewhere import _text\n"
        "\n"
        "def f(node):\n"
        "    return _text(node).replace('a', 'b')\n"
    )
    assert not _proven(source)


def test_datetime_replace_is_not_proven() -> None:
    """`datetime.replace` mutates a datetime, not a string."""
    source = (
        "from datetime import datetime\n"
        "\n"
        "def f(stamp):\n"
        "    return stamp.replace(year=2026)\n"
    )
    assert not _proven(source)


def test_helper_mediated_custody_has_no_effect_records() -> None:
    """The live false positive is gone."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    source = (root / "runtime/helper_mediated_custody.py").read_text(encoding="utf-8-sig")
    assert classify_source_file(source, "runtime/helper_mediated_custody.py") == []


def test_real_filesystem_write_is_still_discovered() -> None:
    """Negative: the string rule must not suppress a genuine write."""
    source = (
        "from pathlib import Path\n"
        "\n"
        "def f(p):\n"
        "    Path(p).write_text('x')\n"
    )
    records = classify_source_file(source, "scripts/writer.py")
    assert [r["effect"] for r in records] == ["filesystem_mutation"]


# --- isoformat keyword handling (PX-OS-1067 pass 2) -------------------------
#
# `isoformat()` returns `str` for every standard-library type that defines it, and its
# only keywords are `sep` and `timespec`. Neither can change the return type, so a
# keyword-bearing call is still a string source. Requiring keyword-freedom rejected the
# common `isoformat(timespec="milliseconds")` spelling and counted a timestamp format as
# a filesystem mutation.


def test_isoformat_with_timespec_keyword_on_proven_datetime_is_proven() -> None:
    """A stdlib datetime receiver makes the keyword harmless."""
    source = (
        "import datetime\n"
        "\n"
        "def f():\n"
        "    return datetime.datetime.now().isoformat(timespec='milliseconds').replace('+', '-')\n"
    )
    assert _proven(source)


def test_isoformat_with_sep_keyword_on_proven_date_is_proven() -> None:
    source = (
        "import datetime\n"
        "\n"
        "def f():\n"
        "    return datetime.date.today().isoformat(sep=' ').replace('-', '/')\n"
    )
    assert _proven(source)


def test_isoformat_with_keyword_on_unproven_receiver_is_not_proven() -> None:
    """The pre-existing contract: an unproven receiver could be any type."""
    source = (
        "def f(value):\n"
        "    return value.isoformat(sep='T').replace('-', '_')\n"
    )
    assert not _proven(source)


def test_isoformat_with_starred_argument_is_not_proven() -> None:
    """A starred argument can expand to anything, so the proof is refuted."""
    source = (
        "from datetime import datetime\n"
        "\n"
        "def f(args):\n"
        "    return datetime.now().isoformat(*args).replace('+', '-')\n"
    )
    assert not _proven(source)


def test_isoformat_with_starred_keyword_is_not_proven() -> None:
    source = (
        "from datetime import datetime\n"
        "\n"
        "def f(kwargs):\n"
        "    return datetime.now().isoformat(**kwargs).replace('+', '-')\n"
    )
    assert not _proven(source)


def test_arbitrary_method_with_keywords_is_not_proven() -> None:
    """Only the enumerated str-returning methods get the keyword allowance."""
    source = (
        "def f(obj):\n"
        "    return obj.render(timespec='milliseconds').replace('+', '-')\n"
    )
    assert not _proven(source)

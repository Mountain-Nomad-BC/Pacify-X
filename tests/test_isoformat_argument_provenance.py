"""PX-OS-1067: `fromisoformat` accepts only a str, so its argument's `replace` is a string op.

`datetime.fromisoformat(stamp.replace("Z", "+00:00"))` was counted as a filesystem mutation
because `stamp` is an attribute the resolver cannot type. The callee's contract proves the
argument is a string, so the receiver's declared type is irrelevant.

The proof is positional and exact. `datetime.min.replace(tzinfo=...)` is a *datetime*
operation and must stay a candidate.
"""

from __future__ import annotations

import ast

import pytest

from runtime.effect_surface import _pure_string_replace_resolver, classify_source_file


def _proven(source: str) -> bool:
    from tests.support.provenance import proven_replace_call

    return proven_replace_call(source)


def test_fromisoformat_argument_is_proven() -> None:
    source = (
        "import datetime\n"
        "\n"
        "def f(context):\n"
        "    return datetime.datetime.fromisoformat(context.deadline_utc.replace('Z', '+00:00'))\n"
    )
    assert _proven(source)


def test_bare_fromisoformat_import_is_proven() -> None:
    source = (
        "from datetime import datetime\n"
        "\n"
        "def f(row):\n"
        "    return datetime.fromisoformat(row.stamp.replace('Z', '+00:00'))\n"
    )
    assert _proven(source)


def test_datetime_min_replace_is_not_proven() -> None:
    """`datetime.min.replace(tzinfo=...)` is a datetime operation, not a string one."""
    source = (
        "import datetime\n"
        "\n"
        "def f():\n"
        "    return datetime.min.replace(tzinfo=datetime.timezone.utc)\n"
    )
    assert not _proven(source)


def test_replace_not_as_fromisoformat_argument_is_not_proven() -> None:
    source = (
        "import datetime\n"
        "\n"
        "def f(context):\n"
        "    text = context.deadline_utc.replace('Z', '+00:00')\n"
        "    return datetime.datetime.fromisoformat(text)\n"
    )
    assert not _proven(source)


def test_fromisoformat_with_extra_arguments_is_not_proven() -> None:
    source = (
        "import datetime\n"
        "\n"
        "def f(context):\n"
        "    return datetime.datetime.fromisoformat(context.stamp.replace('Z', '+00:00'), 'x')\n"
    )
    assert not _proven(source)


def test_arbitrary_function_named_fromisoformat_is_not_proven() -> None:
    """Only `datetime.fromisoformat` or a bare import is admitted."""
    source = (
        "def f(parser, context):\n"
        "    return parser.fromisoformat(context.stamp.replace('Z', '+00:00'))\n"
    )
    assert not _proven(source)


def test_module_level_datetime_now_isoformat_is_proven() -> None:
    """`from datetime import datetime` makes `datetime.now()` a classmethod."""
    source = (
        "from datetime import datetime, timezone\n"
        "\n"
        "def f():\n"
        "    return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')\n"
    )
    assert _proven(source)


def test_live_producers_have_no_replace_effect() -> None:
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    for relative in ("runtime/member_execution.py", "runtime/process_supervisor.py"):
        source = (root / relative).read_text(encoding="utf-8-sig")
        effects = classify_source_file(source, relative)
        assert not [r for r in effects if r["call"] == "replace"], relative

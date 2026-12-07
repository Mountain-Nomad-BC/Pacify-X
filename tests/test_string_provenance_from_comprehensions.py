"""PX-OS-1067: string provenance through list comprehensions.

`runtime/declared_output_target.py` was counted as a mutating producer because of two
`str.replace` calls on CLI option names:

    name = value.lstrip("-").replace("-", "_")          # value is a `for` loop variable
    destination = options[-1].lstrip("-").replace("-", "_")   # options is a list comp

Both are string operations. The proof is narrow: the value must come from a list
comprehension that is filtered to string-valued `ast.Constant` elements, or from a literal
list of strings. Anything else refutes it.

These tests pin both directions so the rule cannot become a blanket suppression.
"""

from __future__ import annotations

import ast

import pytest

from runtime.effect_surface import _pure_string_replace_resolver, classify_source_file


def _proven(source: str) -> bool:
    from tests.support.provenance import proven_replace_call

    return proven_replace_call(source)


# --- loop variable over a filtered comprehension ---------------------------

LOOP_VARIABLE = '''
def f(node):
    literals = [a.value for a in node.args
                if isinstance(a, ast.Constant) and type(a.value) is str]
    for value in literals:
        name = value.lstrip("-").replace("-", "_")
'''


def test_loop_variable_over_filtered_comprehension_is_proven() -> None:
    assert _proven(LOOP_VARIABLE)


def test_loop_variable_over_unfiltered_comprehension_is_not_proven() -> None:
    source = '''
def f(node):
    literals = [a.value for a in node.args]
    for value in literals:
        name = value.lstrip("-").replace("-", "_")
'''
    assert not _proven(source)


def test_loop_variable_over_arbitrary_iterable_is_not_proven() -> None:
    source = '''
def f(items):
    for value in items:
        name = value.lstrip("-").replace("-", "_")
'''
    assert not _proven(source)


def test_loop_variable_rebound_is_not_proven() -> None:
    source = '''
def f(node):
    literals = [a.value for a in node.args
                if isinstance(a, ast.Constant) and type(a.value) is str]
    for value in literals:
        value = object()
        name = value.lstrip("-").replace("-", "_")
'''
    assert not _proven(source)


# --- subscript over a filtered comprehension ------------------------------

SUBSCRIPT = '''
def f(node):
    literals = [a.value for a in node.args
                if isinstance(a, ast.Constant) and type(a.value) is str]
    options = [v for v in literals if v.startswith("--")]
    return options[-1].lstrip("-").replace("-", "_")
'''


def test_subscript_over_filtered_comprehension_is_proven() -> None:
    assert _proven(SUBSCRIPT)


def test_subscript_over_unfiltered_comprehension_is_not_proven() -> None:
    source = '''
def f(node):
    literals = [a.value for a in node.args]
    options = [v for v in literals if v.startswith("--")]
    return options[-1].lstrip("-").replace("-", "_")
'''
    assert not _proven(source)


def test_subscript_over_plain_list_is_not_proven() -> None:
    source = '''
def f(items):
    options = items
    return options[-1].lstrip("-").replace("-", "_")
'''
    assert not _proven(source)


# --- the live module ------------------------------------------------------


def test_declared_output_target_has_no_effect_records() -> None:
    """The live false positive is gone: the module classifies, it never writes."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    source = (root / "runtime/declared_output_target.py").read_text(encoding="utf-8-sig")
    assert classify_source_file(source, "runtime/declared_output_target.py") == []


def test_real_write_is_still_discovered() -> None:
    """Negative: the comprehension rules must not suppress a genuine write."""
    source = (
        "from pathlib import Path\n"
        "\n"
        "def f(p):\n"
        "    Path(p).write_text('x')\n"
    )
    records = classify_source_file(source, "scripts/writer.py")
    assert [r["effect"] for r in records] == ["filesystem_mutation"]


# --- assigned from a `-> str` local function ------------------------------
#
# `claimed = _utc_timestamp(...)` then `claimed.replace(...)`. The inline form
# `_text(node).replace(...)` was already proven; this is the assigned form.


def test_assigned_from_str_function_is_proven() -> None:
    source = '''
def _utc_timestamp(value) -> str:
    return str(value)

def f(stage):
    claimed = _utc_timestamp(stage.get("at"), label="claimed_at")
    return claimed.replace("+00:00", "Z")
'''
    assert _proven(source)


def test_assigned_from_str_function_with_keywords_is_proven() -> None:
    """A keyword cannot change a `-> str` return type."""
    source = '''
def _utc_timestamp(value, *, label) -> str:
    return str(value)

def f(stage):
    claimed = _utc_timestamp(stage.get("at"), label="x")
    return claimed.replace("+00:00", "Z")
'''
    assert _proven(source)


def test_assigned_from_unannotated_function_is_not_proven() -> None:
    source = '''
def _utc_timestamp(value):
    return value

def f(stage):
    claimed = _utc_timestamp(stage.get("at"))
    return claimed.replace("+00:00", "Z")
'''
    assert not _proven(source)


def test_rebound_name_is_not_proven() -> None:
    """A name assigned twice in one scope could hold anything."""
    source = '''
def _utc_timestamp(value) -> str:
    return str(value)

def f(stage):
    claimed = _utc_timestamp(stage.get("a"))
    claimed = _utc_timestamp(stage.get("b"))
    return claimed.replace("+00:00", "Z")
'''
    assert not _proven(source)


def test_assigned_from_starred_call_is_not_proven() -> None:
    source = '''
def _utc_timestamp(value) -> str:
    return str(value)

def f(stage, args):
    claimed = _utc_timestamp(*args)
    return claimed.replace("+00:00", "Z")
'''
    assert not _proven(source)

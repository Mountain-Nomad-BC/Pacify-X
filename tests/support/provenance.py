"""Shared provenance fixtures for effect-surface recognizer tests.

Four test modules previously carried byte-identical copies of `_proven`, which
structural integrity reports as duplicated logic. The recognizer itself lives in
`runtime.effect_surface`; only this thin assertion wrapper was duplicated.
"""

from __future__ import annotations

import ast


def proven_replace_call(source: str) -> bool:
    """Return whether the single `replace` call in `source` is proven pure-string.

    The fixture contract is exactly one `replace` call; more or fewer means the
    test is not exercising what it claims to.
    """
    from runtime.effect_surface import _pure_string_replace_resolver

    tree = ast.parse(source)
    resolver = _pure_string_replace_resolver(tree)
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "replace"
    ]
    assert len(calls) == 1, "fixture must contain exactly one replace call"
    return resolver(calls[0])

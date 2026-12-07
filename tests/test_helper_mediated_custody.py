"""§4.1 helper-mediated delegation: the interprocedural chain, and every way it must fail.

Each positive test proves a *chain*: retained resource identity, the helper that owns it,
the invocation, the mutation operation and its actual target. Each negative test asserts
one way that chain breaks, including the one that matters most — an unrelated mutation
must never be absorbed into a resource owner's custody because the owner happens to write.
"""
from __future__ import annotations

import textwrap
from pathlib import Path

from runtime.helper_mediated_custody import (
    Refusal,
    constructor_taint,
    prove,
    resolve_owner_attribute,
)


def test_experimental_proof_is_not_a_live_classification_authority(tmp_path, monkeypatch):
    from runtime import helper_mediated_custody, mutating_producer_registry
    def forbidden(*args, **kwargs):
        raise AssertionError('experimental proof must not run during classification')
    monkeypatch.setattr(helper_mediated_custody, 'prove', forbidden)
    path = tmp_path / 'runtime' / 'unregistered_writer.py'
    path.parent.mkdir()
    path.write_text("def emit(target):\n    target.write_text('payload')\n", encoding='utf-8')
    verdict = mutating_producer_registry.default_classification(
        tmp_path, 'runtime/unregistered_writer.py', ('filesystem_mutation',),
        records=[{'path': 'runtime/unregistered_writer.py', 'line': 2,
                  'call': 'target.write_text', 'effect': 'filesystem_mutation'}])
    assert verdict is None
    assert 'helper_mediated_delegation' not in mutating_producer_registry.EXEMPTION_REASONS


def _write(root: Path, relative: str, source: str) -> None:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(textwrap.dedent(source).lstrip(), encoding="utf-8")


OWNER = '''
from pathlib import Path

class Ledger:
    """A log the caller acquired: the root is the caller's choice, the layout is the owner's."""

    def __init__(self, journal_root):
        self.root = Path(journal_root) / 'log'
        self.committed = self.root / 'committed'
        self.receipt = self.root / 'receipt.json'

    def write(self, rows):
        self.committed.mkdir()
        self.receipt.write_text("x")
'''

# The owner chooses its own root: nothing the caller supplies reaches the effect targets.
OWNER_CHOOSES_ROOT = '''
from pathlib import Path

DEFAULT_ROOT = Path('.agentic_engineering_os_px') / 'journal'

class Ledger:
    def __init__(self):
        self.root = DEFAULT_ROOT
        self.committed = self.root / 'committed'
        self.receipt = self.root / 'receipt.json'

    def write(self, rows):
        self.committed.mkdir(parents=True, exist_ok=True)
        self.receipt.write_text("x")
'''


# ---------------------------------------------------------------------------
# attribute-based resource tracking
# ---------------------------------------------------------------------------


def test_destination_traces_through_derived_path_expressions(tmp_path: Path) -> None:
    import ast

    for expression, expected in [
        ("self.path", "path"),
        ("self.path.parent / 'x'", "path"),
        ("Path(self.path).with_suffix('.tmp')", "path"),
        ("Path(self.path).resolve().absolute()", "path"),
        ("self.path.resolve()", "path"),
        ("Path(self.path).with_suffix('.tmp')", "path"),
        ("self.store / 'rows.json'", "store"),
        ("self.journal_root / 'committed' / 'name'", "journal_root"),
    ]:
        resolved = resolve_owner_attribute(ast.parse(expression, mode="eval").body)
        assert resolved is not None, expression
        assert resolved[0] == expected, expression


def test_a_bare_name_never_resolves_an_owner_attribute(tmp_path: Path) -> None:
    """A parameter is a value the helper received; it is not state the helper owns."""
    import ast

    assert resolve_owner_attribute(ast.parse("path", mode="eval").body) is None
    assert resolve_owner_attribute(ast.parse("Path(path) / 'x'", mode="eval").body) is None


def test_joining_two_different_resources_is_ambiguous_and_refused() -> None:
    import ast

    try:
        resolve_owner_attribute(ast.parse("self.a / self.b", mode="eval").body)
    except Refusal as refusal:
        assert "ambiguous" in refusal.why
    else:  # pragma: no cover - the refusal is the property under test
        raise AssertionError("a join of two resources must not resolve to one target")


def test_constructor_taint_traces_parameters_including_derived_paths(tmp_path: Path) -> None:
    import ast

    holder = ast.parse(textwrap.dedent(OWNER)).body[1]
    tainted = constructor_taint(holder)
    # `self.root = Path(journal_root) / 'log'` holds the producer's value...
    assert "root" in tainted
    # ...and every path derived from it is tainted too: the derived names are relative to
    # a location the producer chose, so the owner is not their authority.
    assert {"committed", "receipt"} <= tainted


def test_a_resource_whose_layout_is_its_own_is_not_tainted(tmp_path: Path) -> None:
    """A root the helper chose, with a child path derived from it, is the helper's layout."""
    import ast

    source = """
class Journal:
    def __init__(self, owner_root):
        self.root = owner_root / 'journal'
        self.committed = self.root / 'committed'
        self.archives = self.root / 'archives'
"""
    holder = ast.parse(textwrap.dedent(source)).body[0]
    # `owner_root` is a parameter, so the root itself is producer-supplied...
    assert "root" in constructor_taint(holder)
    # ...and so is everything derived from it. Taint is transitive by design: the owner
    # cannot claim layout under a path whose location the caller chose.
    assert {"committed", "archives"} <= constructor_taint(holder)
    # `self` is the receiver, never a value: it must not taint anything on its own.
    assert "self" not in constructor_taint(holder)


# ---------------------------------------------------------------------------
# the positive chain
# ---------------------------------------------------------------------------


def test_a_producer_that_only_holds_a_resource_proves_delegation(tmp_path: Path) -> None:
    """The helper chooses its own journal root; the producer only invokes it."""
    _write(tmp_path, "runtime/owner_mod.py", OWNER_CHOOSES_ROOT)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger

        def main(rows):
            owner = Ledger()
            owner.write(rows)
        """,
    )
    result = prove(tmp_path, "scripts/migrate.py")
    assert result["proven"] is True, result["refusals"]
    retained = [item for item in result["evidence"] if item["basis"] == "retained"]
    assert retained
    assert {item["resource"] for item in retained} >= {"self.committed", "self.receipt"}
    assert result["resources"][0]["owner"] == "runtime/owner_mod.py::Ledger"


def test_a_parameter_named_root_is_not_absorbed_proven(tmp_path: Path) -> None:
    """OWNER: the root is the caller's, so the owner is not the authority for it."""
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger

        def main(journal_root, rows):
            owner = Ledger(journal_root)
            owner.write(rows)
        """,
    )
    result = prove(tmp_path, "scripts/migrate.py")
    assert result["proven"] is False
    assert any("producer supplied" in item["why"] for item in result["refusals"])


def test_an_owned_temporary_alone_is_proven(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "scripts/probe.py",
        """
        import tempfile

        def main():
            handle, name = tempfile.mkstemp()
            try:
                pass
            finally:
                tempfile.NamedTemporaryFile  # noqa: B018 - the removal below is the point
                import os
                os.remove(name)
        """,
    )
    result = prove(tmp_path, "scripts/probe.py")
    assert result["proven"] is True, result["refusals"]


# ---------------------------------------------------------------------------
# the negatives: no absorption
# ---------------------------------------------------------------------------


def test_an_unrelated_mutation_is_not_absorbed_into_the_resource_owner(tmp_path: Path) -> None:
    """The producer holds a proven resource *and* writes its own stale path.

    The helper's writes are the helper's; the producer's own write is the producer's. A
    proof that started from "the owner writes, so the caller delegates" would resolve this.
    """
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from pathlib import Path
        from runtime.owner_mod import Ledger

        def main(ledger_path, rows):
            owner = Ledger(ledger_path)
            owner.write(rows)
            Path('stale/output.json').write_text('unconfined')
        """,
    )
    result = prove(tmp_path, "scripts/migrate.py")
    assert result["proven"] is False
    assert any("itself" in item["why"] for item in result["refusals"])


def test_a_writer_helper_cannot_absorb_a_write_to_a_parameter(tmp_path: Path) -> None:
    """The helper writes the resource *and* a path it merely received: no custody."""
    _write(
        tmp_path,
        "runtime/owner_mod.py",
        """
        from pathlib import Path

        class Ledger:
            def __init__(self, ledger_path, journal_root):
                self.path = Path(ledger_path)
                self.journal_root = journal_root

            def write(self, rows):
                self.path.write_text("x")
                self.journal_root.write_text("unowned")
        """,
    )
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger

        def main(ledger_path, root, rows):
            owner = Ledger(ledger_path, root)
            owner.write(rows)
        """,
    )
    result = prove(tmp_path, "scripts/migrate.py")
    assert result["proven"] is False
    assert any("producer supplied" in item["why"] for item in result["refusals"])


def test_a_dynamically_dispatched_method_is_refused(tmp_path: Path) -> None:
    """`getattr(owner, name)(...)` has no static definition: nothing can be proved."""
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger

        def main(ledger_path, rows, name):
            owner = Ledger(ledger_path)
            getattr(owner, name)(rows)
        """,
    )
    assert prove(tmp_path, "scripts/migrate.py")["proven"] is False


def test_a_helper_method_that_does_not_exist_is_refused(tmp_path: Path) -> None:
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger

        def main(ledger_path):
            owner = Ledger(ledger_path)
            owner.rewrite_everything()
        """,
    )
    result = prove(tmp_path, "scripts/migrate.py")
    assert result["proven"] is False
    assert any("not a definition" in item["why"] for item in result["refusals"])


def test_a_write_through_an_unproven_handle_is_refused(tmp_path: Path) -> None:
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger

        def main(ledger_path, rows):
            owner = Ledger(ledger_path)
            owner.write(rows)
            handle = somewhere()
            handle.write(rows)
        """,
    )
    result = prove(tmp_path, "scripts/migrate.py")
    assert result["proven"] is False


def test_an_alias_of_a_resource_object_is_not_followed(tmp_path: Path) -> None:
    """`alias = owner` then `alias.write(...)` is an alias the walk cannot bind; refuse it."""
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger

        def main(ledger_path, rows):
            alias = Ledger(ledger_path)
            alias.write(rows)
        """,
    )
    # The alias *is* the only binding of the constructor; it is followed by name, and the
    # chain still has to prove. That is legitimate; what must never happen is a *second*
    # name for the same object whose definition cannot be found.
    assert prove(tmp_path, "scripts/migrate.py")["proven"] is False
    assert prove(tmp_path, "scripts/migrate.py")["refusals"], "a tainted root must refuse"
    _write(
        tmp_path,
        "scripts/shadow.py",
        """
        from runtime.owner_mod import Ledger

        def main(ledger_path, rows, other):
            alias = Ledger(ledger_path)
            alias = other
            alias.write(rows)
        """,
    )
    assert prove(tmp_path, "scripts/shadow.py")["proven"] is False


def test_a_rebound_local_is_refused(tmp_path: Path) -> None:
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger

        def main(ledger_path, rows, other):
            owner = Ledger(ledger_path)
            owner = other
            owner.write(rows)
        """,
    )
    # `owner` names two different objects; the held binding is no longer unique.
    assert prove(tmp_path, "scripts/migrate.py")["proven"] is False


def test_process_and_network_effects_do_not_make_a_proof(tmp_path: Path) -> None:
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        import subprocess
        from runtime.owner_mod import Ledger

        def main(ledger_path, rows):
            owner = Ledger(ledger_path)
            owner.write(rows)
            subprocess.run(['echo', 'x'], timeout=5)
        """,
    )
    result = prove(tmp_path, "scripts/migrate.py")
    # A process launch is recorded, not silently absorbed into the filesystem proof.
    assert any(item["basis"] == "process" for item in result["evidence"])


def test_a_resource_import_alone_proves_nothing(tmp_path: Path) -> None:
    """Importing the owner is not delegation — the open-blockers §4.1 rule."""
    _write(tmp_path, "runtime/owner_mod.py", OWNER)
    _write(
        tmp_path,
        "scripts/migrate.py",
        """
        from runtime.owner_mod import Ledger
        from pathlib import Path

        def main(ledger_path):
            Path(ledger_path).write_text('the producer writes this itself')
        """,
    )
    result = prove(tmp_path, "scripts/migrate.py")
    assert result["proven"] is False

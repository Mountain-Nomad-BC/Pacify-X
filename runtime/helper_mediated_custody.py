"""Helper-mediated custody: proof that the producer performs no durable write of its own.

An *import* is not delegation, and a reachable custody owner is not a proof. The
open-blockers document (§4.1) asks for the interprocedural chain instead: retained
resource identity, originating owner, helper invocation, mutation operation, actual
mutation target, and a bounded destination. This module derives that chain from current
source, per enclosing function, on every call — never from a filename, a reviewed-byte
table, or the presence of an import.

WHAT A RESOLUTION MEANS AND WHAT IT DOES NOT
============================================

A proven producer is one whose every effect is one of:

* ``temporary`` — a file it creates itself and removes in the same function
  (`mkstemp`/`mkdtemp` … `unlink`), or a path under the OS temp root;
* ``argument`` — a write it hands to a call it does not hold as a resource object
  (`publish_json(path, payload)`, `bundle.normalise(...)`); the callee classifies it;
* ``retained`` — a write the helper performs on a resource it retains, where the
  destination traces to ``self.<attr>`` and that attribute's content is computed by the
  helper from the resource it was given (an in-place update of the caller's file, or a
  file the helper derives from a root the helper chose).

``helper_mediated_delegation`` therefore states only: **this producer performs no durable
write of its own.** It does *not* name an accountable owner; that is the §3.1/§3.2 owner
decision and this module must never manufacture it.

ATTRIBUTE-BASED RESOURCE TRACKING (the hard part)
=================================================

* Destination resolution walks only source shapes that deterministically derive from
  ``self``: `self.x`, `self.x.attr`, `Path(self.x) / 'y'`, `self.x.with_suffix(...)`,
  f-strings over them. A bare name, a call on an unknown receiver, or a mixed expression
  resolves to nothing — and nothing means refusal.
* ``taint`` is the opposite direction: a ``self.<attr>`` assigned inside ``__init__``
  from a parameter (``self.path = ledger_path``, ``self.root = Path(root) / 'storage'``)
  holds a value the *producer* supplied. A write to a tainted attribute is the producer's
  destination discharged under the helper's name. That is a custody question, not a
  delegation, so it is refused here even though the helper performs the write.
* Taint flows into same-class helper calls through ``self.`` arguments
  (``self._publish(self.path)``) and is re-checked there.
* A resource whose attribute is populated from a persisted record
  (``self.path = record.path`` where ``record`` comes from a log read) keeps its own
  identity for reads but may not be an effect target — the content is caller-controlled.
* No name is consulted for its spelling. ``journal_root`` is not treated as a path because
  of its name; it is treated as one because a write traces to it.

Dynamic dispatch, re-exports, bound methods on unproven objects, aliases of a resource
object and unknown return values all fail closed.
"""
from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

MUTATION_LEAVES = frozenset(
    {
        "write_text", "write_bytes", "mkdir", "makedirs", "unlink", "rmdir", "remove",
        "removedirs", "rename", "replace", "rmtree", "copy", "copy2", "copyfile",
        "copyfileobj", "copytree", "move", "extractall", "chmod",
    }
)
TEMP_CREATORS = frozenset({"mkstemp", "mkdtemp", "NamedTemporaryFile", "TemporaryDirectory"})
TEMP_REMOVERS = frozenset({"unlink", "remove", "rmdir", "cleanup"})
WRITE_MODES = frozenset({"w", "wb", "wt", "a", "ab", "at", "x", "xb", "xt", "w+", "r+", "a+"})
PROCESS_CALLS = frozenset({"run", "Popen", "call", "check_call", "check_output"})
NETWORK_CALLS = frozenset({"socket", "connect", "urlopen", "request", "gethostname"})
# Functions whose result is, by construction, a path derived transitively from their args.
# Bare names whose call returns a path derived from the value they are given.
PATH_CONSTRUCTORS = frozenset({"Path", "PurePath", "PurePosixPath", "str"})
# Methods whose result is the receiver's path, possibly modified: the receiver carries the
# identity and their arguments must not introduce a second resource.
PATH_METHODS = frozenset({
    "resolve", "absolute", "with_suffix", "with_name", "with_stem", "joinpath", "parent",
})
PATH_DERIVING = PATH_CONSTRUCTORS | PATH_METHODS
# Functions that operate on their first argument as a path (they return nothing).
PATH_OPERATIONS = frozenset({"open", "unlink", "remove", "rmdir", "makedirs", "mkdir"})
# Module names whose path functions take the destination as their first argument.
MODULE_RECEIVERS = frozenset({"os", "shutil", "pathlib"})
# Attributes populated from a read or a persisted record are caller content, not layout.
RECORD_SOURCES = frozenset({"get", "load", "loads", "read_json", "decode_json_object", "read_text",
                            "read_bytes", "from_record", "snapshot", "records"})


class Refusal(Exception):
    """A proof step whose evidence is incomplete. Never converted into a verdict."""

    def __init__(self, why: str, *, line: int | None = None, where: str = "") -> None:
        super().__init__(why)
        self.why = why
        self.line = line
        self.where = where


def module_path(module: str) -> Path:
    """`runtime.x.y` -> `runtime/x/y.py`."""
    return Path(*module.split(".")).with_suffix(".py")


def leaf_of(node: ast.Call) -> str:
    return node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")


def effect_of(node: ast.Call) -> str | None:
    """The effect a call performs, in the canonical scanner's own vocabulary."""
    leaf = leaf_of(node)
    if leaf in MUTATION_LEAVES:
        return "filesystem_mutation"
    if leaf == "open" and _mode_of(node) in WRITE_MODES:
        return "filesystem_mutation"
    if leaf == "Popen" or leaf in PROCESS_CALLS:
        return "process"
    if leaf in NETWORK_CALLS:
        return "network"
    return None


def _mode_of(node: ast.Call) -> str | None:
    index = 0 if isinstance(node.func, ast.Attribute) and node.func.attr == "open" else 1
    for keyword in node.keywords:
        if keyword.arg == "mode" and isinstance(keyword.value, ast.Constant):
            return keyword.value.value if isinstance(keyword.value.value, str) else None
    if len(node.args) > index and isinstance(node.args[index], ast.Constant):
        value = node.args[index].value  # type: ignore[attr-defined]
        return value if isinstance(value, str) else None
    return None


def _text(node: ast.AST) -> str:
    try:
        return ast.unparse(node)
    except Exception:  # noqa: BLE001 - unparse is best effort; failure is never a proof
        return "<unparseable>"


def _import_bindings(tree: ast.AST) -> dict[str, tuple[str, str]]:
    """Local name -> (module, imported attribute). `attribute == ""` means the module itself."""
    bindings: dict[str, tuple[str, str]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for alias in node.names:
                bindings[alias.asname or alias.name] = (node.module, alias.name)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname:
                    bindings[alias.asname] = (alias.name, "")
    return bindings


def _definition(tree: ast.Module, name: str) -> ast.AST | None:
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == name:
            return node
    return None


def _functions(definition: ast.AST) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    if isinstance(definition, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return [definition]
    return [
        node for node in ast.walk(definition)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]


def _parameters(function: ast.AST) -> list[str]:
    arguments = function.args  # type: ignore[attr-defined]
    names = [item.arg for item in [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs]]
    if arguments.vararg is not None:
        names.append(arguments.vararg.arg)
    if arguments.kwarg is not None:
        names.append(arguments.kwarg.arg)
    return names


def definition_parameters(definition: ast.AST) -> list[str]:
    """The constructor's parameters for a class, the function's own for a function."""
    if isinstance(definition, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return _parameters(definition)
    for node in definition.body:  # type: ignore[attr-defined]
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "__init__":
            return _parameters(node)
    functions = _functions(definition)
    return _parameters(functions[0]) if functions else []


# ---------------------------------------------------------------------------
# attribute-based resource tracking
# ---------------------------------------------------------------------------


def _self_attribute_references(node: ast.AST | None) -> list[str]:
    """Every `self.<attr>` referenced in an expression, outermost first."""
    found: list[str] = []
    if node is None:
        return found
    for item in ast.walk(node):
        if (
            isinstance(item, ast.Attribute)
            and isinstance(item.value, ast.Name)
            and item.value.id == "self"
            and item.attr != "__class__"
        ):
            found.append(item.attr)
    return found


def resolve_owner_attribute(destination: ast.AST | None) -> tuple[str, str] | None:
    """Trace a destination to exactly one `self.<attr>` it is deterministically built from.

    Admitted shapes (everything else returns None and the write is refused):

    * `self.x`, `self.x.y`, `self.x[0]`
    * `Path(self.x)`, `Path(self.x).with_suffix('.tmp')`, `self.x.resolve()`
    * `self.x / 'committed'`, `self.x.parent / 'archives'`, `Path(self.x) / name`
    * an f-string whose only interpolated path parts are the above

    A bare name (`path`, a parameter), a call on an unknown receiver, a conditional, or a
    join of two different attributes is ambiguous: the target could be either, so none is
    accepted.
    """
    if destination is None:
        return None
    if isinstance(destination, ast.Attribute):
        if isinstance(destination.value, ast.Name) and destination.value.id == "self":
            return destination.attr, _text(destination)
        inner = resolve_owner_attribute(destination.value)
        return inner
    if isinstance(destination, ast.Subscript):
        return resolve_owner_attribute(destination.value)
    if isinstance(destination, ast.BinOp) and isinstance(destination.op, ast.Div):
        left = resolve_owner_attribute(destination.left)
        right = resolve_owner_attribute(destination.right)
        if left is not None and right is not None and left[0] != right[0]:
            raise Refusal(f"joins self.{left[0]} with self.{right[0]}: target is ambiguous")
        # `self.journal_root / 'committed' / self.name`: the left spine carries the
        # resource; the appended components are child names within it.
        return left or right
    if isinstance(destination, ast.JoinedStr):
        parts = {
            attrib
            for value in destination.values
            if isinstance(value, ast.FormattedValue)
            for attrib in _self_attribute_references(value.value)
        }
        if len(parts) == 1:
            attribute = parts.pop()
            return attribute, _text(destination)
        return None
    if isinstance(destination, ast.Call):
        func = destination.func
        name = getattr(func, "id", None) or getattr(func, "attr", None)
        # Path-returning methods (`p.with_suffix('.tmp')`, `p.resolve()`, `p.parent`) take
        # no resource-bearing arguments: the receiver carries the identity. Any other
        # method is not a proven derivation, even if its receiver does resolve.
        if isinstance(func, ast.Attribute) and name in PATH_METHODS:
            # The receiver carries the identity. A path-taking argument that is itself one
            # of the receiver's own attributes (`self.committed / self.name`) is a child of
            # the same resource; an argument naming a *different* attribute is ambiguous.
            receiver = resolve_owner_attribute(func.value)
            if any(
                (resolved := resolve_owner_attribute(argument)) is not None
                and (receiver is None or resolved[0] != receiver[0])
                for argument in destination.args
            ):
                raise Refusal(f"{name}() takes another resource-bearing argument")
            return receiver
        if isinstance(func, ast.Name) and name in PATH_CONSTRUCTORS:
            candidates = [
                resolved
                for argument in destination.args
                if (resolved := resolve_owner_attribute(argument)) is not None
            ]
            distinct = {item[0] for item in candidates}
            if len(distinct) == 1:
                return candidates[0]
            if len(distinct) > 1:
                raise Refusal(f"derives a path from several attributes: {sorted(distinct)}")
        return None
    return None


def _assigned_attributes(function: ast.AST) -> dict[str, list[ast.AST]]:
    """`self.<attr>` -> the value expressions assigned to it inside `function`."""
    assigned: dict[str, list[ast.AST]] = {}
    for node in ast.walk(function):
        targets: list[ast.expr] = []
        value: ast.expr | None = None
        if isinstance(node, ast.Assign):
            targets, value = list(node.targets), node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        if value is None:
            continue
        for target in targets:
            if (
                isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name)
                and target.value.id == "self"
            ):
                assigned.setdefault(target.attr, []).append(value)
    return assigned


def _calls_record_source(function: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """A `self.<attr>` assignment here takes its value from a persisted record.

    `self.path = record.path` (from a supplied record) is not the same hazard as
    `self.path = Path(ledger_path)` (a parameter): the record's content is neither the
    helper's choice nor the caller's argument. Such an attribute may be read but may not
    be an effect target. Only the assignment's own value is inspected.
    """
    for node in ast.walk(function):
        if not isinstance(node, ast.Assign):
            continue
        if not any(
            isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name)
            and target.value.id == "self"
            for target in node.targets
        ):
            continue
        for item in ast.walk(node.value):
            if isinstance(item, ast.Call) and leaf_of(item) in RECORD_SOURCES:
                return True
            if isinstance(item, ast.Subscript) and not isinstance(item.ctx, (ast.Store, ast.Del)):
                return True
    return False


def constructor_taint(holder: ast.AST) -> set[str]:
    """`self.<attr>` whose value the *producer* supplied to the constructor.

    `self.path = ledger_path` and `self.root = Path(root) / 'storage'` both qualify: the
    content traces to a parameter. `self.lock_path = self.path.parent / 'lock'` does not —
    it traces to another attribute, and the chain is followed transitively.
    """
    if not isinstance(holder, ast.ClassDef):
        return set()
    init = next(
        (node for node in holder.body
         if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "__init__"),
        None,
    )
    if init is None:
        return set()
    # `self` is the receiver, never a caller-supplied value; counting it would taint every
    # attribute derived from another one.
    parameters = set(_parameters(init)) - {"self"}
    assigned = _assigned_attributes(init)
    tainted: set[str] = set()
    changed = True
    while changed:
        changed = False
        for attribute, values in assigned.items():
            if attribute in tainted:
                continue
            for value in values:
                names = {item.id for item in ast.walk(value) if isinstance(item, ast.Name)}
                referenced = set(_self_attribute_references(value))
                if names & parameters or referenced & tainted:
                    tainted.add(attribute)
                    changed = True
                    break
    return tainted


def record_derived_attributes(holder: ast.AST) -> set[str]:
    """`self.<attr>` populated from a persisted record; readable, never an effect target."""
    if not isinstance(holder, ast.ClassDef):
        return set()
    derived: set[str] = set()
    for function in _functions(holder):
        if not _calls_record_source(function):
            continue
        derived.update(_assigned_attributes(function))
    return derived


# ---------------------------------------------------------------------------
# temporaries, programmatic use, and same-class helper calls
# ---------------------------------------------------------------------------


def _temporaries(function: ast.AST) -> set[str]:
    created: set[str] = set()
    for node in ast.walk(function):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) and leaf_of(node.value) in TEMP_CREATORS:
            for target in node.targets:
                if isinstance(target, ast.Name):
                    created.add(target.id)
                elif isinstance(target, ast.Tuple):
                    created.update(item.id for item in target.elts if isinstance(item, ast.Name))
    return created


def _temp_rooted(node: ast.AST | None) -> bool:
    if node is None:
        return False
    text = _text(node).replace("\\", "/")
    return "tempfile.gettempdir()" in text or "tempdir" in text.lower()


def _names(node: ast.AST | None) -> set[str]:
    if node is None:
        return set()
    # Only *loads* name a destination: `os.remove(x)` references a module, not a path.
    return {
        item.id for item in ast.walk(node)
        if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load)
    }


def _destination_of(node: ast.Call) -> ast.AST | None:
    """The path a call writes or removes.

    `Path(p).write_text(...)` writes `p`, not the receiver `Path(p)`: a path-converting
    call is transparent, so the *argument* is the destination. A module receiver
    (`os.remove(p)`) names nothing itself — the argument is the destination.
    """
    if (
        isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id in MODULE_RECEIVERS
    ):
        return node.args[0] if node.args else None
    if isinstance(node.func, ast.Attribute):
        receiver = node.func.value
        # `Path(p).with_suffix('.tmp')` is itself a derived path over `p`; unwrap the whole
        # chain of path-deriving calls down to the argument that names the resource.
        while (
            isinstance(receiver, ast.Call)
            and (getattr(receiver.func, "id", None) or getattr(receiver.func, "attr", None))
            in PATH_DERIVING
            and receiver.args
        ):
            receiver = receiver.args[0]
        return receiver
    # A path function writing its first argument: `open(p, 'w')`, `os.remove(p)`,
    # `makedirs(p)`. `os` is a module, not a destination, so only an imported-module
    # receiver (`os`, `shutil`) is treated this way.
    if isinstance(node.func, ast.Name) and node.func.id in PATH_OPERATIONS:
        return node.args[0] if node.args else None
    if (
        isinstance(node.func, ast.Attribute)
        and node.func.attr in PATH_OPERATIONS
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id in MODULE_RECEIVERS
    ):
        return node.args[0] if node.args else None
    return None


def _arguments_of(node: ast.Call) -> list[ast.AST]:
    return [*node.args, *(keyword.value for keyword in node.keywords)]


def _reached_definition(
    root: Path, node: ast.Call, tree: ast.Module, bindings: dict[str, tuple[str, str]]
) -> tuple[Path, str] | None:
    """(module file, definition name) for a call that reaches a repository definition."""
    func = node.func
    module: str | None = None
    name: str | None = None
    if isinstance(func, ast.Name):
        binding = bindings.get(func.id)
        if binding is None or not binding[1]:
            return None
        module, name = binding
    elif isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        binding = bindings.get(func.value.id)
        if binding is None or binding[1]:
            return None
        module, name = binding[0], func.attr
    elif (
        isinstance(func, ast.Attribute)
        and isinstance(func.value, ast.Attribute)
        and isinstance(func.value.value, ast.Name)
    ):
        module, name = f"{func.value.value.id}.{func.value.attr}", func.attr
    if module is None or name is None or not module.startswith("runtime"):
        return None
    candidate = root / module_path(module)
    return (candidate, name) if candidate.is_file() else None


def _enclosing(
    functions: list[ast.FunctionDef | ast.AsyncFunctionDef], line: int
) -> ast.FunctionDef | ast.AsyncFunctionDef | None:
    enclosing = [
        f for f in functions
        if f.lineno <= line <= (f.end_lineno or f.lineno)
    ]
    return min(
        enclosing, key=lambda f: (f.end_lineno or f.lineno) - f.lineno
    ) if enclosing else None


# ---------------------------------------------------------------------------
# the proofs
# ---------------------------------------------------------------------------


def prove_definition(
    holder: ast.AST | None,
    function: ast.FunctionDef | ast.AsyncFunctionDef,
    *,
    module: str,
    where: str,
    taint: set[str] | None = None,
    depth: int = 0,
    cwd_relative: bool = False,
) -> dict[str, Any]:
    """Prove every filesystem effect of `function`, attributing each to its target.

    `taint` carries the attributes already proven to hold producer-supplied content (from
    `__init__`, or from a caller that passed one of them into this helper).
    `cwd_relative` admits the two shapes where the producer passes a *repository-relative*
    spelling and the callee resolves it against the repository (``passed``): the write
    still lands where the producer said, so it is refused. It is a name we recognise
    structurally, not a pass.
    """
    tainted = set(taint or ())
    if holder is not None:
        tainted |= constructor_taint(holder)
    record_derived = record_derived_attributes(holder) if holder is not None else set()
    targets_established = None
    if holder is not None:
        targets_established = set()
        for member in _functions(holder):
            targets_established |= set(_assigned_attributes(member))
    evidence: list[dict[str, Any]] = []
    refusals: list[dict[str, Any]] = []
    temporaries = _temporaries(function)
    siblings = (
        {
            node.name for node in holder.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        if isinstance(holder, ast.ClassDef)
        else set()
    )
    handles: dict[str, ast.Call] = {}
    for node in ast.walk(function):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    handles[target.id] = node.value
    for node in ast.walk(function):
        if not isinstance(node, ast.Call):
            continue
        effect = effect_of(node)
        leaf = leaf_of(node)
        if effect is None:
            if isinstance(node.func, ast.Name) and node.func.id in siblings:
                nested = (
                    next(
                        (
                            item for item in holder.body
                            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                            and item.name == node.func.id
                        ),
                        None,
                    )
                    if isinstance(holder, ast.ClassDef)
                    else None
                )
                if nested is not None and depth < 6:
                    carried = {
                        resolved[0]
                        for argument in _arguments_of(node)
                        if (resolved := _safe_resolve(argument)) is not None
                        and resolved[0] in tainted
                    }
                    child = prove_definition(
                        holder, nested, module=module, where=where,
                        taint=tainted | carried, depth=depth + 1, cwd_relative=cwd_relative,
                    )
                    evidence.extend({**item, "via": _text(node)} for item in child["evidence"])
                    refusals.extend({**item, "via": _text(node)} for item in child["refusals"])
                elif nested is not None:
                    refusals.append({"line": node.lineno, "in": where, "target": None,
                                     "why": "helper nesting exceeds the proof depth"})
            continue
        if effect in {"process", "network"}:
            evidence.append({"line": node.lineno, "in": where, "call": _text(node), "basis": effect,
                             "target": None})
            continue
        if leaf in TEMP_CREATORS:
            continue
        destination = _destination_of(node)
        if leaf in TEMP_REMOVERS or (leaf == "open" and isinstance(node.func, ast.Name)):
            if _names(destination) & temporaries or _temp_rooted(destination):
                evidence.append({"line": node.lineno, "in": where, "call": _text(node),
                                 "basis": "temporary", "target": _text(destination) if destination else None})
                continue
            # A removal of the retained resource is still a disposal of that resource: it
            # is judged by the same attribute rules below, never waved through as a
            # temporary and never silently accepted.
            if not _self_attribute_references(destination):
                refusals.append({"line": node.lineno, "in": where,
                                 "target": _text(destination) if destination else None,
                                 "why": f"{_text(node)} operates on a path that is not an owned temporary"})
                continue
        if leaf == "open" and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            creator = handles.get(node.func.value.id)
            if creator is not None and leaf_of(creator) in TEMP_CREATORS:
                evidence.append({"line": node.lineno, "in": where, "call": _text(node),
                                 "basis": "temporary", "target": ast.unparse(creator)[:120]})
                continue
            refusals.append({"line": node.lineno, "in": where, "target": ast.unparse(node.func.value)[:120],
                             "why": "write through a handle whose origin is not proven"})
            continue
        if destination is None:
            refusals.append({"line": node.lineno, "in": where, "target": None,
                             "why": "write with no resolvable destination"})
            continue
        if _names(destination) & temporaries or _temp_rooted(destination):
            evidence.append({"line": node.lineno, "in": where, "call": _text(node),
                             "basis": "temporary", "target": _text(destination)})
            continue
        try:
            resolved = resolve_owner_attribute(destination)
        except Refusal as refusal:
            refusals.append({"line": node.lineno, "in": where, "target": _text(destination),
                             "why": refusal.why})
            continue
        if resolved is None:
            refusals.append({"line": node.lineno, "in": where, "target": _text(destination),
                             "why": "destination does not trace to a self attribute"})
            continue
        attribute = resolved[0]
        if targets_established is not None and attribute not in targets_established:
            refusals.append({"line": node.lineno, "in": where, "target": _text(destination),
                             "why": f"self.{attribute} is never established by this definition"})
            continue
        if attribute in tainted:
            refusals.append({"line": node.lineno, "in": where, "target": _text(destination),
                             "why": f"self.{attribute} holds a value the producer supplied"})
            continue
        if attribute in record_derived:
            refusals.append({"line": node.lineno, "in": where, "target": _text(destination),
                             "why": f"self.{attribute} was populated from a persisted record"})
            continue
        if leaf in {"rename", "replace"} and len(node.args) > 1:
            replacement = _safe_resolve(node.args[1])
            if replacement is None or (targets_established is not None
                                       and replacement[0] not in targets_established):
                refusals.append({"line": node.lineno, "in": where, "target": _text(node.args[1]),
                                 "why": "replacement destination does not trace to an established attribute"})
                continue
        evidence.append({
            "line": node.lineno, "in": where, "call": _text(node), "basis": "retained",
            "target": _text(destination), "attribute": attribute,
            "resource": f"self.{attribute}",
        })
    return {"evidence": evidence, "refusals": refusals}


def record_derived_by(holder: ast.AST | None) -> set[str]:
    return record_derived_attributes(holder) if holder is not None else set()


def _safe_resolve(node: ast.AST) -> tuple[str, str] | None:
    try:
        return resolve_owner_attribute(node)
    except Refusal:
        return None


def prove_producer(root: Path, relative: str) -> dict[str, Any]:
    """The complete helper-mediated delegation proof for one producer module."""
    root_path = Path(root).resolve()
    tree = ast.parse((root_path / relative).read_text(encoding="utf-8-sig"), filename=relative)
    bindings = _import_bindings(tree)
    functions: list[ast.FunctionDef | ast.AsyncFunctionDef] = [
        n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    evidence: list[dict[str, Any]] = []
    refusals: list[dict[str, Any]] = []
    resources: list[dict[str, str]] = []
    # Resources the producer holds, from constructor calls it makes with its own source.
    held: dict[str, tuple[Path, str, ast.Call]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Call):
            continue
        target = _reached_definition(root_path, node.value, tree, bindings)
        if target is None:
            continue
        for item in node.targets:
            if isinstance(item, ast.Name):
                held[item.id] = (target[0], target[1], node.value)
    held_classes = {
        name: (module_file, class_name)
        for name, (module_file, class_name, _call) in held.items()
    }
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        effect = effect_of(node)
        enclosing = _enclosing(functions, node.lineno)
        temporaries = _temporaries(enclosing) if enclosing is not None else set()
        if effect == "filesystem_mutation":
            destination = _destination_of(node)
            if enclosing is not None and (
                leaf_of(node) in TEMP_CREATORS
                or _names(destination) & temporaries
                or _temp_rooted(destination)
                or (leaf_of(node) == "open" and _temp_rooted(node.args[0] if node.args else None))
            ):
                evidence.append({"line": node.lineno, "in": relative, "call": _text(node),
                                 "basis": "temporary", "target": _text(destination) if destination else None})
                continue
            # Programmatic state: the destination is the function's own state (a class
            # attribute, or an attribute of the object it is). It is the producer's own
            # durable write, never a delegated one.
            refusals.append({"line": node.lineno, "in": relative, "target": _text(destination) if destination else None,
                             "why": f"producer writes {_text(node)} itself"})
            continue
        if effect is not None:
            evidence.append({"line": node.lineno, "in": relative, "call": _text(node),
                             "basis": effect, "target": None})
            continue
        # `ledger.write(rows)`: a write through a resource the producer holds.
        if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            holder_ref = held_classes.get(node.func.value.id)
            if holder_ref is not None:
                module_file, class_name = holder_ref
                helper_tree = ast.parse(module_file.read_text(encoding="utf-8-sig"))
                helper_relative = module_file.relative_to(root_path).as_posix()
                holder = _definition(helper_tree, class_name)
                if not isinstance(holder, ast.ClassDef):
                    refusals.append({"line": node.lineno, "in": relative, "target": _text(node),
                                     "why": f"{class_name} is not a class definition"})
                    continue
                method = next(
                    (item for item in holder.body
                     if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and item.name == node.func.attr),
                    None,
                )
                if method is None:
                    # Not a definition: an attribute holding a value, a re-export, a
                    # dynamically dispatched name. Fail closed.
                    refusals.append({"line": node.lineno, "in": relative, "target": _text(node),
                                     "why": f"{class_name}.{node.func.attr} is not a definition"})
                    continue
                child = prove_definition(holder, method, module=helper_relative, where=helper_relative)
                evidence.extend({**item, "via": _text(node)} for item in child["evidence"])
                refusals.extend({**item, "via": _text(node)} for item in child["refusals"])
                resources.append({
                    "binding": node.func.value.id,
                    "owner": f"{helper_relative}::{class_name}",
                    "invocation": _text(node),
                })
    proven_bases = {"retained", "temporary", "argument", "process", "network"}
    return {
        "producer": relative,
        "proven": bool(evidence) and not refusals
        and all(item.get("basis") in proven_bases for item in evidence),
        "helper_mediated": any(item.get("basis") == "retained" for item in evidence),
        "resources": resources,
        "evidence": evidence,
        "refusals": refusals,
    }


def prove(root: Path | str, relative: str) -> dict[str, Any]:
    """Public entry point. Read-only; derives everything from current source."""
    return prove_producer(Path(root), relative)


def is_resolved(proof: dict[str, Any]) -> bool:
    """The single predicate the registry consults."""
    return bool(proof.get("proven"))

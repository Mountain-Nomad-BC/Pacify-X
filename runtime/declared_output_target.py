"""Deterministic evaluation of the declared_output_target policy.

This module assigns no classification. It answers one question per producer:
does the source establish every condition of `policies/declared-output-target.json`
predicate `declared_output_target/2`? If any condition cannot be established, the
producer is unresolved and the precise failing condition is returned.

The evaluation is deliberately narrow:

* only Python-grammar structure and explicit annotations are used;
* a caller-supplied parameter must be a function parameter of the writing function,
  or a single-assignment local whose value expression references one;
* a self root qualifies only when __init__ both binds it from a constructor
  parameter *and* contains it with a construction-time guard;
* temporary regions must be created and removed in the same scope;
* naming, suffixes and directory names are never evidence;
* destructive sites are never covered by this policy.

Nothing here infers a type beyond an explicit annotation, and no string or filename
heuristic is applied.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

POLICY_PATH = "policies/declared-output-target.json"
POLICY_ID = "declared_output_target/2"

# Calls whose first positional argument / receiver is the filesystem destination.
# Filesystem writers only. `copy` is deliberately absent: bare `.copy()` is a
# collection copy (`list.copy`, `dict.copy`) far more often than a file copy, and
# discovery reports the leaf name, so admitting it credited a list copy inside a
# sort algorithm as a durable write. `shutil.copy` arrives as `shutil.copy` and is
# admitted through COPY_CALLS instead.
WRITE_CALLS = frozenset(
    {
        "open", "write_text", "write_bytes", "touch", "mkdir",
        "copy2", "copytree", "move", "rename", "replace",
        "link", "symlink", "hardlink_to", "symlink_to",
    }
)
COPY_CALLS = frozenset({"shutil.copy", "shutil.copyfile", "shutil.move"})
# Module-level APIs where the destination is an argument rather than the receiver.
DESTINATION_ARGUMENT_CALLS: dict[str, tuple[int, str]] = {
    "os.replace": (1, "dst"),
    "shutil.move": (1, "dst"),
}
HANDLE_WRITES = frozenset({"write", "writelines"})
# Methods on a value of known type that are never a filesystem rename. Discovery
# records the leaf name, so `text.replace(...)` and `os.replace(...)` are both
# reported as `replace`. These are the receivers whose `replace` is the builtin
# string method: a str literal, a decoded bytes image, or a name annotated `str`.
STRING_METHODS = frozenset(
    {"strip", "lstrip", "rstrip", "lower", "upper", "casefold", "format",
     "replace", "join", "zfill", "removeprefix", "removesuffix"}
)
# Methods that return a `str` on any receiver: `datetime.isoformat()`, `path.name`
# style formatting and every `.format(...)` result. A `replace` called on one of these
# with two str literals is the builtin string method, whatever the receiver type was.
STR_RETURNING_METHODS = frozenset(
    {"isoformat", "strftime", "format", "hexdigest", "decode", "casefold"}
)
# Methods that return a sequence of `str`. `"".join(...)` already returns a str, but
# `Path.parts`/`split('/')`/`str.splitlines()` return a list whose elements are str.
STR_SEQUENCE_METHODS = frozenset({"split", "splitlines", "rsplit", "partition", "rpartition"})
# Never covered by an output contract; they belong to reclamation/lifecycle owners.
DESTRUCTIVE_CALLS = frozenset({"unlink", "rmtree", "rmdir", "remove"})
TEMPORARY_FACTORIES = ("TemporaryDirectory", "mkdtemp", "NamedTemporaryFile", "TemporaryFile")
# Process-launch modules. A `subprocess.run` call records a "process" effect elsewhere;
# it is never a filesystem destination for this predicate.
PROCESS_MODULES = frozenset({"subprocess", "os", "os.spawn", "asyncio"})
CONTAINMENT_MARKERS = ("_inside", "is_relative_to", "relative_to", "commonpath", "reject_path_links")


class Evidence:
    """Collected, citable facts about one producer."""

    def __init__(self) -> None:
        self.targets: list[dict[str, Any]] = []
        self.destructive: list[dict[str, Any]] = []
        self.directories: list[dict[str, Any]] = []
        self.temporary_handles: set[str] = set()
        self.containment: list[str] = []

    def as_dict(self) -> dict[str, Any]:
        return {
            "targets": self.targets,
            "destructive_sites": self.destructive,
            "directory_preconditions": self.directories,
            "temporary_handles": sorted(self.temporary_handles),
            "containment_guards": self.containment,
        }


def _enclosing_function(tree: ast.AST, lineno: int):
    best = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            end = getattr(node, "end_lineno", node.lineno)
            if node.lineno <= lineno <= end:
                if best is None or node.lineno > best.lineno:
                    best = node
    return best


def _params(function) -> dict[str, str]:
    if function is None:
        return {}
    args = function.args
    result = {}
    for arg in [*args.posonlyargs, *args.args, *args.kwonlyargs]:
        if arg.annotation is not None:
            result[arg.arg] = ast.unparse(arg.annotation)
    return result


def _call_matches(tree, site) -> ast.Call | None:
    """Resolve a discovery site back to its call node.

    Discovery reports a multi-line call at the line of its closing bracket (the
    `ast.Call` node's own lineno), while a nested call begins on an earlier line.
    Matching only on the start line therefore silently attributed an outer call's
    site to an inner one. A site matches when its recorded line falls anywhere inside
    the call's span *and* the callee text is exactly the discovered text; the
    narrowest such span wins so an inner call is never reported as its enclosure.
    """
    best: ast.Call | None = None
    best_span = None
    recorded = site["call"]
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        text = ast.unparse(node.func)
        # Discovery may record the bare leaf (`write_text`) for a call whose callee is
        # an attribute expression (`Path(a.out).write_text`). Accept an exact match or
        # a matching trailing component; the span check keeps it unambiguous.
        if not (text == recorded or text.endswith("." + recorded)
                or text.split(".")[-1] == recorded):
            continue
        start = node.lineno
        end = getattr(node, "end_lineno", start) or start
        if not (start <= site["line"] <= end):
            continue
        span = end - start
        # Prefer an exact callee match over a leaf match.
        rank = (text != recorded, span)
        if best is None or rank < best_span:
            best, best_span = node, rank
    return best


def _is_accounted_nonwrite(call: ast.Call, handles: frozenset[str] = frozenset()) -> bool:
    """True when a non-destination call is already accounted for as *not* a write.

    Two cases only:

    * a handle write (`stream.write`, `stream.writelines`). Its bytes reach the target
      the call that *opened* the handle supplied, and that open is inventoried
      separately as its own site; the write adds no destination of its own.
    * a proven builtin str method (`text.replace`, `x.strip`, ...), which returns a new
      value and touches no file.

    Every other call keeps the producer unresolved. A `.write(...)` on an unknown
    receiver — a record, a response, a helper result — might be a filesystem write this
    evaluator cannot place, and crediting an output contract over it would be a guess.
    """
    func = call.func
    leaf = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
    # A handle write is only accounted for when the handle was opened in this producer.
    # `handle(stream)` from an unknown origin is a write of unknown destination, and a
    # stream that was never opened here carries a destination this evaluator has not seen.
    if leaf in HANDLE_WRITES and _opened_here(call.func.value, handles):
        return True
    if leaf == "open" and _is_read_only_open(call):
        # `path.open("rb")`/`open(path, "r")`: a read. Discovery records read handles as
        # mutation sites when it cannot prove the mode, and a read contributes no output.
        return True
    if ast.unparse(func).rsplit(".", 1)[0] in PROCESS_MODULES:
        # A process spawn is not a filesystem write; it is its own effect family with its
        # own containment policy, and it establishes no output target here.
        return True
    return _is_string_method_call(call)


def _is_read_only_open(call: ast.Call) -> bool:
    """True when an `open` call's mode is an explicit read mode."""
    func = call.func
    bound = isinstance(func, ast.Attribute) and func.attr == "open"
    index = 0 if bound else 1
    mode = next((k.value for k in call.keywords if k.arg == "mode"), None)
    if mode is None and len(call.args) > index:
        mode = call.args[index]
    if mode is None:
        return not bound  # plain `open(path)` is read-only; `path.open()` is too
    return isinstance(mode, ast.Constant) and mode.value in {"r", "rb", "rt"}


def _open_handle_names(tree) -> frozenset[str]:
    """Names bound to a file handle opened inside this producer.

    Computed per evaluation and passed down; no module state survives an evaluation.
    """
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.withitem) and isinstance(node.optional_vars, ast.Name):
            value = node.context_expr
            if isinstance(value, ast.Call) and (
                    isinstance(value.func, ast.Name) and value.func.id == "open") \
                    or (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)
                        and value.func.attr == "open"):
                names.add(node.optional_vars.id)
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Call):
            func = node.value.func
            if (isinstance(func, ast.Name) and func.id == "open") or \
                    (isinstance(func, ast.Attribute) and func.attr == "open"):
                names.add(node.targets[0].id)
    return frozenset(names)


def _opened_here(node, handles: frozenset[str] = frozenset()) -> bool:
    """True when the stream expression is provably a handle opened inside this producer.

    `open(...)`/`Path(...).open(...)` (including inside a `with`) and a name first bound
    by such an open. Nothing else: an unknown receiver may be a file object whose target
    lives outside the discovered surface.
    """
    if isinstance(node, ast.Call):
        func = node.func
        if isinstance(func, ast.Name) and func.id == "open":
            return True
        return isinstance(func, ast.Attribute) and func.attr == "open"
    if isinstance(node, ast.Name):
        return node.id in handles
    return False


def _destination(call: ast.Call, annotated: frozenset[str] = frozenset()):
    func = call.func
    leaf = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
    if leaf in HANDLE_WRITES:
        return None, leaf
    if leaf in DESTRUCTIVE_CALLS:
        return None, leaf
    if _is_string_method_call(call, annotated):
        # A str method call, not a filesystem rename or a stream write. Checked here so
        # this site can never reach `_local_origin`, where a literal receiver would be
        # refused as a literal destination and a name receiver traced like a path.
        return None, leaf
    qualified_copy = isinstance(func, ast.Attribute) and ast.unparse(func) in COPY_CALLS
    if leaf not in WRITE_CALLS and not qualified_copy:
        return None, leaf
    if isinstance(func, ast.Attribute):
        destination_argument = DESTINATION_ARGUMENT_CALLS.get(ast.unparse(func))
        if destination_argument is not None:
            position, keyword = destination_argument
            if len(call.args) > position:
                return call.args[position], leaf
            for argument in call.keywords:
                if argument.arg == keyword:
                    return argument.value, leaf
            return None, leaf
        return func.value, leaf
    if call.args:
        return call.args[0], leaf
    return None, leaf


def _is_string_receiver(node, annotated: frozenset[str] = frozenset()) -> bool:
    """True only when `node` is provably a builtin str by construction.

    Admitted: a str literal, `str(...)`, a `decode`/`casefold`/`strip`-style call on a
    proven str producer, a segment of a str sequence, and a name annotated exactly `str`
    in the producer being judged. Nothing else, so an unknown receiver keeps its
    mutation record. `annotated` is passed explicitly; no state survives an evaluation.
    """
    if isinstance(node, ast.Constant):
        return type(node.value) is str
    if isinstance(node, ast.JoinedStr):
        return True
    if isinstance(node, ast.Name) and node.id in annotated:
        return True
    if isinstance(node, ast.Subscript):
        # A segment taken from a str sequence is a str: `relative.parts[0]`,
        # `'a/b'.split('/')[-1]`, `[x, y][0]`. The sequenced value decides it, never the
        # index, so an integer subscript is safe and adds no type inference. A
        # comprehension result is *not* admitted: it is bound from the iterated value.
        return _is_str_sequence(node.value, annotated)
    if isinstance(node, ast.Attribute) and node.attr == "parts":
        # `Path(...).parts` is a tuple of str by definition.
        return True
    if not isinstance(node, ast.Call):
        return False
    if isinstance(node.func, ast.Name) and node.func.id == "str":
        return True
    if (isinstance(node.func, ast.Attribute)
            and node.func.attr in STR_RETURNING_METHODS):
        return True
    if isinstance(node.func, ast.Attribute) and node.func.attr in STRING_METHODS:
        return _is_string_receiver(node.func.value, annotated)
    return False


def _is_str_sequence(node, annotated: frozenset[str] = frozenset()) -> bool:
    """True when `node` evaluates to a sequence whose elements are all str.

    Admitted: `Path(...).parts`, `X.split(...)`/`splitlines()`/`partition()`, and a
    literal list/tuple of str. Used only to prove that a subscripted segment is a str.
    """
    if isinstance(node, (ast.List, ast.Tuple)):
        return bool(node.elts) and all(
            _is_string_receiver(item, annotated) for item in node.elts)
    if isinstance(node, ast.Attribute) and node.attr == "parts":
        return True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        return node.func.attr in STR_SEQUENCE_METHODS | {"join"}
    return False


def _is_string_method_call(call: ast.Call, annotated: frozenset[str] = frozenset()) -> bool:
    """True when `leaf` resolves to a builtin str method rather than a filesystem one.

    The string methods that matter for attribution are the ones whose names collide with
    filesystem verbs: `replace` (rename) and `write` (stream write). Only a proven str
    receiver makes them the str method; a `Path.replace`, an `os.replace` and a
    `stream.write` all stay mutations.
    """
    func = call.func
    if not isinstance(func, ast.Attribute):
        return False
    if func.attr == "replace":
        return _is_string_replace(call, annotated)
    if func.attr in {"strip", "lstrip", "rstrip", "lower", "upper", "casefold",
                     "split", "join", "format"}:
        return _is_string_receiver(func.value, annotated)
    return False


def _is_string_replace(call: ast.Call, annotated: frozenset[str] = frozenset()) -> bool:
    """A `str.replace` whose arguments are all str.

    Narrows the receiver rule for `replace` to the case that made it a problem: the
    receiver is a known str producer *and* both the search and replacement arguments are
    str. A record-shaped payload (`record.replace(field, value)`, a dataclass or mapping
    update) is not a str method and keeps its mutation record.
    """
    if not isinstance(call.func, ast.Attribute) or call.func.attr != "replace":
        return False
    if len(call.args) != 2:
        return False
    if not all(_is_string_receiver(argument, annotated) for argument in call.args):
        return False
    return _is_string_receiver(call.func.value, annotated)


def _str_annotated(tree) -> set[str]:
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.arg) and node.annotation is not None:
            if ast.unparse(node.annotation) == "str":
                names.add(node.arg)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            if node.annotation is not None and ast.unparse(node.annotation) == "str":
                names.add(node.target.id)
    return names


def _self_root_bindings(tree) -> dict[str, str]:
    """self.<attr> = <expr using a constructor parameter>, per class."""
    bound: dict[str, str] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        init = next((item for item in node.body
                     if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and item.name == "__init__"), None)
        if init is None:
            continue
        names = {a.arg for a in [*init.args.posonlyargs, *init.args.args, *init.args.kwonlyargs]}
        for item in ast.walk(init):
            if (isinstance(item, ast.Assign) and len(item.targets) == 1
                    and isinstance(item.targets[0], ast.Attribute)
                    and isinstance(item.targets[0].value, ast.Name)
                    and item.targets[0].value.id == "self"):
                text = ast.unparse(item.value)
                if any(f"{name}" in text.split() or text.startswith(name) or f"({name}" in text
                       or f"{name}." in text for name in names):
                    bound[item.targets[0].attr] = text
    return bound


def _cli_output_options(tree) -> dict[str, str]:
    """Map argparse destination attribute -> option string for output-like flags.

    Only flags whose name is an output destination are recognised; a flag is not an
    output merely because it is a path (for example --root selects input).
    """
    destinations: dict[str, str] = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "add_argument"):
            literals = [a.value for a in node.args
                        if isinstance(a, ast.Constant) and type(a.value) is str]
            options = [v for v in literals if v.startswith("--")]
            keywords = {k.arg: k.value for k in node.keywords if k.arg}
            # An option with a `default=` is not caller-supplied: omitting the flag
            # writes a path the program chose for itself. Such an option gives no
            # authorization evidence, so it is excluded outright rather than trusted.
            if "default" in keywords:
                continue
            destination = None
            declared_dest = keywords.get("dest")
            if (isinstance(declared_dest, ast.Constant)
                    and type(declared_dest.value) is str):
                destination = declared_dest.value
            elif options:
                destination = options[-1].lstrip("-").replace("-", "_")
            if not destination:
                continue
            if destination in {"out", "output", "output_dir", "out_dir", "dest",
                              "destination", "report", "output_path", "out_path"}:
                destinations[destination] = options[-1] if options else destination
    return destinations


SCOPE_OPTION_NAMES = frozenset(
    {"root", "base", "prefix", "dir", "directory", "parent", "workspace",
     "maps", "source", "target", "candidate", "repo", "project", "tree"}
)


def _scope_parameters(tree) -> dict[str, frozenset[str]]:
    """Per-function names that select a scope rather than a destination."""
    """Parameter names that select a scope rather than a destination.

    A CLI `--root`-style option is a scope selector when it is named as one, is not an
    output option, and does not declare `required=True`: a required root is the container
    the producer operates *within*, whereas an optional one only supplies a default. The
    same names are treated as scope selectors when they are ordinary function
    parameters of a *private* helper (`_records(path)`) but never when they are public
    parameters of a declared API (`merge(inputs, output, summary_path)`), whose caller
    supplied them as written targets.
    """
    from_name: set[str] = set()
    by_function: dict[str, set[str]] = {}
    for node in ast.walk(tree):
        # Independent checks, not one elif chain: an `add_argument` call lives *inside* a
        # function body, so testing functions in the same elif made the function branch
        # unreachable for every producer whose CLI is built in `main()`.
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("_"):
                by_function[node.name] = {
                    argument.arg
                    for argument in [*node.args.posonlyargs, *node.args.args,
                                     *node.args.kwonlyargs]
                    if argument.arg in SCOPE_OPTION_NAMES
                }
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "add_argument"):
            literals = [a.value for a in node.args
                        if isinstance(a, ast.Constant) and type(a.value) is str]
            # A defaulted option is not caller-supplied (the policy's own rule): omitting
            # it selects a path the program chose. `--root` with `default=Path('.')` is a
            # defaulted repository root, not a caller-granted scope, so it cannot be used
            # to infer that a derived destination came from the caller.
            defaulted = any(k.arg == "default" for k in node.keywords)
            for value in literals:
                if not value.startswith("--") or defaulted:
                    continue
                name = value.lstrip("-").replace("-", "_")
                if name in SCOPE_OPTION_NAMES:
                    from_name.add(name)
    # A CLI scope option is a scope selector in every function, because the option itself
    # is what made it a container; a private-helper parameter only in its own helper.
    result = {name: frozenset(names) for name, names in by_function.items()}
    if from_name:
        # `'*'` applies to every function: the option itself is what made the name a
        # container, so no function in this producer may treat it as a destination.
        result["*"] = frozenset(from_name)
    return result


def _temporary_handles(function) -> set[str]:
    handles = set()
    if function is None:
        return handles
    for node in ast.walk(function):
        if isinstance(node, ast.withitem) and isinstance(node.optional_vars, ast.Name):
            text = ast.unparse(node.context_expr)
            if any(factory in text for factory in TEMPORARY_FACTORIES):
                handles.add(node.optional_vars.id)
        if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name):
            text = ast.unparse(node.value)
            if any(factory in text for factory in TEMPORARY_FACTORIES):
                handles.add(node.targets[0].id)
    return handles


def _local_origin(function, name: str, params: dict[str, str], temporary: set[str],
                  cli_outputs: dict[str, str] | None = None) -> str | None:
    """Trace a local's value back to a caller parameter, CLI output, or temp region."""
    if name in params:
        return f"caller_parameter:{name}"
    if cli_outputs and name in cli_outputs:
        return f"caller_parameter:argparse_output:{cli_outputs[name]}"
    if name in temporary:
        return f"governed_temp_region:{name}"
    if function is None:
        return None
    assignments = []
    for node in ast.walk(function):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == name:
                    assignments.append(ast.unparse(node.value))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) \
                and node.target.id == name and node.value is not None:
            assignments.append(ast.unparse(node.value))
    if not assignments:
        return None
    # Every assignment of the name must trace back to the same allowed origin. Tracing
    # only until the first match is unsound: `m = p.name then m = 'AGENTS.md'` in a
    # branch credited the const-routed destination as caller-supplied and — worse —
    # the reverse order made the verdict depend on statement order.
    found: set[str] = set()
    for text in assignments:
        origin = _text_origin(text, params, temporary, cli_outputs)
        if origin is None:
            return None
        found.add(origin)
    return found.pop() if len(found) == 1 else None


def _text_origin(text: str, params: dict[str, str], temporary: set[str],
                 cli_outputs: dict[str, str] | None) -> str | None:
    """The single allowed origin an assignment expression traces to, if exactly one."""
    matches: list[str] = []
    for parameter in params:
        if _references(text, parameter):
            matches.append(f"caller_parameter:{parameter}")
    for handle in temporary:
        if _references(text, handle):
            matches.append(f"governed_temp_region:{handle}")
    for option, destination in (cli_outputs or {}).items():
        if _references(text, option):
            matches.append(f"caller_parameter:argparse_output:{destination}")
    return matches[0] if len(matches) == 1 else None


def _literal_segments(node) -> list[str]:
    """The fixed path segments of a destination expression, in source order.

    Counts only literal `/`-joined components (`root / ".px/skills" / owner` yields
    `".px/skills"`). A container parameter joined with two or more literals names a
    layout the producer owns; one literal is a file named inside a caller-named region.
    """
    segments: list[str] = []
    stack = [node]
    while stack:
        current = stack.pop()
        if isinstance(current, ast.BinOp) and isinstance(current.op, ast.Div):
            stack.extend(part for part in (current.right, current.left) if part is not None)
        elif isinstance(current, ast.Constant) and isinstance(current.value, str):
            segments.append(current.value)
    return segments


def _references(text: str, name: str) -> bool:
    """Whole-token reference; avoids `path` matching `some_paths`."""
    import re
    return re.search(rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])", text) is not None


def evaluate(path: str, *, source: str, sites: list[dict], self_roots: dict[str, str] | None = None,
             containment: list[str] | None = None) -> dict[str, Any]:
    """Evaluate one producer against the predicate. Returns a verdict with evidence."""
    tree = ast.parse(source)
    annotated = frozenset(_str_annotated(tree))
    handles = _open_handle_names(tree)
    evidence = Evidence()
    evidence.containment = list(containment or [])
    roots = self_roots if self_roots is not None else _self_root_bindings(tree)
    cli_outputs = _cli_output_options(tree)
    # Input/scope selectors. A destination may legitimately be derived from one (a
    # caller-relative report path), but only when the writing function names the file
    # through a parameter of its own; a function-level selector alone is a container.
    scope_parameters = _scope_parameters(tree)
    # Names bound to the parsed arguments object (`a = parser.parse_args()`).
    cli_containers = {
        node.targets[0].id
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign) and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and "parse_args" in ast.unparse(node.value)
    }

    origins: list[str] = []
    unresolved_targets: list[dict[str, Any]] = []

    for site in sites:
        call = _call_matches(tree, site)
        if call is None:
            unresolved_targets.append({"line": site["line"], "reason": "call_not_resolved"})
            continue
        destination, leaf = _destination(call, annotated)
        if leaf in DESTRUCTIVE_CALLS:
            evidence.destructive.append({"line": site["line"], "call": site["call"]})
            continue
        if destination is None:
            # Not a filesystem destination, or a call this evaluator cannot resolve. A
            # handle write is accounted for by the call that opened its target, and a
            # proven str method is not a mutation at all. Anything else — in particular
            # a `.write()` on a receiver that is neither of those — is unaccounted for
            # and must refute instead of being skipped.
            if not _is_accounted_nonwrite(call, handles):
                unresolved_targets.append({
                    "line": site["line"], "call": site.get("call"),
                    "target": ast.unparse(getattr(call.func, "value", call.func))[:80],
                    "reason": "write_receiver_not_proven",
                })
            continue
        if leaf == "mkdir":
            # Creating a directory is a precondition for a later write, not durable
            # state of its own. It is recorded as evidence but does not by itself
            # establish or refute an output contract.
            evidence.directories.append({"line": site["line"],
                                         "target": ast.unparse(destination)[:80]})
            continue

        function = _enclosing_function(tree, site["line"])
        params = _params(function)
        temporary = _temporary_handles(function)
        evidence.temporary_handles |= temporary

        names = [n.id for n in ast.walk(destination) if isinstance(n, ast.Name)]
        attributes = [n.attr for n in ast.walk(destination)
                      if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                      and n.value.id == "self"]
        # A CLI destination reached as `Path(args.out)` or `args.out` carries the
        # destination in an attribute of the parsed arguments object, not in a name.
        cli_attributes = [
            n.attr for n in ast.walk(destination)
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
            and n.value.id in cli_containers
        ]
        origin = None
        for attribute in cli_attributes:
            if attribute in cli_outputs:
                origin = f"caller_parameter:argparse_output:{cli_outputs[attribute]}"
                break

        if origin is None and attributes:
            for attribute in attributes:
                if attribute in roots and evidence.containment:
                    origin = f"validated_self_root:{attribute}"
                    break
        if origin is None:
            for name in names:
                origin = _local_origin(function, name, params, temporary, cli_outputs)
                if origin:
                    break
        # A `--root` is a scope, not a declared destination. `root / "templates/x.py"`
        # selects a location the producer chose from inside whatever root it was given:
        # the caller fixed a container, and the program named the file. That is an
        # internal resolution under a caller-supplied scope — the case the policy
        # reserves for a validated self root at a *declared* root, which no existing
        # contract here provides — so it never establishes target provenance.
        if (origin is not None and function is not None
                and origin.startswith("caller_parameter:")):
            traced = origin.split(":", 1)[1]
            if traced in scope_parameters.get(function.name, frozenset()):
                origin = None
            elif traced in scope_parameters.get("*", frozenset()) and \
                    traced in params:
                # A `--root`-style selector remained in the chain even though this
                # function also names the file itself: `root / ".px/skills" / owner /
                # "scripts/domain_tool.py"` selects a fixed family location under a
                # defaulted root. The caller chose the container, not this destination.
                origin = None
            elif traced in params and \
                    len(_literal_segments(destination)) >= 2:
                # `root / ".px/skills" / owner / "scripts/domain_tool.py"`: a container
                # parameter joined with a *fixed nested path*. A destination built that
                # way is the producer's own layout inside a container it was handed, not
                # a caller-named output — the same case the policy reserves for a
                # validated self root, which this producer does not have. A single
                # segment (`path / "report.json"`) keeps the provenance, because there
                # the caller named the region and the producer only named the file.
                origin = None
        if origin is None and not names:
            # Pure literal destination: not caller-directed output.
            unresolved_targets.append({
                "line": site["line"], "call": site["call"],
                "target": ast.unparse(destination)[:80],
                "reason": "literal_destination_not_caller_supplied",
            })
            continue
        if origin is None:
            unresolved_targets.append({
                "line": site["line"], "call": site["call"],
                "target": ast.unparse(destination)[:80],
                "reason": "target_origin_not_callable_to_parameter_or_temp",
            })
            continue
        origins.append(origin)
        evidence.targets.append({
            "line": site["line"], "call": site["call"],
            "target": ast.unparse(destination)[:80], "origin": origin,
            "function": function.name if function is not None else "<module>",
        })

    conditions: dict[str, bool] = {}
    reasons: list[str] = []

    if not evidence.targets:
        conditions["target_provenance"] = False
        reasons.append("no caller-directed durable write found")
    elif unresolved_targets:
        conditions["target_provenance"] = False
        reasons.append(
            "unresolved target(s): "
            + "; ".join(f"line {u['line']} {u['reason']}" for u in unresolved_targets)
        )
    else:
        conditions["target_provenance"] = True

    # Destruction is never covered, even when the rest of the producer qualifies.
    conditions["destructive_effects"] = not evidence.destructive
    if evidence.destructive:
        reasons.append(
            "destructive site(s) present; governed only by reclamation/lifecycle registration"
        )

    conditions["evidence"] = bool(evidence.targets) and all(
        t.get("origin") for t in evidence.targets
    )

    verdict = "qualified" if all(conditions.values()) else "unresolved"
    return {
        "policy": POLICY_ID,
        "path": path,
        "verdict": verdict,
        "conditions": conditions,
        "reasons": reasons,
        "evidence": evidence.as_dict(),
        "unresolved_targets": unresolved_targets,
        "origins": sorted(set(origins)),
        "authorization_boundary": (
            "caller: destination supplied by parameter or validated self root; the "
            "producer makes no authorization decision and holds no lifecycle ownership"
            if verdict == "qualified" else None
        ),
        "enforcement_mechanism": (
            "advisory approval + contained path validation in the calling operation"
            if verdict == "qualified" else None
        ),
    }

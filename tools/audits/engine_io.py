#!/usr/bin/env python3
"""Static reader of an engine script: which files it opens, and how (C3).

Nothing is executed. Each script is parsed with `ast`; every `open`, `glob`
and `os.path.exists` call becomes one record:

    {'file': 'graph_v49g2.jsonl', 'mode': 'r', 'line': 141,
     'scope': 'module', 'function': None}

`scope` is 'module' when the call runs as soon as the script is loaded, and
'main' when it runs only if the script is started directly. This matters
because many engine scripts load another one to borrow its functions, and
then inherit its module-level reads, plus the reads of the functions they call
(`function` names the function around the call).

File names built at run time become patterns: an unknown part is written as
`*`. A name that cannot be resolved at all is kept as '?' with its source
text, so that it can be reported rather than lost.
"""
import ast
import itertools

UNKNOWN = '*'
MAX_VALUES = 64


def parse(source):
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', SyntaxWarning)
        return ast.parse(source)


def _is_main_guard(node):
    return isinstance(node, ast.If) and '__name__' in ast.unparse(node.test)


class ScriptIO:
    """The file reads, writes and script loads of one parsed script."""

    def __init__(self, source):
        self.tree = parse(source)
        self.parent = {}
        for node in ast.walk(self.tree):
            for child in ast.iter_child_nodes(node):
                self.parent[child] = node
        self.functions = {n.name: n for n in ast.walk(self.tree)
                          if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        self.bindings = self._collect_bindings()
        self.calls = [n for n in ast.walk(self.tree) if isinstance(n, ast.Call)]
        self.loaded_functions = self._functions_run_on_load()

    # ---- which value can a name hold? ----

    def _collect_bindings(self):
        out = {}

        def add(target, value, loop):
            if isinstance(target, ast.Name):
                out.setdefault(target.id, []).append((value, loop, None))
            elif loop and isinstance(target, (ast.Tuple, ast.List)):
                for i, part in enumerate(target.elts):
                    if isinstance(part, ast.Name):
                        out.setdefault(part.id, []).append((value, loop, i))

        for node in ast.walk(self.tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    add(target, node.value, False)
            elif isinstance(node, (ast.For, ast.comprehension)):
                add(node.target, node.iter, True)
        return out

    def _elements(self, node, index, seen):
        """Values a loop variable takes when looping over `node`."""
        if isinstance(node, ast.Name):
            values = [self._elements(v, index, seen | {node.id})
                      for v, loop, _ in self.bindings.get(node.id, [])
                      if not loop and node.id not in seen]
            return set().union(*values) if values else {UNKNOWN}
        if isinstance(node, ast.Call) and ast.unparse(node.func).endswith('.items'):
            node = node.func.value
            if isinstance(node, ast.Name):
                values = [v for v, loop, _ in self.bindings.get(node.id, []) if not loop]
                node = values[0] if len(values) == 1 else node
            if isinstance(node, ast.Dict) and index in (0, 1):
                parts = node.keys if index == 0 else node.values
                return set().union(*[self.values(p, seen) for p in parts if p])
            return {UNKNOWN}
        if isinstance(node, ast.Dict):
            return set().union(*[self.values(k, seen) for k in node.keys if k]) or {UNKNOWN}
        if not isinstance(node, (ast.Tuple, ast.List, ast.Set)):
            return {UNKNOWN}
        out = set()
        for item in node.elts:
            if index is not None:
                if not isinstance(item, (ast.Tuple, ast.List)) or index >= len(item.elts):
                    return {UNKNOWN}
                item = item.elts[index]
            out |= self.values(item, seen)
        return out or {UNKNOWN}

    def _enclosing_functions(self, node):
        while node in self.parent:
            node = self.parent[node]
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                yield node

    def _parameter_values(self, name, node, seen):
        """Values passed for parameter `name` of the function around `node`."""
        for fn in self._enclosing_functions(node):
            names = [a.arg for a in fn.args.args]
            if name not in names:
                continue
            index, out = names.index(name), set()
            for call in self.calls:
                if not (isinstance(call.func, ast.Name) and call.func.id == fn.name):
                    continue
                given = next((k.value for k in call.keywords if k.arg == name), None)
                if given is None and index < len(call.args):
                    given = call.args[index]
                if given is not None:
                    out |= self.values(given, seen)
            default_at = index - (len(names) - len(fn.args.defaults))
            if default_at >= 0:
                out |= self.values(fn.args.defaults[default_at], seen)
            return out or {UNKNOWN}
        return None

    def values(self, node, seen=frozenset()):
        """The set of strings `node` can be; UNKNOWN stands for any text."""
        if isinstance(node, ast.Constant):
            return {str(node.value)}
        if isinstance(node, ast.JoinedStr):
            parts = [self.values(p.value if isinstance(p, ast.FormattedValue) else p, seen)
                     for p in node.values]
            return self._join(parts)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return self._join([self.values(node.left, seen), self.values(node.right, seen)])
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
            return {UNKNOWN}
        if isinstance(node, ast.IfExp):
            return self.values(node.body, seen) | self.values(node.orelse, seen)
        if isinstance(node, ast.Name):
            if node.id in seen:
                return {UNKNOWN}
            passed = self._parameter_values(node.id, node, seen | {node.id})
            if passed is not None:
                return passed
            out = set()
            for value, loop, index in self.bindings.get(node.id, []):
                out |= (self._elements(value, index, seen | {node.id}) if loop
                        else self.values(value, seen | {node.id}))
            return out or {UNKNOWN}
        if isinstance(node, ast.Call):
            return self._call_values(node, seen)
        return {UNKNOWN}

    def _call_values(self, node, seen):
        name = ast.unparse(node.func)
        if name in ('os.environ.get', 'os.getenv') and len(node.args) == 2:
            return self.values(node.args[1], seen)
        if name == 'os.path.join' and node.args:
            return self.values(node.args[-1], seen)
        if name in ('Path', 'pathlib.Path', 'str') and len(node.args) == 1:
            return self.values(node.args[0], seen)
        return {UNKNOWN}

    @staticmethod
    def _join(parts):
        out = set()
        for combo in itertools.islice(itertools.product(*parts), MAX_VALUES + 1):
            out.add(''.join(combo))
        return out if len(out) <= MAX_VALUES else {UNKNOWN}

    # ---- when does a call run? ----

    def _functions_run_on_load(self):
        """Functions reached from module level without the main guard."""
        reached, frontier = set(), {None}
        while frontier:
            found = set()
            for call in self.calls:
                if not (isinstance(call.func, ast.Name) and call.func.id in self.functions):
                    continue
                if self._under_main_guard(call):
                    continue
                around = next((f.name for f in self._enclosing_functions(call)), None)
                if around in frontier and call.func.id not in reached:
                    found.add(call.func.id)
            reached |= found
            frontier = found
        return reached

    def _under_main_guard(self, node):
        while node in self.parent:
            node = self.parent[node]
            if _is_main_guard(node):
                return True
        return False

    def scope(self, node):
        if self._under_main_guard(node):
            return 'main'
        around = next(self._enclosing_functions(node), None)
        if around is None or around.name in self.loaded_functions:
            return 'module'
        return 'main'

    def function(self, node):
        """Name of the outermost function around `node`, if any."""
        around = [f.name for f in self._enclosing_functions(node)]
        return around[-1] if around else None

    def called(self):
        """Names of all functions called, as `f(...)` or `module.f(...)`."""
        return sorted({ast.unparse(c.func).split('.')[-1] for c in self.calls
                       if isinstance(c.func, (ast.Name, ast.Attribute))})

    # ---- results ----

    @staticmethod
    def _mode(call):
        node = next((k.value for k in call.keywords if k.arg == 'mode'), None)
        if node is None and len(call.args) > 1:
            node = call.args[1]
        text = node.value if isinstance(node, ast.Constant) else 'r'
        if '+' in text:
            return 'rw'
        return 'w' if text[:1] in ('w', 'a', 'x') else 'r'

    def files(self):
        """Every file the script opens, one record per name and call."""
        out = []
        for call in self.calls:
            name = ast.unparse(call.func)
            if not call.args or name not in ('open', 'gzip.open', 'glob.glob', 'os.replace', 'os.rename'):
                continue
            if name in ('os.replace', 'os.rename'):
                pairs = [(call.args[0], 'r'), (call.args[1], 'w')]
            else:
                pairs = [(call.args[0], 'r' if name == 'glob.glob' else self._mode(call))]
            for node, mode in pairs:
                for value in sorted(self.values(node)):
                    value = value.replace('\\', '/').split('/')[-1]
                    # '*' or '*.jsonl' says nothing about which file is meant
                    unresolved = value.split('.')[0].strip('*') == '' or value == 'None'
                    out.append({
                        'file': '?' if unresolved else value,
                        'mode': mode, 'line': call.lineno, 'scope': self.scope(call),
                        'function': self.function(call),
                        **({'source': ast.unparse(node)[:80]} if unresolved else {})})
        return sorted(out, key=lambda r: (r['line'], r['file'], r['mode']))

    def scripts(self, known):
        """Other engine scripts this one imports, loads or executes."""
        out = {}

        def add(name, how, node):
            if name in known:
                out.setdefault((name, how), node.lineno)

        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    add(alias.name + '.py', 'loads', node)
            elif isinstance(node, ast.ImportFrom) and node.module:
                add(node.module + '.py', 'loads', node)
            elif isinstance(node, ast.Call):
                self._script_call(node, add)
        return [{'script': s, 'how': how, 'line': line}
                for (s, how), line in sorted(out.items())]

    def _script_call(self, node, add):
        name = ast.unparse(node.func)
        if name.endswith('spec_from_file_location') and len(node.args) == 2:
            for value in self.values(node.args[1]):
                add(value.split('/')[-1], 'loads', node)
        elif name.startswith('subprocess.') and node.args and isinstance(node.args[0], ast.List):
            for item in node.args[0].elts:
                for value in self.values(item):
                    add(value, 'runs', node)
        elif name == 'runpy.run_path' and node.args:
            for value in self.values(node.args[0]):
                add(value, 'runs', node)
        elif name == 'open' and node.args:
            for value in self.values(node.args[0]):
                add(value, 'copies code from', node)


def scan(source, known=()):
    script = ScriptIO(source)
    return {'files': script.files(), 'scripts': script.scripts(set(known)),
            'called': script.called()}

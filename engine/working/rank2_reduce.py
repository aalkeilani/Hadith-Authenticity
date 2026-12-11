"""Safe access to build_v32_final.reduce_group without running its main build:
exec only the source prefix (data loads + function definitions)."""
src = open('build_v32_final.py', encoding='utf-8').read().splitlines(keepends=True)
cut = next(i for i, l in enumerate(src) if l.startswith('for i, r in enumerate(rows31)'))
_ns = {}
exec(''.join(src[:cut]), _ns)
reduce_group = _ns['reduce_group']
normp = _ns['normp']

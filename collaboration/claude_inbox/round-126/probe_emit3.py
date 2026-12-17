"""probe_emit3: candidate emission scores and the bound path of a staged fusion_v49e15 binder for chosen
mention lists (kunya cases of decision 126). Loads the binder source with one debug hook. Read-only.
Usage: probe_emit3.py [BINDER_PY]"""
import sys, types
src = open(sys.argv[1] if len(sys.argv) > 1 else 'fusion_v49e15.py', encoding='utf-8').read()
hook = "        scored.sort(reverse=True)\n        cand_lists.append(scored[:10])\n"
assert src.count(hook) == 1
src = src.replace(hook, hook + "        _DBG.append((name, scored[:6]))\n")
src = src.replace("def _bind_dp(mentions, ban=frozenset()):\n", "_DBG = []\ndef _bind_dp(mentions, ban=frozenset()):\n")
m = types.ModuleType('fx'); m.__file__ = 'fx.py'
sys.argv = ['x']
exec(compile(src, 'fx', 'exec'), m.__dict__)
rows = m.rows
def nm(u):
    return f"{u}{'*' if rows[u].get('is_sahabi') else ''} {(rows[u].get('header') or '')[:40].strip()}"
CH = [
    ['الاعمش', 'ابي صالح', 'ابي هريره'], ['ابي صالح السمان'], ['ابي بردة', 'ابي موسي'], ['ابي موسي الاشعري'],
    ['ابي ذر'], ['المعرور بن سويد', 'ابي ذر'], ['ابي بكر بن ابي شيبه'], ['ابو اسحاق', 'ابي الاحوص'],
    ['ابي سعيد الخدري'], ['ابي سلمه', 'ابي هريره'], ['عطاء بن يزيد', 'ابي سعيد الخدري'],
    ['سعيد بن ابي سعيد', 'ابيه', 'ابي هريره'], ['محمد بن سيرين', 'ام عطيه']]
for ch in CH:
    m._DBG.clear()
    b = m.bind_chain(ch)
    print('CHAIN', ' / '.join(ch))
    print('  bound:', [nm(u) if u is not None else None for u in b])
    for name, sc in m._DBG[-len(ch):]:
        print('   ', name, '|', '; '.join(f'{s:.2f} {nm(c)}' for s, c in sc[:4]))

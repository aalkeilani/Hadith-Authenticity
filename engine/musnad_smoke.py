import json, sys, importlib.util
spec = importlib.util.spec_from_file_location('mf', 'musnad_fusion.py')
mf = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(mf)
units = [json.loads(l) for l in open('musnad_units.jsonl', encoding='utf-8')]
# sample: first 120 + all units whose body mentions عبد الله early (frame/ziyadat rich)
sample = units[:120] + [u for u in units if 'عبد الله' in u['body'][:60]][:40]
ziy = 0; scored = 0; clamps = 0
for u in sample:
    body, stratum = mf.normalize_unit(u['body'])
    if stratum == 'ziyadat_abd_allah':
        ziy += 1
        if ziy <= 3: print('ZIYADAT', u['num'], '->', body[:110])
    scomp = mf.resolve_section(u.get('section'))
    chains = mf.fus.extract_all_chains(body)
    for m in chains:
        b = mf.fus.bind_chain(m)
        b, cl = mf.clamp_chain(b, scomp)
        clamps += 1 if cl else 0
    if chains:
        bb = [mf.fus.bind_chain(m) for m in chains]
        f, s_, bn, nu = mf.fus.fuse_unit(bb)
        if f is not None: scored += 1
print(f'sample {len(sample)}: ziyadat {ziy}, scored {scored}, clamps {clamps}')
print('section resolve tests:', [(s, mf.resolve_section(s)) for s in ('ابي بكر الصديق   ﵁', 'عمر بن الخطاب   ﵁', 'العشره المبشرين بالجنه', 'الامام احمد بن حنبل')])

import json, sys, importlib.util, time
spec = importlib.util.spec_from_file_location('fusion_v49e15', 'fusion_v49e15.py')
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
b = sys.argv[1]
s, out = F.run_book(b)
json.dump({'summary': s, 'units': out, 'd12': dict(F.D12_STATS), 'e13': dict(F.E13_STATS)},
          open(f'v65_{b}.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(f"{b:10s} units {s['units']:6d} | multi {s['multi_chain_units']:5d} | scored {s['scored_units']:6d} | fused p50 {s['fused_p50']:.3f} | {s['seconds']}s | d12 {dict(F.D12_STATS)} | e13 {dict(F.E13_STATS)}")


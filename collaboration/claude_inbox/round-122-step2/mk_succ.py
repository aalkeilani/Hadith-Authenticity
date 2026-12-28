"""Build the run-order step-5 successors that import fusion_v49e12 (ruling 122 Q1 D3):
musnad_fusion8.py from musnad_fusion7.py, item6_fusion2.py from item6_fusion.py. Only the import,
the output file name and the header change; scoring logic is untouched. Writes into engine/."""
E = r'C:\Hadith-Authenticity\engine'
def build(src, dst, reps):
    t = open(f'{E}\\{src}', encoding='utf-8', newline='').read()
    for a, b in reps:
        assert t.count(a) == 1, (src, a)
        t = t.replace(a, b)
    open(f'{E}\\{dst}', 'w', encoding='utf-8', newline='').write(t)
    print('written', dst)
N = '\r\n'
build('musnad_fusion7.py', 'musnad_fusion8.py', [
    ('"""Rank 4: Musnad Ahmad ingestion on the canonical ent14 stack.' + N,
     '"""musnad_fusion8 (decision 122 run-order step 5): musnad_fusion7 with the binder, chain' + N
     + 'extractor and fusion of fusion_v49e12 (D3, D8-D13; decisions 122-123) instead of' + N
     + 'fusion_v49e10. Stage it with the rescore stack under the names fusion_v49e12 opens' + N
     + '(tahdhib_merged_v49ks.jsonl = v49ksc, graph_v49g2.jsonl = g4, ent21 posteriors, rank9 deltas,' + N
     + 'layer3 ent22). Writes musnad_ahmad_scored_v5.json; nothing else changes. musnad_fusion7 header:' + N
     + N + 'Rank 4: Musnad Ahmad ingestion on the canonical ent14 stack.' + N),
    ("spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e10.py')",
     "spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e12.py')"),
    ("open('musnad_ahmad_scored_v4.json', 'w', encoding='utf-8'),",
     "open('musnad_ahmad_scored_v5.json', 'w', encoding='utf-8'),"),
])
build('item6_fusion.py', 'item6_fusion2.py', [
    ('"""Item 6: bind + fuse Muwatta, Darimi, Ibn Khuzayma, Ibn Hibban on the' + N,
     '"""item6_fusion2 (decision 122 run-order step 5): item6_fusion with fusion_v49e12\'s binder and' + N
     + 'fusion instead of fusion_v49e10, on the rescore stack staged under the names fusion_v49e12' + N
     + 'opens. Inputs: item6_units_<book>_prod.jsonl regenerated with the round-13b terminal guard on' + N
     + '(round-122 step 1; sha256 in collaboration/claude_inbox/round-122-step1/' + N
     + 'item6_prod_guard_summary.json). Chains come from the parsers, so the D11/D12 extractor does' + N
     + 'not apply here. Writes item6_books_fused_v2.json. item6_fusion header:' + N
     + N + 'Item 6: bind + fuse Muwatta, Darimi, Ibn Khuzayma, Ibn Hibban on the' + N),
    ("spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e10.py')",
     "spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e12.py')"),
    ("              open('item6_books_fused.json', 'w', encoding='utf-8'), ensure_ascii=False)" + N
     + "    print('WROTE item6_books_fused.json', flush=True)",
     "              open('item6_books_fused_v2.json', 'w', encoding='utf-8'), ensure_ascii=False)" + N
     + "    print('WROTE item6_books_fused_v2.json', flush=True)"),
])

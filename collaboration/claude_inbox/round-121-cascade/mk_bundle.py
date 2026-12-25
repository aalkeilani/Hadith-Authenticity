"""Assemble collaboration/claude_inbox/round-121-cascade/: scripts, small results, gates JSON with hashes."""
import json, hashlib, shutil, os
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
E = S + r'\ent21'
B = r'C:\Hadith-Authenticity\collaboration\claude_inbox\round-121-cascade'
os.makedirs(B, exist_ok=True)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest().upper()
for f in ('gates_cascade.py', 'modeA_frozen.py', 'flipcases.py', 'frozen_ent21.py', 'audit_res.py', 'diff_res.py',
          'nasab_agree.py', 'dbg_res.py', 'mk_l3.py', 'mk_bundle.py', 'fit_pass1_ent21_params.json',
          'fit_pass1_ent21_validation.json', 'pass2_delta_pair_rank8.jsonl'):
    shutil.copy(os.path.join(E, f), B)
shutil.copy(os.path.join(E, 'audit_res_final.txt'), os.path.join(B, 'pass2_resolution_audit_rank5b_vs_rank8.txt'))
par = json.load(open(E + r'\fit_pass1_ent21_params.json', encoding='utf-8'))
val = json.load(open(E + r'\fit_pass1_ent21_validation.json', encoding='utf-8'))
G = {
  'stack': {'table': 'tahdhib_merged_v49ksc.jsonl', 'table_sha256': sha(E + r'\tahdhib_merged_v49ksc.jsonl'),
            'graph': 'graph_v49g4.jsonl', 'graph_sha256': sha(E + r'\graph_v49g4.jsonl')},
  'artifacts': {'fit_pass1_ent21_posteriors.json': sha(E + r'\fit_pass1_ent21_posteriors.json'),
                'fit_pass1_ent21_params.json': sha(E + r'\fit_pass1_ent21_params.json'),
                'pass2_delta_pair_rank8.jsonl': sha(E + r'\pass2_delta_pair_rank8.jsonl'),
                'layer3_edges_ent21.jsonl': sha(E + r'\layer3_edges_ent21.jsonl'),
                'determinism': 'ent21, rank8 and Layer 3 ent21 rebuilt in a clean dir: byte-identical'},
  'gate1_ent21': {ax: {'converged': par[ax]['converged'], 'iters': par[ax]['iters'], 'fpe': par[ax]['fpe'],
                       'abar': par[ax]['abar'], 'cutpoints': par[ax]['cutpoints']} for ax in ('hon', 'mem')},
  'gate1_match_cv_zero': 'max |posterior diff| vs the decision-121 zero run (ksc, fold -1) = 0.002',
  'check_only_taqrib': {'frozen_cohort_spearman': [1391, 0.7279], 'common_expanded': [1625, 0.5873],
                        'canonical_ent19': {'frozen': [1391, 0.7079], 'common': [1627, 0.5811]},
                        'validation_A_all': val['spearman_all'], 'validation_A_n3': val['spearman_n3']},
  'gate3b_validation_B': {'listing_only_B_sd': val['B_listing_only_sd'], 'explicit_A_n12_sd': val['A_n12_sd'],
                          'separation_intact': val['B_listing_only_sd'] > val['A_n12_sd']},
  'gate3a_canaries': {
      'sufyan_ibn_husayn_to_zuhri_delta_mem': {'rank8': [-0.622, 0.525, 2], 'rank5b_canonical': [-0.641, 0.59],
                                               'sufyan_global_mem_ent21': [0.508, 0.303, 8]},
      'mamar_to_zuhri': 'no rank8 record; the brother scope binds 3099 (Abd Allah b. Muslim b. Shihab), delta_mem -1.05',
      'qatada_scoped_table': 'BT comparatives frozen at rank5 (no downstream reader): Hisham 6022 +1.186 > Hammam 6041 +0.882 '
                             '~ Sa\'id 8861 +0.875 > Shu\'ba 2432 +0.706; unchanged by construction'},
  'pass2_rank8': {'pairs_hon': 98, 'pairs_mem': 154, 'unbound_hon': 6, 'unbound_mem': 16,
                  'rank5b_records': 220, 'rank8_records': 252,
                  'resolution_quality': {'rank5b': {'pairs_on_unanchored_rows': 19, 'X_bin_Y_ism_father_match': '74/113'},
                                         'rank8': {'pairs_on_unanchored_rows': 3, 'X_bin_Y_ism_father_match': '122/135'}}},
  'layer3_ent21': {'edges': 69305, 'mean_p_link': 0.854, 'sama_pos_clamp': 244, 'sama_neg_clamp': 127,
                   'tier_reset': 'kept as in ent20h (decision 122 D1 open)'},
  'gate3c_daraqutni': {'canon_E2': '75/75/76', 'zero_swap': '77/77/78', 'cascade': '77/77/78', 'cascade_rank8_in_scorer': '77/77/78'},
  'gate3d_modeA_frozen_point_-0.5_1.0': {
      'canon_E2': {'top1': 36, 'top2': 70, 'cat': 36, 'memory_top1': '27/69'},
      'zero_swap': {'top1': 37, 'top2': 71, 'cat': 33, 'memory_top1': '28/69'},
      'cascade': {'top1': 37, 'top2': 71, 'cat': 33, 'memory_top1': '28/69', 'case_flips_vs_zero_swap': 0},
      'cascade_rank8_in_scorer': {'top1': 37, 'top2': 70, 'cat': 33, 'flip': '1144 HONESTY Top-2 loss; every hop misbound in ilal_bound_ent3'},
      'canon_to_Z_top1_flips': {'gains': [264, 548, 1644], 'losses': [499, 1537],
                                'hand_read': '4 of 5 ride on ilal_bound_ent3 misbindings; 548 (Muhammad b. Thabit al-Abdi) is cleanly bound'},
      'canon_to_Z_category_flips': 'Antigravity review E2b: 431/666/938/1421 misbound losses, 1143 clean gain'},
  'gate3d_modeB': {'canon_E2': '51/89', 'zero_swap': '50/89', 'cascade': '50/89', 'cascade_rank8_in_scorer': '50/89'},
  'gate3d_binder_golden': '46/50 (fails 23, 30, 37, 47); itemA_gate reads no posteriors, Pass-2 or Layer 3, so it is unchanged by construction',
}
json.dump(G, open(os.path.join(B, 'gates_121_cascade.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('bundle written', len(os.listdir(B)), 'files')

"""Rank 7 features (Gemini round-92 guardrails):
- narrator centers: city_tags (extraction of header nisbas) mapped to the
  10 canonical centers; homs folds into sham; isfahan is off-list.
- critic primary base: hand map (classical scholarship) for every critic
  key with >=10 eligible groups; death/tabaqa from the critic's own
  backbone row where one exists, else documented classical values.
- I_local = 1 iff critic base in narrator centers (narrator untagged -> 0).
- I_era = 1 iff -10 <= death(c)-death(i) <= 60; if either death missing,
  fall back to 0 <= tabaqa(c)-tabaqa(i) <= 2; else 0. Death = med_death
  or Taqrib death; tabaqa = Taqrib tabaqa.
- I_polemic = 1 iff critic is al-Juzjani and narrator is Kufan.
"""
import json, importlib.util, sys
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e4.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)
rows = fus.rows

CENTERS = {'kufa', 'basra', 'madina', 'makka', 'baghdad', 'wasit', 'sham', 'misr', 'khurasan', 'rayy'}
def narr_centers(r):
    out = set()
    for t in (r.get('city_tags') or []):
        if t == 'homs': out.add('sham')
        elif t in CENTERS: out.add(t)
    return out

def death_of(r):
    d = fus.med_death(r)
    if d is not None: return d
    td = (r.get('taqrib') or {}).get('death')
    return td if isinstance(td, int) else None
def tabaqa_of(r):
    t = (r.get('taqrib') or {}).get('tabaqa')
    return t if isinstance(t, int) else None

# critic key -> (base, death, tabaqa). Rows verified in v49e4 where noted;
# others are the standard classical values (documented, hand map).
CRITIC_MAP = {
 'ابن حبان': ('khurasan', 354, 13),                    # Bust
 'أبو حاتم': ('rayy', 277, 11),                        # row 4755
 'أبو حاتم الرازي': ('rayy', 277, 11),
 'يحيى بن معين': ('baghdad', 233, 10),                 # row 9649
 'يحيى': ('baghdad', 233, 10),
 'النسائي': ('khurasan', 303, 11),                     # Nasa
 'أحمد بن حنبل': ('baghdad', 241, 10),                 # row 9828
 'أحمد': ('baghdad', 241, 10),
 'أحمد بن عبد الله العجلي': ('kufa', 261, 10),         # al-Ijli, Kufa/Tripoli -> Kufa school base
 'أبو زرعة': ('rayy', 264, 11),                        # al-Razi
 'أبو زرعة الدمشقي': ('sham', 281, 11),
 'البخاري': ('khurasan', 256, 11),                     # row 9339
 'محمد بن سعد': ('baghdad', 230, 10),                  # row 9372 (Baghdad career; tag says basra origin)
 'ابن سعد': ('baghdad', 230, 10),
 'أبو داود': ('basra', 275, 11),                       # row 8907, Sijistani settled Basra
 'أبو أحمد بن عدي': ('khurasan', 365, 13),             # Jurjan
 'ابن عدي': ('khurasan', 365, 13),
 'الدارقطني': ('baghdad', 385, 13),
 'عبد الرحمن بن أبي حاتم': ('rayy', 327, 12),
 'علي بن المديني': ('basra', 234, 10),                 # row 3960 (death 234/235)
 'مسلم': ('khurasan', 261, 11),                        # Naysabur
 'أبو جعفر العقيلي': ('makka', 322, 12),
 'أبو عبيد الآجري': ('basra', None, 11),
 'يعقوب بن سفيان': ('basra', 277, 11),                 # al-Fasawi, Basra/Fasa -> Basra school
 'إبراهيم بن يعقوب الجوزجاني': ('sham', 259, 11),      # Jurjan -> Damascus
 'زكريا بن يحيى الساجي': ('basra', 307, 11),
 'عبد الرحمن بن يوسف بن خراش': ('baghdad', 283, 11),
 'يعقوب بن شيبة': ('baghdad', 262, 11),
 'عمرو بن علي': ('basra', 249, 10),                    # al-Fallas
 'يحيى بن سعيد القطان': ('basra', 198, 9),
 'يحيى بن سعيد': ('basra', 198, 9),
 'أبو الفتح الأزدي': ('baghdad', 374, 13),             # Mosul/Baghdad
 'الحاكم': ('khurasan', 405, 14),                      # al-Naysaburi
 'الترمذي': ('khurasan', 279, 11),
 'الذهبي': ('sham', 748, None),
 'أبو بكر الخطيب': ('baghdad', 463, 15),
 'الخطيب': ('baghdad', 463, 15),
 'الحافظ أبو بكر الخطيب': ('baghdad', 463, 15),
 'دحيم': ('sham', 245, 10),                            # Damascus
 'شعبة': ('basra', 160, 7),                            # row 2432 (settled Basra)
 'عثمان بن سعيد الدارمي': ('khurasan', 280, 11),       # Herat/Sijistan
 'الحاكم أبو أحمد': ('khurasan', 378, 13),
 'أبو سعيد بن يونس': ('misr', 347, 12),
 'سفيان بن عيينة': ('makka', 198, 8),
 'صالح بن محمد البغدادي': ('baghdad', 293, 11),
 'صالح بن محمد الأسدي': ('baghdad', 293, 11),
 'محمد بن عبد الله بن عمار الموصلي': ('baghdad', 242, 10),  # Mosul -> Baghdad circle
 'عبد الرحمن بن مهدي': ('basra', 198, 9),              # row 3426
 'البزار': ('basra', 292, 11),
 'وكيع': ('kufa', 197, 9),
 'عبدا لباقي بن قانع': ('baghdad', 351, 13),
 'ابن عبد البر': ('sham', 463, None),                  # Andalus: off-map, sham placeholder never local
 'سفيان الثوري': ('kufa', 161, 7),
 'محمد بن عبد الله بن نمير': ('kufa', 234, 10),
 'محمد بن عبد الله الحضرمي': ('kufa', 297, 11),        # Mutayyan
 'أبو نعيم': ('isfahan', 430, 14),                     # off-list center -> never local
 'أبو بكر بن أبي خيثمة': ('baghdad', 279, 11),
 'أبو حاتم بن حبان': ('khurasan', 354, 13),
}

def features(critic_key, narrator_row):
    cm = CRITIC_MAP.get(critic_key)
    if cm is None: return (0, 0, 0)
    base, dc, tc = cm
    nc = narr_centers(narrator_row)
    i_local = 1 if base in nc else 0
    di = death_of(narrator_row)
    i_era = 0
    if dc is not None and di is not None:
        i_era = 1 if -10 <= dc - di <= 60 else 0
    else:
        ti = tabaqa_of(narrator_row)
        if tc is not None and ti is not None:
            i_era = 1 if 0 <= tc - ti <= 2 else 0
    i_pol = 1 if (critic_key == 'إبراهيم بن يعقوب الجوزجاني' and 'kufa' in nc) else 0
    return (i_local, i_era, i_pol)

if __name__ == '__main__':
    from collections import Counter
    cnt = Counter(); pol = 0; tot = 0
    for r in rows:
        for g in r.get('groups', []):
            if not g.get('grm_eligible') or g.get('scope_kind') not in ('GLOBAL', 'GLOBAL_EXCEPT_PAIR'):
                continue
            ck = g['critic']
            if ck == 'ابن حبان':
                phr = ' '.join(g.get('phrases', []))
                if 'الثقات' in phr or g.get('semantics') == ['LISTING_POS']: continue
            lo, er, po = features(ck, r)
            cnt[(lo, er)] += 1; pol += po; tot += 1
    print('eligible explicit groups:', tot, '| (local, era) distribution:', dict(cnt), '| polemic cell:', pol)

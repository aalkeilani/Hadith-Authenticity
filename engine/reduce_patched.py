"""reduce_group + the Gemini round-85 Q3 lexicon patch.
Patch phrases are consulted ONLY when the base reduction for that phrase
(with this critic) is [None, None]:
  ليس بثقة / غير ثقة   -> [0, None]  severe jarh tier (متروك-adjacent hon),
                                     NOT the ليس بالقوي family (Gemini r85)
  ضعيف الحديث          -> [None, 1]  as ضعيف
  متروك الحديث          -> [0, None] as متروك
  ليس بالقوي عندهم      -> [None, 2]  as ليس بالقوي
  ليس بذاك القوي        -> [None, 2]  as ليس بالقوي
Majhul class (لا يعرف، مجهول، مجهول الحال، مستور) stays unreduced by design."""
import importlib.util, sys
spec = importlib.util.spec_from_file_location('r2r', 'rank2_reduce.py')
r2r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r2r)
_base = r2r.reduce_group
normp = r2r.normp
PATCH = {'ليس بثقة': [0, None], 'غير ثقة': [0, None],
         'ضعيف الحديث': [None, 1], 'متروك الحديث': [0, None],
         'ليس بالقوي عندهم': [None, 2], 'ليس بذاك القوي': [None, 2]}
PATCH_N = {normp(k): v for k, v in PATCH.items()}

def _min_obs(obs_list):
    hon = min((o[0] for o in obs_list if o[0] is not None), default=None)
    mem = min((o[1] for o in obs_list if o[1] is not None), default=None)
    return [hon, mem]

def reduce_group(group):
    obs, spread = _base(group)
    extra = []
    for ph in group.get('phrases') or []:
        single, _ = _base({'critic': group.get('critic'), 'phrases': [ph]})
        if single == [None, None]:
            p = PATCH_N.get(normp(ph))
            if p is not None: extra.append(p)
    if extra:
        obs = _min_obs([obs] + extra) if obs != [None, None] else _min_obs(extra)
    return obs, spread

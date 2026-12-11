"""Item 3 prep: extract al-Tirmidhi's own grade per unit from the
Risala text (هذا حديث ... statements). These grades were never
used in any fitting — a blind external label set.
Output: tirmidhi_grades.json {num: raw_grade_phrase}
"""
import json, re, sys
import importlib.util
from collections import Counter
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

GRADE_RE = re.compile(r'هذا حديث\s+([^.؛\n]{2,40})')
ALT_RE = re.compile(r'(?:^|\n)\s*حديث\s+(حسن|صحيح|غريب)(?:\s+(حسن|صحيح|غريب))?(?:\s+(حسن|صحيح|غريب))?\s*[.؛]')

def main():
    units = fus.load_units('tirmidhi')
    grades = {}
    forms = Counter()
    for num, body in units:
        b = fus.norm(body)
        m = GRADE_RE.search(b)
        phrase = None
        if m:
            phrase = m.group(1).strip()
            # cut trailing commentary after the grade words
            phrase = re.split(r'\s+(?:وقد|و|لا نعرفه|وفي الباب|وهو قول|قال)\b', phrase)[0].strip()
        if phrase:
            grades[num] = phrase
            forms[phrase] += 1
    print('units:', len(units), '| graded:', len(grades))
    for f, c in forms.most_common(15):
        print(f'{c:6d}  {f}')
    json.dump(grades, open('tirmidhi_grades.json', 'w', encoding='utf-8'), ensure_ascii=False)

if __name__ == '__main__':
    main()

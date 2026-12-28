# Review 142: decision 132, page order of Ibn Hibban

Stay caveman. Read `collaboration/decisions/132-page-order-ibn-hibban.md` and `engine/page_order_hibban.py`.

Check:
1. Rule is by structure only. No hadith number read, no text edited, no constant fitted.
2. Order the raw text yourself. Same output for CR/LF and LF. Words lost = title header only.
3. Read 40 joins of your own (your seed): does each carried text follow the page it belongs to? Read also 5/501 and the pages with two carried pieces (5/505, 7/481, 10/149, 1/151, 1/166).
4. Read 25 changed chains of your own against the text. Longer chain = right men, right order? Any chain that runs into the matn or into another hadith?
5. Read the 42 lost scores, or 20 of them: is the loss honest (a link that does not bind) or does the new order cause it?
6. Read the 18 rises.
7. Run `measure_132.py` on a build. A finished build is in the scratch folder named in your prompt (`b132`); rebuild with `build_132.py` if you doubt it. Compare its numbers with the decision.
8. Run your acceptance golden for Item 6 / Ibn Hibban, if you have one, on old and new units. Report numbers only, no labels.
9. Header docstrings, decision text: true and complete?

Verdict: PROMOTE, REVISE (list bounded defects) or REJECT. Give a measurement for each finding.

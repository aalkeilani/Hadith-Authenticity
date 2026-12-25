# D13 chain-level effect: hand check of the 40 sampled positions (Claude Code, 2026-12-17)

Source: `d13_effect.txt` (`d13eff.py`). All 34,900 Six-Book chains of the final extractor were bound
on the rescore stack with and without D13. Header counts:

- 1,313 chains change; 1,700 bound positions change.
- 597 terminals go from unbound to bound; 1 goes from bound to unbound.
- 739 chains become usable; 11 stop being usable.

Top mentions: «ابا هريره» 330, «انسا» 104, «ابا سعيد الخدري» 66, «جابرا» 62, «نافعا» 39,
«ابا سلمه» 38, «ابا وائل» 30.

The judgement uses the book, the mention and the rows. The sample shows no wider chain, so three
cases rest on the usual teacher in that book's chains, and they are marked as such.

| # | unit | mention | without D13 | with D13 | verdict |
|---|---|---|---|---|---|
| 1 | Bukhārī 7224 | همام | 7306 Abū Hammām al-Dallāl | 6039 Hammām b. Munabbih | right (probable): a bare ism is not a kunya |
| 2 | Muslim 58 | جابرا | — | 8647 Jābir b. ʿAbd Allāh | right |
| 3 | Nasāʾī 2584 | ابا هريره | 10782 Muḥammad b. ʿAlī al-Anṭākī | 7302 Abū Hurayra | right |
| 4 | Nasāʾī 2547 | ابا هريره | — | 7302 | right |
| 5 | Ibn Mājah 1702 | ابا هريره | 10782 | 7302 | right |
| 6 | Bukhārī 5489 | جابرا | — | 8647 | right |
| 7 | Nasāʾī 1879 | ابا هريره | 10782 | 7302 | right |
| 8 | Bukhārī 6582 | الزهري | 6869 Abū Salama | 9437 al-Zuhrī | right (context change) |
| 9 | Nasāʾī 2042 | ابا هريره | — | 7302 | right |
| 10 | Bukhārī 3997 | عبد الله بن يزيد | 3179 al-Maʿāfirī | 10372 al-Khaṭmī (synthesis row) | right identity; synthesis row |
| 11 | Bukhārī 6491 | ابا هريره | 10782 | 7302 | right |
| 12 | Nasāʾī 1622 | حذيفه | 1075 Ḥudhayfa b. Abī Ḥudhayfa | 1076 Ḥudhayfa b. al-Yamān | right |
| 13 | Nasāʾī 4312 | هو ابن زيد - | 7480 | 1937 Zayd b. Abī al-Zarqāʾ | wrong → wrong (annotation fragment) |
| 14 | Bukhārī 5490 | عمرو | 9225 ʿAmr b. ʿAbd Allāh al-Sabīʿī | 9214 ʿAmr b. Dīnār | right (probable): Sufyān – ʿAmr – Jābir |
| 15 | Bukhārī 3567 | ابا رجاء | — | 4290 Abū Rajāʾ al-ʿUṭāridī | right (probable) |
| 16 | Bukhārī 2232 | ابا هريره | 10782 | 7302 | right |
| 17 | Abū Dāwūd 3807 | ابا الزبير | 4989 Muḥammad b. ʿAbd Allāh b. al-Zubayr | 5189 Abū al-Zubayr Ibn Tadrus | right |
| 18 | Bukhārī 6193 | ايوب | 615 Ayyūb b. Bashīr | 9823 Ayyūb al-Sakhtiyānī | right |
| 19 | Nasāʾī 4581 | ابا سعيد الخدري | — | 6850 Abū Saʿīd al-Khudrī | right |
| 20 | Muslim 28 | ابا هريره | — | 7302 | right |
| 21 | Bukhārī 1050 | ابا مسعود | — | 7216 Abū Masʿūd al-Rāzī (3rd c.) | **wrong**: Abū Masʿūd al-Anṣārī |
| 22 | Muslim 112 | ابا الاحوص | — | 1354 Ḥakīm b. ʿUmayr (d q) | **wrong**: ʿAwf b. Mālik or Sallām b. Sulaym |
| 23 | Bukhārī 3464 | ابا هريره | 10782 | 7302 | right |
| 24 | Nasāʾī 2570 | ربعيا | — | 8736 Ribʿī b. Ḥirāsh | right |
| 25 | Nasāʾī 372 | خلاسا | — | 1634 Khilās b. ʿAmr | right |
| 26 | Bukhārī 456 | ابا برده | — | 6593 Abū Burda b. Abī Mūsā | right |
| 27 | Muslim 113 | ابا هريره | 10782 | 7302 | right |
| 28 | Bukhārī 3973 | انسا | — | 574 Anas b. Mālik | right |
| 29 | Bukhārī 2506 | زكريا | 1855 Zakariyyā b. Abī Zāʾida | 10130 the same man (synthesis row) | same identity, twin row |
| 30 | Ibn Mājah 848 | ابا هريره | 10782 | 7302 | right |
| 31 | Ibn Mājah 2257 | ابا سعيد الخدري | — | 6850 | right |
| 32 | Ibn Mājah 2221 | مالكا ابا صفوان بن عميره | — | 5309 Mālik b. ʿUmayra | right |
| 33 | Bukhārī 7370 | ابا الرجال محمد بن عبد الرحمن | 3297 ʿAbd al-Raḥmān b. Abī al-Rijāl | 8426 ʿAmra bint ʿAbd al-Raḥmān | wrong → wrong: Abū al-Rijāl, her son |
| 34 | Ibn Mājah 3982 | ابا هريره | — | 7302 | right |
| 35 | Muslim 57 | ابا هريره | 10782 | 7302 | right |
| 36 | Muslim 114 | ابا ايوب | 8287 Yaḥyā b. Jābir | 6585 Abū Ayyūb al-Marāghī | uncertain: al-Anṣārī or al-Marāghī |
| 37 | Bukhārī 3750 | ابا موسي الاشعري | 411 Aslam al-ʿIjlī | 9722 Abū Mūsā al-Ashʿarī | right |
| 38 | Ibn Mājah 838 | ابا هريره | 10782 | 7302 | right |
| 39 | Bukhārī 7102 | ابا وائل | — | 8993 Shaqīq b. Salama | right |
| 40 | Muslim 204 | ابا جمره الضبعي | — | 9575 Naṣr b. ʿImrān | right |

**Tally:**
- Right: 34, three of them probable. Same identity on a twin row: 1. Uncertain: 1.
- Wrong: 4. Two were wrong before as well (#13, #33). Two go from unbound to wrong (#21, #22).
- Of the changed positions, 35 of 40 are right or the same identity (88 %); 2 of 40 are new
  errors.

The two new errors are bare kunyas («أبا مسعود», «أبا الأحوص»). D13 lets the accusative reach the
binder, and the binder then picks the same namesake it would pick for the nominative «أبو مسعود».
The fault is the binder's kunya ambiguity, not the fold. It is logged for the E3 binder work.

Of the 14 «ابا هريره» rows, 10 move from row 10782 (Muḥammad b. ʿAlī al-Anṭākī) to Abū Hurayra.
Without D13, «ابا» was an unknown token, and the binder bound «هريره» through a prose mention in
10782's header.

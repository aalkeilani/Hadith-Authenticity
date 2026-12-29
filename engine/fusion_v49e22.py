"""fusion_v49e22 (decision 139): fusion_v49e21 with every man's own rating. Reading and binding are those of e21.
- Ratings are looked up by row (`uid` of fit_pass1_ent22), no longer by «entry number | first 20 letters of the header», which gave 105 men a wrong rating.
- A row recovered from the Taqrib has no list of students of its own, so `students_n` 0 says nothing about him. Without a rating he no longer counts as a man with one student at most (-0.45):
  the students the graph knows decide, five or more 0.25, otherwise 0.
- The binder takes a row with no teachers, no students and no verdicts for a cross-reference. A row whose verdicts were taken away in decision 139 (`verdicts_withdrawn`) stays a man.
Stage tahdhib_merged_v49kt as tahdhib_merged_v49ks.jsonl, the ent22 ratings as fit_pass1_ent19_posteriors.json, rank11 as pass2_delta_pair_rank5b.jsonl, ent24 as layer3_edges_ent20h.jsonl.
Writes six_books_fused_v72.json. fusion_v49e21 header:

Item 2: per-hadith mutaba'at fusion over the Six Books.

Design (round 68, Gemini-adjudicated):
- keep ALL chains per unit (hawala segments), bind each with the
  Viterbi-lite binder from six_books.py (stub suppression included)
- fuse on the unit's DAG: nodes = bound entities, edges teacher ->
  student; edge survival and node factors mirror score_chain's
  hop machinery EXACTLY (Layer-3 ent7 edges, ent8 posteriors,
  ent6 delta pairs), so a one-chain unit's fused score equals its
  single-chain score (built-in regression identity)
- DP: faithful(source) = 1 for chain-final (Companion-side) nodes;
  faithful(v) = TH_v * F_v * (1 - prod_{u in teachers(v)} (1 -
  faithful(u) * plink(v,u))); unit score = 1 - prod over the
  collector's unit teachers (1 - faithful(u) * plink(coll,u)).
  Shared edges/nodes are shared by construction: common-link
  bottlenecks cap the fused score (no double counting).
- collector-side collapse (Gemini): identical bound chains are
  deduplicated; the same shaykh is one node in the DAG.
- partial chains (Gemini): a chain enters the DAG only if its
  bound mentions form a contiguous Companion-side suffix covering
  >= 50% of its mentions (unbound strictly at the collector side).
Stack: v44e_clean rows, fit_pass1_ent8 posteriors,
pass2_delta_pair_ent6, layer3_edges_ent8, graph_e3.
Output: six_books_fused.json (stub rule: soft prior -1.2, Item 5)

v49e21 (decision 138) = v49e20 + a reader that knows more second routes and more ways of introducing a man. Only extract_all_chains changed; the binding and the scoring are e20's.
- A: verbs and punctuation the reader did not know: «أنبأني», «حدثتها», «أخبرتها», «حدثوه», «أنه: سمع», «قال: إن أبا هريرة قال»; «أن عائشة ﵂ زوج النبي أخبرته»; «أن عثمان قال له:» makes عثمان the
  source, but not before a question or a request to the man himself. Words after a name («يخطب», «سئل», «ونحن», «- وهو غير كذوب -») are no part of it; «- وهو ابن قيس -» stays, it says who he is, and «عمه - وهو عبد الله بن زيد -» is the man named.
- B: «… عن عائشة. وحدثني محمد بن مقاتل، قال: أخبرني عبد الله …»: a second route without «ح». The same words are used when a narrator inside the text goes on, so the
  books decide: the man must open at least two units of the Six Books or the Musnad (teachers(), read from the staged texts, so they must be in the working directory). «. قال: وأخبرنا موسى بن عبد الرحمن» opens one too when the man has a full name or both paths name the same teacher. Neither is looked for beyond the printed number of the next hadith.
- C: the marks «ح:», «ح.», «(ح):» of the printed Nasai, and «ح وحجاج، عن ابن جريج», a second teacher without a verb of his own.
- D: another pupil's wording of the same link, «عن قتادة - وقال أبو نعيم: عن قتادة - عن أنس», put one man in twice. It is left out.
- E: a chain ends before the words that open what is told («عن الطاعون», «عن بيعة النساء», «سمعت أذناي»); they are no men.
- F: a route before «ح» is completed from the later one where its last two men stand together, else at the first man of that name; e20 took any man of that name. The case of a kunya and a remark after the name do not matter, and Ibn Shihab is al-Zuhri.
- G: «سمعت عمر بن عبد العزيز يسأل السائب: ما سمعت …؟ قال: سمعت العلاء»: the man asked is the source, not the man who asks. «قرأت على عبد الرحمن: مالك» is two men.
Output: six_books_fused_v71.json.

v49e20 (decision 135, ruling 148) = v49e19 + a reader (extract_all_chains) that no longer skips narrators or stops before the last one:
- A: a name is dropped for the words «باب», «كتاب», «النبي», «رسول», not for their letters inside «شبابة», «خباب», «لبابة»,
  «النبيل»; «زر» and «ذر» are names although they have two letters.
- B: «عن عروة أن عائشة أخبرته أن رسول الله» keeps عائشة; the duals «حدثاه», «أخبراه» are known.
- C: «حدثنا أبو بكر، وعلي بن محمد، قالا: حدثنا وكيع» keeps the pair; the comma before «و» lost both men.
- D: «عن أبي هريرة يرفعه», «رفعه», «يبلغ به», «ينميه», «رواية» end a chain after its last name.
- E: «عن مالك بن أنس، فيما قرئ عليه، عن سمي» is read through.  G: so is «عن ابن شهاب أنه قال: أخبرني سعيد».
- H: «عن أم سلمة زوج النبي ﷺ، أن», «عن أبي هريرة: لما رفع», «عن الحكم، نحوه»: a man introduced directly after the last one is read by the
  form of his name when the words after him are unknown to the reader. The chain goes on past a remark («مولى أبي قلابة»،
  «وكان قد أدرك النبي ﷺ») when a transmission word follows it. A name directly followed by the blessing is the Prophet, not a
  narrator. A second route beside the man («أو عن», «وعن») is left as it was. If no chain is left, the text is read without H.
  The same man met twice in a row («شعبة، وحجاج، عن شعبة») stays one man when H read him.
- K: «ان» counts only as a word of its own (e19 read «عثمان بن حكيم … أخبره» as «عثم»); it may follow a colon («حدثني ابن جريج: أن أبا الزبير أخبره»),
  and the name after it may have 60 letters but no deed («أن عمر كان لا يأخذ … حتى أخبره»). «سمعا الشعبي» and «أنهما حدثاه عن» are read, and
  «ثوبان مولى رسول الله ﷺ». «قالا» no longer hides a second route after a full stop. No link over «قلت لسعيد: بلغني أن جابرا كان يقول»,
  and none to the man of the story in «سمعت رجلا يستغفر لأبويه», «وسألناه عن رجل قدم معتمرا», «أن عبد الله بن أبي قال».
- L: «قالا: سمعنا قيسا يقول: سمعت خبابا» is read; so is «سمع عمرو جابرا يقول», which was one man, «عمرو جابرا».
- M: a remark after a man is stepped over: «سمعت عون بن أبي جحيفة، ذكر عن أبيه», «- ثم اتفقا - عن», «- وكان يتيما في حجر عروة - عن عروة».
- J: Muslim's bracket «(قال إسحاق: أخبرنا. وقال الآخرون: حدثنا) معاذ بن هشام» is read as «حدثنا معاذ بن هشام».
- I: «سمعان» is a name, not the verb «سمع»: «النواس بن سمعان», «سعيد بن سمعان». «سمعت أبا القاسم» is the Prophet.
- F (WAVE2): «عن عروة أن عائشة قالت», «أن أبا هريرة كان يقول», «أن ابن عمر سئل»: the person is the source and is added, when the
  words before «أن» are clean, the name has the form of a name and the verb is one of speech, question or hearing.
  Environment E20_WAVE2=0 switches F off, for the separate measurement only.
Output: six_books_fused_v70.json.

v49e19 (decision 133, ruling 144) = v49e18 + Muslim's records read one by one (muslim_attach.py):
- A Muslim unit is its own record; through e18 it ran on to the next numbered record, over routes of other hadiths.
- The records without a number of their own are attached to the unit with their serial. Their chains are extracted record
  by record and enter the unit's DAG after its own chains, when they end on a Companion or join a chain of the unit at a
  shared narrator before its end («عن شعبة، بهذا الإسناد»). The rest stay out: a chain cut at a shaykh would make him a
  source. A chain that would hold one man twice, or that goes on with «بلغنا», stays out too.
- Units, their order and their numbers are those of e18. The other five books are read as before.
- fused_units(book, out) gives the text and the chains of every output row, for the scripts that need them.
- A Muslim unit also carries «unit» (its index in load_units), «n_own» (its own chains, first in the list) and «attached» (the others, with their record).
Output: six_books_fused_v69.json.

v49e18 (decision 130) = v49e17 + rule D, a name explained by «هو» or «يعني»:
- D1: «زيد، هو: ابن أسلم، عن» was skipped, because the extractor ends a name at a comma that no transmission word follows.
  Between two transmission words it is now read as «زيد بن أسلم».
- D2: «حماد - وهو ابن زيد -» and «سليمان (يعني ابن بلال)» were extracted but bound with the dashes and «يعني» as name words.
  A mention of this shape is bound as «حماد بن زيد», and «سفيان (يعني الثوري)» as «سفيان الثوري». Only the text given to
  the matcher changes; no row is edited.
- E (review 137): the و of «وهو» no longer counts as «and». It split one man into two extra parallel chains.

v49e12 (decisions 122-123, Phase-4 combined rescore) = v49e11 + D3 + D8 + D9 + D10 + D11 + D12 + D13:
- D9 (decision 123, for ruling), kin resolution through synthesis twins. resolve_father(u) looks
  only at u's own graph teachers. When the table holds one man on two rows (backbone u and a
  synthesis row v, E3 deferred), the list edge to the father can sit on v: g4 put
  «ابنه عبد الرحمن ابن ابي بكره» (5914's student list) on synthesis 10387, so 3260 had no
  Abu Bakra edge and «أبيه» after 3260 stayed unbound (binder-golden case 30). When u's own
  teachers give no father, D9 looks among the teachers of u's twins. A twin is a live
  synthesis row that names no «تمييز», carries ism + at least two more nasab names, and is
  prefix-compatible with exactly one live backbone row with the same ism and first
  patronymic. The father must match by ism or by any kunya in his full header (D3 aliases
  included). _TWINS_OF holds 207 backbone rows (231 twins) on the E2 table.
- D3, pointer-row kunya aliases. E2 tombstoned the RESOLVED pointer rows («أبو بكرة الثقفي …،
  اسمه: نفيع ابن الحارث» -> 5914), and their headers were blanked, so a kunya missing from the
  target's own header became unreachable (binder-golden case 30). The pointer's own name is
  appended to the live target's full header when it adds tokens (D3_ALIASED lists them).
- D8, the terminal-mention trim (six-books extractor only). The regex extractor below takes up
  to 60 characters before a delimiter, so 22% of six-books terminal mentions carry matn after
  the name («عمر بن الخطاب ﵁ علي المنبر», «عبد الله بن عمرو ان رجلا سال»).
  - e10 bound these loosely, often to a namesake whose full header contained the tail words.
  - e11's terminal evidence floor (Item A) needs a full-token match, so it leaves them
    unbound, and the unit drops out (the partial-chain rule needs a bound Companion suffix).
  - D8 cuts the terminal mention at the first name-boundary marker after its first token: an
    honorific ligature (U+FD40-FD4F, U+FDFA-FDFB), «رضي الله», a colon, or a whole-token
    «قال قالت قالا يقول تقول ان انه انها انهم انما كان كانت سمع سمعت».
  - «علي» is never a cut point, because it is ambiguous (ʿAlī / «على»).
  - Mid-chain mentions are untouched. The Item-6 / Musnad callers pass their own parsed
    chains to bind_chain, so the binder golden (itemA_gate) is unaffected by construction.
- D10 (decision 123), the Arabic comma in full-header tokens. e10/e11 strip «.,؛:» from header
  tokens but not «،», so «… القرشي الزهري، أبو بكر المدني» indexed «الزهري،», never «الزهري»: a
  bare «الزهري» could not reach al-Zuhri (9437) by name, and own-kunya bigrams broke on
  «أبو محمد،». In Bukhari alone e10 bound 471 of 563 bare «الزهري» to Abu Salama (6869), e11
  361 to Salih ibn Kathir (2499); «الأوزاعي» and «الشعبي» likewise went to namesakes. D10
  pads «،» with spaces in the full header and strips it from tokens.
- D11 (decision 123), chain-end boundaries in the six-books extractor. CHAIN_RE accepted a name only
  when a transmission verb, «عن», the Prophet or a QUOTED «قال» followed, and the Prophet test
  looked 30 characters ahead. So in 68% of first chains the last «عن X» was never captured
  («عن أنس، قال: لما»; «عن جابر ﵁ قال»; «عن الأعرج، عن أبي هريرة أن رسول الله»), and the
  chain ended on the Successor, whose own reliability and last link were then never scored. D8
  only covers the cases where no «،» precedes the matn. D11 adds chain-end boundaries that close
  the chain, lets a continuation pass a ligature, «رضي الله عنه», «.», an unquoted «قال:» or «و»,
  reads «سمع», «قرأت على» and «أن X حدثه/أخبره» as transmission, and stops at the Prophet only
  when no other narrator comes first. A verb must start a word or follow «و» or punctuation, so
  «يحدثنا», «المسمعي» and «وأنا أسمع» hold none; «يحدث / يحدثنا / يخبر …» after a name lead on
  to the next transmission or close the chain. Anna-chains without a verb («عن عروة أن عائشة قالت») still
  end on the Successor. For the Musnad (musnad_fusion8 imports this extractor) it also blanks
  page-gap dot runs inside names and reads «حدثنا شعبة. وحجاج، أخبرني شعبة» as a hawala.
- D12 (decision 123), hawala heads. A ح segment that is only an isnad head («حدثنا قتيبة. حدثنا ليث.
  ح») gave a chain whose last narrator never met the shared tail, so in the DAG he was a source
  (faithful = 1) and the short head path alone could carry the unit: in v61, Muslim units with a
  two-node chain among several have median fused 0.80 against 0.535. D12 joins each head to a later
  chain at its last narrator (article-folded prefix match), else (heads of at most 3 names) to the
  names after a later «كلهم/كلاهما/جميعا عن». Finally a chain needs at least 3 names: no complete
  Six-Book isnad has fewer (the thulathiyyat have 3), and in v61 the 2,353 units (9.2%) scored only
  on chains of <= 2 nodes have median fused 0.686 against 0.286, because the DAG takes the last
  extracted narrator as a source with faithful = 1.
- D13 (decision 123), accusative mention forms. D11 now captures the Companion after «سمعت»,
  where he stands in the accusative («سمعت أبا هريرة», «سمعت أنسًا»). The binder read «ابا» and
  «انسا» as unknown tokens, left the terminal unbound, and the chain went unused. _acc_fold reads
  «ابا» as «ابو», and an alif-final token that no row's name core contains as its indexed stem
  («جابرا» as «جابر», «عمرا» as «عمرو»). Matching only.
v49e13 (ruling 123, review 122s2-123) = v49e12 + the review's findings 1-7 and 9a + Q6 variant B:
- F1 (D9 twins): a backbone row and a synthesis row are twins only if both are dated within 15
  years of each other (when both dates exist), and the backbone key has >= 3 names or is a kunya
  patronymic («X بن أبي Y») that shares at least one non-name token with the synthesis header.
  The guards filter the candidates before the uniqueness test (the review's measured form: 137
  backbone rows / 142 twins on the E2 table; D9 changes 6 fathers, all right, against 5 of 10 in
  e12). A father found through a twin must be 15-60 years older than the son (when both dated).
- F2 (D11 holes): a ح may carry a «.» and stand before «قال و…» as well as «وقال …»; _PRE crosses
  «قال.» / «يحدث.»; Muslim's «جميعا عن X. قال Y: حدثنا X، عن …» reads on as «جميعا عن X، عن …».
- F3 (D12 joins): marker tails come from the post-join chains of the later segment, a marker is
  taken only inside the isnad span (within 80 characters of the mention before it, and never after
  an ihala such as «بهذا الإسناد»), and a one-name marker tail does not join.
- F4 (D13): the accusative fold applies to every reading of the mention (the anonymous terminal
  test, the nasab-prefix rule, head alignment, the ibn-X rule, the terminal floor). Head alignment
  is skipped for an accusative kunya («أبا X»), which the own-kunya term scores: with the fold,
  «أبا سعيد الخدري» would otherwise head-align to a «سعيد …» row (11 mentions moved off 8826). The
  review's wider form (every «أبو / أبي / أم» mention) cost the binder golden 4 cases («أبو الدرداء»
  ×4 to 8008) and moved «أبو الأحوص» (case 37), so nominative kunyas keep e12's head alignment.
- F5: a mention more than 100 characters after the previous one ends the chain (no hop across
  skipped text), and a mention that carries «صلى الله عليه وسلم» or «نبي الله» is not a narrator.
- F6 (D3): pointer aliases come only from backbone rows (uid < 9831), with leading sigla stripped.
- F7a + Q6 (b): a source node that is not a flagged Companion enters with its own reliability
  F_v * TH_v (_src_w) in the exact reliability, the DP fallback, the bottleneck DP and best_single;
  such a source can be reported as the bottleneck. No new constant.
- F9a: Muslim's ornate page marks «⦗…⦘» are removed with the other page marks.
Stack read at run time (cwd): tahdhib_merged_v49ks.jsonl, graph_v49g2.jsonl,
fit_pass1_ent19_posteriors.json, pass2_delta_pair_rank5b.jsonl, layer3_edges_ent20h.jsonl,
tadlis_tiers_e4_flat.json, itemA_stub_audit.json. Stage the rescore stack under these names.
Output: six_books_fused_v63.json (e12 wrote v62).
v49e14 (decision 124 Q6) = v49e13 + the sink rule:
- fuse_unit's sinks (edge to the collector, weight 1) are the collector-side ends of the used chains,
  as the design note above states ("over the collector's unit teachers"). Through e13 a sink was a node
  that teaches no one in the pooled DAG, so a chain extended by one front link («X» + chain A) took the
  sink away from A, and every path had to cross the extra hop (cluster 75156: Ibn Khuzayma 0.377 alone,
  0.006 pooled with Ibn Hibban's «عيسى بن يونس» + A). With chain ends as sinks, adding a chain only adds
  paths. The same holds inside a unit («حدثنا X ح وحدثنا Y عن X»). No new constant.
Output: six_books_fused_v64.json.
v49e15 (decision 126) = v49e14 + Companion-identity rules of the binder. No new constant.
- Kunya gender. A kunya «أم X» names a woman and «أبو / أبي / أبا X» a man. Through e14 the kunya test
  folded «أم» into «أبو» (its forms were «أم X», «أبو X», «أبي X») and the name-token match drops both
  heads, so «أم سلمة» bound Abū Salama b. ʿAbd al-Raḥmān (row 6869) and «أم عطية» Abū ʿAṭiyya al-Wādiʿī
  (7045): 536 of the 1,178 aligned links with an «أم» surface in the e14 A2 records sat on a row whose
  name opens with «أبو». FEMALE[uid]: the row's name (after the number and the sigla) opens with «أم», or
  reads «X بنت Y», or, when no man's «X بن Y» or «أبو X» opens it, the entry says «روت عن», «روى عنها»,
  «روت عنها», «لها صحبة» or «لها رؤية» in its first 300 characters. A mention headed by «أم» binds only a
  FEMALE row and its own-kunya forms are «أم X» alone; one headed by «أبو / أبي / أبا» never binds a
  FEMALE row.
- Own kunya. The kunya test read the token before the kunya with its punctuation, so «روت عن: أم عطية»
  («عن:») made «أم عطية» Umm Shuraḥbīl's own kunya (row 8521). It now strips the punctuation and treats
  relational words as not-own (KUNYA_NOT_OWN: «مولى», «زوج», «امرأة», «أخت», «أخو», «ابنة», «صاحب», …),
  also behind «و» («وجد أبي بكر»), except «وهو / وهي», which name the man himself («أسعد وهو أبو أمامة»).
  header_core / header_full also end at «روت عن», as they end at «روى عن», so a woman's teacher list
  is not part of her name.
- List fragments and kunya pointers. FRAGMENT rows are not entries. A fragment is the tail of the row
  before it, cut at a list item (7285 «أبو نضرة العبدي، اسمه: المنذر بن مالك» + 7286 «[روى عن:] أبي سعيد
  الخدري (ر م ٤) ، وغيره. روى عنه: قتادة …»): its name part opens with a genitive / accusative kunya
  «أبي X» / «أبا X» (hamza; X not «بن»: Ubayy b. Kaʿb; «آبي اللحم» has madda), or reads «… ، وغيره.»
  within 60 characters (a student list, or a nisba list «جماعة، منهم:»), or «X (sigla) . •», or
  prose that continues the row before («يقول: ما رأيت …», «قال …», «توفي …»). A kunya pointer opens with «أبو /
  أم X» and says «مشهور باسمه وكنيته» («أبو موسى محمد بن المثنى العنزي …»). Neither is an entry of its
  own: ALIAS maps it to the row of the man it names (the row's own name, bound with the fragments
  excluded, kept only when that row carries the name; a bare kunya names a man only when one row has it
  as its own; collector references and nisba lists «جماعة …» name none). A mapped row's name reading
  counts for its man: the candidate is the man's row, its stub, flagged-stub, synthesis-row and degree
  terms are his, and one row enters the DP once, at its best reading. Its graph edges become his (g4
  resolved other narrators' lists to these rows: 7286 has 98 students). An unmapped one never binds;
  neither does the father resolver use one. Through e14 «أبي سعيد الخدري» bound the fragment 7286 at
  1,747 terminals, «أبو بكر بن أبي شيبة» the fragment 7196 at 1,499 links, «أبو موسى» the pointer 7267
  (Ibn al-Muthannā) at 377, and «أبي صالح» Abū Ṣāliḥ al-Ashʿarī 6912 (siglum «ق»: Ibn Mājah only) at
  388. The kunya-first fragment 6851 «أبو صالح السمان (ع) ، وغيره» names Dhakwān 1702; read for him
  with his own degree it carries «أبي صالح» to him (6912 keeps 2 links); scored with the fragment's
  empty degree it did not (6912 kept 432).
- A kunya matches a kunya. For a mention headed by «أبو / أبي / أبا / أم X», the subset bonus (+0.5) needs
  the row's core (its name before the first comma, after the number, the sigla and a label such as
  «عارم:») to carry «أبو X» as its own kunya (not after KUNYA_NOT_OWN), and the head bonus (+0.6) needs
  the core to open with it. Through e14 the name-token
  match dropped the kunya head, so «أبي صالح» aligned with «صالح بن أبي صالح السمان» (row 9014, the son of
  Abū Ṣāliḥ Dhakwān) and «أبي ذر» was a subset of «عمر بن ذر». Rows whose name is the kunya (Abū Dharr,
  Abū Hurayra) keep both bonuses.
- Review 126 findings 2 and 3. KUNYA_NOT_OWN also holds «آل» (normalized «ال») and «بني»: 12 rows read
  «مولى آل أبي X» / «من آل أبي X» and 2 «من بني أبي X», and the patron's kunya is not the man's own (Sulaymān
  b. Mūsā al-Ashdaq 8934, «مولى آل أبي سفيان»). header_core / header_full also end at Tahdhīb's stub form
  «<name>. عن: <teacher>» (552 rows), so a stub's teacher list is not part of its name: 6820 «أبو زرعة. عن:
  أبي إدريس الخولاني» no longer carries Abū Idrīs al-Khawlānī's kunya.
- Headings and bare relational words (round 127, found in the R rebuild). A row whose header opens with
  «فصل» is a FRAGMENT: 22 rows (the prologue, the nisba / laqab / mubham lists), none an entry, 7 with
  is_sahabi. A bare «عمه / عمي / أخيه / أخي / أمه / عمته / خالته / ابنه / امرأته …» (one word, or one word
  and a speech verb) never token-binds, as «أبيه / جده» never did; no resolver reads it, so it stays
  unbound; «أبيها» too (review 127 finding 1: the father resolver skips «بنت»). The R stub cut took
  «عمه» from the stub 7603 «السعدي. عن: أبيه أو
  عمه» to the heading 7362 «فصل فيمن اشتهر بالنسبة إلى أبيه أو جده أو أمه أو عمه …» (flagged is_sahabi),
  and, with the heading out, to «أم فروة عمة القاسم» by the «ة / ه» fold.
Output: six_books_fused_v65.json.
v49e16 (decision 127) = v49e15 + a rescue of candidates cut by the ten-best prune. No new constant.
- _bind_dp keeps the ten best-scored candidates per mention (scored[:10]) before the DP. A bare
  «عبد الله» matches the 616 rows whose name opens with it, all with the same name score; the degree term
  (0.06 log(1 + degree)) orders them, and Ibn Masʿūd (9114) ranks 11th, behind Ibn ʿUmar, Ibn al-Mubārak,
  Ibn ʿAbbās, Ibn ʿAmr, Ibn Idrīs, Ibn Numayr, Ibn Wahb, Ibn Lahīʿa and others. So «عن أبي وائل، عن عبد
  الله» and «عن علقمة، عن عبد الله» bound Ibn ʿUmar or Ibn ʿAbbās, although g4 has the edges Abū Wāʾil → Ibn
  Masʿūd and ʿAlqama → Ibn Masʿūd and none to Ibn ʿUmar; the DP never saw the reading the edges support.
- The rescue: a candidate below the ten re-enters the DP when the graph makes it a teacher of a kept
  candidate of the mention before it, or a student of a kept candidate of the mention after it (the
  neighbours' kept lists, so the order of positions is moot), and only when its name score (its
  score without the degree term) is at least the best name score among the kept ten: the prune cut it on
  the degree term alone, among equal name matches. A weaker name match does not re-enter, so two graph
  edges (+1.6) cannot carry a partial match past a full one (decision 127: the edge-only rescue moved
  «محمد بن كعب» to Muḥammad b. Qaraẓa and «أيوب» to Abū Ayyūb al-Marāghī in the ʿIlal). The DP then weighs it
  as before.
Output: six_books_fused_v66.json.

v49e17 (decision 129, rule C): the article on a man's first name. A mention that opens «الX» also reads as
«X» for the rows whose own name opens with X: «الليث بن سعد» is the row «ليث بن سعد» 4727, whom
e16 missed for his son Shuʿayb b. al-Layth 8990. The reading is added per candidate, so a row headed «الX»
matches as before.
Rule A: headers are cut at 120 characters (extract13.py), so a long name lost its nisba or kunya («الحميدي» of
2863). header_names2.py reads the rest of the name from the entry text; it joins the full header (fulls,
full_toks), never the core, and only after the alias map is built. Everything else is e16.
New input: header_names_v2.jsonl (header_names2.py; review 134 rejected v1, whose words were often not the man's own).
Output: six_books_fused_v68.json (e17 wrote v67).
"""
import itertools, json, os, re, sys, time, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muslim_attach
import numpy as np
from scipy.special import expit
from collections import Counter, defaultdict

def devoc(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')

def norm(s):
    return re.sub(r'\s+', ' ', devoc(s)).strip().replace('طاووس', 'طاوس')

BOOKS = {
    'bukhari': ('bukhari.txt', 'bullet'),
    'muslim': ('muslim.txt', 'numbered'),
    'abudawud': ('abudawud.txt', 'numbered'),
    'tirmidhi': ('tirmidhi.txt', 'numbered'),
    'nasai': ('nasai.txt', 'numbered'),
    'ibnmajah': ('ibnmajah.txt', 'numbered'),
}

ROUTES = {}          # v49e19: Muslim unit index -> its attached records
E19_STATS = Counter()

def load_units(book):
    fn, kind = BOOKS[book]
    if book == 'muslim':  # v49e19
        units, routes, stats = muslim_attach.units_and_routes(open(fn, encoding='utf-8', newline='').read())
        ROUTES.clear(); ROUTES.update(routes)
        E19_STATS.clear(); E19_STATS.update({'record ' + k: n for k, n in stats.items()})
        return units
    txt = open(fn, encoding='utf-8').read()
    txt = re.sub(r'--- \[صفحة \d+\] ---', '\n', txt)
    txt = re.sub(r'\(¬\d+\)', ' ', txt)
    txt = re.sub(r'\(\d+\)', ' ', txt)
    txt = re.sub(r'⦗[^⦘]{0,16}⦘', ' ', txt)  # v49e13 F9a: Muslim's ornate page marks
    txt = devoc(txt)
    if kind == 'bullet':
        parts = re.split(r'•\s*\[(\d+|[٠-٩]+)\]', txt)
        return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
    pat = re.compile(r'(?m)^\s*([٠-٩\d]+)\s*-\s+(?=\(?[٠-٩\d]*\)?\s*و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا))')
    ms = list(pat.finditer(txt))
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(txt)
        out.append((m.group(1), txt[m.end():end]))
    return out

VERBS = r'(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حدث|سمعت)'
# v49e12 D11 (decision 123). e11 accepted a name only when a transmission verb, «عن», the Prophet
# or a QUOTED «قال» followed it, so «عن أنس، قال: لما …», «عن جابر ﵁ قال» and «عن أبي هريرة، أن
# رسول الله» were never captured and the chain ended on the Successor. D11:
# - CONT (continuation) may pass a ligature or «رضي الله عنه», a «،», «.» or «؛», an unquoted
#   «قال/قالت/قالا/قالوا/يقول/تقول:», and «و» before the verb; «أن X حدثه/أخبره» continues too;
# - TERM (chain-end boundary): an honorific ligature, «رضي الله», «.»/«؛», or a whole-word
#   «قال/يقول/أن/أنه …» that no transmission verb follows. A mention before TERM closes the chain;
#   a lone first mention before TERM is dropped instead (e11 never captured it either);
# - «سمع», «قرأت على», «قرئ على» introduce a name like the verbs, and «أن X حدثه/أخبره» names X.
_VB = (r'(?<![^\s،:؛.,\-و"“(«])(?!سمعان(?=[\s،.:؛]|$))(?:حدثنا|حدثني|اخبرنا|اخبرني|انبان[اي]|حدثتني|حدثتنا|اخبرتني|اخبرتنا|حدث(?!ان)(?!\s+ايضا)|سمعت'
       r'|سمعا|سمع|قرات علي|قرئ علي)')  # «الحدثان» is a name; «أخبرتني عمرة»; a verb starts a word or follows
# «و»: «يحدثنا» / «يحدث» are not «حدثنا» / «حدث»
_HON = r'[\ufd40-\ufd4f\ufdfa\ufdfb]'
_YVB = r'(?:يحدثنا|يحدثهم|يحدثه|يحدث|تحدثنا|تحدث|يخبرنا|يخبرهم|يخبر)'  # «سمعت ابن جريج يحدثنا عن عطاء»
_ANNA =r'(?:حدثه|حدثهم|حدثها|حدثته|حدثهما|حدثاه|حدثتهم|حدثتهما|اخبرتهما|اخبره|اخبرهم|اخبرها|اخبرته|اخبرهما|اخبراه|اخبرتهم|انباه|حدثتها|اخبرتها|حدثوه|اخبروه|انباته)(?=[\s،.:؛]|$)'
_ALL = r'(?:كلاهما|كلهما|كلهم|كلاهم|جميعا|ثلاثتهم|اربعتهم)'  # hawala tail marker («كلهم عن يحيى»)
_PRE = (r'\s*(?:' + _HON + r'\s*|رضي الله عن(?:هما|هم|ها|ه)\s*)?(?:[-،]?\s*المعني\s*-?\s*)?(?:[،.؛:]\s*)?'
        r'(?:(?:قال|قالت|قالا|قالوا|يقول|تقول|' + _YVB + r')[:\s،؛.]*)?(?:' + _ALL + r'[:\s،؛]+)?'
        r'(?:(?:قال|قالا|قالوا)[:\s،؛.]*)?')  # v49e13 F2c: «قال.» / «يحدث.» before a verb  # «سمعت أبا هريرة يحدث عن النبي»; «سمعت عطاء يخبر، قال: أخبرني»
_NM = r'[^،.؛\ufd40-\ufd4f\ufdfa\ufdfb]'  # a name never runs through a ligature
_HONX = r'\s*(?:' + _HON + r'\s*|رضي الله عن(?:هما|هم|ها|ه)\s*)?'
_WIFE = r'(?:[\s،-]*(?:زوج\s+(?:النبي|رسول الله|نبي الله)|ام المؤمنين)(?:\s*(?:صلي الله عليه وسلم|ﷺ))?\s*[،-]?)?'  # v49e21 A
_ANNA_X = r'(?:\s*[،.؛])?' + _HONX + _WIFE + r'\s' + _ANNA  # «أن الحسن بن مسلم، أخبره»
# «ان» is a word of its own: e19 found it inside «عثمان بن حكيم … أخبره» and read «عثم». A deed before «أخبره» («أن عمر كان لا يأخذ … حتى أخبره») names no source.
_NMA = r'(?:(?!\s(?:كان|كانت|لا|لم|لما|فلما|حتي|سال|اذا)\s)' + _NM + r'){2,60}?'
_CONT_ANNA = r'(?::\s*)?(?<![^\s،.:؛])ان\s+' + _NMA + _ANNA_X  # v49e20: «حدثني ابن جريج: أن أبا الزبير أخبره»; e19 took 40 letters
_SAMIA = (r'(?<![^\s،:؛.])(?:انه|انها|انهما|انهم)(?:\s*[:،])?\s+(?:سمعا?|سمعت|(?:حدثاه|اخبراه|حدثه|حدثهم|حدثها|حدثهما|اخبره|اخبرهم|اخبرها|اخبرهما|حدثته|اخبرته|حدثتهم|اخبرتهم|حدثتها|اخبرتها)'
          r'(?=[\s،؛:])'
          # v49e20 G: «عن ابن شهاب؛ أنه قال: أخبرني سعيد بن المسيب»
          r'|(?:قال|قالت)[:\s،]*' + _VB + r'\s+(?!ب|عن\s|يا\s|رسول|النبي|نبي|رجلا|الناس|اذن|ان\s))')  # «؛ أنه سمع ابن عمر», «عن يحيى بن عبد الرحمن أنه حدثهم، عن ابن عمر»
_DOTS = re.compile(r'(?:\s*\.){3,}')  # «عبد الله بن . . . . سليمان»: page-gap dots (Musnad text)
_HV = r'(?:حدثنا|حدثني|اخبرنا|اخبرني|انبان[اي])'
_NOTNAME = (r'(?:قال|قالت|كان|كانت|قد|هكذا|كذا|تابع|رواه|روي|يروي|زاد|ذكر|اخرج|حدث|حاث|حث|اخبر|انبا|سمع|في|هذا|هو'
            r'|هي|لم|لا|ليس|ان|اذا|ثم|عن|به|بهذا|بمثل|بنحو|مثل|نحو)')
# «حدثنا محمد بن جعفر، حدثنا شعبة. وحجاج، أخبرني شعبة، عن الحكم»: when everything before the «.»
# is isnad (verb + name links only), «. و» + a name (or a verb) that a transmission follows starts a
# second path: Ahmad's hawala without «ح». It becomes « ح وحدثنا حجاج، …» for matching; D12 joins.
_PAR_SHAYKH = re.compile(r'\.\s+و(?:(?=' + _HV + r'\s)|(?!' + _NOTNAME + r')(?=[^.،؛:\s][^.،؛:]{1,40}?'
                         r'(?:\s*،\s*|\s+)(?:(?:قال|قالا)[:\s]*)?(?:' + _HV + r'|عن\s)))')
_HEAD = re.compile(r'(?:\s*(?:ح\s+)?(?:قال[:\s]*)?و?(?:' + _HV + r'|عن)\s+[^.،؛:]{2,60}?'
                   r'(?:\s*،\s*(?:(?:قالا|قالوا|قال)[:\s]*)?|\s+(?=ح\s|عن\s|قال)|\s*$))+')
_VERB_AT = re.compile('(?:' + _HV + r'|قرات علي|قرئ علي)\s')
_HAWALA_PAREN = re.compile(r'\(\s*ح\s*\)(?:\s*[.:،](?=\s))?|(?<=\s)ح\s*[.:](?=\s+و)')  # Abu Dawud prints «(ح)»

# v49e21 C: «ابن جريج ح وحجاج، عن ابن جريج»: the second shaykh without a verb of his own
_HAWALA_AND = re.compile(r'\sح\s+و(?!' + _HV + r'|(?:قال|عن|هو|في)\s)(?=[^.،؛:\s][^.،؛:]{1,60}?(?:\s*[،:]\s*|\s+)(?:(?:قال|قالا)[:\s]*)?(?:' + _HV + r'|عن)\s)')

# v49e20 C: «حدثنا أبو بكر، وعلي بن محمد، قالا: حدثنا وكيع»: the comma before «و» ended the first name and lost both men.
# Only between two names that a transmission follows; never before «وحدثنا», «وهو» or a frame word.
_NAME_RUN = r'(?:(?!' + _HV + r'\s|عن\s|قال)[^\s،.؛:()]+\s*)'
_COMMA_WA = re.compile(r'\s*،\s*(?=و)')
_FIRST_MAN = re.compile(r'(?<![^\s،:؛.])(?:و?' + _HV + r'|عن|سمعت)\s+(?P<a>' + _NAME_RUN + r'{1,7})$')
_SECOND_MAN = re.compile(r'و(?!' + _NOTNAME + r'(?:\s|،)|' + _HV + r'\s)(?:(?!ان\s)' + _NAME_RUN + r'){1,7}?(?=\s*،?\s*(?:(?:جميعا|كلاهما|المعني)\s+)?'
                         r'(?:(?:قالا|قالوا|قال)[:\s،]*)?(?:' + _HV + r'|عن|سمعا)\s+(?P<next>[^\s،.؛:()]+(?: [^\s،.؛:()]+){0,9}))')
def _comma_and(body):
    pos = 0
    while True:
        m = _COMMA_WA.search(body, pos, min(len(body), 1200))
        if not m:
            return body
        pos = m.end()
        cut = max(body.rfind(c, 0, m.start()) for c in '،.؛:()') + 1
        first, second = _FIRST_MAN.search(body[cut:m.start()]), _SECOND_MAN.match(body, m.end())
        # «حدثنا شعبة، وحجاج، قال: حدثني شعبة»: the second man narrates from the first, so they are not joined
        if first and second and not (second['next'] + ' ').startswith(first['a'].strip() + ' '):
            body = body[:m.start()] + ' ' + body[m.end():]
            pos = m.start()

def _par_shaykh(body):
    """v49e12 D11: rewrite «X. وY، حدثنا» to «X ح وحدثنا Y، حدثنا» while the text before is pure isnad."""
    pos = 0
    for _ in range(4):
        m = _PAR_SHAYKH.search(body, pos, min(len(body), 400))
        if not m or not _HEAD.fullmatch(body, 0, m.start()):
            break
        body = body[:m.start()] + (' ح و' if _VERB_AT.match(body, m.end()) else ' ح وحدثنا ') + body[m.end():]
        pos = m.start() + 4
    return body

# v49e21 B: «… عن عائشة. وحدثني محمد بن مقاتل، قال: أخبرني عبد الله …»: a second path without «ح», after a text or a chain that _par_shaykh
# does not know as pure isnad. The words are the same when a narrator inside the text goes on («. وحدثني نافع، عن ابن عمر»), so the books decide:
# the man must open at least two other units of the Six Books or the Musnad. The list is read once from the staged texts, the same for every caller.
_OPENER = re.compile(r'^[\s\-.,:()0-9٠-٩"]*(?:قال[:\s]*)?و?' + _HV + r'\s+([^.،؛:]{2,60}?)(?=\s*[.،:(-]|\s+(?:قال|قالا|عن|' + _HV + r')\s)')
_SECOND = re.compile(r'(?:\.|،(?!\s+و\s?اخبرني))\s+و\s?(?P<v>' + _HV + r')\s+(?P<x>[^.،؛:]{2,60}?)(?=\s*[،:(-](?!\s*فقال)|\s+(?:قال|قالا|عن|' + _HV + r')\s)')
_TEACHERS = None
def teachers():
    global _TEACHERS
    if _TEACHERS is None:
        c = Counter()
        for fn in ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah'):
            txt = open(fn + '.txt', encoding='utf-8').read()
            for part in re.split(r'(?m)^\s*•?\s*\[?[٠-٩\d]+\]?\s*-?\s+', txt):
                m = _OPENER.match(norm(part[:260]))
                if m: c[m[1].strip()] += 1
        with open('musnad_units.jsonl', encoding='utf-8') as f:
            for l in f:
                m = _OPENER.match(norm(json.loads(l)['body'][:260]))
                if m: c[m[1].strip()] += 1
        _TEACHERS = {k for k, n in c.items() if n >= 2}
    return _TEACHERS
# «… عن هشام. قال: وأخبرنا موسى بن عبد الرحمن، حدثنا حسين …»: the collector goes on. But «حدثنا عبد الرزاق. قال: وأخبرني هشيم» is Abd al-Razzaq's
# own word, so the man must have a full name, or the men before and after him must be the same («حدثنا شعبة. قال: وحدثنا عمرو، أخبرنا شعبة»).
_GOES_ON = re.compile(r'(?:\.|(?<=وسلم))\s+قال\s*:?\s+و\s?(?P<v>' + _HV + r')\s+(?P<x>[^.،؛:]{2,60}?)(?=\s*[.،:(-](?!\s*فقال)|\s+(?:قال|قالا|عن|' + _HV + r')\s)')
def _goes_on(m):
    x, s = m['x'].strip(), m.string
    prev = s[:m.start()].split()[-1:]
    same = prev and re.match(r'\s*،?\s*(?:قال:?\s+)?(?:عن|' + _HV + r')\s+' + re.escape(prev[0]) + r'(?=[\s،.])', s[m.end():])
    return f" ح و{m['v']} {x}" if x in teachers() and (len(x.split()) > 1 or same) else m[0]
_NEXT_UNIT = re.compile(r'•\s*\[|\*\s*\d+\s*-')  # the printed number of the next hadith, where a unit holds more than its own text (review 154)
def _second_path(body):
    nxt = _NEXT_UNIT.search(body); stop = min(400, nxt.start()) if nxt else 400
    body = _GOES_ON.sub(lambda m: _goes_on(m) if m.start() < stop else m[0], body)
    return _SECOND.sub(lambda m: f" ح و{m['v']} {m['x']}" if m.start() < stop and (m['x'].strip() in teachers() or m['x'].split(' و')[0].strip() in teachers()) else m[0], body)
# v49e20 D: «عن أبي هريرة يرفعه: …», «يبلغ به النبي»
_TERM = (r'\s*' + _HON + r'|[\s،:؛-]+(?:اراه\s+)?(?:(?:رفعه|يرفعه|رفعته|يبلغ به|ينميه)(?!\s+(?:الي|علي)\s)(?=[\s:،؛."“-]|$)|روايه(?=\s*(?:[:،؛."“-]|قال|يبلغ)))|\s+رضي الله|(?:\s+|\s*[،:؛]\s*)(?:قال|قالت|قالا|قالوا|يقول|تقول|' + _YVB + r'|ان|انه|انها'
         r'|انهما|انهم)'
         r'(?=[\s:،؛."“]|$)|\s*[.؛]')  # Muslim: «سمعت أبا السوار يحدث؛ أنه سمع»
CHAIN_RE = re.compile(
    r'(?:قال[:\s]*)?' + _VB + r'\s+(?P<n1>' + _NM + r'{2,60}?)(?=(?P<c1>' + _PRE + r'(?:و?' + _VB + r'|' + _CONT_ANNA
    + r'|' + _SAMIA + r'|عن\s|،\s*عن\s|ﷺ|رسول الله|النبي\s|قال[:\s]*["“]|$))|(?P<t1>' + _TERM + r'))'
    r'|عن\s+(?P<n2>' + _NM + r'{2,60}?)(?=(?P<c2>' + _PRE + r'(?:و?' + _VB + r'|' + _CONT_ANNA
    + r'|' + _SAMIA + r'|عن\s|ﷺ|رسول الله|قال[:\s]*["“]|$))|(?P<t2>' + _TERM + r'))'
    r'|(?<![^\s،])ان\s+(?P<n3>' + _NMA + r')(?=' + _ANNA_X + r'(?P<c3>' + _PRE + r'(?:و?' + _VB + r'|'
    + _CONT_ANNA + r'|' + _SAMIA + r'|عن\s))?)')
_INTRO = re.compile(r'(?:^|[\s،])(?:عن|و?' + _VB + r')\s+(?!رسول الله|النبي|نبي الله)\S')

# v49e20 F (decision 135, ruling 148): «عن عروة أن عائشة قالت: …», «أن أبا هريرة كان يقول», «أن ابن عمر سئل». X is a narrator only
# when the words before «أن» are clean, X has the form of a name, and the verb after it is one of speech, question or hearing. A
# deed («أن عمر خرج»), an address («قال: يا رسول الله», «قال لعمر») or a nameless head makes X a person of the story.
WAVE2 = os.environ.get('E20_WAVE2', '1') != '0'
BY_FORM = os.environ.get('E20_BYFORM', '1') != '0'  # rule H; 0 only to measure it
_KUN = r'(?:ابا|ابو|ابي|ام|ابن|بنت|ابنه)\s+'
_TOK = r'(?!(?:بن|ابن|بنت|شاء|قال|كان|عن|ان|من|في|الي|ما|لا|لم|لما|اذا|ثم|قد|سئل|سمع|يا)\s)[^\s،.؛:()"“\-]+'
_ONE = r'(?:(?:' + _KUN + r'){0,2}(?:عبي?د\s+(?:الله|ال' + _TOK + r')|عبد\s+' + _TOK + r'|' + _TOK + r'))'
_KIN_W = r'اباه|ابيه|ابوه|اباها|ابيها|امه|امها|جده|جدها|جدته|عمه|عمها|عمته|خاله|خالته|زوجها|امراته|اخاه|اخته|اخيه|ابنه|ابنته|مولاه|مولاته'
_XNAME = (r'(?P<n4>(?:(?:' + _KIN_W + r')\s+)?' + _ONE + r'(?:\s+(?:بن|ابن|بنت|ابنه)\s+' + _ONE + r'){0,5}(?:\s+ال[^\s،.؛:()]+){0,2}'
          r'(?:\s*،?\s*(?:(?:﵂\s*،?\s*|رضي الله عنها\s*،?\s*)?(?:زوج|مولي|خادم)\s+(?:النبي|رسول الله|نبي الله)(?:\s*(?:صلي الله عليه وسلم|ﷺ))?|ام المؤمنين|مولي\s+(?:(?:ال|بني)\s+)?' + _ONE + r'(?:\s+(?:بن|ابن)\s+' + _ONE + r'){0,4})){0,2})')
_X_NOT = re.compile(r'^(?:(?:رسول|النبي|نبي|الله|محمدا|القاسم|رجل|رجلا|رجلين|رجال|رجالا|امراه|امراتين|اعرابي|اعرابيا|يهودي|يهوديا|يهوديه|يهوديين|يهود|اليهود|نصراني|نصرانيا'
                    r'|النصاري|غلام|غلاما|فتي|شيخ|شيخا|جاريه|قوم|قوما|ناس|ناسا|الناس|اناس|اناسا|نفر|نفرا|رهط|رهطا|نسوه|نساء|قريش|قريشا|الانصار|المهاجرين|المشركين|المسلمين|اهل|بعض|احد'
                    r'|احدكم|احدهم|احدهما|اصحاب|ازواج|بني|بنو|وفد|جبريل|الملك|ملكا|الملائكه|ابليس|الشيطان|نوح|نوحا|ادم|لقمان|هرقل|الشمس|تلبيه|الصلوات|يوم|الذي|التي|الرب|ربكم|ربي|المؤمن'
                    r'|الرجل|المراه|العبد|الميت|عبدا|كل|اول|اخر|هذا|هذه|ذلك|مولي|مولاه|صاحب|سائلا|مناديا|موسي|عيسي|داود|سليمان|يوسف|ابراهيم)(?:\s|$)|عبد$|(?:ابن|ابنه|بنت|ام|اخ|اخت)\s+ل|ابا القاسم$)')
_X_NAMED = re.compile(r'^(?:موسي|عيسي|داود|سليمان|يوسف|ابراهيم)\s+(?:بن|ابن)\s')  # only the bare name can be the prophet's
_X_KIN = re.compile(r'^(?:' + _KIN_W + r')(?:\s+(?P<who>(?!ل).+))?$')
_LEAD = (_HONX + r'[\s،:؛.]*(?:(?:(?:انه|انها)\s+)?(?:قال|قالت|يقول|تقول)\s*[:،]?\s+(?=ان\s))?(?:(?:انه|انها)\s+)?(?:(?:يحدث|يخبر|حدثهما|' + _ANNA + r')[\s،:؛.]*)?(?<![^\s،:؛.\ufd40-\ufd4f\ufdfa\ufdfb])ان\s+')
_SAID = (r'(?:(?:كان|كانت|كانوا)\s+(?:يقول|تقول|يقولون|يحدث|تحدث|يخبر|تخبر)|قال|قالت|قالا|قالوا|يقول|تقول|سئلت|سئل'
         r'|(?=(?:سمعت|سمعا|سمع)\s+(?:رسول الله|النبي|نبي الله|(?:' + _ONE + r'(?:\s+(?:بن|ابن)\s+' + _ONE + r'){0,4})\s*[،]?\s*' + _HONX + r'(?:يقول|تقول|قال|يحدث))))(?=[\s:،؛."“]|$|سمع)')
_SAID_RE = re.compile(_LEAD + _XNAME + r'\s*،?' + _HONX + r'،?\s*(?P<v4>' + _SAID + r')'
                      r'(?P<c4>[:\s،"“]*(?:(?:انه|انها)\s+)?(?=(?:(?:و?' + _VB + r')\s+(?!ب|عن\s|يا\s|رسول|النبي|نبي)|عن\s+(?!رسول|النبي|نبي))))?')
_ADDRESSED = re.compile(r'[^"“.]{0,70}-\s*(?:قال|قالت)[:\s]*يا (?:رسول|نبي) الله|[:\s،"“]*(?:(?![وف]?(?:قلت|قلنا|قال|سال|سئل|جاء))[^\s]+\s+){0,5}?يا (?:رسول|نبي) الله|\s+ل(?!(?:ه|ها|هم)\s*[:،"“](?!\s*(?:حدثني|حدثنا|اخبرني|اخبرنا|هل|الا|سل|اساله|يا بنيه،|في اي)\s))(?!(?:ما|م|ا|قد|و|ولا|ئن|يس|عن|ي|نا|يت|عل|يله)[\s:،])\S+'
                        r'|\s+(?:في|عند|يوم)\s[^:]{0,80}?(?:هل|انشدك|انشدكم)\s'
                        r'|\s+ل(?:ه|ها|هم)\s*[:،]\s*(?:اذا اتيت|(?:[^\s:.]{1,20}\s+){0,4}فاخبر)')  # an order to tell it on (review 154)
_HEARD_OF = re.compile(r'(?:^|\s)(?:بلغ(?:ني|نا|ه|ها|هم)|يقال|زعموا|ذكروا|قلت|قلنا)(?:\s|$)')
_ONWARD = re.compile(r'\sف(?:حدثه|حدثته|اخبره|اخبرته|حدثهم|اخبرهم)\s')
# v49e20 H: «عن أم سلمة زوج النبي ﷺ، أن», «عن أبي هريرة: لما رفع», «عن الحكم، نحوه», «عن وبر، شيخ من أهل الطائف، عن»: words that
# CHAIN_RE does not know follow the name, so it passed over the man. Where a transmission word stands directly after the last
# mention and CHAIN_RE found nothing there, the name is read by its form. The chain goes on when, after a short remark closed by a comma,
# a transmission word follows; otherwise it ends there.
_HOLE = re.compile(_HONX + r'[\s،.؛:]*(?:^و)?(?:(?:قال|قالت|قالا|قالوا|يقول|يحدث|انه|انها|جميعا|كلاهما|' + _ANNA + r')[\s،:]+){0,3}(?:' + _VB + r'|عن)\s+' + _XNAME)
_HOLE_ANNA = re.compile(_HONX + r'[\s،.؛:]*(?:' + _ANNA + r'[\s،؛:]*)?ان\s+' + _XNAME + r'\s*،?' + _HONX + r'،?\s*' + _ANNA)  # «أن عائشة زوج النبي ﷺ أخبرته»
_REMARK_ON = re.compile(r'(?P<r>[^"“«﴿]{0,110}?)[\s،.)\-:]\s*(?:(?:قال|قالا|قالوا)[:\s،]*)?(?=(?:' + _VB + r'|عن)\s+(?!رسول|النبي|نبي)|ان\s+(?:[^\s،.:]+\s+){1,8}?(?:حدثه|حدثهم|حدثته|حدثهما|حدثها|اخبره|اخبرهم|اخبرته|اخبرهما|اخبرها)[\s،:])')
# words that end the isnad, and words that begin another route beside this one
_REMARK_END = re.compile(r'(?:^|[\s،.:(\-])(?:و?نحوه|و?مثله|بمثله|بنحوه|بهذا|باسناده|بمعناه|و?ف?ذكره?|حين|لما|كان|كانت|كنا|في(?!\s+(?:حديثه|هذا الحديث|غير هذا))|ان|رايت|مره|يا|النبي|رسول|ثم|اذا|قلت|عجبت|نهي|مثل|قوله|و(?:' + _HV + r'))(?=[\s،.:]|$)')
_REMARK_OTHER = re.compile(r'(?:^|[\s،.:(\-])(?:او|و\s?عن|ام|احدهما|وقال(?!\s+الاخر|\s*:))(?=\s|$)')  # «وقال الآخران: حدثنا» is wording, not a route
_LAQAB = {'الاعرج', 'الاعمش', 'الازرق', 'الاحول', 'الاكبر', 'الاصغر', 'الطويل', 'الحذاء', 'القطان', 'الاسود', 'الاحمر', 'السمان', 'الاشجع', 'البناني'}
_REMARK_ASIDE = re.compile(r'(?:^|(?<=\s))ثم (?=من |ال\S+ي\b|احد )|و?ذكر (?:اخر|رجلا اخر|كلمه)|(?:ادرك|راي|صحب|خدم|خادم|صاحب|اصحاب|مولي|مع|زوج)\s+(?:النبي|رسول الله|نبي الله)')
_ASKED = re.compile(r'(?:سال|يسال|سئل|تسال|سالته|سالت|يسئل|نهي|ينهي)(?:\s+[^\s،.:؛]+){0,5}\s*$')
_BLESSED = re.compile(r'[\s،\-(]*(?:صلي الله عليه|صلوات الله|ﷺ|﷿)')
def _hole(seg, end, start, first):
    """The man introduced directly at `end`, before CHAIN_RE's next mention at `start`: (name, end of name, reading goes on at) or None."""
    h = _HOLE.match(seg, end) or _HOLE_ANNA.match(seg, end)
    if not h or h.start('n4') >= start or _ASKED.search(seg[max(0, end - 45):h.start('n4')].rsplit('عن', 1)[0]):
        return None
    n, end = _said_name(h), h.end()
    w = n.split()
    if len(w) > 1 and w[-1].startswith('ال') and not w[-1].endswith('ي') and w[-1] not in _LAQAB and w[-2] not in ('بن', 'ابن', 'ابي', 'ابو', 'ابا', 'عبد', 'عبيد', 'ام', 'مولي', 'بني'):
        n, end = ' '.join(w[:-1]), seg.rindex(w[-1], 0, h.end())  # «سمع عمر الغد»
    if not _is_name(n) or (w[0] in _PARTICLE and not (w[0] == 'ام' and len(w) > 1)) or _HOLE_NOT.match(n):
        return None
    if _BLESSED.match(seg, end) or re.search('[﴿﴾؟!]', n):  # «سمعت أبا القاسم ﷺ», «سمعت الصادق المصدوق ﷺ»: the Prophet himself
        return None
    on = _REMARK_ON.match(seg, end)
    if on and _REMARK_OTHER.search(on['r'] + ' ' + seg[on.end():on.end() + 1]) or _REMARK_OTHER.match(seg, end) or seg[end:end + 8].lstrip(' ،').startswith(('او ', 'وعن ', 'و عن ')) or re.match(r'[\s،.]*وقال (?!الاخر|\s*:)', seg[end:end + 14]):
        return None  # «عن أبي سعيد، أو عن أبي الهيثم عن أبي سعيد»: read as before
    if on and _REMARK_END.search(_REMARK_ASIDE.sub(' ', on['r']) + ' '):
        on = None
    if first and not on:
        return None
    if not on and (w[-1] == 'رجلا' and re.match(r'\s+(?:يستغفر|يقرا|سال|يسال|يدعو|يلبي)\s', seg[end:end + 12])
                   or w[-1] == 'رجل' and re.search(r'سال(?:ت|نا|ه)\S*\s+عن\s+$', seg[:h.start('n4')])):  # «سمعت رجلا يستغفر», «وسألناه عن رجل»: a man of the story
        return None
    return n, h.start('n4'), end, on.end() if on else None
_HOLE_NOT = re.compile(r'(?:غير|احد|بعض|اصحاب|اصحابه|اصحابنا|خليلي|حبي|حبيبي|الصادق|الحبيب|ببعض|بمعناه|انه|انها|حديثا|صلاه|الصلاه|المضاجع|البقره|الغسل|الوتر|المسلمون|وكان|دخل|الجراد|نبيذ|المصمت|ثلاث|رويا|صوم|ركوب|اذناي|اذني|ذلك|هذا|هذه|كل|بيع|حديث|هولاء|رسول|النبي|نبي|الله|جماعه|عده|ناس|بهذا|مثل|نحو|يوم|شيء|مثله|نحوه|من|ما)(?:\s|$)')
def _said_match(seg, m):
    x = WAVE2 and _SAID_RE.match(seg, m.end())
    if not x or _HEARD_OF.search(seg[m.start():m.end()]):
        return None
    n, v = x['n4'], x['v4']
    p, q = (re.sub(r'\bاب[اي]\s', 'ابو ', z) for z in (seg[m.start():m.end()], n))
    if q.startswith('ابو ') and ' بن ' not in p and ' مولي ' not in p and f'{q} ' in p + ' ':
        return None  # «عن أبي برزة الأسلمي؛ أن أبا برزة قال»: one man
    if (_X_NOT.match(n) and not _X_NAMED.match(n)) or (_X_KIN.match(n) and len((_X_KIN.match(n)['who'] or '').split()) < 2):
        return None
    if re.search(r'(?:بن|ابن) ابي$', n):  # Ibn Ubayy: the saying he is blamed for
        return None
    if v in ('قال', 'قالت', 'قالا', 'قالوا', 'يقول', 'تقول') and _ADDRESSED.match(seg, x.end('v4')):
        return None
    after = seg[x.end('v4'):x.end('v4') + 200]
    p = min([i for i in (after.find('رسول الله'), after.find('النبي'), after.find('ﷺ')) if i >= 0] or [len(after)])
    return None if _ONWARD.search(after[:p]) else x
def _said_name(x):
    k = _X_KIN.match(x['n4'])  # «أن أباه كعب بن مالك قال»: the proper name only
    return re.sub(r'\s+', ' ', re.sub(r'\s*،?\s*(?:(?:﵂\s*،?\s*|رضي الله عنها\s*،?\s*)?(?:زوج|مولي|خادم)\s+(?:النبي|رسول الله|نبي الله)(?:\s*(?:صلي الله عليه وسلم|ﷺ))?|ام المؤمنين)', '', k['who'] if k and k['who'] else x['n4']).replace('،', ' ')).strip() or 'ام المؤمنين'
_INTRO_ANNA = re.compile(_HONX + r'\s*،?\s*(?:' + _ANNA + r'\s*[،؛]?\s*)?' + _CONT_ANNA)

def _prophet_next(seg, m):
    """v49e12 D11: e11 stopped when «رسول الله» lay within 30 characters after a mention (or «ﷺ»
    from its start). That fired one mention early when the next name is short («عن الأعرج، عن
    أبي هريرة أن رسول الله»). Stop only when no other narrator is introduced before the Prophet."""
    if 'ﷺ' in seg[m.start():m.end()]:
        return True
    w = seg[m.end():m.end() + 30]
    js = [x for x in (w.find('رسول الله'), w.find('ﷺ'), w.find('النبي')) if x >= 0]
    # v49e20 B: «عن عروة أن عائشة أخبرته أن رسول الله»: one more narrator comes before the Prophet
    return bool(js) and not _INTRO.search(w[:min(js)]) and not _INTRO_ANNA.match(seg, m.end())

_TRIM_TOK = {'قال', 'قالت', 'قالا', 'يقول', 'تقول', 'ان', 'انه', 'انها', 'انهم', 'انما',
             'كان', 'كانت', 'سمع', 'سمعت', 'سئل', 'وسئل', 'يسال', 'وسالته', 'وساله', 'سالته', 'وهو', 'يخطب', 'يزعم', 'ونحن', 'سالت', 'سالتها'}
_TRIM_HON = re.compile(r'[\ufd40-\ufd4f\ufdfa\ufdfb]|رضي الله|:')

_PRAISE = re.compile(r'\s*[(-]\s*وهو(?:\s+(?:غير|احد|عندنا|ابن اخي|يخبر\S*|يحدث\S*|يقول)(?:\s.*)?)?$')  # «البراء - وهو غير كذوب -»: says nothing of his name
_KIN_IS = re.compile(r'^(?:عمه|جده|خاله)\s*-\s*وهو\s+([^-]+?)\s*-?$')  # «عن عمه - وهو عبد الله بن زيد -» is Abd Allah b. Zayd

def _trim_terminal(name):
    """v49e12 D8: cut a terminal mention at the first name-boundary marker after its first token."""
    name = _KIN_IS.sub(r'\1', _PRAISE.sub('', name))
    m = _TRIM_HON.search(name)
    cut = name[:m.start()] if m else name
    toks = cut.split()
    for i in range(1, len(toks)):
        if toks[i] == 'وهو' and toks[i - 1] == '-':
            continue  # v49e21: «أبي حية - وهو ابن قيس -» says who he is (review 154)
        if toks[i] in _TRIM_TOK:
            toks = toks[:i]
            break
    out = ' '.join(toks).strip(' ،')
    if len(out) < 3 or not toks or toks[0] in _TRIM_TOK:
        return name  # no name token before the marker: leave the mention as extracted
    return out

_ALL_RE = re.compile(r'(?<![^\s،.])' + _ALL + r'[:\s،]+(?:(?:قال|قالا|قالوا)[:\s]*)?(?:عن|' + _VB + r')\s')
# v49e13 F2a: Muslim's «حدثنا أبو بكر وأبو كريب جميعا عن أبي معاوية. قال أبو بكر: حدثنا أبو معاوية، عن
# الأعمش …». The «.» closed the chain at its second name, so D12 dropped it. The joint shaykh's own
# wording is cut: «… جميعا عن أبي معاوية، عن الأعمش …».
_ALL_QALA = re.compile(r'(?P<keep>(?<![^\s،.])' + _ALL + r'[:\s،]+(?:(?:قال|قالا|قالوا)[:\s]*)?(?:عن|' + _VB
                       + r')\s+[^.،؛:]{2,60}?)\s*\.\s*قال\s+[^.،؛:()]{2,40}?\s*[:،]?\s*' + _HV
                       + r'\s+[^.،؛:]{2,60}?(?=\s*[،.]|\s+عن\s|\s+قال)')
_IHALA_RE = re.compile(r'بهذا الاسناد|باسناده|بمثله|نحوه|بهذا الحديث|بمعناه')  # v49e13 F3b
_GAP_CAP = 100  # v49e13 F5: characters between consecutive mentions of one chain
E13_STATS = Counter()
_FOLD_P = {'ابو', 'ابي', 'ابا', 'ام', 'ابن', 'بن', 'عبد'}
D12_STATS = Counter()

def _same_name(a, b):
    """v49e12 D12: article-folded token-prefix match («ليث» = «الليث» = «الليث بن سعد»)."""
    ta = [re.sub(r'^ال', '', t) for t in a.split()]
    tb = [re.sub(r'^ال', '', t) for t in b.split()]
    n = min(len(ta), len(tb))
    return n > 0 and not (n == 1 and ta[0] in _FOLD_P) and ta[:n] == tb[:n]

_KUNYA_CASE = re.compile(r'^(?:ابي|ابا)(?=\s\S)')
def _bare(x):
    """v49e21 F: «أبا سلمة» is «أبو سلمة»; «شعبة - واللفظ له -» is «شعبة»; «خالد - يعني الطحان -» is «خالد الطحان»; «ابن شهاب» is al-Zuhri."""
    m = re.match(r'(.*?)\s*[-(]\s*(?:يعني|وهو|هو)\s+([^-()]+)', x)
    x = f'{m[1]} {m[2]}' if m else re.sub(r'\s*[-(].*$', '', x)
    x = re.sub(r'(?<=\S\s)ابن(?=\s)', 'بن', _KUNYA_CASE.sub('ابو', x.strip()))
    return 'الزهري' if x == 'ابن شهاب' else x
def _same_bare(a, b): return _same_name(_bare(a), _bare(b))

def _taken_up(l, c, same=_same_name):
    """v49e21 F: where the later chain l takes up the head c: where its last two men stand together («مالك، عن عبد الرحمن بن القاسم» of Medina,
    not the Egyptian pupil of Malik of the same name), else at the first man of that name."""
    ps = [p for p in range(len(l)) if same(l[p], c[-1])]
    return sorted(ps, key=lambda p: not (p and len(c) > 1 and same(l[p - 1], c[-2])))[:1]

def _join_hawala(segc, route=None):
    """v49e12 D12: a ح segment that is only an isnad head («حدثنا قتيبة. حدثنا ليث. ح») gave a chain
    whose last narrator never met the shared tail, so in the DAG he was a source (faithful = 1) and
    the short head path alone could carry the unit (Muslim units with a <=2-node chain among several:
    median fused 0.80 against 0.535 in v61). A head is a non-final segment that ends within 30
    characters of its last name. Each head, latest first, continues a later chain from its last
    narrator (article-folded prefix match; a match on that chain's own last narrator leaves it as
    it is), else, when it has at most 3 names, takes the names after a later «كلهم/كلاهما/جميعا عن».
    Otherwise it is kept as extracted (the >= 3-name rule then decides)."""
    out = [None] * len(segc)
    for i in range(len(segc) - 1, -1, -1):
        chs, head, tail = segc[i]
        if not head or i == len(segc) - 1:
            out[i] = chs
            continue
        later = [c for j in range(i + 1, len(segc)) for c in out[j]]
        tails = []  # v49e13 F3a: from the post-join chains, from the marker mention on
        for j in range(i + 1, len(segc)):
            T = segc[j][2]
            if not T:
                continue
            best = None
            for c in out[j]:
                for p in range(len(c)):
                    if c[p:p + len(T)] == T:
                        if best is None or len(c) - p > len(best):
                            best = c[p:]
                        break
            best = best or T
            if len(best) >= 2 or route is not None:  # v49e13 F3c: a one-name marker tail does not join (v49e19: in a route it does)
                tails.append(best)
            else:
                D12_STATS['marker_tail_one_name'] += 1
        new = []
        for c in chs:
            on, hit = next(((l, l[p + 1:]) for l in later for p in _taken_up(l, c)), (None, None))
            if hit is None and not (tails and len(c) <= 3):
                on, hit = next(((l, l[p + 1:]) for l in later for p in _taken_up(l, c, _same_bare)), (None, None))
            if hit is not None:
                new.append(c + hit); D12_STATS['joined_by_name' if hit else 'shares_terminal'] += 1
            elif tails and len(c) <= 3:
                new.append(c + tails[0]); D12_STATS['joined_by_marker'] += 1
            else:
                new.append(c); D12_STATS['head_unjoined'] += 1
                continue
            if route is not None and (tuple(on) in route if hit is not None else len(tails[0]) == 1):
                route.add(tuple(new[-1]))  # v49e19: ends on a one-name marker, so it may only be completed
        out[i] = new
    flat, seen = [], set()
    for chs in out:
        for c in chs:
            if tuple(c) not in seen:
                seen.add(tuple(c)); flat.append(c)
    return flat

# v49e20 E: «عن مالك بن أنس، فيما قرئ عليه، عن سمي»
_REMARK = re.compile(r'\s*،?\s*فيما\s+(?:قرئ|قري|قرا|قرات)\s+علي(?:ه|\s+مالك)?(?=\s*،?\s*(?:عن|' + _HV + r')\s)')
# v49e18 D (decision 130): «زيد، هو: ابن أسلم» and «زيد - هو ابن أسلم -» name one man, «زيد بن أسلم»
_THAT_V = r'(?:حدثنا|حدثني|اخبرنا|اخبرني|انبان[اي]|سمعت|عن)'
_THAT_WORD = r'(?!' + _THAT_V + r'\s)[^\s،.؛:()]+'  # one word of a name; never the next transmission word
_THAT_COMMA = re.compile(
    r'(?<![^\s،:؛.])(و?' + _THAT_V + r'\s+(?:' + _THAT_WORD + r'\s+){0,4}?' + _THAT_WORD + r')\s*،\s*(و?هو|يعني)\s*:?\s*'
    r'((?:ابن|بن|ابو|ابي|ابا|ال)[^،.؛:()–-]{1,45}?)[-–)،:\s]*(?=(?:ح\.?\s+)?(?:(?:قال|قالا|انه)[:\s،]*)?(?:و?' + _THAT_V + r')\s)')
# v49e21 E: words that open what is told, never a man. The chain ends before them.
_THING = re.compile(r'(?:رويا|جرح|بيعه|الكي|الورود|كلتيهما|اذناي|اذني|نبيذ|وضوء|المحرم|ونحن|تبوك|اول ما|الدابه|انها|الناس|القراءه|وقتها|ذلك|البتع|بيع|فيما|هذه|هذا|صيام|بمثله|الخضاب|شيب|شراب|التيمم'
                    r'|اخبارهم|الصلاه|شيء|العمره|الشرب|يساره|القلوص|صوم|ركوب|كلمتين|افتراش|الجراد|الدباء|القسامه|الطاعون|خلق|يتيم|اباك|اهل الجاهليه|رجلا?\s+(?:طلق|من\s+[^\s]+\s+سال))(?=[\s؟"]|$)')
def _thing(mentions, seg, en):
    for j in range(1, len(mentions)):
        if _THING.match(mentions[j]) or mentions[j] == 'رجلا' and re.match(r'\s*(?:وهو\s+)?(?:قرا|يقرا|يستغفر|يدعو|يلبي|ينشد)\s', seg[en[j]:en[j] + 20] if j < len(en) else ''):
            return j
_THAT_NAME = re.compile(r'^([^-()–]{2,40}?)\s*[-(–]\s*(?:و?هو|يعني)\s*:?\s*'
                        r'((?:ابن|بن|ابو|ابي|ابا)\s+[^-()–]{2,40}?|ال(?!ذي\s|تي\s)[^-()–]{2,40}?)\s*[-)–]*\s*$')
_NASAB_WORD = re.compile(r'(?:^|\s)(?:بن|ابن)\s')
_THAT_KIN = re.compile(r'^(?:ابي|ابيه|ابيها|ابوه|امه|جده|جدته|عمه|عمته|عمها|خاله|خالته|اخيه|اخوه|اخي|مولاه|رجل|امراه)$')
def _that_comma(m):
    """D1: join the explained name; other explanations keep a dashed form, which the extractor accepts."""
    if re.search('[-–]', m[1]):  # «عثمان - يعني ابن المغيره، وهو الاعشي -»: the first explanation is enough
        return f'{m[1]} - '
    rest = re.sub(r'^(?:ابن|بن)\s+', '', m[3])
    if rest != m[3] and not _NASAB_WORD.search(m[1]):
        return f'{m[1]} بن {rest}، '
    return f'{m[1]} - {m[2]} {m[3]} - '
def _that_name(name):
    """D2: «حماد - وهو ابن زيد -» -> «حماد بن زيد»; «سفيان (يعني الثوري)» -> «سفيان الثوري»."""
    m = _THAT_NAME.match(name)
    if not m or _THAT_KIN.match(m[1]):
        return name
    if m[1].startswith('ابن عم '):  # «ابن عم نبيكم - يعني ابن عباس -»: only the explanation is a name
        return m[2]
    rest = re.sub(r'^(?:ابن|بن)\s+', '', m[2])
    return f'{m[1]} بن {rest}' if rest != m[2] else f'{m[1]} {rest}'
# v49e18 E (review 137): the و of «وهو», or of a name such as «ابي وائل» or «ابن وهب», joins no second man.
# «ابي وحفص بن غياث» («my father and Hafs») does, so after «ابي» only the names that begin with و are kept whole.
_JOINT_AND = re.compile(r'(?<!\sابو)(?<!^ابو)(?<!\sابا)(?<!^ابا)(?<!\sابن)(?<!^ابن)(?<!\sبن)'
                        r'(?!(?:(?<=\sابي)|(?<=^ابي)) (?:وائل|واقد|وهب|وجزه|وداعه|وقاص|وكيع|واصل|وردان)(?:\s|$)) و(?!ه[وي]\s)')
# v49e20 A (decision 135): «شبابة», «خباب», «لبابة» hold the letters «باب», «النبيل» holds «النبي»; «زر» and «ذر» have two
# letters. The words are now compared whole, and a mention of two letters is dropped only when it is a particle.
_FROM_BOOK = re.compile(r'\s+(?:من|في)\s+كتابه?\s*:?$')
_NOT_NAME_WORD = re.compile(r'^ابا القاسم[\s\-]*$|^ليله(?=\s|$)|(?:^|\s)طائفه(?=\s|$)|(?:^|\s)(?:[وفبل]?(?:رسول|النبي|باب|كتاب)|نبي الله|صلي الله عليه وسلم)(?=\s|$)')
_PARTICLE = {'من', 'عن', 'ما', 'ان', 'لا', 'لم', 'قد', 'هو', 'هي', 'في', 'ثم', 'كم', 'او', 'اي', 'يا', 'به', 'له', 'لو', 'اذ', 'بن', 'ام', 'بل', 'هل', 'نا', 'ح', 'كل', 'ذا', 'ذي'}
# v49e20 J: «حدثنا يحيى وقتيبة (قال يحيى: أخبرنا. وقال الآخران: حدثنا أبو عوانة) عن قتادة», «… وقال الآخرون: حدثنا) معاذ بن هشام»: the
# bracket only tells who said «حدثنا» and who «أخبرنا»; the last verb stands for all
# v49e20 M: remarks after a man, between him and his shaykh. The chain ended there once he was read, and lost the men behind the remark.
_ASKS = r'(?<=\s)(?P<v>سمعت|سمع|سمعنا)\s+[^\s:،.؛]+(?:\s+[^\s:،.؛]+){0,5}?\s+(?:وهو\s+)?يسال\s+(?!عن\s|رسول|النبي|نبي|الناس|اهل|ان\s)'
_ASIDES = [(re.compile(a), b) for a, b in (
    (r'(?<=\s)(اخبره|حدثه)\s+(?=\1\s)', ''),  # printed twice
    (r'(?<=قرات علي عبد الرحمن)(\s+بن مهدي)?\s*:\s*(?=مالك)', r'\1، عن '),  # «قرأت على عبد الرحمن: مالك» is Ibn Mahdi from Malik, not one man
    (r'(?<=مالك)\.\s*قال(?:\s+ابي)?\s*:\s*وحدثناه?\s', ' ح وحدثنا '),
    (r'(?<=\sو)(?:حتثنا|حذثنا|حاثنا)(?=\s)', 'حدثنا'),  # misprints
    (r'(?<=سمعت) - يعني -(?=\s)', ''),
    (r'(?<=\sو)حدثنا ببعضه في مكان اخر\s*:\s*قال\s*:\s*(?=حدثنا\s)', ''),
    (r'(?<=قال:\s)وقال(?=\s+[^:،.]{2,40}:\s*' + _HV + r'\s)', 'قال'),
    (r'(?<=\sابي):\s*(?=قال\s+[^:،.]{2,40}:\s*' + _HV + r'\s)', '، قال: '),
    (r'(?<=[^\s،])\s+(?=وابو الزبير يسمع)', '، '),
    (r'سمعت هذا الحديث من(?=\s(?!ابي\s))', 'سمعت'),
    # «ابن وهب، حدثني مالك، وأخبرني يونس، عن ابن شهاب»: Ibn Wahb had it from both; Yunus's route is the one that goes on
    (r'(?<=ابن وهب)(?P<g>[،.]\s+(?:قال:?\s*)?)' + _HV + r'\s+مالك\s*،\s*واخبرني\s+(?=يونس\s*،)', r'\g<g>اخبرني '),
    # «سمعت ثابتا يسأل أنس بن مالك», «سمع رجلا من أهل الشام وهو يسأل ابن عمر عن …»: the man asked is the source, not the man who asks
    (_ASKS + r'(?P<y>[^:،.؛"]{3,45}?)\s*،?\s+عن\s[^:،.؛؟]{2,60}?(?=[:،.؛؟])؟?', r'\g<v> \g<y>، '),
    (_ASKS + r'(?P<y>[^:،.؛"]{3,45}?)\s*(?=[:،.؛]|\s(?:قال|يقول)[\s:،])', r'\g<v> \g<y> '),
    (r'(?<=[^\s،:؛.])\s*:\s*(?:ما|هل)\s+سمعت\s+في\s[^؟:.]{3,40}؟\s*ف?قال\s*[:،]\s*(?=(?:' + _HV + r'|سمعت)\s)', '، '),
    (r'(?<=[^\s،:؛.])\s*:\s*كيف\s+(?=سمعت\s)', '، '),
    # «حدثنا بهز، وحدثنا عفان، قالا: حدثنا همام»: two teachers of the collector, not a chain
    (r'(?P<v>' + _HV + r')\s+(?P<a>[^،.:؛()-]{2,40}?)\s*،\s*و\s?' + _HV + r'\s+(?P<b>[^،.:؛()-]{2,40}?)\s*(?=،\s*قالا[\s:])', r'\g<v> \g<a> و\g<b>'),
    (r'(?<=\sابو معن)\s+(?=قال)', '، '),
    (r'،\s*ولقد\s+(?=' + _HV + r'\s)', '، '),
    (r'عن ابيه يرد الي مكحول، الي(?=\s)', 'عن ابيه، عن مكحول، عن'),
    (r'(?<=\sان\s)(?P<x>(?:[^\s:،.]+\s){1,4}?)كتب الي(?:ه|هم|هما)\s*:\s*(?=ان\s(?:[^\s:،.]+\s){1,8}?(?:اخبره|حدثه)[\s،:])', r'\g<x>اخبره، '),
    (r'،\s*وكان من اصحاب [^،.:]{3,30}،\s*(?=ان\s)|،\s*و?كان\s+(?:يسكن|ينزل)\s[^،.:]{2,40}،\s*(?=(?:قال:?\s+)?(?:' + _HV + r'|عن)\s)', '، '),
    (r'(?<=عائشه)\s*[-،]\s*وذكر لها(?=\s+ان\s)', '. وذكر لها'),  # what she was told, not whom she heard
    (r'\s-\s?وكانت في حجر عائشه زوج النبي صلي الله عليه وسلم\s*-?\s*(?=عن\s)|،\s*وكانت في حجر عائشه، زوج النبي صلي الله عليه وسلم\s*،\s*(?=عن\s)', '، '),
    # one man told by two pupils: «محمد بن فضيل (قال أبو بكر: عن أبي سنان. وقال ابن المثنى: عن ضرار بن مرة) عن محارب» is read with the first
    (r'\(\s*قال:?\s+[^():]{2,45}:\s*(?P<v>عن|' + _HV + r')\s+(?P<n>[^().:]{2,90}?)\s*[.،]\s*وقال\s+[^():]{2,45}:\s*(?:عن|' + _HV + r')\s+(?:[^()]|\([^()]{1,40}\)){2,160}\)\s*(?=(?:عن|' + _HV + r')\s)', r' \g<v> \g<n> '),
    (r'\[\[|\]\]', ' '),  # the editor's additions, «[[عن أبي أيوب الأنصاري]]»
    (r'\s-\s?[^\-"“]{0,90}?ثم اتفق(?:ا|وا)\s?-\s*(?=عن\s)', '، '),  # «ثنا مسدد وموسى … - ثم اتفقا - عن أبيه»
    (r'\s-\s?(?:وكان(?:ت)?\s|دخل حديث)[^\-"“]{3,60}-\s*(?=عن\s)', '، '),  # «- وكان يتيما في حجر عروة بن الزبير - عن عروة»
    (r'،\s*(?:ذكر\s+(?=عن\s)|ذكر\s+(?=ان\s+[^\s،.:]+(?:\s[^\s،.:]+){0,5}\s+(?:اخبره|حدثه)\s))', '، '),  # «سمعت عون بن أبي جحيفة، ذكر عن أبيه»
    (r'،\s*مما حدثه\s+(?=[^\s،]+ [^،.]{2,40}،)', '، عن '), (r'،\s*مما ذكر\s+(?=انه سمع\s)', '، '),  # «حدثني أبو الزناد، مما حدثه عبد الرحمن الأعرج، مما ذكر أنه سمع أبا هريرة»
    (r'،\s*في مرضه الذي (?:مات|قبض) فيه[^:"“]{0,40}?(?=قال[:\s]+سمعت\s)', '، '),
    (r'،\s*(?:في (?:مسجد|مجلس|حلقه)\s+[^\s،.:]+(?:\s[^\s،.:]+){0,3}|مؤذنا كان يؤذن لهم)\s*[،:]?\s*(?=عن\s|(?:قال[:\s]+)?(?:حدثني|سمعت)\s)', '، '),
    (r'(?<=\sانهما)،\s*(?=سمعا\s)', ' '), (r'(?<=\s)سمعت?\s+(?=خطبه\s)', 'شهد '))]
# «قالا: سمعنا قيسا يقول» is «سمعت قيسا»; «سمع عمرو جابرا يقول» (Sufyan's way of speaking of his shaykhs) is «عن عمرو، سمع جابرا»
_ASIDE_SAID = re.compile(r'(?P<b>[^\s،.؛:()-]+)?(?P<g>\s*)-\s?و?قال:?\s+[^-:،.]{2,40}:\s*(?:قال:\s*)?(?P<w>عن|' + _HV + r'|سمعت|وقال لي)?(?:\s*(?P<n>[^-:،.]{2,60}?))?(?:\s+يقول|\s+تقول)?\s*-\s*،?\s*(?=(?P<a>(?:قال:?\s+(?=سمعت\s|' + _HV + r'\s))?[^\s:،]+))')
def _aside_said(m, body):
    """v49e21 D: «عن قتادة - وقال أبو نعيم: عن قتادة - عن أنس»: another pupil's wording of the same link put one man in twice. It is left out when
    a transmission word follows, or when the verb before it still waits for its name («حدثني - وقال مرة: حدثنا - سليمان»)."""
    on = re.fullmatch('(?:عن|(?:قال:?\\s+)?(?:' + _HV + '|سمعت|سمع))', m['a'])
    if re.match('(?:ابيه|جده|امه)(?:\\s|$)', m['n'] or ''): return m[0]  # one more man, not another wording
    if not m['w'] and (not on or len((m['n'] or '').split()) > 4): return m[0]
    waits = m['b'] and re.fullmatch('(?:عن|' + _HV + '|سمعت)', m['b'])
    if not on and not waits: return m[0]
    if on and not m['n'] and waits: return m[0]
    return (m['b'] or '') + ('،§ ' if on else ' ')
_SAME_AGAIN = re.compile(r'((?:^|\s)عن\s+[^،.:؛§]+?)\s*،§\1(?=[\s،.:؛]|$)')  # «عن عبد الله - وقال إسرائيل: … - عن عبد الله» is one man (review 154)
_WE_HEARD = re.compile(r'(?<=[\s:،])سمعنا\s+(?!رسول|النبي|نبي|من\s|ان\s)(?=[^\s،.:؛]+(?:\s[^\s،.:؛]+){0,6}\s*،?\s*(?:يقول|يحدث|يذكر|قال)[\s:،])')
_THEY_SAY = re.compile(r'\s*،?\s*يقولان:?\s+(?=سمعت\s)')
_HE_HEARD = re.compile(r'(?<![^\s:،.])سمع\s+(?P<x>عمرو|الزهري|ابن المنكدر|ابو الزبير)\s+(?!(?:بن|ابن\s+دينار|من|ان|عن|وهو|هو|يقول|يحدث|هذا|بهذا|قال|و\S+)[\s:،])(?=[^\s،.:؛])')
_WORDING = re.compile(r'\(\s*(?:قال\s+[^():]{2,45}:\s*' + _HV + r'[\s.،]*)(?:و?قال\s+[^():]{2,45}:\s*' + _HV + r'[\s.،]*)*و?قال\s+[^():]{2,45}?:?\s*(?P<v>' + _HV + r')(?P<n>[^():]{0,70})\)')
def _same_man(a, b):
    f = lambda n: re.sub(r'^اب[ياو] ', 'ابو ', re.sub(r'\s*[(\-].*$', '', n).strip())
    return f(a) == f(b)
def _is_name(name):
    return len(name) >= 2 and name not in _PARTICLE and not _NOT_NAME_WORD.search(name)
def extract_all_chains(body, route=None, joint=True, by_form=True):
    """route (v49e19): an empty set, given for an attached record of Muslim, whose chains may still be completed. Two names
    are enough, and the heads of «… كلهم عن الأعمش، بهذا الإسناد» take the one shared name; those chains are put in the set."""
    by_form = by_form and BY_FORM
    body = norm(body)
    body = _DOTS.sub(' ', body)  # v49e12 D11: page-gap dots inside a name (Musnad text)
    body = _HAWALA_AND.sub(' ح وحدثنا ', _HAWALA_PAREN.sub(' ح ', body))  # v49e12 D11: «(ح)» is the hawala mark
    body = _REMARK.sub(' ', body)  # v49e20 E
    for _p, _q in _ASIDES:  # v49e20 M
        body = _p.sub(_q, body)
    body = _HE_HEARD.sub(r'عن \g<x>، سمع ', _THEY_SAY.sub('، ', _WE_HEARD.sub('سمعت ', body)))  # v49e20 L
    body = _SAME_AGAIN.sub(r'\1', _ASIDE_SAID.sub(lambda m: _aside_said(m, body), body)).replace('،§', '،')  # v49e21 D
    if by_form:
        body = _WORDING.sub(r' \g<v>\g<n> ', body)  # v49e20 J
    body = _THAT_COMMA.sub(_that_comma, body)  # v49e18 D1
    _b0, body = body, _comma_and(body) if joint else body  # v49e20 C
    joint = joint and _b0 != body
    body = _par_shaykh(body)  # v49e12 D11: «… شعبة. وحجاج، أخبرني شعبة» is a hawala
    body = _second_path(body)  # v49e21 B
    body = re.sub(r'(?<=\sان\s)(?:امها|امه)\s*[-،]\s*(?=ام\s)', '', body)  # v49e21 A: «أن أمها - أم سلمة - أخبرتها» is one woman, by her name
    body, _nq = _ALL_QALA.subn(lambda m: m.group('keep'), body)  # v49e13 F2a
    E13_STATS['all_qala_cut'] += _nq
    # v49e13 F2b: «ح.» and «ح قال وحدثنا» split too
    segs = re.split(r'\sح\.?\s+(?=(?:و?قال[:\s]*)?و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبان[اي]|حثنا|قرات علي|قرئ علي))', body)
    chains, seen = [], set()
    _segc = []  # v49e12 D12: per segment (chains, is_head, marker tail)
    for seg in segs:
        mentions = []
        _st, _end = [], 0
        _en = []  # v49e13 F3b: mention ends
        _c0 = len(chains)
        seg = seg[:1200]
        _pos = _form = 0  # _form: the last man was read by form
        while _pos is not None:
            _from, _pos = _pos, None
            for m in itertools.chain(CHAIN_RE.finditer(seg, _from), (None,)):  # None: nothing more was found
                h = by_form and (mentions or not _from) and _hole(seg, max(_end, _from), m.start() if m else len(seg), not mentions)  # after a remark: from its end
                if h:  # v49e20 H
                    if mentions and h[0] == mentions[-1]:  # «حدثنا مالك، وإسحاق - يعني ابن عيسى -، أخبرني مالك»: one man
                        _end = _en[-1] = h[2]
                    else:
                        mentions.append(h[0]); _st.append(h[1]); _end = h[2]; _en.append(_end); _form = len(mentions)
                    E13_STATS['by form'] += 1
                    _pos = h[3]
                    break
                if m is None:
                    break
                name = (m.group('n1') or m.group('n2') or m.group('n3') or '').strip(' ،')
                name = re.sub(r'\s+', ' ', name)
                if mentions and m.start() - _end > _GAP_CAP:  # v49e13 F5: no hop across skipped text
                    E13_STATS['gap_cap_break'] += 1
                    break
                name = _FROM_BOOK.sub('', name)
                if _form and _form == len(mentions) and _same_man(name, mentions[-1]):  # «شعبة، وحجاج، عن شعبة»: one man, read by form first
                    _end = _en[-1] = m.end()
                elif _is_name(name):  # v49e20 (e13 F5 looked for the letters «باب», «كتاب», «النبي» inside a word)
                    mentions.append(name)
                    _st.append(m.start()); _end = m.end(); _en.append(m.end())
                elif by_form and mentions:  # v49e20 H: «عن أم سلمة زوج النبي ﷺ» was one name with «النبي» in it
                    h = _hole(seg, max(_end, _from), m.end(), False)
                    if h and h[0] != mentions[-1]:
                        mentions.append(h[0]); _st.append(h[1]); _end = h[2]; _en.append(_end); _form = len(mentions)
                        E13_STATS['by form'] += 1
                        _pos = h[3]
                        break
                x = mentions and _st[-1] == m.start() and _said_match(seg, m)
                if x:  # v49e20 F
                    mentions[-1] = _trim_terminal(mentions[-1]) if m.group('t1') or m.group('t2') else mentions[-1]
                    mentions.append(_said_name(x)); _st.append(x.start('n4')); _end = x.end(); _en.append(_end)
                    E13_STATS['said'] += 1
                    _pos = x.end() if x['c4'] is not None and not x['v4'].startswith('سئل') else None  # «سئل عن الضب»
                    break
                if (m.group('t1') is not None or m.group('t2') is not None
                        or (m.group('n3') is not None and m.group('c3') is None)):  # v49e12 D11: chain end
                    if len(mentions) >= 2:
                        break
                    mentions = []  # a lone first mention before a chain end is not a chain start
                    _st = []
                    _en = []
                    continue
                if _prophet_next(seg, m):  # v49e12 D11 (e11: any «رسول الله» within 30 characters)
                    h = by_form and mentions and _hole(seg, max(_end, _from), len(seg), False)  # v49e20 H: «عن أم سلمة زوج النبي»
                    if h and h[0] != mentions[-1]:
                        mentions[-1] = _trim_terminal(mentions[-1])
                        mentions.append(h[0]); _st.append(h[1]); _end = h[2]; _en.append(_end); _form = len(mentions)
                        E13_STATS['by form'] += 1
                        _pos = h[3]
                    break
                if len(mentions) >= 12:
                    break
        _k = _thing(mentions, seg, _en)
        if _k:
            mentions, _st, _en = mentions[:_k], _st[:_k], _en[:_k]; _end = _en[-1]
        if len(mentions) >= 2:
            mentions[-1] = _trim_terminal(mentions[-1])  # v49e12 D8
            key = tuple(mentions)
            if key not in seen:
                seen.add(key)
                chains.append(mentions)
            # Rank 5: conjunction expansion — a joint mention
            # («حدثنا مسدد وأحمد بن حنبل قالا») is two parallel chains
            # sharing the tail. Expand at most one conjunction per
            # segment; the و must not sit inside a nasab (no بن on
            # side 1) and side 2 must carry a patronymic.
            for j, mtxt in enumerate(mentions):
                base = re.sub(r'\s+(?:قالا|قال)\s*:?$', '', mtxt)
                if not _JOINT_AND.search(base): continue  # v49e18 E
                s1, s2 = _JOINT_AND.split(base, maxsplit=1)
                s1, s2 = s1.strip(), s2.strip()
                if (len(s1) >= 3 and len(s2) >= 4 and 'بن' not in s1
                        and ('بن' in s2 or 'ابن' in s2)
                        and not any(w in base for w in ('رسول', 'النبي'))):
                    for side in (s1, s2):
                        alt = mentions[:j] + [side] + mentions[j + 1:]
                        k2 = tuple(alt)
                        if k2 not in seen:
                            seen.add(k2); chains.append(alt)
                    break
        # v49e13 F3b: a marker counts only inside the isnad span: after the first mention, before the
        # last one's end, within 80 characters of the mention before it, and never after an ihala
        _mk = None
        if mentions and len(_st) == len(mentions) == len(_en):
            for _m in _ALL_RE.finditer(seg, 0, _end + 1):
                if _m.start() < _st[0]:
                    continue
                _prev = max((e for s_, e in zip(_st, _en) if s_ < _m.start()), default=None)
                if _prev is None or _m.start() - _prev > 80 or _IHALA_RE.search(seg, 0, _m.start()):
                    E13_STATS['marker_rejected'] += 1
                    break
                _mk = _m
                # v49e19: in «زهير وإسحاق كلاهما عن شبابة. … جميعا عن قتادة» the first marker joins Muslim's own two
                # shaykhs; the heads share the next one, when there is one
                if route is None or sum(s_ < _m.start() for s_ in _st) >= 2:
                    break
        _tail = [x for x, s in zip(mentions, _st) if _mk and s > _mk.start()] if _mk else []
        _segc.append((chains[_c0:], len(mentions) >= 2 and len(seg) - _end <= 30, _tail))
    if len(_segc) > 1:
        chains = _join_hawala(_segc, route)
    _n = len(chains)
    chains = [c for c in chains if len(c) >= (3 if route is None else 2)]  # v49e12 D12: no complete Six-Book isnad has < 3 names
    D12_STATS['dropped_short'] += _n - len(chains)
    if not chains and joint and route is None:  # v49e20 C: when joining the pair leaves no chain at all, the text is read as printed
        return extract_all_chains(_b0, route, False)
    if not chains and by_form and route is None:  # v49e20 H: the same for a man read by form
        return extract_all_chains(_b0, route, False, False)
    return chains

rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
# v49e12 D3: remember pointer tombstones («X، اسمه Y») before their headers are blanked
_PTR_ALIAS = {_i: (_r.get('header') or '', _r['merged_into']) for _i, _r in enumerate(rows)
              if _i < 9831 and _r.get('merged_into') is not None  # v49e13 F6: backbone pointers only
              and 'اسمه' in devoc(_r.get('header') or '')}
_D3_SIGLA = {'خت', 'ع', 'خ', 'م', 'د', 'ت', 'س', 'ق', 'عس', 'بخ', 'مد', 'خد', 'فق', 'عخ', 'ل', 'ر', 'ص', 'كن', 'سي',
             'قد', 'تم', 'رم', '٤'}
def _strip_sigla(a):
    """v49e13 F6: leading sigla («رم د س ق: …») are not part of the alias."""
    t = a.split()
    while t and (t[0].strip(':：') in _D3_SIGLA or t[0] in (':', '：')):
        last = t[0].endswith((':', '：'))
        t = t[1:]
        if last:
            break
    return ' '.join(t)
for _r in rows:
    if _r.get('merged_into') is not None:
        _r['header'] = '—'  # alias shell (6777 -> 3537): never a bind target
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'\.\s*عن\s*:|يروي عن|روي عن|روى عن|روت عن', h)[0]  # stub headers embed (v49e15 A2: «روت عن»;
    # review 126 F3: the stub form «<name>. عن: <teacher>»)
    # 'narrates from: <names>' — those names are not the entry's own
    return re.split(r'[،(]', h)[0].strip()
def header_full(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'\.\s*عن\s*:|يروي عن|روي عن|روى عن|روت عن', h)[0]  # v49e15 A2; review 126 F3
    return re.sub(r'\s*،\s*', ' ، ', h)  # v49e12 D10: «الزهري، أبو بكر» -> «الزهري ، أبو بكر»
cores = [header_core(r.get('header') or '') for r in rows]
fulls = [header_full(r.get('header') or '') for r in rows]
STOP_D3 = {'بن', 'ابن', 'ابو', 'ابي', 'ام', 'ال'}
tok2ent = defaultdict(set)
core_toks = []
full_toks = []
for i, c in enumerate(cores):
    ct = {t.strip('.,؛:') for t in c.split() if t.strip('.,؛:')}
    core_toks.append(ct)
    ft = {t.strip('.,؛:،') for t in fulls[i].split() if t.strip('.,؛:،')}  # v49e12 D10
    full_toks.append(ft)
    for t in ft:
        tok2ent[t].add(i)
_SIGLA_TOK = {'د', 'س', 'ق', 'ت', 'م', 'ع', 'خ', 'بخ', '٤', 'سي', 'خت', 'تمييز', 'مد', 'عس', 'فق', 'قد', 'عخ',
              'تم', 'ص', 'دس', 'ر', 'ل', 'صد', 'كن', 'خد', 'مق', 'دق', 'ي', 'دت', 'كد', 'دسي', 'ف', 'رم', 'رد',
              'مدت', 'ز', 'سن', 'دفق', 'قدس', 'مدس', 'دعس', 'خدق', 'رق', 'مكرر', 'زم', 'صدق', 'دكن', 'دسن', 'رمق',
              'خدص', 'رس', 'مدق', 'سى', 'دسى'}
def _name_part(h):
    """v49e15: the header without its entry number and sigla («٧٤٠٩ - ع: أبو سلمة …» -> «أبو سلمة …»).
    The sigla prefix is cut only when every token before the colon is a sigla (data vocabulary), so an
    unnumbered «أم سلمة زوج النبي ﷺ. روى عنها: …» keeps its name."""
    h = re.sub(r'^[\s\d\u0660-\u0669]+-\s*', '', (h or '').strip())
    m = re.match(r'^([^:]{1,40}):\s*-?\s*', h)
    if m and all(t.strip('()[]،.,-') in _SIGLA_TOK for t in m.group(1).split()):
        h = h[m.end():]
    return h
# v49e15 (decision 126) A: women's rows, for the kunya gender rule in _bind_dp
_FEM_SELF = re.compile(r'(?:^|[\s.،])(?:روت عن|روي عنها|روت عنها|لها صحبه|لها رؤيه)(?:\s|[:.،(]|$)')
def _female(h):
    h = norm(_name_part(h))
    w = h.split()
    if w[:1] == ['ام'] or (len(w) >= 2 and w[1] == 'بنت'):
        return True
    if (len(w) >= 2 and w[1] in ('بن', 'ابن')) or w[:1] in (['ابو'], ['ابي']):
        return False                                   # a man's nasab or kunya opens the name
    return bool(_FEM_SELF.search(h[:300]))
FEMALE = [_female(r.get('header') or '') for r in rows]
# v49e15 (decision 126) C: list fragments and kunya pointer rows are not entries of their own
_FRAG_RE = re.compile(r'^(?:(?:أبي|أبا) (?!بن )|[^.]{3,60}?،\s*وغيره\s*\.|[^.:]{3,60}?\([^)]{1,25}\)\s*\.\s*•'
                      r'|(?:يقول|وقال|قال|وروى|روى له|توفي|مات|سنة)[\s:])')   # prose continuing the row before
ALIAS = {}   # fragment / pointer row -> the row of the man it names (filled once the binder is defined)
_PTR_RE = re.compile(r'^(?:أبو|أم) .{0,120}?مشهور (?:باسمه وكنيته|بكنيته واسمه)')
def _raw_name(h):
    return re.sub(r'[\u064b-\u0652\u0670]', '', _name_part(h or ''))
FRAGMENT = {i for i, r in enumerate(rows)
            if _FRAG_RE.search(_raw_name(r.get('header'))) or _PTR_RE.search(_raw_name(r.get('header')))
            or _raw_name(r.get('header')).startswith('فصل ')}   # v49e15 H: a «فصل» heading is no entry
def _alias_name(h):
    """The man a fragment / pointer row names, for carrying its graph edges to his own row:
    «أبي سعيد الخدري (ر م ٤) ، وغيره …» -> «أبو سعيد الخدري»; «أبو موسى محمد بن المثنى العنزي …،
    مشهور باسمه وكنيته» -> «محمد بن المثنى العنزي …»; «…، اسمه سعد بن مالك، …» -> «سعد بن مالك»."""
    t = _raw_name(h)
    m = re.search(r'(?:^|[\s،])اسمه:?\s+([^،.(]{3,60})', t[:160])   # not «مشهور باسمه»
    if _PTR_RE.search(t) and m:
        return m.group(1).strip()
    if _PTR_RE.search(t):
        w = re.split(r'[،.(]', t)[0].split()
        w = re.split(r'\s*مشهور ', ' '.join(w))[0].split()
        return ' '.join(w[2:]) if len(w) > 3 and ('بن' in w[2:] or len(w) > 4) else ' '.join(w)
    nm = re.split(r'[،.(:]', t)[0].strip()
    nm = re.sub(r'^(?:أبي|أبا) ', 'أبو ', nm)
    return '' if nm.startswith('جماعة') or len(nm.split()) < 2 else nm
# v49e12 D3: a pointer tombstone's own name (the part before «اسمه», after any «•» list
# marker, sigla stripped, cut at the first «،» or at «صاحب / له») is an alias of its live
# target. It is appended to the target's FULL header only when it adds tokens the target's
# stored header lacks, so the kunya reaches candidate lookup, the own-kunya term and the
# full-header subset term. The core header (head alignment) is untouched.
D3_ALIASED = {}
for _p, (_h, _t) in sorted(_PTR_ALIAS.items()):
    _seen = set()
    while rows[_t].get('merged_into') is not None and _t not in _seen:
        _seen.add(_t); _t = rows[_t]['merged_into']
    _a = norm(_h).split('اسمه')[0].split('•')[-1]
    _a = _strip_sigla(CD.sub('', NUM.sub('', _a.strip())).strip())  # v49e13 F6
    _a = re.split(r'[،(]|\sصاحب\s|\sله\s', ' ' + _a + ' ')[0].strip(' .،')
    _at = {t.strip('.,؛:') for t in _a.split() if t.strip('.,؛:')}
    if len(_at) < 2 or not (_at - STOP_D3) - full_toks[_t]:
        continue
    fulls[_t] = fulls[_t] + ' ، ' + _a
    full_toks[_t] |= _at
    for _tok in _at:
        tok2ent[_tok].add(_t)
    D3_ALIASED[_p] = (_t, _a)
graph = {}
for l in open('graph_v49g2.jsonl', encoding='utf-8'):
    g = json.loads(l)
    graph[g['row']] = g
teachers_of = {i: set(g.get('teachers', [])) for i, g in graph.items()}
students_of = defaultdict(set)
for i, ts in teachers_of.items():
    for t in ts:
        students_of[t].add(i)
def net_degree(i):
    return len(teachers_of.get(i, ())) + len(students_of.get(i, ()))
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def med_death(r):
    d = [c['value'] if isinstance(c, dict) else c for c in r.get('death_candidates', []) if (isinstance(c, dict) and isinstance(c.get('value'), int)) or isinstance(c, int)]
    return sorted(d)[len(d) // 2] if d else None
tadlis = {}
import os
if os.path.exists('tadlis_tiers_e4_flat.json'):
    raw = json.load(open('tadlis_tiers_e4_flat.json', encoding='utf-8'))
    if isinstance(raw, dict):
        tadlis = {int(k): v for k, v in raw.items()}
STOP = {'بن', 'ابن', 'ابو', 'ابي', 'ام', 'ال'}

# Item A (Phase 4): flagged capture-risk synthesis rows (itemA_stub_audit)
import os as _os
FLAGGED_STUBS = set()
if _os.path.exists('itemA_stub_audit.json'):
    FLAGGED_STUBS = {int(k) for k in json.load(open('itemA_stub_audit.json', encoding='utf-8'))}
# anonymous terminal mentions: never bind (whole-phrase links stay unbound)
ANON_TERMINAL = {'رجل', 'امراه', 'نسوه', 'مصدق', 'اعرابي', 'يهوديه', 'وليدة', 'ولیده'}



# ---------- Rank 5: deterministic kin-reference resolution ----------
# Gemini round-88 rule: a bare relational mention («أبي/أبيه/جده») at
# position k>=1, with position k-1 bound to u, resolves to u's father:
# primary = unique graph teacher of u whose ism matches u's patronymic
# (and whose own father matches u's grandfather, when present);
# secondary = unique corpus-wide exact 2-generation match with era gap
# 15-60 years and a shared nisba token. Otherwise abstain (None).
KIN_FATHER = {'ابي', 'ابيه', 'اباه'}
# v49e15 H: other bare relational references (uncle, aunt, brother, sister, mother, son, daughter, spouse)
# never token-bind either; no resolver reads them, so they stay unbound. «أبيها» is here, not in
# KIN_FATHER (review 127 finding 1): _patronymic skips «بنت», so the father resolver would give a
# woman's grandfather (8434 Fāṭima bint al-Ḥusayn -> ʿAlī 3954)
KIN_OTHER = {'عمه', 'عمي', 'عمها', 'عمته', 'عمتي', 'عمتها', 'خاله', 'خالي', 'خالها', 'خالته', 'خالتي', 'خالتها',
             'اخيه', 'اخي', 'اخيها', 'اخته', 'اختي', 'اختها', 'امه', 'امي', 'امها', 'ابنه', 'ابنها', 'ابنته',
             'ابنتها', 'زوجها', 'زوجته', 'امراته', 'ابيها'}
def _other_kin(name):
    t = norm(name).strip(' ،.').split()
    return (len(t) == 1 or (len(t) == 2 and t[1] in ('قال', 'يقول', 'حدثنا', 'اخبرنا'))) and t[0] in KIN_OTHER
KIN_GRAND = {'جدي', 'جده', 'جدته', 'جدها'}
KIN_ALL = KIN_FATHER | KIN_GRAND
def _pure_kin(name):
    """The kin token iff the mention is EXACTLY a bare relational
    reference (optionally trailed by a speech verb spill). A 2-token
    mention like «ابي هريره» is a kunya, NOT a kin reference."""
    t = norm(name).strip(' ،.').split()
    if len(t) == 1 and t[0] in KIN_ALL: return t[0]
    if len(t) == 2 and t[0] in KIN_ALL and t[1] in ('قال', 'يقول', 'حدثنا', 'اخبرنا'): return t[0]
    return None
_SIGLA = {'خت', 'ع', 'خ', 'م', 'د', 'ت', 'س', 'ق', 'تمييز', 'عس', 'بخ', 'مد', 'خد', 'فق', 'عخ', 'ل', 'ر', 'ص', 'كن', 'سي', 'قد', 'تم', 'رم', '٤'}
def _ism_of(uid):
    t = cores[uid].split()
    while t and (t[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in t[0])
                 or t[0].isdigit() or t[0].endswith(':') or len(t[0]) == 1):
        t = t[1:]
    if not t: return ''
    if t[0] in ('عبد', 'عبيد') and len(t) >= 2: return t[0] + ' ' + t[1]
    if t[0] in ('ابو', 'ابي', 'ام') and len(t) >= 2: return 'ابو ' + t[1]  # kunya case-normalized
    return t[0]
def _patronymic(uid, level=1):
    t = cores[uid].split()
    idx = [i for i, x in enumerate(t) if x in ('بن', 'ابن')]
    if len(idx) < level: return ''
    i = idx[level - 1] + 1
    if i >= len(t): return ''
    if t[i] in ('عبد', 'عبيد') and i + 1 < len(t): return t[i] + ' ' + t[i + 1].strip('.,؛:')
    if t[i] in ('ابو', 'ابي', 'ام') and i + 1 < len(t): return 'ابو ' + t[i + 1].strip('.,؛:')  # kunya case-normalized
    return t[i].strip('.,؛:')
def _nisba_tokens(uid):
    t = cores[uid].split()
    idx = [i for i, x in enumerate(t) if x in ('بن', 'ابن')]
    start = (idx[-1] + 2) if idx else 1
    return {x for x in t[start:] if len(x) >= 4}
def _backbone_swap(v):
    # Item A: a synthesis duplicate of a backbone row resolves to the
    # backbone representative (same ism + first two patronymics).
    if v < 9831: return v
    key = (_ism_of(v), _patronymic(v, 1), _patronymic(v, 2))
    bb = [x for x in range(9831)
          if (_ism_of(x), _patronymic(x, 1), _patronymic(x, 2)) == key]
    return bb[0] if len(bb) == 1 else v

def _kunyas(v):
    t = fulls[v].split()
    return {'ابو ' + t[k + 1].strip('.,؛:') for k in range(len(t) - 1)
            if t[k] in ('ابو', 'ابي', 'ام') and (k == 0 or t[k - 1] not in ('بن', 'ابن'))}
def _nasab_key(u):
    return [_ism_of(u)] + [p for p in (_patronymic(u, k) for k in (1, 2, 3, 4)) if p]
_BB_KEY = defaultdict(list)
for _u in range(min(9831, len(rows))):
    if rows[_u].get('merged_into') is None:
        _n = _nasab_key(_u)
        if len(_n) >= 2 and _n[0]:
            _BB_KEY[(_n[0], _n[1])].append(_u)
_TWINS_OF = defaultdict(list)   # D9: backbone row -> synthesis rows of the same man
def _name_toks(u):
    return {w for p in _nasab_key(u) for w in p.split()}
def _twin_ok(u, v):
    """v49e13 F1 (review 122s2-123): dated within 15 years of each other; the backbone key has >= 3
    names, or is a kunya patronymic sharing a non-name token with the synthesis header."""
    du, dv = med_death(rows[u]), med_death(rows[v])
    if du is not None and dv is not None and abs(du - dv) > 15:
        return False
    nu = _nasab_key(u)
    if len(nu) >= 3:
        return True
    if len(nu) < 2 or not nu[1].startswith('ابو '):
        return False
    shared = {t for t in (full_toks[u] & full_toks[v]) - _name_toks(u) - _name_toks(v) - STOP_D3
              if len(t) >= 3 and t not in _SIGLA and not any(ch.isdigit() for ch in t)}
    return bool(shared)
for _v in range(9831, len(rows)):
    if rows[_v].get('merged_into') is not None or 'تمييز' in (rows[_v].get('header') or '')[:40]:
        continue
    _n = _nasab_key(_v)
    if len(_n) < 3 or not _n[0]:
        continue   # ism + two names at least: «احمد بن خالد» alone is not an identity
    _c = [_u for _u in _BB_KEY.get((_n[0], _n[1]), ())
          if 'تمييز' not in (rows[_u].get('header') or '')[:40]
          and (lambda a, b: a[:len(b)] == b or b[:len(a)] == a)(_nasab_key(_u), _n)]
    _c = [_u for _u in _c if _twin_ok(_u, _v)]  # v49e13 F1: the guards filter before the uniqueness test
    if len(_c) == 1:
        _TWINS_OF[_c[0]].append(_v)

def resolve_father(u):
    fk = _patronymic(u, 1)
    if not fk: return None
    gk = _patronymic(u, 2)
    ggk = _patronymic(u, 3)
    cand = [t for t in teachers_of.get(u, ())
            if t not in FRAGMENT and _ism_of(t) == fk and (not gk or _patronymic(t, 1) == gk)  # v49e15 C
            and (not ggk or _patronymic(t, 2) == ggk)]
    if not cand and u in _TWINS_OF:
        # v49e12 D9: no father among u's own teachers -> look among the teachers of u's
        # synthesis twins (same person, second row; E3 merges them). The father must match
        # by ism or by any kunya in his full header (D3 aliases included).
        _tt = set().union(*(teachers_of.get(v, set()) for v in _TWINS_OF[u]))
        cand = sorted({_backbone_swap(t) for t in _tt
                       if (_ism_of(t) == fk or fk in _kunyas(t)) and (not gk or _patronymic(t, 1) == gk)
                       and (not ggk or _patronymic(t, 2) == ggk)})
        _du = med_death(rows[u])  # v49e13 F1: the father must be 15-60 years older (when dated)
        cand = [t for t in cand if _du is None or med_death(rows[t]) is None
                or 15 <= _du - med_death(rows[t]) <= 60]
    if len(cand) == 1: return _backbone_swap(cand[0])
    if len(cand) > 1 or not gk: return None
    du = med_death(rows[u])
    def _kunya_of(v):
        t = fulls[v].split()
        for k in range(len(t) - 1):
            if t[k] in ('ابو', 'ابي', 'ام'):
                if k == 0 or t[k - 1] not in ('بن', 'ابn'.replace('n','ن'), 'ابن'):
                    return t[k] + ' ' + t[k + 1].strip('.,؛:')
        return ''
    pre = []
    for v in range(len(rows)):
        if (_ism_of(v) != fk and _kunya_of(v) != fk) or _patronymic(v, 1) != gk: continue
        if v in FRAGMENT: continue  # v49e15 C
        if ggk and _patronymic(v, 2) != ggk: continue
        rv = rows[v]
        if (rv.get('teachers_n') or 0) + (rv.get('students_n') or 0) == 0 and not (rv.get('groups') or rv.get('verdicts_withdrawn')):
            continue  # stub / cross-reference rows are not bind targets
        pre.append(v)
    hits = []
    for v in pre:
        if not (_nisba_tokens(u) & _nisba_tokens(v)): continue
        dv = med_death(rows[v])
        if du is not None and dv is not None and not (15 <= du - dv <= 60): continue
        hits.append(v)
    if len(hits) > 1:
        # Item A: duplicate rows for one man (backbone + synthesis) —
        # if all hits share one name-key, take the backbone row.
        _keys = {(_ism_of(h), _patronymic(h, 1), _patronymic(h, 2)) for h in hits}
        if len(_keys) == 1:
            _bb = [h for h in hits if h < 9831]
            if len(_bb) == 1: return _bb[0]
        return None
    if len(hits) != 1: return None
    if du is None and not ggk and not fk.startswith('ابو ') and len(pre) > 2:
        return None  # no era anchor, no 3rd generation, common name:
        # a unique nisba hit is not specific enough
    return _backbone_swap(hits[0])

BACKBONE_KEYS = set()
for _i in range(min(9831, len(rows))):
    BACKBONE_KEYS.add((_ism_of(_i), _patronymic(_i, 1)))

_ACC_FIX = {'عمرا': 'عمرو'}
_CORE_TOKS_ALL = set().union(*core_toks)  # every token of every row's name core
def _acc_fold(t):
    """v49e12 D13: the case form a mention takes after «سمعت / أن» («أبا هريرة», «أنسًا»,
    «جابرًا»). D11 now captures these Companions, and the binder never matched them. Matching
    only: «ابا» reads «ابو»; a token ending in alif that no row's name core contains reads
    without it when that stem is indexed («جابرا» reads «جابر», «عمرا» reads «عمرو»). The core
    test, not the whole index, decides: «جابرا» also sits in one row's prose."""
    if t == 'ابا':
        return 'ابو'
    if t in _ACC_FIX:
        return _ACC_FIX[t]
    if len(t) >= 4 and t.endswith('ا') and t not in _CORE_TOKS_ALL and t[:-1] in tok2ent:
        return t[:-1]
    return t

def bind_chain(mentions):
    mentions = [_that_name(m) for m in mentions]  # v49e18 D2
    bound = _bind_dp(mentions)
    # Item A acyclicity repair: an isnad never contains the same man
    # twice. If the DP path repeats a uid, ban it at its last position
    # and re-run (at most twice).
    for _try in range(2):
        seen = {}
        rep = None
        for _i, _v in enumerate(bound):
            if _v is not None:
                if _v in seen: rep = (_v, _i)
                seen[_v] = _i
        if rep is None: break
        bound = _bind_dp(mentions, ban={(rep[1], rep[0])})
    return bound

# v49e15 A2 (decision 126): a kunya after one of these is someone else's («مولى أبي أيوب», «روت عن: أم عطية»)
KUNYA_NOT_OWN = {'بن', 'ابن', 'بنت', 'هو', 'هي', 'عن', 'قال', 'يقول', 'مولي', 'مولاه', 'زوج', 'زوجه', 'امراه',
                 'اخت', 'اخو', 'اخي', 'ابنه', 'صاحب', 'خادم', 'كاتب', 'ربيب', 'ربيبه', 'جد', 'جده', 'عم', 'عمه',
                 'خال', 'خاله', 'والد', 'والده', 'ختن', 'حليف', 'غلام', 'سريه', 'حاجب', 'وعنه', 'وعنها', 'روي',
                 'اسم', 'واسم',   # «واسم أبي صالح ذكوان»: the father's kunya
                 'ولد', 'وقال', 'قالت', 'وقالت',   # «من ولد أبي موسى», «وقال أبو موسى»
                 'عنه', 'عنها', 'تحت',   # «روى عنه: أبو بكر بن أبي شيبة»: a student; «وكانت تحت أبي سعيد»
                 'ال', 'بني'}   # review 126 F2: «مولى آل أبي سفيان», «من بني أبي الحرام»
def _not_own(p):
    """p, the word before a kunya, makes it someone else's (also with the conjunction: «وجد أبي بكر»;
    not «وهو / وهي», which name the man himself: «أسعد وهو أبو أمامة بن سهل»)."""
    p = p.strip(':،.,؛()')
    return p in KUNYA_NOT_OWN or (len(p) > 2 and p[0] == 'و' and p[1:] in KUNYA_NOT_OWN
                                  and p[1:] not in ('هو', 'هي'))
def _head_ism(ci):
    c = [x.strip('.,؛:،-()') for x in cores[ci].split()]
    while c and (not c[0] or c[0] in _SIGLA or any(ch.isdigit() for ch in c[0]) or len(c[0]) == 1):
        c = c[1:]
    return _acc_fold(c[0]) if c else ''
ISM_ROWS = defaultdict(set)   # v49e17 C: rows by the first word of their own name
for _i in range(len(rows)):   # review 134: synthesis rows too («الحجاج بن محمد» is 10035), not fragments, the
    # unnamed, or a second row of a man with a backbone row (10650 took «الفضيل بن عياض» from 9294)
    if _i < 9831 or (_i not in FRAGMENT and _head_ism(_i) not in ANON_TERMINAL and _backbone_swap(_i) == _i):
        ISM_ROWS[_head_ism(_i)].add(_i)
ISM_ROWS.pop('', None)
ISM_ROWS = dict(ISM_ROWS)
def _bind_dp(mentions, ban=frozenset()):
    cand_lists = []
    _rest = {}   # v49e16: each position's candidates below the ten best
    for _pos, name in enumerate(mentions):
        _is_last = _pos == len(mentions) - 1
        _fn = [_acc_fold(x) for x in norm(name).split()]  # v49e13 F4: every reading folds
        _khead = (_fn[0] if len(_fn) >= 2 and _fn[0] in ('ام', 'ابو', 'ابي', 'ابا') else None)  # v49e15
        _kbare = _khead is not None and not ({'بن', 'ابن', 'بنت'} & set(_fn))  # v49e15 B: kunya (+ nisba) only
        if _is_last and set(_fn) & ANON_TERMINAL and len(_fn) <= 3:
            cand_lists.append([])  # anonymous terminal: must stay unbound
            continue
        if _pure_kin(name) is not None or _other_kin(name):  # v49e15 H
            cand_lists.append([])  # kin references never token-bind;
            continue               # the resolver below decides them
        toks = {_acc_fold(t) for t in norm(name).split()} - STOP  # v49e12 D13
        if not toks:
            cand_lists.append([])
            continue
        cand = set()
        for t in toks:
            cand |= tok2ent.get(t, set())
        _fn0, _toks0, _artx = _fn, toks, None   # v49e17 C
        if len(_fn) and _fn[0].startswith('ال') and len(_fn[0]) > 4 and _fn[0][2:] in ISM_ROWS:
            _artx = _fn[0][2:]
            cand |= ISM_ROWS[_artx]
        scored = []
        _nsc = {}
        for ci in cand:
            _fn, toks = _fn0, _toks0
            if _artx is not None and ci in ISM_ROWS[_artx]:   # v49e17 C: his own name lacks the article
                _fn = [_artx] + _fn0[1:]
                toks = (_toks0 - {_fn0[0]}) | {_artx}
            if _khead is not None and FEMALE[ci] != (_khead == 'ام'):
                continue  # v49e15 A (decision 126): «أم X» is a woman, «أبو X» a man
            if ci in FRAGMENT and ci not in ALIAS:
                continue  # v49e15 C: a fragment is no entry; one that names a man stands for him
            hdr = rows[ci].get('header') or ''
            if 'هو:' in hdr[:16] or 'هي:' in hdr[:16]:
                continue
            _cu = ALIAS.get(ci, ci)  # v49e15 C: the man a fragment / pointer reading stands for
            r_ = rows[_cu]
            is_stub = (r_.get('teachers_n') or 0) + (r_.get('students_n') or 0) == 0 and not (r_.get('groups') or r_.get('verdicts_withdrawn')) and net_degree(_cu) == 0
            ct = core_toks[ci] - STOP
            ft = full_toks[ci] - STOP
            inter = len(toks & ft)
            if inter < min(2, len(toks)):
                continue
            s = inter / max(len(toks), 1)
            if is_stub:
                s -= 1.2  # Item 5: stub prior — bindable only when
                # no substantive namesake competes and context agrees
            _prose = any(t in {'قال', 'قيل', 'يقال', 'كان', 'وهو', 'وهي', 'سمعت', 'قرية', 'عن', 'ترجمة', 'ترجمه'} for t in cores[ci].split()[:10])
            _subset_ok = False
            _ckown = None  # v49e15 K: where the row's core carries the mention's kunya as its own
            if _khead is not None:
                _cr = cores[ci].split()  # the head test's prefix strip: sigla, numbers, labels «عارم:»
                while _cr and (_cr[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in _cr[0])
                               or _cr[0].isdigit() or _cr[0].endswith(':') or len(_cr[0]) == 1):
                    _cr = _cr[1:]
                _cr = [x.strip('.,؛:،') for x in _cr]
                _kf2 = {'ام ' + _fn[1]} if _khead == 'ام' else {'ابو ' + _fn[1], 'ابي ' + _fn[1], 'ابا ' + _fn[1]}
                for _k in range(len(_cr) - 1):
                    if _cr[_k] + ' ' + _cr[_k + 1] in _kf2 and (_k == 0 or not _not_own(_cr[_k - 1])):
                        _ckown = _k
                        break
            if (toks <= core_toks[ci] or ct <= toks) and (len(core_toks[ci]) <= 12 or not _prose) \
                    and (_khead is None or _ckown is not None):  # v49e15 K: a kunya matches a kunya
                _subset_ok = True
                s += 0.5  # subset bonus for name-length cores, and for
                # long cores that are pure nasab (a famous man's long
                # lineage is still a name); prose-polluted cores (with
                # sentence tokens) earn no bonus
            elif toks <= ft:
                s += 0.25  # matched only in the full header (a laqab
                # or kunya sitting after the first comma)
            _kown = False
            raw = [_acc_fold(x) for x in norm(name).split()]  # v49e12 D13
            if raw and raw[0] in ('ابو', 'ابي', 'ام') and len(raw) >= 2:
                # kunya-headed mention: prefer the entity whose OWN
                # recorded kunya matches; a namesake whose nasab
                # merely contains the kunya string is a substring
                # magnet. Rank-4b refinement: match either case form
                # (ابو/ابي), and if the kunya bigram in the candidate's
                # full header is immediately preceded by بن/ابن, the
                # kunya belongs to an ANCESTOR in the nasab (e.g.
                # al-Qasim ibn Muhammad ibn Abi Bakr for the mention
                # 'Abu Bakr al-Siddiq') — penalize, do not reward.
                _kforms = ({'ام ' + raw[1]} if raw[0] == 'ام' else  # v49e15 A: «أم X» is not «أبو X»
                           {raw[0] + ' ' + raw[1], 'ابو ' + raw[1], 'ابي ' + raw[1]})
                _ftoks = fulls[ci].split()
                _own = False; _seen = False
                for _k in range(len(_ftoks) - 1):
                    if (_ftoks[_k] + ' ' + _ftoks[_k + 1]) in _kforms:
                        _seen = True
                        if _k == 0 or not _not_own(_ftoks[_k - 1]):  # v49e15 A2
                            _own = True; break
                if _own:
                    s += 0.8
                    _kown = True
                else:
                    s -= 0.8
            # Rank 5: nasab-prefix rule — for a بن-mention, prefer the
            # candidate whose core STARTS with the mention's first
            # token and contains the rest in order near the head
            # (the man himself); a candidate whose core merely
            # contains the mention deeper in the nasab is a
            # DESCENDANT (Yusuf ibn Abi Burda was binding his own
            # grandson-line namesake Abd Allah ibn Barrad).
            _mtoks = [t for t in _fn if t not in STOP]  # v49e13 F4
            _rawt = _fn
            if len(_mtoks) >= 2 and ('بن' in _rawt or 'ابن' in _rawt):
                _ct = cores[ci].split()
                while _ct and (_ct[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in _ct[0])
                               or _ct[0].isdigit() or _ct[0].endswith(':') or len(_ct[0]) == 1):
                    _ct = _ct[1:]
                _ct = [t for t in _ct if t not in STOP]
                if _ct and _ct[0] == _mtoks[0]:
                    _pos = 0; _ok = True
                    for _t in _mtoks:
                        _f = -1
                        for _j in range(_pos, min(len(_ct), len(_mtoks) + 3)):
                            if _ct[_j] == _t: _f = _j; break
                        if _f < 0: _ok = False; break
                        _pos = _f + 1
                    if _ok: s += 0.6
                elif _mtoks[0] in _ct:
                    s -= 0.3
            # Item A head alignment (all mentions): the candidate's core
            # should START with the mention's first token, in order.
            _head_ok = False
            _mt2 = [t for t in _fn if t not in STOP]  # v49e13 F4
            if _mt2 and norm(name).split()[:1] != ['ابا'] and (_khead is None or _ckown == 0):  # v49e13 F4; v49e15 K
                _ct2 = [t for t in cores[ci].split() if t not in STOP]
                while _ct2 and (_ct2[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in _ct2[0])
                                or _ct2[0].isdigit() or _ct2[0].endswith(':') or len(_ct2[0]) == 1):
                    _ct2 = _ct2[1:]
                if _ct2 and _ct2[0] == _mt2[0]:
                    _p = 0; _okh = True
                    for _t in _mt2:
                        _f = -1
                        for _j in range(_p, min(len(_ct2), len(_mt2) + 3)):
                            if _ct2[_j] == _t or (len(_t) >= 5 and len(_ct2[_j]) >= 5
                                                  and _ct2[_j][:5] == _t[:5]): _f = _j; break
                        if _f < 0: _okh = False; break
                        _p = _f + 1
                    if _okh: s += 0.6; _head_ok = True
                elif _mt2[0] in _ct2 and _fn[0] not in ('ابن', 'بن', 'ابو', 'ابي', 'ام', 'ابا'):  # v49e13 F4
                    s -= 0.3
            _rawm = _fn  # v49e13 F4
            if len(_rawm) == 2 and _rawm[0] in ('ابن', 'بن'):
                # Item A ibn-X rule: «ابن عمر» denotes the SON of Umar —
                # reward the candidate whose patronymic is X, penalize
                # X himself (core headed by X).
                _x = _rawm[1]
                if _patronymic(ci, 1) == _x:
                    s += 0.9
                _chead = [t for t in cores[ci].split() if t not in STOP]
                while _chead and (_chead[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in _chead[0])
                                  or _chead[0].isdigit() or _chead[0].endswith(':') or len(_chead[0]) == 1):
                    _chead = _chead[1:]
                if _chead and _chead[0] == _x:
                    s -= 0.9
            if _is_last:
                _missing = toks - ft
                _ordered = [t for t in _fn if t not in STOP]  # v49e13 F4
                _suffix_only = (_head_ok and len(_missing) == 1 and _ordered
                                and next(iter(_missing)) == _ordered[-1])
                if not ((inter == len(toks) or _suffix_only) and (_head_ok or (_subset_ok and not _prose) or _kown)):
                    continue  # Item A terminal evidence floor: a terminal
                    # bind needs a full-token match anchored at the row's
                    # own name (head, subset, or own-kunya) — prose
                    # mentions and partial namesakes stay unbound
                if _cu in FLAGGED_STUBS:  # v49e15 C: the man's row
                    _namesake = (_ism_of(_cu), _patronymic(_cu, 1)) in BACKBONE_KEYS
                    s -= (0.3 if _head_ok and not _namesake else 1.5)  # Item A: flagged
                    # stub/cross-ref rows are demoted at the terminal;
                    # a flagged row whose OWN name heads the entry and
                    # matches the mention is a genuine thin entry, not
                    # a capture (demote lightly)
                elif _cu >= 9831:
                    s -= 0.4  # Item A: synthesis rows yield to backbone
                    # rows at the terminal when a real competitor exists
            _dt = 0.06 * np.log1p(net_degree(_cu) + (rows[_cu].get('students_n') or 0))  # v49e15 C: the man's
            _nsc[(s + _dt, ALIAS.get(ci, ci))] = s   # v49e16: the name score, before the degree term
            s += _dt
            scored.append((s, ALIAS.get(ci, ci)))  # v49e15 C: a fragment / pointer reads for its man
        _best = {}  # v49e15 C: one entry per row, at its best reading
        for _s, _c in scored:
            if _c not in _best or _s > _best[_c]:
                _best[_c] = _s
        scored = [(_s, _c) for _c, _s in _best.items()]
        scored.sort(reverse=True)
        cand_lists.append(scored[:10])
        _top = max((_nsc[x] for x in scored[:10]), default=0.0)
        _rest[len(cand_lists) - 1] = [x for x in scored[10:] if _nsc[x] >= _top]   # v49e16: cut on degree alone
    # v49e16 (decision 127): the rescue. A candidate cut by the ten-best prune re-enters when the graph
    # makes it a teacher of a kept candidate of the mention before it, or a student of a kept candidate
    # of the mention after it (the neighbours' kept lists, so the order of positions is moot).
    _kept = [[c for _s, c in cl] for cl in cand_lists]
    for _j, _r in _rest.items():
        _add = [(s_, c_) for s_, c_ in _r
                if (_j > 0 and any(c_ in teachers_of.get(p_, ()) for p_ in _kept[_j - 1]))
                or (_j + 1 < len(_kept) and any(n_ in teachers_of.get(c_, ()) for n_ in _kept[_j + 1]))]
        if _add:
            cand_lists[_j] = sorted(cand_lists[_j] + _add, reverse=True)
    if ban:
        cand_lists = [[(s, ci) for s, ci in cl if (j, ci) not in ban]
                      for j, cl in enumerate(cand_lists)]
    NEG = -1e9
    dp = []
    for j, cl in enumerate(cand_lists):
        states = [(ci, s) for s, ci in cl if (j, ci) not in ban] + [(None, -0.7)]
        cur = []
        for ci, em in states:
            if j == 0:
                cur.append((em, None))
                continue
            best_prev, best_val = None, NEG
            prev_states = [(c, s) for s, c in cand_lists[j - 1]] + [(None, -0.7)]
            for pi, (pci, _pem) in enumerate(prev_states):
                pv = dp[j - 1][pi][0]
                if pv <= NEG / 2:
                    continue
                tr = 0.0
                if ci is not None and pci is not None:
                    if ci in teachers_of.get(pci, set()):
                        tr = 0.8
                    else:
                        ds, dt_ = med_death(rows[pci]), med_death(rows[ci])
                        if ds and dt_ and (ds - dt_ < -5 or ds - dt_ > 110):
                            tr = -0.6
                    _tqs = (rows[pci].get('taqrib') or {}).get('tabaqa') if isinstance(rows[pci].get('taqrib'), dict) else None
                    _tqt = (rows[ci].get('taqrib') or {}).get('tabaqa') if isinstance(rows[ci].get('taqrib'), dict) else None
                    if _tqs and _tqt and _tqt - _tqs >= 3:
                        tr -= 1.0  # Item A: a teacher 3+ tabaqat later
                        # than his student is an anachronism
                val = pv + tr
                if val > best_val:
                    best_val, best_prev = val, pi
            cur.append((best_val + em if best_val > NEG / 2 else NEG, best_prev))
        dp.append(cur)
    if not dp:
        return []
    last = max(range(len(dp[-1])), key=lambda i: dp[-1][i][0])
    path = []
    for j in range(len(mentions) - 1, -1, -1):
        states = [ci for _s, ci in cand_lists[j] if (j, ci) not in ban] + [None]
        path.append(states[last])
        last = dp[j][last][1]
        if last is None:
            last = 0
    bound = list(reversed(path))
    # Rank 5 kin-reference pass (left-to-right; a resolved father at
    # k-1 is the antecedent for a grandfather token at k).
    for k in range(1, len(mentions)):
        if bound[k] is not None or bound[k - 1] is None: continue
        if _pure_kin(mentions[k]) is not None:
            # Item A coreference: «ابن X، عن أبيه» where the binder put X
            # himself at k-1 (X's core == the بن-tail of mention k-1):
            # the kin token denotes that same man.
            if norm(mentions[k - 1]).split()[:1] not in (['ابن'], ['بن']):
                _prev = []
            else:
                _prev = [t for t in norm(mentions[k - 1]).split() if t not in STOP]
            _core = [t for t in cores[bound[k - 1]].split() if t not in STOP]
            while _core and (_core[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in _core[0])
                             or _core[0].isdigit() or _core[0].endswith(':') or len(_core[0]) == 1):
                _core = _core[1:]
            if _core and len(_prev) >= 2 and _prev[:min(len(_prev), len(_core))] == _core[:min(len(_prev), len(_core))] and len(_prev) <= len(_core):
                bound[k] = bound[k - 1]
                continue
            v = resolve_father(bound[k - 1])
            if v is not None: bound[k] = v
    return bound

# v49e15 C (decision 126): a fragment / pointer row names a man; ALIAS maps it to his own row, found by
# binding the row's own name with the fragment rows excluded. From then on the row's name reading counts
# for him (_bind_dp) and its graph edges are his (g4 resolved other narrators' lists «… عن أبي سعيد
# الخدري» to the fragment 7286). A target is kept only when its own row carries the name: a kunya name as
# the row's own kunya (not after KUNYA_NOT_OWN) with its other tokens in the full header, an ism name as
# the opening of the row's core (ism and father).
def _names_row(nm, t):
    w = [_acc_fold(x) for x in norm(nm).split()]
    if len(w) < 2:
        return False
    if w[0] in ('ابو', 'ام'):
        f = [x.strip(':،.,؛()') for x in fulls[t].split()]
        own = any(f[k] in (w[0], 'ابي' if w[0] == 'ابو' else w[0]) and f[k + 1] == w[1]
                  and (k == 0 or not _not_own(f[k - 1])) for k in range(len(f) - 1))
        return own and set(w[2:]) <= full_toks[t]
    c = [x.strip('.,؛:،') for x in cores[t].split()]
    while c and (c[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in c[0]) or c[0].isdigit() or len(c[0]) == 1):
        c = c[1:]
    if 'بن' not in w:
        return False
    k = w.index('بن') + 2                              # ism and father («عبد الرحمن بن عمرو»)
    if k <= len(w) and w[k - 1] in ('عبد', 'عبيد', 'ابي', 'ابو'):
        k += 1                                         # «… بن عبد الله», «… بن أبي شيبة»
    return k <= len(w) and c[:k] == w[:k]
def _zone(t):
    """A row's name sentence: its full header to the first full stop, matching tokens."""
    z = [_acc_fold(x.strip('.,؛:،()')) for x in re.split(r'\.(?:\s|$)', fulls[t], 1)[0].split()]
    while z and (z[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in z[0]) or z[0].isdigit() or len(z[0]) <= 1):
        z = z[1:]
    return z
def _kunya_owner(w):
    """The one numbered entry (fragments excluded) whose name sentence carries the kunya «w[0] w[1]» as the
    man's own (not after KUNYA_NOT_OWN) and the name's other words; None when no row or several do."""
    out = []
    for t in sorted(tok2ent.get(w[1], ())):
        if t in FRAGMENT or not rows[t].get('entries'):
            continue
        z = _zone(t)
        if any(z[k] in ({'ام'} if w[0] == 'ام' else {'ابو', 'ابي'}) and z[k + 1] == w[1]
               and (k == 0 or not _not_own(z[k - 1])) for k in range(len(z) - 1)) \
                and set(w[2:]) <= set(z):
            out.append(t)
    return out[0] if len(out) == 1 else None
_al = {}
_PROSE_NM = {'في', 'عن', 'حديث', 'حديثا', 'روي', 'قال', 'وهو', 'هو'}
for _a in sorted(FRAGMENT):
    _nm = _alias_name(rows[_a].get('header'))
    _w = [_acc_fold(x) for x in norm(_nm).split()]
    if not _nm or set(_w) & _PROSE_NM:
        continue                                       # «أبو داود في فضائل الأنصار»: a collector reference
    if _w[0] in ('ابو', 'ام'):                       # a kunya name: its one owner, or none
        _t = _kunya_owner(_w)
        if _t is not None:
            _al[_a] = _t
        continue
    _pk = [_acc_fold(x) for x in norm(_raw_name(rows[_a].get('header'))).split()[:2]]
    _pk = _pk if _PTR_RE.search(_raw_name(rows[_a].get('header'))) else None   # a pointer's own kunya
    for _try in (_nm, ' '.join(_nm.split()[:5]), ' '.join(_nm.split()[:4]), ' '.join(_nm.split()[:3])):
        _b = bind_chain([_try])
        if _b and _b[0] is not None and _b[0] not in FRAGMENT and _names_row(_try, _b[0]) \
                and (_pk is None or _names_row(' '.join(_pk), _b[0])):  # the pointer's man has its kunya
            _al[_a] = _b[0]
            break
ALIAS.update(_al)   # built against an empty ALIAS, so no alias depends on another
for _a, _t in sorted(ALIAS.items()):
    for _s in sorted(students_of.get(_a, ())):
        teachers_of.setdefault(_s, set()).add(_t); students_of[_t].add(_s)
    for _x in sorted(teachers_of.get(_a, ())):
        teachers_of.setdefault(_t, set()).add(_x); students_of[_x].add(_t)
# v49e17 A: after the alias map, which is decided on the headers as they stand: a restored «الطيالسي» on 3094
# made the pointer 7297 «أبو الوليد الطيالسي» ambiguous and cost 6024 his alias.
for _l in open('header_names_v2.jsonl', encoding='utf-8'):   # v49e17 A: the end of the names cut at 120 characters
    _r = json.loads(_l); _u = _r['uid']; _n = header_full(_r['name'])
    fulls[_u] = fulls[_u] + ' ، ' + _n
    for _t in {x.strip('.,؛:،') for x in _n.split()} - {''}:
        full_toks[_u].add(_t)
        tok2ent[_t].add(_u)
post = {_o['uid']: _o for _o in json.load(open('fit_pass1_ent19_posteriors.json', encoding='utf-8'))}   # v49e22: by row
for _i in range(9831, len(rows)):      # v49e22: a recovered row has no list of its own; the graph's students stand in for it
    if not rows[_i].get('teachers_n') and not rows[_i].get('students_n'):
        rows[_i]['graph_students'] = len(students_of.get(_i, ()))
delta = {}
for l in open('pass2_delta_pair_rank5b.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d['axis'] == 'mem':
        delta[(d['student_uid'], d['teacher_uid'])] = d['delta_mean']
edges = {}
for l in open('layer3_edges_ent20h.jsonl', encoding='utf-8'):
    e = json.loads(l)
    edges[(e['student_uid'], e['teacher_uid'])] = e

def era_gate(srow, trow):
    ds, dt = med_death(srow), med_death(trow)
    if ds is None or dt is None:
        return 0.85
    gap = ds - dt
    if gap < -5: return 0.02
    if gap < 15: return 0.45
    if gap <= 75: return 0.97
    if gap <= 110: return 0.75
    return 0.25

def footprint_eta(r):
    if r.get('is_sahabi'): return 0.0
    if 'graph_students' in r: return 0.25 if r['graph_students'] >= 5 else 0.0
    sn = r.get('students_n') or 0
    if sn >= 5: return 0.25
    if sn <= 1: return -0.45
    return 0.0

def hop_params(s, t):
    """(plink, F, TH) for hop student=s <- teacher=t; mirrors
    six_books.score_chain exactly."""
    srow, trow = rows[s], rows[t]
    e = edges.get((s, t))
    if e is not None:
        plink = e['p_link']; F = e['hop_fidelity']; TH = e['honesty']
        o = post.get(s)
        if not o and not srow.get('is_sahabi'):
            F = float(expit(1.4 + footprint_eta(srow) + delta.get((s, t), 0.0)))
        return float(plink), float(F), float(TH)
    if t in teachers_of.get(s, set()):
        plink = era_gate(srow, trow) * 0.95
    else:
        td = tadlis.get(s, 0)
        factor = 0.30 if td >= 4 else 0.68 if td == 3 else 0.82 if td == 2 else 0.88
        plink = era_gate(srow, trow) * factor
    o = post.get(s)
    eta_m = o.get('mem_mean', 0.0) if o else footprint_eta(srow)
    F = float(expit(1.4 + eta_m + delta.get((s, t), 0.0)))
    TH = float(expit(3.0 + 0.7 * (o.get('hon_mean', 0.0) if o else 0.0)))
    return float(plink), F, TH

def bound_suffix(bound):
    """Index k such that bound[k:] are all non-None (Companion-side
    suffix in extracted/collector-first order); None if the bound
    part is not a clean suffix."""
    k = len(bound)
    while k > 0 and bound[k - 1] is not None:
        k -= 1
    if any(b is not None for b in bound[:k]):
        return None
    return k

def _reliability(edges, sources, terminals, budget):
    """Exact P(at least one intact source->terminal path) for a tiny
    graph, edges {(u,v): w}. Recursive edge conditioning with
    series / parallel / component reductions. budget[0] counts
    calls; on exhaustion returns None (caller falls back to DP)."""
    budget[0] += 1
    if budget[0] > 20000:
        return None
    # prune edges not on any source->terminal path
    fwd, bwd = defaultdict(set), defaultdict(set)
    for (u, v) in edges:
        fwd[u].add(v); bwd[v].add(u)
    def reach(starts, adj):
        seen, stack = set(starts), list(starts)
        while stack:
            x = stack.pop()
            for y in adj.get(x, ()):
                if y not in seen:
                    seen.add(y); stack.append(y)
        return seen
    if any(u in terminals for u in sources):
        return 1.0
    rs, rt = reach(sources, fwd), reach(terminals, bwd)
    live = {e: w for e, w in edges.items() if e[0] in rs and e[1] in rs
            and e[0] in rt and e[1] in rt}
    if not live:
        return 0.0
    edges = live
    # parallel merge
    merged = {}
    for (u, v), w in edges.items():
        merged[(u, v)] = 1.0 - (1.0 - merged.get((u, v), 0.0)) * (1.0 - w)
    edges = merged
    # series reduction: node with indeg==outdeg==1, not source/terminal
    indeg, outdeg = defaultdict(int), defaultdict(int)
    nodes = set()
    for (u, v) in edges:
        outdeg[u] += 1; indeg[v] += 1; nodes.add(u); nodes.add(v)
    for x in nodes:
        if x in sources or x in terminals:
            continue
        if indeg[x] == 1 and outdeg[x] == 1:
            (a, _), w1 = next(((e, w) for e, w in edges.items() if e[1] == x))
            (_, b), w2 = next(((e, w) for e, w in edges.items() if e[0] == x))
            if a == b:
                continue
            new_edges = {e: w for e, w in edges.items() if e[1] != x and e[0] != x}
            w = 1.0 - (1.0 - new_edges.get((a, b), 0.0)) * (1.0 - w1 * w2)
            new_edges[(a, b)] = w
            return _reliability(new_edges, sources, terminals, budget)
    # component split (disjoint node sets)
    parent = {x: x for x in nodes}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for (u, v) in edges:
        parent[find(u)] = find(v)
    comps = defaultdict(list)
    for x in nodes:
        comps[find(x)].append(x)
    if len(comps) > 1:
        total_fail = 1.0
        for comp_nodes in comps.values():
            cs = set(comp_nodes)
            sub = {e: w for e, w in edges.items() if e[0] in cs}
            r = _reliability(sub, sources & cs, terminals & cs, budget)
            if r is None:
                return None
            total_fail *= (1.0 - r)
        return 1.0 - total_fail
    # condition on the most entropic edge that lies on a path
    (u, v), w = max(edges.items(), key=lambda kv: -abs(kv[1] - 0.5))
    if w >= 1.0:
        present = {e: ww for e, ww in edges.items() if e != (u, v)}
        # contract u->v: reroute v's out-edges to u, u keeps identity
        contracted = {}
        for (a, b), ww in present.items():
            na = u if a == v else a
            nb = u if b == v else b
            if na == nb: continue
            contracted[(na, nb)] = 1.0 - (1.0 - contracted.get((na, nb), 0.0)) * (1.0 - ww)
        ns = {u if x == v else x for x in sources}
        nt = {u if x == v else x for x in terminals}
        return _reliability(contracted, ns, nt, budget)
    if w <= 0.0:
        return _reliability({e: ww for e, ww in edges.items() if e != (u, v)},
                             sources, terminals, budget)
    removed = {e: ww for e, ww in edges.items() if e != (u, v)}
    r0 = _reliability(removed, sources, terminals, budget)
    if r0 is None: return None
    present = dict(removed)
    contracted = {}
    for (a, b), ww in present.items():
        na = u if a == v else a
        nb = u if b == v else b
        if na == nb: continue
        contracted[(na, nb)] = 1.0 - (1.0 - contracted.get((na, nb), 0.0)) * (1.0 - ww)
    ns = {u if x == v else x for x in sources}
    nt = {u if x == v else x for x in terminals}
    r1 = _reliability(contracted, ns, nt, budget)
    if r1 is None: return None
    return w * r1 + (1.0 - w) * r0


def _src_w(v):
    """v49e13, ruling 123 Q7 (variant B): a DAG source that is not a flagged Companion (is_sahabi)
    enters with its own node reliability F_v * TH_v, the student-side factors of hop_params without
    a teacher: F_v = expit(1.4 + mem_mean_v) (footprint_eta for rows without a posterior), TH_v =
    expit(3.0 + 0.7 * hon_mean_v). No new constant. The missing link above him is not charged."""
    r = rows[v]
    if r.get('is_sahabi'):
        return 1.0
    o = post.get(v)
    eta_m = o.get('mem_mean', 0.0) if o else footprint_eta(r)
    return float(expit(1.4 + eta_m)) * float(expit(3.0 + 0.7 * (o.get('hon_mean', 0.0) if o else 0.0)))

def fuse_unit(bound_chains):
    """Returns (fused_score, best_single, bottleneck_entity, n_used).
    Fused score = exact network reliability of the unit DAG with
    edge weights w(u->v) = plink(v,u) * F_v * TH_v (student-side
    factors, mirroring score_chain); falls back to the DP
    combination on budget exhaustion (flagged in output by caller
    via n_used < 0 convention — not used; fallback is silent but
    bounded)."""
    used, singles = [], []
    for bound in bound_chains:
        if not bound or len(bound) < 2:
            continue
        k = bound_suffix(bound)
        if k is None or (len(bound) - k) / len(bound) < 0.5:
            continue
        seg = bound[k:]
        distinct = [x for i, x in enumerate(seg) if i == 0 or x != seg[i - 1]]
        if len(distinct) < 2:
            continue  # degenerate: all mentions bound to one entity
        used.append(seg)
        if k == 0:
            surv = _src_w(bound[-1])  # v49e13 Q6 (b)
            for j in range(len(bound) - 1):
                p, F, TH = hop_params(bound[j], bound[j + 1])
                surv *= p * F * TH
            singles.append(surv)
    if not used:
        return None, None, None, 0
    teachers_in = defaultdict(set)
    nodes = set()
    hop_cache = {}
    for chain in used:
        seq = list(reversed(chain))
        seq = [x for i, x in enumerate(seq) if i == 0 or x != seq[i - 1]]
        nodes.update(seq)
        for j in range(len(seq) - 1):
            t, s = seq[j], seq[j + 1]
            if t != s:
                teachers_in[s].add(t)
            if (s, t) not in hop_cache:
                hop_cache[(s, t)] = hop_params(s, t)
    students = set(teachers_in.keys())
    sources = nodes - students
    if not sources and used:
        s0 = used[0][-1]
        teachers_in.pop(s0, None)
        students = set(teachers_in.keys())
        sources = nodes - students
    terminals = sorted({c[0] for c in used if c[0] not in sources} or set(students))  # v49e14 Q6: chain ends
    SS, TT = -1, -2
    edges = {}
    for s, ts in teachers_in.items():
        for t in ts:
            p, F, TH = hop_cache[(s, t)]
            edges[(t, s)] = p * F * TH
    for v in sources:
        edges[(SS, v)] = _src_w(v)  # v49e13 Q6 (b)
    for v in terminals:
        edges[(v, TT)] = 1.0
    budget = [0]
    score = _reliability(edges, {SS}, {TT}, budget)
    if score is None:
        # DP fallback (Gemini round-68 combination rule)
        faithful = {}
        order = sorted(nodes, key=lambda x: 0 if x in sources else 1)
        # topological order via Kahn
        succ = defaultdict(set)
        for s, ts in teachers_in.items():
            for t in ts: succ[t].add(s)
        ind = {v: len(teachers_in.get(v, ())) for v in nodes}
        queue = [v for v in nodes if ind[v] == 0]
        topo = []
        while queue:
            v = queue.pop(); topo.append(v)
            for s in succ.get(v, ()):
                ind[s] -= 1
                if ind[s] == 0: queue.append(s)
        for v in nodes:
            if v not in topo: topo.append(v)
        for v in topo:
            ts = teachers_in.get(v, ())
            if not ts:
                faithful[v] = _src_w(v); continue  # v49e13 Q6 (b)
            prod = 1.0
            for u in ts:
                p, _F, _TH = hop_cache[(v, u)]
                prod *= (1.0 - faithful.get(u, 0.0) * p)
            _p, F, TH = hop_cache[(v, next(iter(ts)))]
            faithful[v] = TH * F * (1.0 - prod)
        prod = 1.0
        for v in terminals:
            prod *= (1.0 - faithful[v])
        score = 1.0 - prod
    # bottleneck diagnostic: DP faithful minimum over non-sources
    faithful = {}
    succ = defaultdict(set)
    for s, ts in teachers_in.items():
        for t in ts: succ[t].add(s)
    ind = {v: len(teachers_in.get(v, ())) for v in nodes}
    queue = [v for v in nodes if ind[v] == 0]
    topo = []
    while queue:
        v = queue.pop(); topo.append(v)
        for s in succ.get(v, ()):
            ind[s] -= 1
            if ind[s] == 0: queue.append(s)
    for v in nodes:
        if v not in topo: topo.append(v)
    for v in topo:
        ts = teachers_in.get(v, ())
        if not ts:
            faithful[v] = _src_w(v); continue  # v49e13 F7a
        prod = 1.0
        for u in ts:
            p, _F, _TH = hop_cache[(v, u)]
            prod *= (1.0 - faithful.get(u, 0.0) * p)
        _p, F, TH = hop_cache[(v, next(iter(ts)))]
        faithful[v] = TH * F * (1.0 - prod)
    cand = [(faithful[v], v) for v in nodes if v not in sources or not rows[v].get('is_sahabi')]  # v49e13 F7a
    bottleneck = min(cand)[1] if cand else None
    return float(score), (max(singles) if singles else None), bottleneck, len(used)

_MID_REF = re.compile(r'\s*،?\s*بهذا الحديث\s+(?=عن\s)')  # «ابن جريج، بهذا الحديث عن عطاء»: the chain goes on
_REACHED = re.compile(r'[^،]{0,40}?بلغن[اي]')               # «ابن شهاب؛ أنه قال: بلغنا أن أبا هريرة»: a gap, not a shared isnad

def attached_chains(own, own_bound, records):
    """v49e19: [(record, surface chain, bound chain, how)] of the attached records that may enter the unit."""
    out, targets = [], list(own)
    seen = {tuple(-1 if x is None else x for x in b) for b in own_bound}
    own_ids = {x for b in own_bound for x in b if x is not None}
    own_ends = {b[-1] for b in own_bound if b[-1] is not None}
    companion = lambda b: b[-1] is not None and bool(rows[b[-1]].get('is_sahabi'))
    for rec in records:
        text, cut = muslim_attach.cut_ihala(rec.text)
        text = _MID_REF.sub(' ', norm(text))
        end = text.rstrip(' .،')
        loose = set()
        found = extract_all_chains(text, route=loose)
        if not found:
            E19_STATS['attached record without a chain'] += 1
        for c in found:
            refers = cut and end.endswith(c[-1])  # the chain runs up to «بهذا الإسناد»
            bound = bind_chain(c)
            # a chain cut at «بهذا الإسناد» or at a one-name marker ends on a shaykh: a Companion there is a namesake
            # («الزهري» read as the Companion 9506), unless the unit's own chain ends on him (review 145)
            whole = (len(c) >= 3 and companion(bound) and tuple(c) not in loose
                     and (not refers or bound[-1] in own_ends))
            at = text.rfind(c[-1])
            if not whole and at >= 0 and _REACHED.match(text, at + len(c[-1])):
                E19_STATS['refused, «بلغنا»'] += 1
                continue
            joined = muslim_attach.complete(c, targets, _same_name) if refers or not whole else None
            if joined:
                full, bound, how = joined, bind_chain(joined), 'ihala joined' if refers else 'joined'
            elif whole:
                full, how = c, 'whole'
            else:
                E19_STATS['refused, no anchor' + (' (ihala)' if refers else '')] += 1
                continue
            ids = [x for x in bound if x is not None]
            key = tuple(-1 if x is None else x for x in bound)
            if len(full) < 3 or len(set(ids)) < len(ids):
                E19_STATS['refused, short' if len(full) < 3 else 'refused, one man twice'] += 1
                continue
            if not companion(bound) and bound[-1] not in own_ids:
                E19_STATS['refused, end bound elsewhere'] += 1
                continue
            targets.append(full)
            if key in seen:
                E19_STATS['already in the unit'] += 1
                continue
            seen.add(key)
            E19_STATS['entered, ' + how] += 1
            out.append((rec, full, bound, how))
    return out

def fused_units(book, out):
    """v49e19: (number, own text, chains) of every row that run_book wrote, in its order, by replaying the reader and the
    extractor. The attached chains of Muslim are taken from the row. Every number and chain count is checked."""
    units = load_units(book)
    if book == 'muslim':
        sel = [(*units[u['unit']], extract_all_chains(units[u['unit']][1]), u) for u in out]
        for num, _, own, u in sel:
            assert len(own) == u['n_own'], (book, num)
        sel = [(num, body, own + [x['chain'] for x in u['attached']]) for num, body, own, u in sel]
    else:
        sel = [(num, body, ch) for num, body in units for ch in [extract_all_chains(body)] if ch]
    assert len(sel) == len(out), (book, len(sel), len(out))
    for (num, _, ch), u in zip(sel, out):
        assert num == u['num'] and len(ch) == u['n_chains'], (book, num)
    return sel

def run_book(book):
    units = load_units(book)
    t0 = time.time()
    out = []
    fused_scores, deltas = [], []
    multi = 0
    for k, (num, body) in enumerate(units):
        chains = extract_all_chains(body)
        bound_chains = [bind_chain(m) for m in chains]
        extra = {}
        if book == 'muslim':  # v49e19
            more = attached_chains(chains, bound_chains, ROUTES.get(k, ()))
            extra = {'unit': k, 'n_own': len(chains), 'attached': [
                {'page': r.page, 'serials': r.serials, 'chain': c, 'how': how} for r, c, _, how in more]}
            chains = chains + [c for _, c, _, _ in more]
            bound_chains = bound_chains + [b for _, _, b, _ in more]
        if not chains:
            continue
        # dedupe identical bound chains (collector-side collapse)
        uniq, seen = [], set()
        for b in bound_chains:
            key = tuple(-1 if x is None else x for x in b)
            if key not in seen:
                seen.add(key); uniq.append(b)
        fused, single, bn, n_used = fuse_unit(uniq)
        if fused is None:
            out.append({'num': num, 'n_chains': len(chains), 'fused': None,
                        'bound_chains': uniq, **extra})
            continue
        if len(chains) > 1: multi += 1
        fused_scores.append(fused)
        if single is not None:
            deltas.append(fused - single)
        out.append({'num': num, 'n_chains': len(chains), 'n_used': n_used,
                    'fused': fused, 'best_single': single, 'bottleneck': bn,
                    'bound_chains': uniq, **extra})
    dt = time.time() - t0
    summ = {'book': book, 'units': len(units), 'multi_chain_units': multi,
            'scored_units': len(fused_scores),
            'fused_p10': float(np.percentile(fused_scores, 10)) if fused_scores else None,
            'fused_p50': float(np.percentile(fused_scores, 50)) if fused_scores else None,
            'fused_p90': float(np.percentile(fused_scores, 90)) if fused_scores else None,
            'median_gain': float(np.median(deltas)) if deltas else None,
            'mean_gain': float(np.mean(deltas)) if deltas else None,
            'seconds': round(dt, 1)}
    return summ, out

if __name__ == '__main__':
    which = sys.argv[1:] or list(BOOKS)
    all_out, summaries = {}, []
    for b in which:
        s, out = run_book(b)
        summaries.append(s); all_out[b] = out
        print(f"{b:10s} units {s['units']:6d} | multi {s['multi_chain_units']:5d} | scored {s['scored_units']:6d} | "
              f"fused p50 {s['fused_p50']:.3f} | median gain {s['median_gain']} | {s['seconds']}s")
    json.dump({'summaries': summaries, 'units': all_out}, open('six_books_fused_v72.json', 'w', encoding='utf-8'), ensure_ascii=False)

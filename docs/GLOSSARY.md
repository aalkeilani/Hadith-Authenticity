# Glossary — Arabic terms for newcomers

One line each. Transliteration follows the simplified scholarly style used
across this repository; Arabic script is given for the key terms.

| Term | Arabic | Meaning |
|---|---|---|
| **isnād** | إسناد | The chain of transmitters prefixed to a hadith: "A heard from B, who heard from C…" — the object this engine scores. |
| **matn** | متن | The actual text/content of the hadith, as opposed to its chain. |
| **jarḥ wa-taʿdīl** | الجرح والتعديل | "Wounding and accrediting": the classical discipline of criticizing narrators — declaring them unreliable (jarḥ) or upright (taʿdīl). |
| **ʿilm al-rijāl** | علم الرجال | "The science of the men": the biographical discipline that records narrators' lives, teachers, students, and verdicts on them. |
| **ʿilal** (sg. ʿilla) | علل | "Hidden defects": flaws in a transmission that are invisible from the chain's surface — the subject of Ibn Abī Ḥātim's casebook used as this engine's benchmark. |
| **samāʿ** | سماع | Explicit hearing: direct attestation that a narrator actually heard from his teacher (or, negatively, that he did *not*). The strongest single-hop evidence in the link model. |
| **tadlīs** | تدليس | Concealment in transmission: using an ambiguous "from" (ʿan) to imply a hearing that did not occur, or obscuring a weak intermediary. Ibn Ḥajar graded its practitioners into tiers of severity. |
| **wahm** | وهم | An inadvertent slip or confusion by a narrator. *Wahm al-thiqāt* — a one-off slip by a trustworthy narrator — is the defect class no single-chain analysis can detect (see WHITEPAPER §6.3). |
| **thiqa** | ثقة | "Trustworthy": the standard accreditation for a narrator sound in both integrity and memory. |
| **ṣadūq** | صدوق | "Truthful": honest, but with a fallible memory — the classical distinction the engine's two axes (integrity vs memory) formalize. |
| **ḍaʿīf** | ضعيف | "Weak": a narrator (or a hadith) whose transmission is not relied upon. |
| **ṭabaqa** | طبقة | A generation layer of narrators (Companions, Successors, their successors, …). Used for era feasibility and shrinkage priors. |
| **kunya** | كنية | The "Abū X / Umm X" name ("father/mother of X") by which many narrators are primarily known — a major source of identity ambiguity. |
| **nisba** | نسبة | The attributive name element indicating origin, tribe, or trade (al-Baṣrī, al-Kūfī…); the engine reads city from header nisbas. |
| **ʿanʿana** | عنعنة | Transmission with the bare preposition ʿan ("from"), without an explicit "I heard" — the ambiguous form that tadlīs exploits. |
| **muḥmal / muhmal** | مهمل | An ambiguous name in a chain (just "Ḥammād", "Muḥammad ibn ʿAbd Allāh") that could be several people; resolved probabilistically, never by editorial fiat. |
| **shudhūdh** | شذوذ | Divergence: a narrator transmitting against the collective of his peers from the same teacher — the Mode B dispute pattern. |
| **ikhtilāṭ** | اختلاط | Late-life confusion: a narrator whose memory deteriorated in old age, so his early and late transmissions must be priced differently. |
| **riwāya** | رواية | A transmission/recension of a work or report; also one quoted instance of a critic's verdict (several riwāyas of one opinion pool into one observation). |

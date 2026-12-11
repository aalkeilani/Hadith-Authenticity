#!/usr/bin/env python3
"""Classification decisions for stage2 wave2 shard_02 (429 segments).
Default = BIOGRAPHICAL_NOISE with empty fields; overrides below."""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(BASE, 'stage2_wave2_shards/shard_02.jsonl'), encoding='utf-8')]
wl = set(json.load(open(os.path.join(BASE, 'critic_whitelist.json'), encoding='utf-8'))['whitelist'])

# idx -> dict of overrides
D = {}
def S(i, cls, critic='', phrase='', sk='', st='', typ='', over='', link='', doc='', pros=False, bleed=False, note=''):
    D[i] = dict(cls=cls, critic=critic, phrase=phrase, sk=sk, st=st, typ=typ, over=over,
                link=link, doc=doc, pros=pros, bleed=bleed, note=note)

# ---------- indices 0-44 ----------
S(0, 'BIOGRAPHICAL_NOISE', note='Bukhari: residence/death place, no verdict')
S(1, 'SCOPED_VERDICT', critic='ابن حبان', phrase='ذكره ابن حبان في كتاب الثقات', sk='GLOBAL',
  note='Ibn Hibban listing; also Sayyar: أشرف من أن يكذب (critic not in candidates)')
S(14, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='رجل سوء', sk='GLOBAL',
  doc='يقع في علي بن أبي طالب', note='verdict plus nasb label')
S(15, 'BIOGRAPHICAL_NOISE', note='anecdote implying nasb; no critic label')
S(17, 'UNRESOLVED_RAW', bleed=True, note='verdict كان ثقة with no critic named in segment or neighbors')
S(18, 'SCOPED_VERDICT', critic='ابن حبان', phrase='ذكره ابن حبان كتاب الثقات', sk='GLOBAL',
  note='Ibn Hibban listing; also al-Dabbi biographical remark')
S(19, 'COMPARATIVE_RANK', critic='أحمد بن صالح المصري', typ='PAIRWISE',
  note='Ahmad ibn Salih affirmed narrator أرفع وأنبل than unnamed group (شد يده وقال نعم)')
S(20, 'COMPARATIVE_RANK', critic='أحمد بن صالح المصري', typ='PAIRWISE', over='خالد بن يزيد بن أبي مالك',
  note='narrator أنبل من هذين; second peer: الحسن بن يحيى الخشني')
S(21, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='لم يرض أن يكذب على أبيه حتى كذب على أصحاب رسول الله', sk='GLOBAL')
S(22, 'BIOGRAPHICAL_NOISE', note='anecdote: gave the Diyat book away to be cut up')
S(23, 'BIOGRAPHICAL_NOISE', note='money anecdote with embedded praise')
S(29, 'LINK_ATTESTATION', critic='سفيان بن عيينة',
  link='زعم أنه رأى عمرو بن حريث؟ فقال: كذب لعله رأى جعفر بن عمرو بن حريث',
  note='denial of claimed ru’ya of Amr ibn Hurayth, via Ahmad')
S(30, 'LINK_ATTESTATION', critic='أحمد بن حنبل',
  link='رأى خلف بن خليفة عمرو بن حريث؟ قال: لا ولكنه عندي شبه عليه حين قال: رأيت عمرو بن حريث',
  note='denial of ru’ya')
S(31, 'LINK_ATTESTATION', critic='أحمد بن حنبل', bleed=True,
  link='هذا ابن عيينة، وشعبة والحجاج لم يروا عمرو بن حريث، يراه خلف؟ ! ما هو عندي إلا شبه عليه',
  note='continuation of ru’ya denial')
S(32, 'BIOGRAPHICAL_NOISE', note='Ahmad’s encounter; left him over old-age confusion')
S(34, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='لان أعلم به بأسا', sk='GLOBAL',
  note='as written (لا بأس به); also Ibn Hibban listing; via Harb ibn Isma’il')
S(35, 'UNRESOLVED_RAW', bleed=True, note='verdict يخطئ with no critic named in segment or neighbors')
S(36, 'BIOGRAPHICAL_NOISE', note='unnamed غيره; vague praise plus poetry')
S(37, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='رأيته ولس بشيء', sk='GLOBAL',
  note='as written (ليس بشيء); quoted by al-Bukhari')
S(38, 'SCOPED_VERDICT', critic='أبو أحمد بن عدي', phrase='في حديثه بعض النكرة', sk='GLOBAL')
S(40, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='شبه لا شيء، كان لا يدري ما الحديث', sk='GLOBAL',
  note='also: al-Bukhari said the same')
S(41, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='ليس له بخت', sk='GLOBAL')
S(42, 'UNRESOLVED_RAW', bleed=True,
  note='accusation of stealing Kitab al-Aql and re-chaining it; speaker named only in earlier entry context')
S(44, 'SCOPED_VERDICT', critic='أبو حاتم والنسائي', phrase='ثقة', sk='GLOBAL', note='joint verdict')

# ---------- indices 45-113 ----------
S(45, 'SCOPED_VERDICT', critic='أبو حاتم', phrase='ليس بالمتين، ذهب حديثه', sk='GLOBAL',
  note='second verdict: al-Bukhari: يخالف في بعض حديثه')
S(46, 'BIOGRAPHICAL_NOISE', note='narration report with vague praise (أثنى عليه خيرا), critic not in candidates')
S(49, 'BIOGRAPHICAL_NOISE', note='له حديث plus canonical-usage route info, no verdict')
S(51, 'BIOGRAPHICAL_NOISE', note='brothers/transmission note about Mas’ud, not the narrator')
S(54, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='لا يسأل عن مثله', sk='GLOBAL',
  note='via Ishaq ibn Mansur; second verdict: al-Sha’bi: كان من معادن الصدق')
S(59, 'BIOGRAPHICAL_NOISE', note='piety superlative testimonial (أشدهم ورعا), not a reliability rank')
S(69, 'SCOPED_VERDICT', critic='يحيى بن سعيد', phrase='كان يحيى بن سعيد لا يرضاه', sk='GLOBAL',
  note='via Ibn Ammar; also Yahya did not narrate from him per Amr ibn Ali and Ibn al-Muthanna')
S(70, 'COMPARATIVE_RANK', critic='يحيى بن سعيد', typ='PAIRWISE', over='مبارك بن فضالة',
  note='also: Yahya confirmed he narrated nothing from the narrator')
S(71, 'BIOGRAPHICAL_NOISE', note='al-Shafi’i maxim anecdote (praise outside his craft), no direct grade')
S(72, 'COMPARATIVE_RANK', critic='البخاري', typ='PAIRWISE', over='مبارك بن فضالة',
  note='al-Bukhari via Abu al-Walid: Mubarak more mudallis than narrator; also Affan ibn Muslim: أحاديثه كلها مقلوبة (critic not in candidates)')
S(73, 'SCOPED_VERDICT', critic='أبو حاتم', phrase='رجل صالح', sk='GLOBAL',
  note='also comparative: Mubarak preferred; also Shu’ba via Muslim ibn Ibrahim: من سادات المسلمين')
S(74, 'SCOPED_VERDICT', critic='أبو سعيد بن يونس', phrase='في حديثه مناكير', sk='GLOBAL',
  note='also death date c.120 AH')
S(77, 'BIOGRAPHICAL_NOISE', note='suhba/tabaqa determination (ليس له صحبة; 2nd tabaqa), not jarh')
S(78, 'BIOGRAPHICAL_NOISE', note='suhba doubted plus death at Rahit')
S(80, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='شيخ ثقة من الثقات مأمون', sk='GLOBAL',
  note='via his son Abdullah')
S(81, 'SCOPED_VERDICT', critic='أبو حاتم', phrase='أحاديث مرفوعة منكرة', sk='PAIR', st='زياد النميري',
  note='uncertainty whether defect is his or Ziyad’s; also al-Qawariri: لم يكن به بأس (critic not in candidates)')
S(82, 'SCOPED_VERDICT', critic='أبو داود', phrase='لا أعرف خبره', sk='GLOBAL',
  note='also al-Nasa’i: لا أدري من هو')
S(83, 'BIOGRAPHICAL_NOISE', note='narration/biographical note')
S(84, 'BIOGRAPHICAL_NOISE', note='Mujahid testimonial list of four, not a rank of the narrator')
S(86, 'BIOGRAPHICAL_NOISE', note='hadith story follow-up, not a narrator link attestation')
S(87, 'SCOPED_VERDICT', critic='صالح بن محمد البغدادي', phrase='مجهول', sk='GLOBAL',
  note='also: narrated only two or three hadiths')
S(106, 'SCOPED_VERDICT', critic='الترمذي', phrase='له أحاديث مناكير عن أنس وغيره', sk='PAIR', st='أنس',
  note='also Ibn Adi: أحاديثه وبعض متون أحاديثه منكرة')
S(107, 'BIOGRAPHICAL_NOISE', note='hifz testimonial by al-Mundhir ibn Shadhan (not a candidate critic)')
S(108, 'UNRESOLVED_RAW', bleed=True,
  note='ليس بذلك by a critic named only earlier in the entry; also Ya’qub ibn Sufyan listed him among those avoided')
S(109, 'UNRESOLVED_RAW', bleed=True,
  note='Ibn Adi-style conclusion (مما ذكرته: ضعيف إلا أنه يكتب حديثه); critic not named in segment')
S(111, 'SCOPED_VERDICT', critic='النسائي', phrase='ليس بالمشهور', sk='GLOBAL',
  note='also Ibn Hibban listing')
S(112, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='لا أعرفه', sk='GLOBAL',
  note='via Uthman ibn Sa’id al-Darimi, asked about Zuhayr ibn Marzuq')
S(113, 'UNRESOLVED_RAW',
  note='comparative by Mu’adh ibn Mu’adh (not in candidates): ما كان سفيان أثبت من زهير')

# ---------- indices 114-211 ----------
S(114, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='كان من معادن الصدق', sk='GLOBAL',
  note='also Ahmad (PAIR, Abu Ishaq): ثبت فيما روى عن المشايخ، وفي حديثه عن أبي إسحاق لين، سمع منه بأخرة')
S(119, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='اكتبوا عنه فإنه شعبة الصغير', sk='GLOBAL',
  note='also superlative by Abu Ishaq al-Asbahani: ليس على بسيط الأرض أحد أوثق من زياد بن أيوب')
S(120, 'BIOGRAPHICAL_NOISE', note='identity/ru’ya note distinguishing Ziyad ibn al-Jarrah from Ziyad ibn Abi Maryam')
S(121, 'BIOGRAPHICAL_NOISE', note='empty fragment')
S(122, 'UNRESOLVED_RAW', bleed=True, note='verdict ربما وهم with no critic named in segment')
S(123, 'SCOPED_VERDICT', critic='أبو حاتم', phrase='مجهول', sk='GLOBAL')
S(124, 'COMPARATIVE_RANK', critic='سفيان بن عيينة', typ='SUPERLATIVE_RANK',
  note='أثبت أصحاب الزهري; via Abu Dawud / Abu Ubayd al-Ajiri')
S(132, 'BIOGRAPHICAL_NOISE', note='teacher/student listing data, speaker unnamed')
S(133, 'BIOGRAPHICAL_NOISE', note='identity distinction note')
S(134, 'BIOGRAPHICAL_NOISE', note='identity distinction between Ziyad ibn al-Jarrah and Ziyad ibn Abi Maryam')
S(135, 'UNRESOLVED_RAW',
  note='Yazid ibn Zuray’ (not in candidates): لا تحدث عن أبي الجارود فإنه أخذ كتابه فأحرقه')
S(136, 'SCOPED_VERDICT', critic='أبو حاتم بن حبان', phrase='كان رافضيا، يضع الحديث', sk='GLOBAL',
  doc='رافضيا', note='also: لا يحل كتب حديثه')
S(137, 'SCOPED_VERDICT', critic='أبو أحمد بن عدي', phrase='عامة أحاديثه غير محفوظة', sk='GLOBAL',
  doc='من المعدودين من أهل الكوفة المغالين', note='also explains Ibn Ma’in’s weakening of him')
S(138, 'SCOPED_VERDICT', critic='علي بن المديني', phrase='زياد بن ميناء مجهول لا أعرفه', sk='GLOBAL',
  note='also: إسناد صالح يقبله القلب (about a hadith); Ibn Hibban listing')
S(139, 'SCOPED_VERDICT', critic='أبو أحمد بن عدي', phrase='مقدار ما له لا يتابع عليه', sk='GLOBAL')
S(140, 'BIOGRAPHICAL_NOISE', note='age/piety note about Adi’s brother via Shu’ba chain')
S(141, 'UNRESOLVED_RAW',
  note='comparative by Sa’d ibn Ibrahim (not in candidates): كان أرضى عندي من عدي وأفضل')
S(142, 'LINK_ATTESTATION', critic='يحيى بن معين',
  link='لم يسمع من جابر، ولا من أبي هريرة',
  note='via Abbas al-Duri; also Malik’s awe of Zayd ibn Aslam')
S(153, 'BIOGRAPHICAL_NOISE', note='anecdote fragment (visit to al-A’mash)')
S(161, 'BIOGRAPHICAL_NOISE', note='isnad intro fragment')
S(163, 'BIOGRAPHICAL_NOISE', note='fragment: وقيل غير ذلك')
S(167, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='صاحب حديث، كيسا', sk='GLOBAL',
  note='via al-Marrudhi; travel and poverty anecdote follows')
S(168, 'LINK_ATTESTATION', critic='الحافظ أبو بكر الخطيب',
  link='عنى بذلك سماع زيد من معاوية بن صالح الحضرمي، وكان يتولى قضاء الأندلس، فظن أحمد أن زيدا سمع منه هناك، وهذا وهم منه ﵀ وأحسب أن زيدا سمع منه بمكة، فإن عبد الرحمن بن مهدي سمع منه بمكة',
  note='al-Khatib corrects Ahmad: the sama’ from Mu’awiya ibn Salih was in Makka, not al-Andalus')
S(169, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='كان يقلب حديث الثوري', sk='PAIR', st='الثوري',
  note='via al-Ghallabi; also general: ولم يكن به بأس')
S(170, 'LINK_ATTESTATION', critic='',
  link='أنا سمعت من زيد بن حبان قبل أن يفسد أو يتغير',
  note='Ma’mar al-Raqqi’s sama’ before the narrator’s ikhtilat; frame via Abdullah ibn Ahmad')
S(171, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='كان زيد بن حبان يشرب', sk='GLOBAL',
  note='also Ahmad: تركنا حديثه; Abu Nu’aym: قد ترك حديثه، وكان يشرب حتى يسكر')
S(172, 'SCOPED_VERDICT', critic='أبو أحمد بن عدي', phrase='لا أرى برواياته بأسا', sk='GLOBAL',
  note='also Ibn Hibban listing')
S(173, 'BIOGRAPHICAL_NOISE', note='death date 158 AH plus canonical usage')
S(175, 'BIOGRAPHICAL_NOISE', note='name pronunciation question (يثيع/أثيع)')
S(176, 'BIOGRAPHICAL_NOISE', note='name variants in isnads')
S(177, 'UNRESOLVED_RAW', bleed=True,
  note='joint statement truncated; مأمون added by al-Husayn al-Naysaburi (not in candidates); also Ibn Hibban listing')
S(178, 'COMPARATIVE_RANK', critic='يحيى بن سعيد', typ='PAIRWISE', over='سمي',
  note='Yahya affirmed Abu al-Nadr is فوق سمي; also al-Bukhari via Ibn al-Madini: له نحو خمسين حديثا')
S(179, 'BIOGRAPHICAL_NOISE', note='non-narration report plus Abu Yunus kunya anecdote')
S(182, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='ما أظن بن بأسا في الحديث', sk='GLOBAL',
  doc='شيعيا', note='as written (ما أظن به بأسا); also: وهو قليل الحديث')
S(183, 'DOCTRINAL_AFFILIATION', doc='من رؤوس من ينتقص أبا بكر وعمر',
  note='via Hajjaj ibn al-Minhal / Muhammad ibn Talha / Khalaf ibn Hawshab')
S(184, 'DOCTRINAL_AFFILIATION', doc='يرضى بقتل عثمان',
  note='Umar ibn Dharr’s accusation, via Sufyan ibn Uyayna / Ibn al-Madini')
S(185, 'DOCTRINAL_AFFILIATION', doc='لبيك لبيك قاتل نعثل ، لبيك لبيك مهلك بني أمية',
  note='his chant reported by Ibn Idris via Sa’id ibn Mansur')
S(186, 'DOCTRINAL_AFFILIATION', doc='لبيك قاتل نعثل ، لبيك مهلك بني أمية', bleed=True,
  note='same chant via Husayn ibn Ali al-Ju’fi: فذكر مثله')
S(187, 'UNRESOLVED_RAW',
  note='Jarir’s ترك statement via al-Uqayli / Ibn al-Madini (Jarir not in candidates); reason phrase as written is suspect: لأنه كان خصما للشيعة')
S(188, 'BIOGRAPHICAL_NOISE', bleed=True, note='rhetorical fragment about Jarir’s ترك')
S(189, 'DOCTRINAL_AFFILIATION', doc='لبيك مهلك بني أمية لبيك',
  note='his chant while circumambulating, reported by Jarir')
S(190, 'DOCTRINAL_AFFILIATION', doc='وددت أني كنت شريك علي في جميع ما كان فيه',
  note='his expressed wala’, reported by Muhammad ibn Bishr al-Abdi')
S(202, 'BIOGRAPHICAL_NOISE',
  note='isnad superlative by Ahmad and Ishaq ibn Rahwayh: أصح الأسانيد الزهري عن سالم عن أبيه (chain, not narrator rank)')
S(203, 'LINK_ATTESTATION', critic='البخاري', link='لم يسمع من عائشة',
  note='Salim did not hear from A’isha; also al-Nasa’i on Salim/Nafi’ disagreements')
S(205, 'COMPARATIVE_RANK', critic='النسائي', typ='PAIRWISE', over='نافع', bleed=True,
  note='وسالم أجل من نافع, yet Nafi’s three versions judged أولى بالصواب; critic carried from segment 203')
S(206, 'COMPARATIVE_RANK', critic='علي ابن المديني', typ='PAIRWISE', over='خصيف',
  doc='يقول بالإرجاء',
  note='Salim al-Aftas أثبت حديثا than Khusayf though Khusayf was liked; plus irja’ label')
S(211, 'UNRESOLVED_RAW', bleed=True,
  note='verdict fragment ربما خالف, critic not named; Bukhari quote cut off')

# ---------- indices 212-310 ----------
S(212, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='اكتب عنه', sk='GLOBAL',
  note='via Muhammad ibn Awf: Ahmad told him to write from the narrator')
S(216, 'LINK_ATTESTATION', critic='علي بن المديني',
  link='سعد بن إبراهيم سمع من عبد الله بن جعفر؟ قال: ليس فيه سماع. ثم قال علي: لم يلق سعد بن إبراهيم أحدا من أصحاب النبي ﷺ',
  note='via Ya’qub ibn Shayba; denial of sama’ and of meeting any Companion')
S(217, 'LINK_ATTESTATION', critic='علي بن المديني',
  link='كان سعد بن إبراهيم لا يحدث بالمدينة، فلذلك لم يكتب عنه أهل المدينة، ومالك لم يكتب عنه، وإنما سمع منه شعبة وسفيان بواسط، وسمع منه ابن عيينة بمكة شيئا يسيرا',
  note='via Abu Hatim; who heard from him and where')
S(223, 'SCOPED_VERDICT', critic='ابن حبان', phrase='ذكره ابن حبان في كتاب الثقات', sk='GLOBAL',
  note='Ibn Hibban listing; also Ibn Ma’in’s Basri/Kufi disambiguation of Sa’d ibn Aws')
S(226, 'DOCTRINAL_AFFILIATION', critic='سفيان بن عيينة', doc='قدريا',
  note='via Abu Ma’mar al-Qati’i; as cited by al-Uqayli in the Maqbari entry')
S(227, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='صالح', sk='GLOBAL', bleed=True,
  note='one riwaya’s wording missing before في رواية أخرى')
S(228, 'SCOPED_VERDICT', critic='أبو حاتم', phrase='مؤدي', sk='GLOBAL',
  note='via his son Abd al-Rahman: كان لا يحفظ ويؤدي ما سمع')
S(229, 'SCOPED_VERDICT', critic='أبو أحمد بن عدي', phrase='لا أرى بحديثه بأسا', sk='GLOBAL',
  note='also Ibn Hibban listing')
S(230, 'UNRESOLVED_RAW', bleed=True, note='verdict كان يخطئ with no critic named in segment')
S(231, 'SCOPED_VERDICT', critic='أبو حاتم بن حبان',
  phrase='ما روى عن سنان بن سعد يشبه أحاديث الثقات', sk='GLOBAL',
  note='identity split: narrations as Sinan resemble thiqat; as Sa’d/Sa’id ibn Sinan contain manakir')
S(232, 'LINK_ATTESTATION', critic='أحمد بن صالح المصري',
  link='سنان بن سعد سمع أنسا؟ فغضب من إجلاله له',
  note='Abu Dawud’s sama’ question; Ahmad ibn Salih’s angry reaction')
S(233, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='لم أكتب أحاديث سنان بن سعد', sk='GLOBAL',
  note='because of name اضطراب (Sa’d ibn Sinan vs Sinan ibn Sa’d); via Ahmad ibn Abi Yahya')
S(234, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='روى خمسة عشر حديثا منكرة كلها، ما أعرف منها واحدا', sk='GLOBAL',
  note='via Muhammad ibn Ali al-Warraq')
S(235, 'SCOPED_VERDICT', critic='إبراهيم بن يعقوب الجوزجاني', phrase='أحاديثه واهية', sk='GLOBAL',
  note='also: لا تشبه أحاديث الناس عن أنس')
S(236, 'SCOPED_VERDICT', critic='أبو أحمد بن عدي', phrase='ليس هذه الأحاديث مما يجب أن يترك أصلا', sk='GLOBAL',
  note='defense against Ibn Hanbal’s ترك')
S(237, 'DOCTRINAL_AFFILIATION', doc='غلو في التشيع',
  note='also Abu al-Walid weakened him (via Abu Bakr al-A’yan; critic not in candidates)')
S(257, 'DOCTRINAL_AFFILIATION', critic='أبو داود', doc='القدر',
  note='Abu Hatim used to defend him against the qadar charge; reported by Abu Dawud via al-Ajiri')
S(258, 'UNRESOLVED_RAW',
  note='al-Ansari’s takdhib (يكذبه) reported by Bundar; neither in candidates; also Abu Zayd’s counter-takdhib of Abu Ubayda and al-Asma’i and their praise of his عفاف وتقوى')
S(264, 'LINK_ATTESTATION', critic='أحمد بن حنبل',
  link='ربما ابتدأنا الجريري، وكان قد أنكر',
  note='via Yazid ibn Harun; hearing from al-Jurayri after his inkar/ikhtilat')
S(265, 'LINK_ATTESTATION', critic='يحيى بن معين',
  link='لا نكذب الله، سمعنا من الجريري وهو مختلط',
  note='sama’ statement of Muhammad ibn Abi Adi, quoted by Ibn Ma’in')
S(266, 'LINK_ATTESTATION', critic='أبو داود',
  link='أرواهم عن الجريري إسماعيل بن علية، وكل من أدرك أيوب فسماعه من الجريري جيد',
  note='via Abu Ubayd al-Ajiri; sama’ quality relative to ikhtilat')
S(267, 'BIOGRAPHICAL_NOISE', note='identification of the narrator (نراه أبا عبد الرحمن الدمشقي)')
S(268, 'BIOGRAPHICAL_NOISE', note='identity disagreement note by al-Hakim')
S(269, 'BIOGRAPHICAL_NOISE', bleed=True, note='Baqiyya anecdote in defense of the narrator; referent in earlier context')
S(271, 'SCOPED_VERDICT', critic='سفيان بن عيينة', phrase='كان حافظا', sk='GLOBAL',
  note='via Marwan ibn Muhammad, at Jamrat al-Aqaba')
S(272, 'SCOPED_VERDICT', critic='دحيم', phrase='يوثقه', sk='GLOBAL', bleed=True,
  note='speaker Abu Zur’a al-Dimashqi from entry context; also Sa’id ibn Abd al-Aziz: خذ عنه التفسير ودع ما سوى ذلك فإنه كان حاطب ليل; and Ibn Mahdi narrated then left him (via Amr ibn Ali)')
S(273, 'BIOGRAPHICAL_NOISE', note='Ibn al-Muthanna report: Ibn Mahdi narrated from him then left him')
S(274, 'BIOGRAPHICAL_NOISE', note='Ahmad’s reported answers about Ibn Mahdi’s ترك; no direct grade')
S(294, 'SCOPED_VERDICT', critic='أبو جعفر العقيلي', phrase='لا يتابع على حديثه', sk='GLOBAL',
  note='also Ibn Hibban listed him in al-Thiqat with bio data')
S(295, 'BIOGRAPHICAL_NOISE', note='Ibn Hibban identity distinction (فرق بينهما وهما واحد)')
S(296, 'SCOPED_VERDICT', critic='ابن حبان', phrase='لا يجوز الاحتجاج به', sk='GLOBAL', bleed=True,
  note='from his Kitab al-Du’afa’; author carried from context; also: يروي عن أنس ما لا يتابع عليه')
S(297, 'SCOPED_VERDICT', critic='أبو نعيم', phrase='لا شيء', sk='GLOBAL',
  note='also: روى عن أنس بن مالك مناكير')
S(299, 'LINK_ATTESTATION', critic='',
  link='قد لقي مالكا، وكان أبوه وصي مالك',
  note='Ibn Abi Uways (not in candidates) answering Abu Hatim: the narrator met Malik')
S(300, 'BIOGRAPHICAL_NOISE', bleed=True,
  note='Ibn al-Madini’s remark on the Zanbari’s Malik narrations, completed by al-Khatib’s gloss in next segment')
S(301, 'BIOGRAPHICAL_NOISE', bleed=True,
  note='al-Khatib’s gloss: Ibn al-Madini found the Malik narrations objectionable')
S(302, 'BIOGRAPHICAL_NOISE', note='Ahmad smiled and stayed silent when the Zanbari was named; anecdote')
S(303, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='أخاف أن يكون الزنبري قد خلط على نفسه', sk='GLOBAL',
  note='via Abu Bakr al-Athram')
S(306, 'BIOGRAPHICAL_NOISE', note='testimonial by Abu Isma’il al-Harawi (not a candidate critic)')
S(308, 'SCOPED_VERDICT', critic='يحيى بن سعيد', phrase='يضعف سعيد بن زيد في الحديث جدا', sk='GLOBAL',
  note='via Ali ibn al-Madini; also: قد حدثني وكلمته')

# ---------- indices 311-428 ----------
S(327, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='كان صاحب تصحيف ما شئت', sk='GLOBAL',
  note='via his son Abdullah, on Sa’dawayh')
S(328, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='كان سعدويه قبل أن يحدث أكيس منه حين حدث', sk='GLOBAL',
  note='via Ja’far al-Tayalisi')
S(330, 'BIOGRAPHICAL_NOISE', note='Yahya ibn Sa’id remark via Abu Dawud; anecdotal fragment')
S(331, 'BIOGRAPHICAL_NOISE', note='Ibn Mahdi’s testimonial urging his son to keep to Sa’id ibn Amir')
S(332, 'BIOGRAPHICAL_NOISE', note='superlative testimonial by Ziyad ibn Ayyub and Abu Mas’ud al-Razi (not candidates)')
S(334, 'SCOPED_VERDICT', critic='يحيى بن معين', phrase='ليث به بأس', sk='GLOBAL',
  note='as written (لا بأس به); via Uthman ibn Sa’id al-Darimi; also Abu Hatim: لا يعرف; Ibn Hibban listing')
S(335, 'SCOPED_VERDICT', critic='أبو حاتم', phrase='مجهول', sk='GLOBAL',
  note='also Ibn Hibban listing: عداده في أهل الكوفة')
S(337, 'COMPARATIVE_RANK', critic='أحمد بن حنبل', typ='SUPERLATIVE_RANK',
  note='ليس بالشام رجل أصح حديثا منه; equal to al-Awza’i عندي سواء')
S(338, 'COMPARATIVE_RANK', critic='دحيم', typ='PAIRWISE', over='الأوزاعي',
  note='via Abu Zur’a al-Dimashqi: ranked jointly after Ibn Jabir among Makhul’s companions; more مجالسة of Makhul than al-Awza’i')
S(341, 'BIOGRAPHICAL_NOISE', note='had no book; his knowledge was in his chest (bio/hifz note)')
S(342, 'SCOPED_VERDICT', critic='ابن حبان', phrase='ذكره ابن حبان في كتاب الثقات', sk='GLOBAL',
  note='Ibn Hibban listing; also Shu’ba’s wishing testimonial via Abu Dawud')
S(343, 'BIOGRAPHICAL_NOISE', note='had no book and memorized everything; hifz biography')
S(344, 'COMPARATIVE_RANK', critic='أبو عوانة', typ='SUPERLATIVE_RANK',
  note='ما كان عندنا في ذلك الزمان أحد أحفظ منه; via al-Mu’alla ibn Mahdi')
S(345, 'UNRESOLVED_RAW',
  note='superlative by Abu Dawud al-Tayalisi (not in candidates; not Abu Dawud al-Sijistani): أحفظ أصحاب قتادة')
S(346, 'COMPARATIVE_RANK', critic='أبو زرعة', typ='PAIRWISE', over='أبان العطار', bleed=True,
  note='سعيد أحفظ than Aban; joint superlative: أثبت أصحاب قتادة هشام وسعيد; asker frame from outside shard')
S(347, 'LINK_ATTESTATION', critic='أبو داود',
  link='سألت أبا داود عن سماع وكيع فقال: بعد الهزيمة، يعني من سعيد بن أبي عروبة',
  note='via Abu Ubayd al-Ajiri; Waki’s sama’ was after the ikhtilat; also Waki’s own statement via Salih al-Khandaqi')
S(348, 'LINK_ATTESTATION', critic='النسائي',
  link='من حدث عنه سعيد بن أبي عروبة ولم يسمع منه، لم يسمع من: عمر وبن دينار، ولا من هشام بن عروة، ولا من زيد بن أسلم، ولا من عبيد الله بن عمر، ولا من أبي الزناد، ولا من الحكم، ولا من حماد، ولا من إسماعيل بن أبي خالد',
  note='list of teachers he narrated from without hearing')
S(350, 'SCOPED_VERDICT', critic='عبد الرحمن بن يوسف بن خراش', phrase='لم يتكلم فيه', sk='GLOBAL',
  note='also Ibn Hibban listing')
S(352, 'LINK_ATTESTATION', critic='يحيى بن معين',
  link='كان عنده كتاب عن منصور، فقال له رجل: سمعت هذا من منصور؟ قال: حتى يجئ ابني فاسأله',
  note='via Abbas al-Duri; evasive answer about his sama’ from Mansur')
S(365, 'COMPARATIVE_RANK', critic='يحيى بن معين', typ='PAIRWISE', over='الحسن',
  note='مرسلات سعيد بن المسيب أحب إلي من مرسلات الحسن; mursal preference')
S(366, 'COMPARATIVE_RANK', critic='أحمد بن حنبل', typ='SUPERLATIVE_RANK',
  note='مرسلات سعيد صحاح، لا يرى أصح من مرسلاته; al-Maymuni added al-Hasan’s and Ata’s mursals are the weakest')
S(367, 'COMPARATIVE_RANK', critic='أحمد بن حنبل', typ='SUPERLATIVE_RANK',
  note='أفضل التابعين سعيد بن المسيب; Alqama and al-Aswad named as runners-up')
S(368, 'COMPARATIVE_RANK', critic='علي بن المديني', typ='SUPERLATIVE_RANK',
  note='لا أعلم في التابعين أحدا أوسع علما منه, grounded in breadth of his رواية')
S(372, 'COMPARATIVE_RANK', critic='أبو حاتم', typ='SUPERLATIVE_RANK',
  note='ليس في التابعين أنبل منه; also pair-scoped: وهو أثبتهم في أبي هريرة')
S(374, 'SCOPED_VERDICT', critic='أحمد بن حنبل', phrase='من أهل الفضل والصدق', sk='GLOBAL',
  note='via Hanbal ibn Ishaq; also Harb: Ahmad praised him well')
S(375, 'BIOGRAPHICAL_NOISE', note='reports of Ahmad’s praise (أحسن الثناء عليه وفخم أمره), truncated')
S(376, 'BIOGRAPHICAL_NOISE',
  note='habitual praise (وكان ثبتا) by Muhammad ibn Abd al-Rahim reported by unnamed غيره')
S(382, 'SCOPED_VERDICT', critic='أبو حاتم', phrase='صالح', sk='GLOBAL')
S(383, 'SCOPED_VERDICT', critic='الدارقطني', phrase='لا يعتبر به', sk='GLOBAL',
  note='full: السفر بن نسير حمصي ولا يعتبر به')
S(385, 'BIOGRAPHICAL_NOISE', note='best Kufan isnad per al-Ijli; chain evaluation, not a narrator verdict')
S(386, 'BIOGRAPHICAL_NOISE', note='collective title testimonial: سفيان أمير المؤمنين في الحديث')
S(389, 'COMPARATIVE_RANK', critic='عبد الرحمن بن مهدي', typ='SUPERLATIVE_RANK',
  note='ما رأيت أحفظ للحديث من الثوري; also superlatives for Shu’ba, Malik, Ibn al-Mubarak in other respects; first clause is Sufyan’s own saying via Abd al-Razzaq')
S(390, 'COMPARATIVE_RANK', critic='شعبة', typ='PAIRWISE', over='شعبة',
  note='Shu’ba concedes: سفيان أحفظ مني; via Waki’')
S(391, 'COMPARATIVE_RANK', critic='يحيى بن سعيد القطان', typ='PAIRWISE', over='شعبة',
  note='loves Shu’ba most, but when Sufyan contradicts him he takes Sufyan’s word')
S(392, 'COMPARATIVE_RANK', critic='أبو داود', typ='PAIRWISE', over='شعبة',
  note='Sufyan prevails over Shu’ba in 50+ hadiths; via Abu Ubayd al-Ajiri')
S(393, 'COMPARATIVE_RANK', critic='يحيى بن معين', typ='SUPERLATIVE_RANK',
  note='ما خالف أحد سفيان في شيء إلا كان القول قول سفيان; via Abu Dawud')
S(396, 'SCOPED_VERDICT', critic='علي بن المديني',
  phrase='لا أعلم سفيان صحف في شيء قط إلا في اسم امرأة أبي عبيد', sk='GLOBAL',
  note='single tashif exception: حفينة for جفينة')
S(397, 'LINK_ATTESTATION', critic='أحمد بن حنبل',
  link='ما سمع الثوري من آبو عون غير هذا الحديث الواحد، يعني: حديث الوضوء مما مست النار - والباقي يرسلها مرسلة',
  note='via his son Abdullah; only one hadith heard from Abu Awn, the rest mursal')
S(407, 'SCOPED_VERDICT', critic='الحافظ أبو بكر الخطيب',
  phrase='مجمعا على أمانته بحيث يستغني عن تزكيته مع الإتقان والحفظ', sk='GLOBAL',
  note='al-Khatib’s summary verdict')
S(409, 'SCOPED_VERDICT', critic='الحاكم أبو أحمد', phrase='حديثه ليس بالقائم', sk='GLOBAL',
  note='also Ibn Hibban listing')
S(418, 'COMPARATIVE_RANK', critic='يحيى بن معين', typ='PAIRWISE', over='الثوري',
  note='teacher-scoped to Amr ibn Dinar: Ibn Uyayna أعلم به than al-Thawri, Hammad ibn Zayd and Shu’ba; via Uthman ibn Sa’id al-Darimi')

# ---------- build + validate + write ----------
out = []
problems = []
for i, r in enumerate(rows):
    d = D.get(i, dict(cls='BIOGRAPHICAL_NOISE', critic='', phrase='', sk='', st='', typ='',
                      over='', link='', doc='', pros=False, bleed=False, note=''))
    rec = {
        'entry': r['entry'],
        'class': d['cls'],
        'critic_id': d['critic'],
        'phrase': d['phrase'],
        'scope_kind': d['sk'],
        'scope_teacher_name': d['st'],
        'type': d['typ'],
        'over_student_name': d['over'],
        'link': d['link'],
        'doctrinal_label': d['doc'],
        'is_proselytizer': d['pros'],
        'bleed_risk': d['bleed'],
        'note': d['note'],
    }
    # validation
    cands = wl | set(r.get('entry_critics') or [])
    if rec['critic_id'] and rec['critic_id'] not in cands:
        problems.append((i, 'critic not in candidates', rec['critic_id']))
    if rec['phrase'] and rec['phrase'] not in r['seg']:
        problems.append((i, 'phrase not substring', rec['phrase']))
    if rec['class'] == 'SCOPED_VERDICT' and not rec['phrase']:
        problems.append((i, 'verdict without phrase', ''))
    if rec['class'] == 'UNRESOLVED_RAW' and rec['critic_id']:
        problems.append((i, 'unresolved with critic', rec['critic_id']))
    out.append(rec)

os.makedirs(os.path.join(BASE, 'stage2_wave2_results'), exist_ok=True)
with open(os.path.join(BASE, 'stage2_wave2_results/shard_02_results.jsonl'), 'w', encoding='utf-8') as f:
    for rec in out:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

from collections import Counter
print('lines written:', len(out))
print(Counter(r['class'] for r in out))
print('problems:', len(problems))
for p in problems:
    print(p)

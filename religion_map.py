#!/usr/bin/env python3
"""
RELIGION MAP — what religions/traditions exist, what their texts say, what
their followers claim and practice, and where readings differ.
Phase 1 prototype (Dec 19, 2026). Shane: "You know how we did with the law
couldn't we do that with religion and other things?"

Same pattern as law_map.py (Lexifina-inspired): corpus -> typed entries
quoting/attributing claims -> machine checks -> difference list with sources.
KEY DIFFERENCE FROM LAW: law has a checker (court/state says in force or not).
Religion has no single checker. So "legitimacy / in force" here means:
recognized as authoritative BY WHOM, canon accepted by which community,
living practice today — never "true/false" from this tool.
Respectful, neutral: no preaching, no debunking. Claims are attributed
("Christians believe...", "the Qur'an states..."), tensions are labeled
"as read" with each side's own resolution noted where known.
Seeded is NOT mapped. UNKNOWN is a first-class answer.

Usage:
  python3 religion_map.py                # coverage + counts + differences
  python3 religion_map.py <keyword>      # filter (e.g. canon, prayer, buddhism)
  python3 religion_map.py --traditions   # every tradition/branch layer
  python3 religion_map.py --layers       # taxonomy + coverage layers/gaps
  python3 religion_map.py --faults [fam] # difference taxonomy + flagged items
  python3 religion_map.py --domains      # same pattern for science/medicine/etc
"""
import sys
from collections import Counter

VERIFIED_DATE = "2026-12-19"
PEW = "https://www.pewresearch.org/religion/2025/06/09/how-the-global-religious-landscape-changed-from-2010-to-2020/"
TUFTS = "https://researchguides.library.tufts.edu/religion/primary-sources"
WHITTIER = "http://whittier.libguides.com/c.php?g=118491&p=771774"

# ---------------------------------------------------------------- taxonomy
# layer-kind: (where it lives, who authorizes it, what outranks it inside the
# tradition, legitimacy test = recognized by whom, ingest source)
TAXONOMY = {
 "scripture_canon": ("closed/open canon lists per community", "community/council recognizing texts",
   "nothing above it inside that community (usually)", "on whose canon list? which edition/recension?",
   "primary-text libraries: Sefaria, Quran.com, Vatican, SuttaCentral, sacred-texts (via Tufts/Whittier guides)"),
 "oral_tradition": ("memorized recitation, elder teaching, ritual speech", "lineage holders / community memory",
   "varies; sometimes equals scripture", "transmitted by whom, unbroken how, recorded when?",
   "field recordings, community archives — consent-first, many closed to outsiders"),
 "commentary": ("tafsir, Talmudic discussion, patristics, bhashya, shastra", "scholars/schools",
   "scripture above it; rival commentaries beside it", "which school accepts it? how old, how cited?",
   "Sefaria, BUDA/BDRC, CBETA, Vatican Library, Muktabodha"),
 "law_code": ("canon law, halakha codes, fiqh manuals, vinaya, dharma-shastra", "jurists/councils/institutions",
   "scripture + founding authority", "binding on members how — court, conscience, custom?",
   "official codes (Vatican), Sefaria halakha, fiqh manuals, vinaya translations"),
 "creed_doctrine": ("creeds, catechisms, confessions, articles of faith", "councils/denominations",
   "scripture (as that body reads it)", "adopted by which body, when, still affirmed?",
   "denominational official sites; conciliar texts"),
 "liturgy_practice": ("prayer books, ritual manuals, calendars, pilgrimage", "communities/institutions",
   "scripture/law in theory; custom in practice", "actually practiced today, where, how often?",
   "liturgical texts, Pew/ARDA surveys, ethnography"),
 "institution": ("churches, mosques, temples, sanghas, orders, movements", "founders/successors/members",
   "its own charter/doctrine", "recognized by members? by state? by parent body?",
   "official directories, ARDA, Pew, state registries"),
 "history_archaeology": ("manuscripts, inscriptions, sites, dated artifacts", "evidence, not authority",
   "does not outrank faith claims; dates the record", "dated how, peer-reviewed, consensus or contested?",
   "museum/library digitizations, excavation reports, manuscript studies"),
 "lived_folk": ("household practice, festivals, healing, ancestor rites", "families/communities",
   "often parallel to official doctrine", "practiced by whom regardless of official teaching?",
   "ethnography, surveys — hardest layer, mostly UNKNOWN"),
 "worldview_unaffiliated": ("atheism, agnosticism, 'spiritual not religious', humanism", "individuals/movements",
   "n/a", "self-identification in census/survey (Pew 'nones')",
   "Pew religious landscape; census self-ID"),
}

# difference ("fault") taxonomy — neutral, mirrors law faults
FAULTS = {
 "canon_difference": "Communities accept different book lists (law analog: different code editions).",
 "textual_variant": "Manuscripts/recensions differ in wording (law analog: wording fault).",
 "translation_difference": "Same source text, translations diverge on meaning.",
 "internal_tension_as_read": "Two passages/teachings appear to pull opposite ways as read plainly; traditions usually carry a resolution — record both.",
 "historical_development": "Teaching/practice changed over time (law analog: outdated/superseded provision).",
 "authority_dispute": "Who may interpret/decide is itself contested (law analog: jurisdiction fight).",
 "practice_text_gap": "Lived practice differs from official text/teaching (law analog: enforcement reality).",
 "counting_difference": "Adherent counts differ by definition/method (Pew self-ID vs other counts).",
 "interpretation_difference": "Same text, schools read it differently — both sides cite the text.",
 "reference_difference": "Cross-references between traditions/texts don't line up one-to-one (law analog: broken reference).",
}

# ---------------------------------------------------------------- coverage
LAYERS = {
 "Christianity (2.3B, 28.8% Pew 2020)": ("seeded","Bible 66/73/81-book canons + 2,000 yrs commentary","Vatican, Bible libraries, denominational texts","canon lists days; corpus years, fleet by branch",1),
 "Islam (2.0B, 25.6%)": ("seeded","Qur'an 114 surahs + hadith collections + fiqh/tafsir","Quran.com, Sunnah.com, Al-Islam (Shia)","Qur'an text days; hadith grading is the hard layer",1),
 "Unaffiliated (1.9B, 24.2%)": ("seeded","no canon; self-ID category","Pew/census","survey layer, ongoing",1),
 "Hinduism (1.2B, 14.9%)": ("seeded","Vedas, Upanishads, epics, Puranas — no single closed canon","sacred-texts, Muktabodha, Digital South Asia Library","open corpus; boundary itself is a research question",2),
 "Buddhism (324M, 4.1%)": ("seeded","Pali Canon, Mahayana sutras, Tibetan Kangyur/Tengyur","SuttaCentral, BUDA/BDRC, CBETA, 84000","three canons, three languages; years",2),
 "Other religions (172M, 2.2%)": ("seeded","Sikh, Jain, Daoist, Shinto, Baha'i, Zoroastrian, folk...","tradition libraries (Baha'i Reference Library etc.)","per-tradition packs, like state packs",2),
 "Judaism (14.8M, 0.2%)": ("seeded","Tanakh 24 books + Mishnah/Talmud/codes/responsa","Sefaria (open, CC)","best digitized; template proof",1),
 "Indigenous/traditional (in Pew 'other')": ("unmapped","mostly oral, community-held","community consent only","sovereignty-respecting; never scrape closed knowledge",3),
 "New religious movements": ("unmapped","founding texts, living founders/successors","movement publications, ARDA","fast-changing; date every entry",3),
 "Ancient/dead religions": ("unmapped","Egyptian, Greek, Norse, Mesopotamian corpora","museum/library digitizations","historical layer; revival movements separate",3),
 "Lived/folk practice layer": ("unmapped","household/festival/healing practice","ethnography, surveys","hardest; partial forever, label UNKNOWN",3),
 "Manuscript/archaeology layer": ("unmapped","dated physical evidence","library/museum collections","dates the record, doesn't settle faith",2),
}

# other domains — same pattern (Shane: "and other things")
DOMAINS = {
 "science": ("papers, datasets, replications","peer review + replication = checker","retractions/corrections = fault list; consensus vs frontier labeled","OpenAlex, arXiv, PubMed, retraction databases"),
 "medicine": ("trials, guidelines, drug labels","FDA/guideline bodies + evidence grades","guideline conflicts, off-label gap = practice_text_gap","ClinicalTrials.gov, FDA labels, guideline libraries"),
 "history": ("primary sources, archives","provenance + corroboration","single-source claims, forged docs, dating disputes","Internet Archive, national archives, HathiTrust"),
 "language": ("dictionaries, corpora, grammars","usage + academies","prescriptive vs descriptive; dead vs living forms","Wiktionary, corpora, academy dictionaries"),
 "law": ("DONE phase 1 — see ~/workspace/rules_as_code/law_map.py","courts/state","65,233 Lexifina faults pulled","OLRC, eCFR, IGA"),
 "religion": ("THIS MAP","no single checker — recognized-by-whom","canon/text/translation/interpretation differences","primary-text libraries"),
 "food/recipes": ("cookbooks, regional traditions","cooks/communities","same dish name, different dish; origin claims contested","cookbook archives, regional sources"),
 "music": ("scores, recordings, oral traditions","performers/communities","attribution disputes, variant versions","IMSLP, recording archives"),
 "geography/places": ("maps, gazetteers, surveys","survey + naming authorities","border/name disputes, outdated maps","OSM, USGS, GeoNames"),
 "family/genealogy": ("records, DNA, oral history","documents + DNA","same name different person; record gaps = UNKNOWN","census, vital records — privacy-gated"),
}

# ---------------------------------------------------------------- entries
# tradition, branch, item, kind, plain claim/practice (attributed), authority
# (recognized by whom / status), source, cross_refs, differences[(family,note)], verified
E = []
def add(*a): E.append(a)
V, U = True, False

# Christianity
add("Christianity","Catholic","Bible canon 73 books","scripture_canon",
 "Catholics recognize 73 books (46 OT incl. deuterocanonical + 27 NT) as Scripture.",
 "Canon affirmed by Catholic Church (Trent, 1546); living, ~1.4B members (count varies by method).",
 TUFTS,["Protestant 66-book canon","Orthodox canon"],
 [("canon_difference","7 deuterocanonical books in Catholic/Orthodox canons, not in Protestant/Jewish canons; each side cites early-church practice.")],V)
add("Christianity","Protestant (general)","Bible canon 66 books","scripture_canon",
 "Most Protestants recognize 66 books (39 OT + 27 NT); deuterocanonical books read by some as Apocrypha, not canon.",
 "Per-denomination confessions; no single Protestant authority.",
 TUFTS,["Catholic 73","Tanakh 24 (same OT content, different count/order)"],
 [("canon_difference","Same texts, different canon boundary — see Catholic entry."),
  ("authority_dispute","Sola scriptura vs church tradition as interpreter: Reformation-era split, still defining.")],V)
add("Christianity","Eastern Orthodox","Canon + Septuagint","scripture_canon",
 "Orthodox churches use the Septuagint (Greek OT) tradition; canon lists vary slightly by church (e.g. additional books/psalm).",
 "Each autocephalous church; living practice.",
 TUFTS,["Catholic canon","Ethiopian Orthodox 81-book canon"],
 [("canon_difference","Ethiopian Orthodox canon is broader still (81 books incl. Enoch/Jubilees) — widest Christian canon."),
  ("textual_variant","Septuagint vs Masoretic Hebrew readings differ in places (e.g. psalm numbering, some verse wording).")],U)
add("Christianity","all branches","Resurrection claim","creed_doctrine",
 "Christians believe Jesus was crucified, buried, and rose on the third day; this is the central claim of the faith.",
 "Affirmed in historic creeds (Nicene, Apostles'); believed, not this tool's to grade.",
 TUFTS,["1 Corinthians 15 (earliest written summary in NT)"],
 [("interpretation_difference","Gospel accounts differ in detail (order, witnesses named); churches read them as complementary, critics as discrepant — record both readings.")],V)
add("Christianity","all branches","Baptism / Eucharist practice","liturgy_practice",
 "Baptism and the Lord's Supper/Eucharist are practiced across branches with different theology (infant vs believer baptism; real presence understandings).",
 "Denominational doctrine; living weekly practice worldwide.",
 TUFTS,[],
 [("interpretation_difference","Same founding texts, different sacramental theology — a main historic dividing line."),
  ("practice_text_gap","Frequency/form in lived practice varies widely within each branch.")],U)

# Islam
add("Islam","Sunni + Shia (shared)","Qur'an 114 surahs","scripture_canon",
 "Muslims believe the Qur'an is God's revelation to Muhammad, recited in Arabic; 114 surahs, ~6,236 verses (counting methods vary slightly).",
 "Universally recognized canon across branches; living recitation/prayer daily.",
 TUFTS,["Hadith collections","Tafsir commentary"],
 [("textual_variant","Qira'at (recitation traditions, e.g. Hafs vs Warsh) differ in some vowel/word readings; communities regard them as transmitted variants."),
  ("counting_difference","Verse counts differ by counting tradition, not by different text content.")],V)
add("Islam","Sunni","Hadith (Bukhari, Muslim, etc.)","commentary",
 "Sunni Islam treats authenticated reports of Muhammad's words/actions (hadith), graded by chain of transmission, as authoritative guidance after the Qur'an.",
 "Scholarly grading tradition; six canonical collections commonly cited.",
 TUFTS,["Shia hadith collections"],
 [("authority_dispute","Sunni and Shia hadith collections differ (different transmitters trusted) — same genre, different canon of reports."),
  ("interpretation_difference","Hadith authenticity grading is itself a scholarly discipline with disputed individual reports.")],U)
add("Islam","Shia (Twelver)","Imamate doctrine","creed_doctrine",
 "Twelver Shia believe leadership after Muhammad passed to twelve Imams from his family; the twelfth is awaited.",
 "Affirmed by Twelver Shia institutions; living practice (Ashura, Arbaeen pilgrimage).",
 TUFTS,["Sunni caliphate history"],
 [("authority_dispute","Succession after Muhammad (632 CE) is the original Sunni-Shia dividing question; both sides cite early history/hadith.")],U)
add("Islam","all branches","Five Pillars practice","liturgy_practice",
 "Shahada (declaration), salat (5 daily prayers), zakat (almsgiving), sawm (Ramadan fast), hajj (pilgrimage if able) structure Muslim practice.",
 "Qur'an + hadith; living practice of ~2.0B people (Pew 2020).",
 PEW,[],
 [("practice_text_gap","Observance levels vary by person/country; survey layer needed, not assumed."),
  ("interpretation_difference","Details (prayer postures, zakat calculation, moon sighting for Ramadan) differ by school (madhhab).")],V)

# Judaism
add("Judaism","all denominations","Tanakh 24 books","scripture_canon",
 "Jewish Scripture: Torah (5), Nevi'im/Prophets (8), Ketuvim/Writings (11) = 24 books; same content as Protestant OT counted as 39.",
 "Shared canon across denominations; commentary overlays differ.",
 WHITTIER,["Protestant OT 39","Catholic OT 46"],
 [("canon_difference","Counting/order difference, not content difference vs Protestant OT; deuterocanonical books not in Tanakh.")],V)
add("Judaism","Rabbinic (Orthodox/Conservative/Reform...)","Talmud + halakha","law_code",
 "Rabbinic Judaism reads Torah through Mishnah/Talmud and later codes (halakha = Jewish law); denominations differ on bindingness and change.",
 "Sefaria open library; living practice, denominational authorities.",
 WHITTIER,["Karaite Judaism (rejects rabbinic oral law)"],
 [("authority_dispute","Karaites vs Rabbanites: is oral law authoritative? Historic split, both still exist."),
  ("interpretation_difference","Denominations differ on how halakha adapts (e.g. Shabbat technology, egalitarian roles).")],V)
add("Judaism","all","Shabbat + festivals","liturgy_practice",
 "Weekly Shabbat rest, Passover, Rosh Hashanah, Yom Kippur, Sukkot, Hanukkah structure the Jewish year.",
 "Torah + tradition; living practice worldwide.",
 WHITTIER,[],
 [("practice_text_gap","Observance spectrum wide; Pew-style survey layer applies.")],U)

# Hinduism
add("Hinduism","many sampradayas","Vedas + Upanishads","scripture_canon",
 "Hindus regard the Vedas (shruti, 'heard') as foundational revelation; Upanishads explore self (atman) and ultimate reality (Brahman). No single closed canon or central authority.",
 "Lineages/teachers (gurus), temples, families; living practice ~1.2B (Pew).",
 TUFTS,["Bhagavad Gita","Puranas","Epics"],
 [("canon_difference","Open corpus: which texts are central varies by tradition (Shaiva, Vaishnava, Shakta, Smarta...)."),
  ("interpretation_difference","Advaita (non-dual) vs Dvaita (dual) Vedanta read same Upanishads to different conclusions.")],V)
add("Hinduism","broadly","Bhagavad Gita","scripture_canon",
 "Dialogue of Krishna and Arjuna on duty, devotion, and liberation (moksha); among the most read Hindu texts worldwide.",
 "Part of Mahabharata epic; commentaries by every major school.",
 TUFTS,["Mahabharata","Ramayana"],
 [("interpretation_difference","Commentarial schools (Shankara, Ramanuja, Madhva...) read key verses differently — record each school's reading.")],V)
add("Hinduism","broadly","Dharma/karma/samsara/moksha","creed_doctrine",
 "Core concepts in many Hindu traditions: dharma (duty/order), karma (action-consequence), samsara (rebirth cycle), moksha (liberation). Emphases vary.",
 "Taught across traditions with variation; lived in festivals, puja, pilgrimage.",
 TUFTS,["Buddhist karma/rebirth (related, different doctrine)"],
 [("reference_difference","Shared vocabulary with Buddhism/Jainism, different doctrines underneath — don't merge."),
  ("practice_text_gap","Household/folk practice often centers local deities/festivals beyond philosophical texts.")],U)

# Buddhism
add("Buddhism","Theravada","Pali Canon (Tipitaka)","scripture_canon",
 "Theravada canon in Pali: Vinaya (monastic rules), Sutta (discourses), Abhidhamma (analysis). Dhammapada is its best-known short text.",
 "Preserved by Theravada sanghas (Sri Lanka, SE Asia); SuttaCentral open texts.",
 WHITTIER,["Mahayana sutras","Tibetan Kangyur"],
 [("canon_difference","Mahayana sutras (Lotus, Heart, Diamond...) not in Pali Canon; Theravada does not accept them as Buddha-word, Mahayana does.")],V)
add("Buddhism","Mahayana","Sutras + bodhisattva ideal","creed_doctrine",
 "Mahayana teaches the bodhisattva path — awakening for the sake of all beings — and emptiness (shunyata) philosophy.",
 "Schools: Zen/Chan, Pure Land, Tibetan (Vajrayana), Nichiren, etc.",
 WHITTIER,["Theravada arahant ideal"],
 [("interpretation_difference","Goal/ideal framing differs by school; each cites its canon."),
  ("historical_development","Mahayana sutras appear centuries after Buddha; schools account for this differently (hidden/revealed teachings vs historical development).")],U)
add("Buddhism","all schools","Four Noble Truths / Eightfold Path","creed_doctrine",
 "Buddhist teaching: suffering (dukkha), its origin in craving, its cessation (nirvana), and the Eightfold Path as way.",
 "Founding teaching across schools; living meditation/monastic/lay practice.",
 WHITTIER,[],
 [("interpretation_difference","Nirvana, no-self (anatta), and rebirth are interpreted differently across schools and modern teachers.")],V)

# Sikh, Jain, Daoist, Shinto, Baha'i, Zoroastrian
add("Sikhism","Khalsa + broader","Guru Granth Sahib","scripture_canon",
 "Sikhs regard Guru Granth Sahib (compiled hymns of Gurus and saints) as eternal Guru; one God, honest work, sharing (vand chakko), langar free kitchen.",
 "Installed in gurdwaras; living practice, ~30M (estimates vary).",
 PEW,[],
 [("counting_difference","Counts vary by census definition (Pew folds Sikhism into 'other religions').")],U)
add("Jainism","Digambara + Shvetambara","Agamas","scripture_canon",
 "Jains follow Mahavira's teaching: ahimsa (nonviolence) toward all life, karma as material bondage, liberation by shedding karma.",
 "Two main branches with different canon lists and monastic practice.",
 PEW,["Hindu/Buddhist karma"],
 [("canon_difference","Digambara and Shvetambara accept different Agama corpora; historic split over texts and practice.")],U)
add("Daoism","philosophical + religious","Dao De Jing + Zhuangzi","scripture_canon",
 "Daoist texts teach alignment with the Dao (the Way), wu wei (effortless action), balance of yin-yang; religious Daoism adds ritual, deities, longevity practices.",
 "Temples/lineages in China/Taiwan/diaspora; huge folk overlap.",
 PEW,["Confucianism (often practiced alongside)"],
 [("practice_text_gap","Philosophical Daoism (books) vs lived temple/folk practice are different layers — map both."),
  ("counting_difference","Pew counts most Chinese practitioners as unaffiliated; folk practice undercounted — method note required.")],U)
add("Shinto","shrine + folk","Kojiki / Nihon Shoki + kami practice","liturgy_practice",
 "Shinto centers reverence for kami (spirits/deities) at shrines, purity, festivals (matsuri), ancestor and nature reverence; no single creed or founder.",
 "Shrine associations, imperial rites, household practice in Japan.",
 PEW,["Japanese Buddhism (often practiced alongside)"],
 [("counting_difference","Many Japanese participate in both Shinto and Buddhist rites; single-affiliation counts mislead.")],U)
add("Baha'i Faith","global","Writings of Baha'u'llah","scripture_canon",
 "Baha'is believe Baha'u'llah is the most recent Manifestation of God; teachings include unity of humanity/religions, progressive revelation.",
 "Universal House of Justice; official Baha'i Reference Library; living global community.",
 WHITTIER,[],
 [("authority_dispute","Covenant/succession disputes produced small breakaway groups; mainstream body does not recognize them.")],U)
add("Zoroastrianism","Parsi + Iranian","Avesta","scripture_canon",
 "Ancient Iranian faith of Zarathustra: Ahura Mazda, good thoughts/words/deeds, fire temples; among the oldest living religions, now small in number.",
 "Priestly tradition, fire temples (India/Iran/diaspora).",
 PEW,[],
 [("historical_development","Once imperial religion of Persia; today ~100-200k (estimates vary) — survival layer, oral/textual loss documented.")],U)

# Indigenous / folk / new / ancient / unaffiliated
add("Indigenous traditions","many nations (e.g. Native American, Aboriginal Australian, African traditional)","Oral + ceremonial knowledge","oral_tradition",
 "Each nation holds its own teachings, ceremonies, and law; much is community-held and not for outside publication.",
 "Tribal/community authority only. This map records existence + public self-description, never closed content.",
 PEW,[],
 [("counting_difference","Pew folds folk/traditional into 'other'; Cherokee and other nations' own counts/definitions govern."),
  ("authority_dispute","Who may speak/publish is itself governed by the community — consent is the legitimacy test.")],V)
add("New religious movements","many","Founding texts / living teachers","institution",
 "Movements founded in last ~200 years (e.g. Latter-day Saints 1830, Jehovah's Witnesses, Scientology, Wicca/modern paganism) with their own canons/authorities.",
 "Each movement's own body; state recognition varies by country.",
 PEW,["Christianity (LDS/JW self-identify Christian; others dispute)"],
 [("authority_dispute","Classification itself contested: insider self-ID vs outsider taxonomy — record both, pick neither."),
  ("historical_development","Fast-changing; every entry needs a date.")],U)
add("Ancient religions","Egyptian, Greek/Roman, Norse, Mesopotamian","Surviving texts/artifacts","history_archaeology",
 "Historical corpora (Pyramid Texts, Homeric hymns, Eddas, Enuma Elish) preserved by archaeology/manuscripts; modern revival (e.g. Heathenry, Hellenism) is a separate living layer.",
 "Scholarly editions; revival communities for living practice.",
 TUFTS,[],
 [("historical_development","Ancient practice reconstructed from fragments — gaps labeled UNKNOWN, not filled by imagination.")],U)
add("Unaffiliated / worldviews","atheist, agnostic, 'none', humanist, spiritual-not-religious","No canon (self-ID)","worldview_unaffiliated",
 "1.9B people (24.2%, Pew 2020) identify with no religion — includes atheists, agnostics, and many who hold spiritual beliefs/practices without affiliation.",
 "Self-identification in census/survey is the authority.",
 PEW,[],
 [("counting_difference","'Unaffiliated' ≠ atheist: Pew category mixes belief positions; China counting drives global share."),
  ("practice_text_gap","Many 'nones' pray/meditate/attend occasionally — practice layer separate from identity layer.")],V)

# cross-tradition reference entries
add("Cross-tradition","Abrahamic","Abraham / Moses / Jesus / Muhammad references","reference_difference",
 "Judaism, Christianity, Islam share figures and stories (Abraham, Moses, Exodus) with different accounts and theological roles; Jesus is Messiah/Son of God in Christianity, prophet in Islam, not accepted as Messiah in Judaism.",
 "Each tradition's canon governs its account.",
 TUFTS,[],
 [("reference_difference","Shared names, non-identical accounts — map side-by-side, never merge into one story."),
  ("interpretation_difference","Each tradition reads shared texts through its own later revelation/authority.")],V)
add("Cross-tradition","Dharmic","Karma/rebirth/liberation vocabulary","reference_difference",
 "Hinduism, Buddhism, Jainism, Sikhism share concepts (karma, samsara, liberation) with materially different doctrines (self vs no-self, God, path).",
 "Each tradition's texts/teachers.",
 TUFTS,[],
 [("reference_difference","Same words, different systems — the map's job is keeping them distinct while showing the family resemblance.")],U)

# ---------------------------------------------------------------- modes
def show(e):
    trad,branch,item,kind,plain,auth,src,xrefs,diffs,ver = e
    print(f"\n[{'VERIFIED' if ver else 'UNKNOWN'} {VERIFIED_DATE}] {trad} / {branch} — {item}")
    print(f"  kind={kind} | authority/status: {auth}")
    print(f"  {plain}\n  source: {src}")
    if xrefs: print(f"  cross-refs: {'; '.join(xrefs)}")
    for fam,note in diffs: print(f"  ⚠ {fam}: {note}")

def coverage():
    print("="*78)
    print("RELIGION MAP phase 1 — seeded ≠ mapped. Neutral: claims attributed,")
    print("no preaching, no debunking. 'Legitimacy' = recognized by whom.")
    print("="*78)
    ver = sum(1 for e in E if e[-1])
    print(f"\nSeed entries: {len(E)}  verified {ver}  UNKNOWN {len(E)-ver}")
    print("By tradition:", dict(Counter(e[0] for e in E).most_common()))
    print("By kind:     ", dict(Counter(e[3] for e in E).most_common()))
    st = Counter(v[0] for v in LAYERS.values())
    print(f"\nLayers: {len(LAYERS)}  mapped {st.get('mapped',0)}  seeded {st['seeded']}  unmapped {st['unmapped']}")
    print("Pew 2020 anchors: Christians 2.3B/28.8% · Muslims 2.0B/25.6% · unaffiliated 1.9B/24.2% ·")
    print("Hindus 1.2B/14.9% · Buddhists 324M/4.1% · other 172M/2.2% · Jews 14.8M/0.2%")
    diffs = [(e[0]+"/"+e[2],f,n) for e in E for f,n in e[8]]
    print(f"\nDifferences flagged: {len(diffs)}  by family: {dict(Counter(f for _,f,_ in diffs).most_common())}")
    for who,f,n in diffs[:10]: print(f"  ⚠ {who} [{f}]: {n}")
    print("\nUNKNOWN entries (label, don't guess):")
    for e in E:
        if not e[-1]: print(f"  ? {e[0]} / {e[1]} — {e[2]}")

def traditions():
    print("TRADITIONS — one engine, per-tradition pack (like 50-state law packs):")
    print("canon + commentary + law/practice + institutions + history + lived layer.")
    for name,(status,size,src,est,phase) in LAYERS.items():
        print(f"\n[{status:8}] phase {phase} {name}: {size}\n           ingest: {src} | est: {est}")

def layers():
    print("TAXONOMY — kinds of religious authority (no single checker; recognized-by-whom)")
    for k,(where,who,above,test,ingest) in TAXONOMY.items():
        n = sum(1 for e in E if e[3]==k)
        print(f"\n{k} [{n} seeds]\n  lives: {where} | authorized by: {who}\n  outranked by: {above}\n  legitimacy: {test}\n  ingest: {ingest}")
    traditions()

def faults(fam=None):
    print("DIFFERENCE TAXONOMY (neutral 'faults' — where records/readings differ):")
    for f,desc in FAULTS.items():
        n = sum(1 for e in E for ff,_ in e[8] if ff==f)
        print(f"  {f} [{n} flagged]: {desc}")
    print()
    for e in E:
        for f,n in e[8]:
            if fam is None or f==fam:
                print(f"  ⚠ {e[0]}/{e[1]} — {e[2]} [{f}]: {n}")

def domains():
    print("SAME PATTERN, OTHER DOMAINS (Shane: 'and other things'):")
    print("corpus -> typed entries -> checker -> difference list -> plain query.")
    for d,(corpus,checker,fault,ingest) in DOMAINS.items():
        print(f"\n{d}\n  corpus: {corpus}\n  checker: {checker}\n  differences: {fault}\n  ingest: {ingest}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: coverage()
    elif a[0]=="--traditions": traditions()
    elif a[0]=="--layers": layers()
    elif a[0]=="--faults": faults(a[1] if len(a)>1 else None)
    elif a[0]=="--domains": domains()
    else:
        kw = " ".join(a).lower()
        hits = [e for e in E if kw in " ".join(str(x) for x in e).lower()]
        print(f"{len(hits)} entries matching '{kw}'")
        for e in hits: show(e)

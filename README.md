# Religion Map — the law-map pattern applied to religion (and other things)

Built Dec 19, 2026, 1:58 AM EST. Shane: *"You know how we did with the law
couldn't we do that with religion and other things?"*

## The pattern, copied from the law map
Law map (Lexifina-inspired): corpus → typed entries quoting original words →
machine checks → fault list with sources → plain-words query → coverage map
with named gaps. Seeded ≠ mapped. UNKNOWN is a first-class answer.

Religion map: traditions → typed entries (canon, commentary, law code, creed,
liturgy/practice, institution, history/archaeology, oral, lived/folk,
unaffiliated worldview) → difference list with sources → plain query →
coverage honesty.

**The one big difference:** law has a checker — a court/state decides what is
in force. Religion has no single checker. So "legitimacy / in force" here
means **recognized as authoritative by whom**: on whose canon list, affirmed
by which body, actually practiced today where. This tool never grades a faith
true or false. No preaching, no debunking. Claims are attributed
("Christians believe…", "Muslims believe the Qur'an is…"), and where readings
differ, both sides' own accounts are recorded.

## Run it
```
python3 religion_map.py                # coverage + counts + differences
python3 religion_map.py <keyword>      # e.g. canon, prayer, buddhism, karma
python3 religion_map.py --traditions   # per-tradition packs (like state packs)
python3 religion_map.py --layers       # taxonomy + coverage layers/gaps
python3 religion_map.py --faults [fam] # difference taxonomy + flagged items
python3 religion_map.py --domains      # science/medicine/history/language/etc
```

## Phase 1 built (Dec 19, 2026)
- **30 seed entries** (14 verified, 16 UNKNOWN) across Christianity (Catholic/Protestant/Orthodox),
  Islam (Sunni/Shia), Judaism, Hinduism, Buddhism (Theravada/Mahayana),
  Sikhism, Jainism, Daoism, Shinto, Baha'i, Zoroastrianism, Indigenous
  traditions, new religious movements, ancient religions, unaffiliated
  worldviews, plus cross-tradition reference entries (Abrahamic shared
  figures; Dharmic shared vocabulary). Verified/UNKNOWN labeled per entry.
- **Pew 2020 anchors** (2,700+ censuses/surveys, 201 countries):
  Christians 2.3B (28.8%), Muslims 2.0B (25.6%), unaffiliated 1.9B (24.2%),
  Hindus 1.2B (14.9%), Buddhists 324M (4.1%), other religions 172M (2.2%),
  Jews 14.8M (0.2%).
  https://www.pewresearch.org/religion/2025/06/09/how-the-global-religious-landscape-changed-from-2010-to-2020/
- **Primary-source routes** (not summaries of summaries): Sefaria (Jewish
  texts, open), Quran.com / Sunnah.com / Al-Islam (Islam), Vatican (Catholic),
  SuttaCentral / BUDA-BDRC / CBETA / 84000 (Buddhist canons), sacred-texts /
  Muktabodha (Hindu), Baha'i Reference Library — cataloged in university
  guides: https://researchguides.library.tufts.edu/religion/primary-sources
  and http://whittier.libguides.com/c.php?g=118491&p=771774
- **Difference taxonomy** (neutral analog of Lexifina's fault families):
  canon_difference (66 vs 73 vs 81-book Bibles; Pali vs Mahayana canon),
  textual_variant (Septuagint vs Masoretic; Qur'an qira'at Hafs/Warsh),
  translation_difference, internal_tension_as_read (record tradition's own
  resolution too), historical_development, authority_dispute (succession,
  oral law, who interprets), practice_text_gap (lived vs official — the
  "enforcement reality" analog), counting_difference (Pew self-ID vs other
  counts; China/Japan multiple belonging), interpretation_difference,
  reference_difference (shared names, non-identical accounts).

## How it grows (packs, like the 50 states)
One engine, per-tradition pack: canon + commentary + law/practice +
institutions + history + lived layer. Judaism is the template proof
(Sefaria already open/structured, like Indiana was law pack #1 because
Lexifina lacked it). Fleet-parallel: one tradition/branch per node.
Indigenous traditions: sovereignty-respecting, consent-first — record public
self-description only, never closed ceremonial knowledge. Lived/folk layer
is hardest and stays partial forever; UNKNOWN is the honest label.

## And other things — same pattern, other domains (`--domains`)
Science (papers/replications; retractions = fault list), medicine (trials/
guidelines; guideline conflicts), history (primary sources; provenance
checker), language (corpora/dictionaries; usage vs academy), food, music,
geography, genealogy (privacy-gated). Each: corpus → typed entries → a named
checker → difference list → plain query → coverage gaps. Law and religion
are packs #1 and #2 of one bigger thing: **map every human knowledge system
the same honest way.**

## Honest limits
Seeded examples are not coverage. Counts depend on definition/method.
Translation is interpretation. A difference flag is about texts/readings as
recorded, not about truth of faith. Respectful and neutral by design.


Built by Shane Jay and Buddy (an AI). Cross-reference rule: whatever we start, we cross-reference everyone who already did it first.

## License
Code: MIT. Data/map entries: CC0.

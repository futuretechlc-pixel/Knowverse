#!/usr/bin/env python3
"""Generate KNOWVERSE History Kingdom regions 1-10 (data + locales).

Authoritative content source for History R1..R10. Run from the project root:
    python3 tools/gen_history_regions.py
Writes data/kingdoms/history/region01.json .. region10.json and the flat
locale fragment data/l10n_fragments/history.json (same format as
data/l10n.json). It does NOT touch data/l10n.json or data/kingdoms.json;
the coordinator merges the fragment and wires the regions in.

GDD GAP (documented): the GDD/TDD v1.0 defines the History Kingdom
learning outcomes (chronology, civilizations, artifacts, historical
evidence, cultural heritage, cause and effect), the signature
environment (a time museum with respectful, researched environments
inspired by world history), the activity set (Time Traveler, Ancient
Builder, History Detective, Lost Civilization, Artifact Hunter,
Timeline Puzzle, Civilization Match, Historical Quiz, Museum Explorer,
Guardian of Time) and the story (reassemble a broken timeline using
evidence, context and sequence), but it does NOT define per-region
themes for History regions 1-10. The mapping below is therefore the
documented local choice, following the doc's outcome/activity list in
order with rising difficulty, the section 6.2 ten-stage pattern, and
section 6.4 (every stage varies >= 2 dimensions: objective, content
set, interaction, narrative context -- never just a number):

    R1  time_museum       What history is: past/present/future,
                          timelines, old vs new. Keeper of the Museum.
    R2  ancient_egypt     Ancient Egypt: pyramids, the Nile, pharaohs,
                          hieroglyphs. Guardian of the Pyramids.
    R3  ancient_greece    Ancient Greece: Olympics, Athens, myths,
                          democracy. Guardian of Olympus.
    R4  ancient_rome      Ancient Rome: roads, aqueducts, Colosseum,
                          Roman numerals. Guardian of Rome.
    R5  middle_ages       Castles, knights, trade, guilds.
                          Guardian of Castles.
    R6  explorers         Explorers, voyages, trade routes, maps.
                          Guardian of Voyages.
    R7  inventions        Great inventions through time: printing,
                          steam, electricity, flight.
                          Guardian of Inventions.
    R8  world_cultures    World heritage: cultures, festivals,
                          landmarks. Guardian of Heritage.
    R9  artifact_archive  Historical evidence: artifacts, sources,
                          cause and effect. History Detective.
    R10 timeline_tower    Master timeline: mixed mastery of the whole
                          kingdom. Guardian of Time.

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the
Language/Science generators: quiz options and puzzle pieces are literal
data strings. History options are language-neutral where possible
(years like "2560 BCE", counts, place and person names, which are the
same in both languages). Where words are needed, the options ARE the
learning content and the question/hint/explanation locale keys (AR+EN)
make the task clear in both language modes.

FACTS (checked while authoring; approximations worded "about / نحو"):
Great Pyramid built about 2560 BCE; first Olympic Games 776 BCE in
Olympia; Rome founded 753 BCE (legend); printing press about 1440
(Gutenberg); first airplane flight 1903 (Wright brothers); telephone
1876 (Bell); Columbus crossed the Atlantic 1492; Magellan's voyage
1519-1522 circled the world; wheel first used about 3500 BCE;
Eiffel Tower finished 1889; Taj Mahal built about 1632-1653 (about
20 years); Tutankhamun's tomb found 1922; Rosetta Stone found 1799.
Puzzle fractions are framed as counts in the subject ("3 of 4 pots
are painted" -> 3/4); the generator asserts every pair against the
allowed pie set. Number Run rules are framed by a count the child
just computed (a count of pyramids, years, towers, fingers); the
generator asserts the framing count matches the rule.

Modeled on tools/gen_language_regions.py (same L() helper, stage
builders, _place/_completion helpers) and tools/gen_science_regions.py
(same multi-region REGIONS dict).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "history"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="time_museum", name_en="Time Museum",
            name_ar="متحف الزمن", age="7_9", fall=280,
            topic_en="what history is",
            topic_ar="ما التاريخ",
            desc_en="What history is: past, present and future — 10 stages",
            desc_ar="ما التاريخ: الماضي والحاضر والمستقبل — 10 مراحل",
            guardian_en="Keeper of the Museum", guardian_ar="حارس المتحف",
            skill="chronology"),
    2: dict(id="ancient_egypt", name_en="Ancient Egypt",
            name_ar="مصر القديمة", age="7_9", fall=293,
            topic_en="Ancient Egypt",
            topic_ar="مصر القديمة",
            desc_en="Ancient Egypt: pyramids, the Nile, pharaohs and hieroglyphs — 10 stages",
            desc_ar="مصر القديمة: الأهرامات والنيل والفراعنة والهيروغليفية — 10 مراحل",
            guardian_en="Guardian of the Pyramids", guardian_ar="حارس الأهرامات",
            skill="egypt_knowledge"),
    3: dict(id="ancient_greece", name_en="Ancient Greece",
            name_ar="اليونان القديمة", age="7_9", fall=306,
            topic_en="Ancient Greece",
            topic_ar="اليونان القديمة",
            desc_en="Ancient Greece: Olympics, Athens, myths and democracy — 10 stages",
            desc_ar="اليونان القديمة: الألعاب الأولمبية وأثينا والأساطير والديمقراطية — 10 مراحل",
            guardian_en="Guardian of Olympus", guardian_ar="حارس الأولمب",
            skill="greece_knowledge"),
    4: dict(id="ancient_rome", name_en="Ancient Rome",
            name_ar="روما القديمة", age="10_12", fall=319,
            topic_en="Ancient Rome",
            topic_ar="روما القديمة",
            desc_en="Ancient Rome: roads, aqueducts, the Colosseum and Roman numerals — 10 stages",
            desc_ar="روما القديمة: الطرق والقنوات المائية والكولوسيوم والأرقام الرومانية — 10 مراحل",
            guardian_en="Guardian of Rome", guardian_ar="حارس روما",
            skill="rome_knowledge"),
    5: dict(id="middle_ages", name_en="Middle Ages",
            name_ar="العصور الوسطى", age="10_12", fall=332,
            topic_en="the Middle Ages",
            topic_ar="العصور الوسطى",
            desc_en="Middle Ages: castles, knights, trade and guilds — 10 stages",
            desc_ar="العصور الوسطى: القلاع والفرسان والتجارة والنقابات — 10 مراحل",
            guardian_en="Guardian of Castles", guardian_ar="حارس القلاع",
            skill="medieval_knowledge"),
    6: dict(id="explorers", name_en="Explorers",
            name_ar="المستكشفون", age="10_12", fall=345,
            topic_en="explorers and voyages",
            topic_ar="المستكشفون والرحلات",
            desc_en="Explorers: voyages, trade routes and maps — 10 stages",
            desc_ar="المستكشفون: الرحلات وطرق التجارة والخرائط — 10 مراحل",
            guardian_en="Guardian of Voyages", guardian_ar="حارس الرحلات",
            skill="exploration_knowledge"),
    7: dict(id="inventions", name_en="Inventions",
            name_ar="الاختراعات", age="10_12", fall=358,
            topic_en="great inventions",
            topic_ar="الاختراعات العظيمة",
            desc_en="Great inventions: printing, steam, electricity and flight — 10 stages",
            desc_ar="اختراعات عظيمة: الطباعة والبخار والكهرباء والطيران — 10 مراحل",
            guardian_en="Guardian of Inventions", guardian_ar="حارس الاختراعات",
            skill="invention_knowledge"),
    8: dict(id="world_cultures", name_en="World Cultures",
            name_ar="ثقافات العالم", age="10_12", fall=371,
            topic_en="world cultures and heritage",
            topic_ar="ثقافات العالم والتراث",
            desc_en="World heritage: cultures, festivals and landmarks — 10 stages",
            desc_ar="التراث العالمي: الثقافات والمهرجانات والمعالم — 10 مراحل",
            guardian_en="Guardian of Heritage", guardian_ar="حارس التراث",
            skill="heritage_knowledge"),
    9: dict(id="artifact_archive", name_en="Artifact Archive",
            name_ar="أرشيف القطع الأثرية", age="13_14", fall=384,
            topic_en="historical evidence",
            topic_ar="الأدلة التاريخية",
            desc_en="Historical evidence: artifacts, sources, cause and effect — 10 stages",
            desc_ar="الأدلة التاريخية: القطع الأثرية والمصادر والسبب والنتيجة — 10 مراحل",
            guardian_en="History Detective", guardian_ar="المحقق التاريخي",
            skill="artifact_evidence"),
    10: dict(id="timeline_tower", name_en="Timeline Tower",
             name_ar="برج الخط الزمني", age="13_14", fall=397,
             topic_en="the whole History Kingdom",
             topic_ar="مملكة التاريخ كلها",
             desc_en="Master timeline: mixed mastery of the whole kingdom — 10 stages",
             desc_ar="الخط الزمني الرئيسي: مراجعة شاملة لمملكة التاريخ كلها — 10 مراحل",
             guardian_en="Guardian of Time", guardian_ar="حارس الزمن",
             skill="timeline_mastery"),
}

# Number-run rule per region (s04 rule, s08 rule): only even /
# multiple_of_3 / multiple_of_5, framed per region by a count the child
# just computed (checked by check_rule_count).
RUN_RULES = {
    1: ("even", "multiple_of_3"),
    2: ("multiple_of_3", "even"),
    3: ("even", "multiple_of_5"),
    4: ("multiple_of_3", "even"),
    5: ("even", "multiple_of_5"),
    6: ("multiple_of_5", "even"),
    7: ("even", "multiple_of_3"),
    8: ("multiple_of_3", "even"),
    9: ("even", "multiple_of_5"),
    10: ("multiple_of_3", "even"),
}

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 4), (4, 6), (5, 6)]

RESERVED = set("""number_forest addition_valley multiplication_meadow division_river
fraction_cavern decimal_desert geometry_city measure_mountain ratio_rapids
equation_tower discovery_lab matter_lab cell_gardens forces_field
energy_valley star_observatory electricity_lab body_systems
experiment_station machine_observatory letter_garden word_meadow
rhyme_river story_forest grammar_garden translation_town
spelling_mountain reading_river word_workshop tower_of_stories
map_islands continents oceans_seas landforms countries_flags capitals
climate_zones navigation rivers_lakes globe_observatory animal_groups
jungle_canopy savanna ocean_life wetlands polar_region adaptations
food_chains prehistoric_valley ecosystem robot_city sequences algorithms
binary_garden circuits debugging robots ai_explorer digital_safety
digital_observatory color_valley shape_studio patterns drawing_quest
music_garden rhythm_stage sculpture_garden design_studio art_history
festival football_field basketball_court olympics swimming_pool
athletics_track team_games fair_play fitness champions champion_arena
clue_cottage mystery_museum pattern_lane memory_house code_cottage
logic_workshop mystery_observatory puzzle_mansion evidence_lab final_case
sense_garden skeleton muscles heart_mission lungs digestion brain
microbes wellness_machine health_guardian memory_garden pattern_garden
sequence_tower mirror_maze shape_rotation logic_arena attention brain_maze
genius_tournament ultimate_brain""".split())


# ---------------------------------------------------------------- helpers
def count_pairs(counts):
    """Puzzle pairs from (filled, total) counts; asserts the allowed set."""
    pairs = []
    for filled, total in counts:
        assert (filled, total) in ALLOWED_PIES, \
            "no pie for %d/%d" % (filled, total)
        pairs.append(("%d/%d" % (filled, total), filled, total))
    assert len(set(p for p, _, _ in pairs)) == len(pairs), \
        "duplicate pieces %s" % (counts,)
    return pairs


def check_rule_count(rule, n):
    """The number-run rule must match the framing count."""
    if rule == "even":
        assert n % 2 == 0, "rule even but framing count is %d" % n
    elif rule == "multiple_of_3":
        assert n % 3 == 0, "rule multiple_of_3 but framing count is %d" % n
    elif rule == "multiple_of_5":
        assert n % 5 == 0, "rule multiple_of_5 but framing count is %d" % n
    else:
        raise AssertionError("unknown rule %s" % rule)


def vary(q, seed):
    """Rotate a question's options (for review/guardian reuse) so the
    correct answer sits at a different position each time."""
    opts = list(q.options)
    rot = seed % len(opts)
    new_opts = opts[rot:] + opts[:rot]
    ci = (q.correct_index - rot) % len(opts)
    return QSpec(q.text_en, q.text_ar, new_opts, ci, q.skill,
                 q.hint_en, q.hint_ar, q.exp_en, q.exp_ar)


class QSpec:
    """One quiz question; text/hint/explanation authored here."""
    def __init__(self, text_en, text_ar, options, correct_index, skill,
                 hint_en, hint_ar, exp_en, exp_ar):
        assert 0 <= correct_index < len(options), "correct_index out of range"
        assert len(set(options)) == len(options), "dup options %s" % options
        self.text_en, self.text_ar = text_en, text_ar
        self.options = [str(o) for o in options]
        self.correct_index = correct_index
        self.skill = skill
        self.hint_en, self.hint_ar = hint_en, hint_ar
        self.exp_en, self.exp_ar = exp_en, exp_ar


def Q(text_en, text_ar, options, correct_index, skill,
      hint_en, hint_ar, exp_en, exp_ar):
    return QSpec(text_en, text_ar, options, correct_index, skill,
                 hint_en, hint_ar, exp_en, exp_ar)


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Tap the correct answer."),
    2: ("Count what the past left behind", "Count the objects in each group, then match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use history in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer history puzzles", "Count carefully, match the fractions, then answer the follow-up question."),
    8: ("A fast history challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("عُدّ ما تركه الماضي", "عُدّ الأشياء في كل مجموعة، ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدم التاريخ في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز التاريخ الأطول", "عُدّ بعناية، وطابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع في التاريخ", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
    9: ("مراجعة {t}", "مراجعة مختلطة للمنطقة كلها. أنت تعرف هذا!"),
    10: ("واجه {g}", "{g} بانتظارك! أجب جيداً لتفوز بالمنطقة."),
}


def _stage_texts(r, seq, instruction_override=None):
    meta = REGIONS[r]
    obj_en, inst_en = _PURPOSE[seq]
    obj_ar, inst_ar = _PURPOSE_AR[seq]
    obj_en = obj_en.format(t=meta["topic_en"], g=meta["guardian_en"])
    inst_en = inst_en.format(t=meta["topic_en"], g=meta["guardian_en"])
    obj_ar = obj_ar.format(t=meta["topic_ar"], g=meta["guardian_ar"])
    inst_ar = inst_ar.format(t=meta["topic_ar"], g=meta["guardian_ar"])
    if instruction_override:
        inst_en, inst_ar = instruction_override
    return obj_en, inst_en, obj_ar, inst_ar


_DIFF = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 2, 8: 3, 9: 2, 10: 3}


def _difficulty(r, seq):
    # Section 6.2 base difficulty + (region_number - 1), capped at 5.
    return min(5, _DIFF[seq] + (r - 1))


def _completion(n_questions):
    # Mirrors Language/Science generators: 4Q -> 3, 5Q -> 4, 6Q -> 4.
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def _lk(r, seq, suffix):
    return "STAGE.HISTORY.R%d.S%02d.%s" % (r, seq, suffix)


def quiz_stage(r, seq, questions, skills):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    qs = []
    for i, q in enumerate(questions, start=1):
        L(_lk(r, seq, "Q%d.TEXT" % i), q.text_en, q.text_ar)
        L(_lk(r, seq, "Q%d.HINT" % i), q.hint_en, q.hint_ar)
        L(_lk(r, seq, "Q%d.EXPLANATION" % i), q.exp_en, q.exp_ar)
        qs.append({"id": "q%d" % i, "text_key": _lk(r, seq, "Q%d.TEXT" % i),
                   "hint_key": _lk(r, seq, "Q%d.HINT" % i),
                   "explanation_key": _lk(r, seq, "Q%d.EXPLANATION" % i),
                   "options": q.options, "correct_index": q.correct_index,
                   "skill": q.skill})
    lk = {"objective": _lk(r, seq, "OBJECTIVE"),
          "instruction": _lk(r, seq, "INSTRUCTION")}
    mech = {"allow_hint": True}
    reward = "standard_stage"
    if seq == 10:
        mech["guardian"] = True
        reward = "guardian_stage"
        lk["guardian"] = _lk(r, 10, "GUARDIAN")
        lk["guardian_defeated"] = _lk(r, 10, "GUARDIAN_DEFEATED")
        meta = REGIONS[r]
        L(_lk(r, 10, "GUARDIAN"), meta["guardian_en"], meta["guardian_ar"])
        L(_lk(r, 10, "GUARDIAN_DEFEATED"),
          "You defeated the %s! The broken timeline is whole again!" % meta["guardian_en"],
          "هزمت %s! الخط الزمني المكسور أصبح كاملاً من جديد!" % meta["guardian_ar"])
    return {"stage_id": "history_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "quiz", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": lk, "mechanic": mech,
            "content": {"questions": qs},
            "completion": _completion(len(qs)),
            "reward_policy": reward, "content_version": 1}


def puzzle_stage(r, seq, pairs, skills, followup=None, instruction_override=None):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq, instruction_override)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    for piece, filled, total in pairs:
        assert (filled, total) in ALLOWED_PIES, "no such pie: %d/%d" % (filled, total)
        assert 0 <= filled <= total and total >= 1, "bad pie target %s" % (piece,)
    assert len(pairs) >= 2, "puzzle needs >= 2 pairs"
    assert len(set(p for p, _, _ in pairs)) == len(pairs), "duplicate pieces"
    content = {"pairs": [{"piece": p, "target": {"filled": f, "total": t}}
                         for (p, f, t) in pairs]}
    if followup is not None:
        text_en, text_ar, options, ci = followup
        assert len(set(options)) == len(options), "dup followup options"
        assert 0 <= ci < len(options), "followup correct_index out of range"
        L(_lk(r, seq, "FOLLOWUP.TEXT"), text_en, text_ar)
        content["followup"] = {"text_key": _lk(r, seq, "FOLLOWUP.TEXT"),
                               "options": [str(o) for o in options],
                               "correct_index": ci}
    n = len(pairs) + (1 if followup else 0)
    return {"stage_id": "history_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content, "completion": _completion(n),
            "reward_policy": "standard_stage", "content_version": 1}


EVEN_ITEMS = [2, 5, 8, 3, 12, 7, 20, 9, 14, 6]
MULT3_ITEMS = [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6]
MULT5_ITEMS = [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3]
RULE_ITEMS = {"even": EVEN_ITEMS, "multiple_of_3": MULT3_ITEMS,
              "multiple_of_5": MULT5_ITEMS}


def run_stage(r, seq, rule, count, need_correct, rule_en, rule_ar, skills):
    check_rule_count(rule, count)
    assert RUN_RULES[r][0 if seq == 4 else 1] == rule, \
        "r%d s%d rule %s != planned %s" % (r, seq, rule, RUN_RULES[r])
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    L(_lk(r, seq, "RULE"), rule_en, rule_ar)
    assert rule in RULE_ITEMS, "unknown rule %s" % rule
    items = RULE_ITEMS[rule]
    good = sum(1 for it in items
               if (rule == "even" and it % 2 == 0)
               or (rule == "multiple_of_3" and it % 3 == 0)
               or (rule == "multiple_of_5" and it % 5 == 0))
    assert len(items) >= 6 and good >= need_correct, \
        "run stage r%d s%d: only %d good items, need %d" % (r, seq, good, need_correct)
    fall = REGIONS[r]["fall"] + (40.0 if seq == 8 else 0.0)
    return {"stage_id": "history_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "number_run", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "fall_speed_base": float(fall)},
            "content": {"rule": rule, "rule_key": _lk(r, seq, "RULE"),
                        "items": items, "need_correct": need_correct},
            "completion": {"minimum_correct": need_correct,
                           "required_actions": need_correct + 1},
            "reward_policy": "standard_stage", "content_version": 1}



# ================================================================ REGION 1
def region1():
    r = 1
    q01 = [
        Q("What is history?",
          "ما التاريخ؟",
          ["The story of the past", "A kind of food", "A new game", "A type of car"],
          0, "chronology",
          "History is about things that happened before today.",
          "التاريخ يتحدث عن أشياء حدثت قبل اليوم.",
          "History is the story of the past — what people did long ago.",
          "التاريخ هو قصة الماضي — ما فعله الناس منذ زمن بعيد."),
        Q("Which of these is from long ago?",
          "أي مما يلي من زمن بعيد؟",
          ["A stone castle", "A smartphone", "A tablet computer", "A laptop"],
          0, "chronology",
          "Think about which one people used hundreds of years ago.",
          "فكّر في أي شيء استخدمه الناس منذ مئات السنين.",
          "A stone castle is from long ago. Phones, tablets and laptops are new.",
          "القلعة الحجرية من زمن بعيد. أما الهواتف والأجهزة اللوحية والحواسيب فجديدة."),
        Q("What does a timeline show?",
          "ماذا يُظهر الخط الزمني؟",
          ["The order of events in time", "The weather today", "A shopping list", "A recipe"],
          0, "timeline_reading",
          "A timeline puts events in the order they happened.",
          "الخط الزمني يضع الأحداث بالترتيب الذي حدثت فيه.",
          "A timeline shows the order of events in time — what came first, next and last.",
          "الخط الزمني يُظهر ترتيب الأحداث في الزمن — ما جاء أولاً ثم بعد ذلك ثم أخيراً."),
        Q("Which came first?",
          "أي مما يلي جاء أولاً؟",
          ["Dinosaurs", "Cars", "Airplanes", "Telephones"],
          0, "chronology",
          "Dinosaurs lived millions of years before cars or phones.",
          "عاشت الديناصورات قبل السيارات والهواتف بملايين السنين.",
          "Dinosaurs came first — they lived long before cars, airplanes or telephones.",
          "الديناصورات جاءت أولاً — فقد عاشت قبل السيارات والطائرات والهواتف بزمن طويل."),
    ]
    s01 = quiz_stage(r, 1, q01, ["chronology"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 3), (1, 2), (1, 6)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "In the museum case there are 4 old coins: 3 are made of gold. "
                           "3 old keys: 2 are made of iron. "
                           "2 old maps: 1 is torn. "
                           "6 old books: 1 is open. "
                           "Match each fraction to the pie that shows it.",
                           "في صندوق المتحف 4 عملات قديمة: 3 منها مصنوعة من الذهب. "
                           "و3 مفاتيح قديمة: 2 منها مصنوعة من الحديد. "
                           "وخريطتان قديمتان: 1 منهما ممزقة. "
                           "و6 كتب قديمة: 1 منها مفتوح. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("Which word means 'a long time ago'?",
          "أي كلمة تعني «منذ زمن بعيد»؟",
          ["Ancient", "Tomorrow", "Next week", "Today"],
          0, "chronology",
          "Ancient means very old — from long ago.",
          "كلمة «Ancient» تعني قديم جداً — من زمن بعيد.",
          "'Ancient' means from a long time ago.",
          "كلمة «Ancient» تعني من زمن بعيد."),
        Q("What do we call something made long ago that people keep in a museum?",
          "ماذا نسمي شيئاً صُنع منذ زمن بعيد ويحتفظ به الناس في المتحف؟",
          ["An artifact", "A toy", "A snack", "A new shoe"],
          0, "artifact_evidence",
          "An artifact is an old object that tells us about the past.",
          "القطعة الأثرية شيء قديم يخبرنا عن الماضي.",
          "It is an artifact — an object made long ago that people keep to learn from.",
          "إنها قطعة أثرية — شيء صُنع منذ زمن بعيد ويحتفظ به الناس ليتعلموا منه."),
        Q("Which one is the present?",
          "أي مما يلي هو الحاضر؟",
          ["Today", "100 years ago", "100 years from now", "Long ago"],
          0, "chronology",
          "The present is the time we are living in now.",
          "الحاضر هو الزمن الذي نعيش فيه الآن.",
          "Today is the present. Long ago is the past, and the future has not happened yet.",
          "اليوم هو الحاضر. أما «منذ زمن بعيد» فهو الماضي، والمستقبل لم يحدث بعد."),
        Q("What helps us learn about the past?",
          "ما الذي يساعدنا على التعلم عن الماضي؟",
          ["Old objects and stories", "A new phone", "Tomorrow's news", "A magic trick"],
          0, "artifact_evidence",
          "Old objects and stories from the past teach us about it.",
          "الأشياء والقصص القديمة من الماضي تعلّمنا عنه.",
          "Old objects and stories help us learn about the past.",
          "الأشياء والقصص القديمة تساعدنا على التعلم عن الماضي."),
    ]
    s03 = quiz_stage(r, 3, q03, ["chronology", "artifact_evidence"])

    s04 = run_stage(r, 4, "even", 6, 5,
                    "Catch the even numbers! Count the pictures on the timeline: there are 6 — and 6 is even.",
                    "اجمع الأعداد الزوجية! عُدّ الصور على الخط الزمني: هناك 6 صور — والعدد 6 زوجي.",
                    ["number_sense", "chronology"])

    q05_new = Q("Which came first, the wheel or the airplane?",
                "أي مما يلي جاء أولاً: العجلة أم الطائرة؟",
                ["The wheel", "The airplane", "They came together", "Neither came first"],
                0, "chronology",
                "The wheel was first used about 3500 BCE; the airplane first flew in 1903.",
                "استُخدمت العجلة لأول مرة نحو عام 3500 قبل الميلاد؛ أما الطائرة فطارت لأول مرة عام 1903.",
                "The wheel came first — about 3500 BCE, thousands of years before the airplane in 1903.",
                "العجلة جاءت أولاً — نحو عام 3500 قبل الميلاد، أي قبل الطائرة عام 1903 بآلاف السنين.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[2], 1), q05_new],
                     ["chronology", "artifact_evidence"])

    q06 = [
        Q("Why do museums keep old objects?",
          "لماذا تحتفظ المتاحف بالأشياء القديمة؟",
          ["So we can learn from the past", "So they can be thrown away",
           "So they stay secret", "So they become new"],
          0, "historical_reasoning",
          "Old objects teach us how people lived long ago.",
          "الأشياء القديمة تعلّمنا كيف عاش الناس منذ زمن بعيد.",
          "Museums keep old objects so we can learn from the past.",
          "تحتفظ المتاحف بالأشياء القديمة حتى نتعلم من الماضي."),
        Q("Why do we put events in order on a timeline?",
          "لماذا نضع الأحداث بالترتيب على الخط الزمني؟",
          ["To see what happened first", "To make them longer",
           "To hide them", "To change the past"],
          0, "historical_reasoning",
          "Order shows us what happened first, next and last.",
          "الترتيب يُظهر لنا ما حدث أولاً ثم بعد ذلك ثم أخيراً.",
          "A timeline puts events in order so we can see what happened first.",
          "الخط الزمني يضع الأحداث بالترتيب حتى نرى ما حدث أولاً."),
        Q("Why is a photo of your grandparents as children history?",
          "لماذا تُعد صورة أجدادك وهم أطفال تاريخاً؟",
          ["It shows the past", "It shows tomorrow", "It is a new photo", "It shows the future"],
          0, "historical_reasoning",
          "The photo was taken long ago — it shows the past.",
          "التُقطت الصورة منذ زمن بعيد — إنها تُظهر الماضي.",
          "The photo shows the past: your grandparents as children, long ago.",
          "الصورة تُظهر الماضي: أجدادك وهم أطفال، منذ زمن بعيد."),
        Q("Why do historians ask questions about old objects?",
          "لماذا يسأل المؤرخون أسئلة عن الأشياء القديمة؟",
          ["To find out what life was like", "To make the objects newer",
           "To sell the objects", "To forget the past"],
          0, "historical_reasoning",
          "Questions help us learn what life was like long ago.",
          "الأسئلة تساعدنا على معرفة كيف كانت الحياة منذ زمن بعيد.",
          "Historians ask questions about old objects to find out what life was like.",
          "يسأل المؤرخون أسئلة عن الأشياء القديمة ليعرفوا كيف كانت الحياة."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(3, 4), (2, 4), (4, 4)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many fourths of the old pots are painted?",
                                 "كم ربعاً من القدور القديمة ملوّن؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "4 old pots: 3 are painted. "
                           "4 old tools: 2 are made of stone. "
                           "4 old crowns: 4 are gold. "
                           "Match the fractions, then answer the question.",
                           "4 قدور قديمة: 3 منها ملوّنة. "
                           "و4 أدوات قديمة: 2 منها مصنوعة من الحجر. "
                           "و4 تيجان قديمة: 4 منها ذهبية. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 3, 6,
                    "Catch the multiples of 3! The museum has 3 old keys — and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! في المتحف 3 مفاتيح قديمة — والعدد 3 من مضاعفات العدد 3.",
                    ["number_sense", "chronology"])

    q09_new = Q("What comes after the past?",
                "ماذا يأتي بعد الماضي؟",
                ["The present", "Long ago", "Ancient times", "The dinosaurs"],
                0, "chronology",
                "Time goes: past, then present, then future.",
                "الزمن يسير هكذا: الماضي، ثم الحاضر، ثم المستقبل.",
                "The present comes after the past — and the future comes after the present.",
                "الحاضر يأتي بعد الماضي — والمستقبل يأتي بعد الحاضر.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[1], 3),
                            vary(q03[3], 2), vary(q06[0], 1), q09_new],
                     ["chronology", "artifact_evidence", "historical_reasoning"])

    q10_new = Q("Which of these is a timeline?",
                "أي مما يلي خط زمني؟",
                ["A line of events in order", "A list of foods",
                 "A picture of a car", "A song about the sea"],
                0, "timeline_reading",
                "A timeline is a line that shows events in order.",
                "الخط الزمني خط يُظهر الأحداث بالترتيب.",
                "A timeline is a line of events in order.",
                "الخط الزمني هو خط للأحداث بالترتيب.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[2], 3), vary(q06[1], 2), q10_new],
                     ["chronology", "timeline_reading", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
def region2():
    r = 2
    q01 = [
        Q("Which river helped farmers in Ancient Egypt?",
          "أي نهر ساعد المزارعين في مصر القديمة؟",
          ["The Nile", "The Danube", "The Amazon", "The Thames"],
          0, "egypt_knowledge",
          "Egypt's great river flows through the desert.",
          "نهر مصر العظيم يجري عبر الصحراء.",
          "The Nile helped farmers in Ancient Egypt.",
          "نهر النيل ساعد المزارعين في مصر القديمة."),
        Q("What are the pyramids?",
          "ما الأهرامات؟",
          ["Tombs for pharaohs", "Houses for farmers", "Shops for traders", "Schools for children"],
          0, "egypt_knowledge",
          "Pyramids were built as tombs for kings.",
          "بُنيت الأهرامات كمقابر للملوك.",
          "The pyramids are tombs for pharaohs — the kings of Egypt.",
          "الأهرامات مقابر للفراعنة — ملوك مصر."),
        Q("Who was a pharaoh?",
          "من كان الفرعون؟",
          ["A king of Egypt", "A Roman soldier", "A Greek sailor", "A castle knight"],
          0, "egypt_knowledge",
          "A pharaoh was the king who ruled Egypt.",
          "الفرعون هو الملك الذي حكم مصر.",
          "A pharaoh was a king of Egypt.",
          "الفرعون كان ملكاً لمصر."),
        Q("What did Egyptians write with?",
          "بماذا كتب المصريون القدماء؟",
          ["Hieroglyphs", "Roman numerals", "Letters on a keyboard", "Smoke signals"],
          0, "egypt_knowledge",
          "Egyptians wrote with pictures called hieroglyphs.",
          "كتب المصريون بصور تُسمى الهيروغليفية.",
          "Egyptians wrote with hieroglyphs — pictures that stand for words and sounds.",
          "كتب المصريون بالهيروغليفية — صور ترمز إلى كلمات وأصوات."),
    ]
    s01 = quiz_stage(r, 1, q01, ["egypt_knowledge"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 3), (1, 2), (1, 5)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 statues: 3 are made of stone. "
                           "3 pots: 2 are painted. "
                           "2 crowns: 1 is gold. "
                           "5 scrolls: 1 is open. "
                           "Match each fraction to the pie that shows it.",
                           "4 تماثيل: 3 منها مصنوعة من الحجر. "
                           "و3 قدور: 2 منها ملوّنة. "
                           "وتاجان: 1 منهما ذهبي. "
                           "و5 لفائف: 1 منها مفتوحة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("About when was the Great Pyramid built?",
          "متى بُني الهرم الأكبر تقريباً؟",
          ["About 2560 BCE", "About 1903", "About 1440", "About 776 BCE"],
          0, "chronology",
          "The Great Pyramid is more than 4500 years old.",
          "عمر الهرم الأكبر أكثر من 4500 سنة.",
          "The Great Pyramid was built about 2560 BCE.",
          "بُني الهرم الأكبر نحو عام 2560 قبل الميلاد."),
        Q("What did the Nile's floods leave behind?",
          "ماذا خلّفت فيضانات النيل وراءها؟",
          ["Rich soil for farming", "Snow", "Sand for building roads", "Salt for cooking"],
          0, "egypt_knowledge",
          "The floods left dark, rich soil that helped crops grow.",
          "خلّفت الفيضانات تربة داكنة خصبة ساعدت المحاصيل على النمو.",
          "The Nile's floods left rich soil for farming.",
          "خلّفت فيضانات النيل تربة خصبة للزراعة."),
        Q("What is a hieroglyph?",
          "ما الهيروغليفية؟",
          ["A picture that stands for a word or sound", "A kind of pyramid",
           "A boat on the Nile", "A gold crown"],
          0, "egypt_knowledge",
          "Hieroglyphs are pictures used as writing.",
          "الهيروغليفية صور تُستخدم للكتابة.",
          "A hieroglyph is a picture that stands for a word or a sound.",
          "الهيروغليفية صورة ترمز إلى كلمة أو صوت."),
        Q("Where is Egypt?",
          "أين تقع مصر؟",
          ["In Africa", "In South America", "In Australia", "In Antarctica"],
          0, "egypt_knowledge",
          "Egypt is in the north-east of Africa.",
          "تقع مصر في شمال شرق أفريقيا.",
          "Egypt is in Africa.",
          "تقع مصر في أفريقيا."),
    ]
    s03 = quiz_stage(r, 3, q03, ["egypt_knowledge", "chronology"])

    s04 = run_stage(r, 4, "multiple_of_3", 3, 5,
                    "Catch the multiples of 3! There are 3 big pyramids at Giza — and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! هناك 3 أهرامات كبيرة في الجيزة — والعدد 3 من مضاعفات العدد 3.",
                    ["number_sense", "egypt_knowledge"])

    q05_new = Q("Which animal did Egyptians see along the Nile?",
                "أي حيوان رآه المصريون على ضفاف النيل؟",
                ["A crocodile", "A penguin", "A polar bear", "A panda"],
                0, "egypt_knowledge",
                "Crocodiles live in the Nile.",
                "تعيش التماسيح في نهر النيل.",
                "Egyptians saw crocodiles along the Nile.",
                "رأى المصريون التماسيح على ضفاف النيل.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["egypt_knowledge", "chronology"])

    q06 = [
        Q("Why did Egyptians build pyramids near the Nile?",
          "لماذا بنى المصريون الأهرامات قرب النيل؟",
          ["The river carried the heavy stones", "The river was the only road",
           "The pyramids needed water to stand", "The Nile hid the pyramids"],
          0, "historical_reasoning",
          "Heavy stones could travel by boat on the river.",
          "كان يمكن نقل الحجارة الثقيلة بالقوارب على النهر.",
          "The Nile carried the heavy stones by boat to the building site.",
          "كان النيل ينقل الحجارة الثقيلة بالقوارب إلى موقع البناء."),
        Q("Why do we study hieroglyphs?",
          "لماذا ندرس الهيروغليفية؟",
          ["They tell us what Egyptians thought and did", "They are the prettiest pictures",
           "They are easy to draw", "They hide gold"],
          0, "historical_reasoning",
          "Writing tells us what people thought and did.",
          "الكتابة تخبرنا بما فكّر فيه الناس وما فعلوه.",
          "Hieroglyphs tell us what Egyptians thought and did.",
          "الهيروغليفية تخبرنا بما فكّر فيه المصريون وما فعلوه."),
        Q("Why was the Nile important for farming?",
          "لماذا كان النيل مهماً للزراعة؟",
          ["Its floods left rich soil", "Its water was salty",
           "It never flooded", "It froze every winter"],
          0, "historical_reasoning",
          "Floods left soil that helped crops grow.",
          "خلّفت الفيضانات تربة ساعدت المحاصيل على النمو.",
          "The Nile's floods left rich soil, so crops grew well.",
          "خلّفت فيضانات النيل تربة خصبة، فكانت المحاصيل تنمو جيداً."),
        Q("Why was a pharaoh important?",
          "لماذا كان الفرعون مهماً؟",
          ["The pharaoh was the king who ruled Egypt", "The pharaoh built all the boats",
           "The pharaoh was a farmer", "The pharaoh wrote all the books"],
          0, "historical_reasoning",
          "The pharaoh was the ruler of the whole land.",
          "كان الفرعون حاكم البلاد كلها.",
          "The pharaoh was the king who ruled Egypt.",
          "كان الفرعون الملك الذي حكم مصر."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(5, 6), (2, 4), (1, 3)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the amulets are blue?",
                                 "كم سُدساً من التمائم أزرق؟",
                                 ["4", "5", "3", "2"], 1),
                       instruction_override=(
                           "6 amulets: 5 are made of blue stone. "
                           "4 jars: 2 are full of grain. "
                           "3 scarabs: 1 is gold. "
                           "Match the fractions, then answer the question.",
                           "6 تمائم: 5 منها مصنوعة من حجر أزرق. "
                           "و4 جرار: 2 منها مليئة بالحبوب. "
                           "و3 جعارين: 1 منها ذهبي. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 4, 6,
                    "Catch the even numbers! Count the sides of a pyramid's base: 4 sides — and 4 is even.",
                    "اجمع الأعداد الزوجية! عُدّ أضلاع قاعدة الهرم: 4 أضلاع — والعدد 4 زوجي.",
                    ["number_sense", "egypt_knowledge"])

    q09_new = Q("What did Egyptian builders use to move heavy stones?",
                "ماذا استخدم البنّاؤون المصريون لنقل الحجارة الثقيلة؟",
                ["Boats on the Nile", "Airplanes", "Trains", "Cars"],
                0, "egypt_knowledge",
                "The Nile was the best way to move heavy stones.",
                "كان النيل أفضل وسيلة لنقل الحجارة الثقيلة.",
                "Egyptian builders moved heavy stones on boats on the Nile.",
                "نقل البنّاؤون المصريون الحجارة الثقيلة على قوارب في النيل.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["egypt_knowledge", "historical_reasoning"])

    q10_new = Q("Tutankhamun was a...",
                "كان توت عنخ آمون...",
                ["Pharaoh", "Roman emperor", "Greek athlete", "Castle knight"],
                0, "egypt_knowledge",
                "Tutankhamun was a young king of Egypt; his tomb was found in 1922.",
                "كان توت عنخ آمون ملكاً شاباً لمصر؛ وقد عُثر على مقبرته عام 1922.",
                "Tutankhamun was a pharaoh of Egypt.",
                "كان توت عنخ آمون فرعوناً لمصر.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["egypt_knowledge", "chronology", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    q01 = [
        Q("Where were the first Olympic Games held?",
          "أين أُقيمت الألعاب الأولمبية الأولى؟",
          ["Olympia, in Greece", "Rome, in Italy", "Cairo, in Egypt", "London, in England"],
          0, "greece_knowledge",
          "The Games were held in Olympia, a place in Greece.",
          "أُقيمت الألعاب في أولمبيا، وهي مكان في اليونان.",
          "The first Olympic Games were held in Olympia, in Greece.",
          "أُقيمت الألعاب الأولمبية الأولى في أولمبيا، في اليونان."),
        Q("About when were the first Olympic Games?",
          "متى أُقيمت الألعاب الأولمبية الأولى تقريباً؟",
          ["776 BCE", "1903", "1440", "753 BCE"],
          0, "chronology",
          "The first Games were almost 2800 years ago.",
          "أُقيمت الألعاب الأولى قبل نحو 2800 سنة.",
          "The first Olympic Games were about 776 BCE.",
          "أُقيمت الألعاب الأولمبية الأولى نحو عام 776 قبل الميلاد."),
        Q("Which city is the home of democracy?",
          "أي مدينة هي موطن الديمقراطية؟",
          ["Athens", "Rome", "Cairo", "Sparta"],
          0, "greece_knowledge",
          "In Athens, citizens voted to choose their leaders.",
          "في أثينا كان المواطنون يصوّتون لاختيار قادتهم.",
          "Democracy began in Athens.",
          "بدأت الديمقراطية في أثينا."),
        Q("Who is Zeus in Greek stories?",
          "من هو زيوس في القصص اليونانية؟",
          ["The king of the gods", "A Roman emperor", "A pharaoh", "A knight"],
          0, "greece_knowledge",
          "Zeus was the most powerful god in Greek myths.",
          "كان زيوس أقوى الآلهة في الأساطير اليونانية.",
          "Zeus is the king of the gods in Greek stories.",
          "زيوس هو ملك الآلهة في القصص اليونانية."),
    ]
    s01 = quiz_stage(r, 1, q01, ["greece_knowledge"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 6), (1, 2), (1, 5)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 laurel crowns: 3 are made of olive leaves. "
                           "6 columns: 2 are broken. "
                           "2 statues: 1 is marble. "
                           "5 torches: 1 is lit. "
                           "Match each fraction to the pie that shows it.",
                           "4 أكاليل غار: 3 منها مصنوعة من أوراق الزيتون. "
                           "و6 أعمدة: 2 منها مكسورة. "
                           "وتمثالان: 1 منهما من الرخام. "
                           "و5 مشاعل: 1 منها مضاء. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("What did athletes win at the ancient Olympics?",
          "ماذا كان يفوز به الرياضيون في الألعاب الأولمبية القديمة؟",
          ["A crown of olive leaves", "A gold medal", "A trophy cup", "A silver coin"],
          0, "greece_knowledge",
          "Winners received a crown made from olive leaves.",
          "كان الفائزون يحصلون على تاج مصنوع من أوراق الزيتون.",
          "Athletes won a crown of olive leaves — gold medals came much later.",
          "كان الرياضيون يفوزون بتاج من أوراق الزيتون — أما الميداليات الذهبية فجاءت بعد ذلك بكثير."),
        Q("What is the Parthenon?",
          "ما البارثينون؟",
          ["A temple in Athens", "A castle in Rome", "A pyramid in Egypt", "A ship in Greece"],
          0, "greece_knowledge",
          "The Parthenon is a famous temple on a hill in Athens.",
          "البارثينون معبد مشهور على تل في أثينا.",
          "The Parthenon is a temple in Athens.",
          "البارثينون معبد في أثينا."),
        Q("Athens was named after which goddess?",
          "سُميت أثينا على اسم أي إلهة؟",
          ["Athena", "Hera", "Artemis", "Demeter"],
          0, "greece_knowledge",
          "The city was named after Athena, goddess of wisdom.",
          "سُميت المدينة على اسم أثينا، إلهة الحكمة.",
          "Athens was named after Athena.",
          "سُميت أثينا على اسم الإلهة أثينا."),
        Q("What did Greeks build to watch plays and games?",
          "ماذا بنى اليونانيون لمشاهدة المسرحيات والألعاب؟",
          ["Theatres and stadiums", "Pyramids", "Castles", "Aqueducts"],
          0, "greece_knowledge",
          "Greeks built open-air theatres and stadiums.",
          "بنى اليونانيون مسارح وملاعب في الهواء الطلق.",
          "Greeks built theatres and stadiums.",
          "بنى اليونانيون المسارح والملاعب."),
    ]
    s03 = quiz_stage(r, 3, q03, ["greece_knowledge"])

    s04 = run_stage(r, 4, "even", 776, 5,
                    "Catch the even numbers! The first Olympic Games were in 776 BCE — and 776 is even.",
                    "اجمع الأعداد الزوجية! أُقيمت الألعاب الأولمبية الأولى عام 776 قبل الميلاد — والعدد 776 زوجي.",
                    ["number_sense", "chronology"])

    q05_new = Q("Which sea is Greece next to?",
                "أي بحر يقع بجانب اليونان؟",
                ["The Mediterranean Sea", "The Red Sea", "The North Sea", "The Black Sea"],
                0, "greece_knowledge",
                "Greece is in the south of Europe, by the Mediterranean.",
                "تقع اليونان في جنوب أوروبا، بجانب البحر المتوسط.",
                "Greece is next to the Mediterranean Sea.",
                "تقع اليونان بجانب البحر المتوسط.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["greece_knowledge", "chronology"])

    q06 = [
        Q("Why did Greeks hold the Olympic Games?",
          "لماذا أقام اليونانيون الألعاب الأولمبية؟",
          ["To honour Zeus and celebrate sport", "To choose a new king",
           "To build a new city", "To trade olive oil"],
          0, "historical_reasoning",
          "The Games were a festival for Zeus, with sport at its heart.",
          "كانت الألعاب مهرجاناً لزيوس، والرياضة في قلبها.",
          "Greeks held the Olympic Games to honour Zeus and celebrate sport.",
          "أقام اليونانيون الألعاب الأولمبية تكريماً لزيوس واحتفالاً بالرياضة."),
        Q("Why is Athens important in history?",
          "لماذا تُعد أثينا مهمة في التاريخ؟",
          ["Democracy began there", "The pyramids were built there",
           "The printing press was made there", "The first airplane flew there"],
          0, "historical_reasoning",
          "Athens was where people first voted to rule themselves.",
          "كانت أثينا المكان الذي صوّت فيه الناس لأول مرة ليحكموا أنفسهم.",
          "Athens is important because democracy began there.",
          "أثينا مهمة لأن الديمقراطية بدأت فيها."),
        Q("Why do we still tell Greek myths?",
          "لماذا ما زلنا نروي الأساطير اليونانية؟",
          ["They teach us about Greek beliefs and heroes", "They are true stories about kings",
           "They tell us how to build pyramids", "They are maps of Greece"],
          0, "historical_reasoning",
          "Myths are stories that show what Greeks believed.",
          "الأساطير قصص تُظهر ما آمن به اليونانيون.",
          "We still tell Greek myths because they teach us about Greek beliefs and heroes.",
          "ما زلنا نروي الأساطير اليونانية لأنها تعلّمنا عن معتقدات اليونانيين وأبطالهم."),
        Q("Why did Greek athletes train hard?",
          "لماذا كان الرياضيون اليونانيون يتدربون بجد؟",
          ["To win honour for their city", "To become pharaohs",
           "To build temples", "To sail to Rome"],
          0, "historical_reasoning",
          "Winning brought honour to the athlete's whole city.",
          "كان الفوز يجلب الشرف لمدينة الرياضي كلها.",
          "Greek athletes trained hard to win honour for their city.",
          "كان الرياضيون اليونانيون يتدربون بجد ليفوزوا بالشرف لمدينتهم."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(2, 3), (1, 4), (4, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the helmets are bronze?",
                                 "كم سُدساً من الخوذات برونزي؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "3 shields: 2 are round. "
                           "4 vases: 1 is painted red. "
                           "6 helmets: 4 are bronze. "
                           "Match the fractions, then answer the question.",
                           "3 دروع: 2 منها مستديرة. "
                           "و4 مزهرية: 1 منها مطلية بالأحمر. "
                           "و6 خوذات: 4 منها برونزية. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, 6,
                    "Catch the multiples of 5! Count the Olympic rings: 5 rings — and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! عُدّ حلقات الأولمبياد: 5 حلقات — والعدد 5 من مضاعفات العدد 5.",
                    ["number_sense", "greece_knowledge"])

    q09_new = Q("What did the ancient Olympics NOT have?",
                "ما الذي لم يكن موجوداً في الألعاب الأولمبية القديمة؟",
                ["Gold medals", "Running races", "Wrestling", "Olive crowns"],
                0, "greece_knowledge",
                "Ancient winners got olive crowns, not gold medals.",
                "كان الفائزون القدماء يحصلون على أكاليل الزيتون، وليس الميداليات الذهبية.",
                "The ancient Olympics did not have gold medals — winners got olive crowns.",
                "لم تكن هناك ميداليات ذهبية في الألعاب الأولمبية القديمة — كان الفائزون يحصلون على أكاليل الزيتون.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["greece_knowledge", "historical_reasoning"])

    q10_new = Q("The Olympic Games began in Greece about...",
                "بدأت الألعاب الأولمبية في اليونان نحو عام...",
                ["776 BCE", "776 CE", "1903", "1440"],
                0, "chronology",
                "The first Games were in 776 BCE — before year 1.",
                "أُقيمت الألعاب الأولى عام 776 قبل الميلاد — أي قبل السنة الأولى.",
                "The Olympic Games began about 776 BCE.",
                "بدأت الألعاب الأولمبية نحو عام 776 قبل الميلاد.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["greece_knowledge", "chronology", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    q01 = [
        Q("About when was Rome founded?",
          "متى تأسست روما تقريباً؟",
          ["753 BCE", "776 BCE", "1440", "1903"],
          0, "chronology",
          "Rome was founded in 753 BCE, in the old story.",
          "تأسست روما عام 753 قبل الميلاد، حسب القصة القديمة.",
          "Rome was founded about 753 BCE.",
          "تأسست روما نحو عام 753 قبل الميلاد."),
        Q("What was the Colosseum?",
          "ما الكولوسيوم؟",
          ["A big arena for games", "A temple for gods",
           "A palace for the emperor", "A market for traders"],
          0, "rome_knowledge",
          "The Colosseum was a huge arena where crowds watched games.",
          "كان الكولوسيوم ساحة ضخمة تشاهد فيها الجماهير الألعاب.",
          "The Colosseum was a big arena for games.",
          "كان الكولوسيوم ساحة كبيرة للألعاب."),
        Q("What did aqueducts carry?",
          "ماذا كانت تحمل القنوات المائية؟",
          ["Water", "Grain", "Soldiers", "Stone"],
          0, "rome_knowledge",
          "Aqueducts were channels that carried water into cities.",
          "القنوات المائية قنوات تحمل الماء إلى المدن.",
          "Aqueducts carried water into Roman cities.",
          "كانت القنوات المائية تحمل الماء إلى المدن الرومانية."),
        Q("What is the Roman numeral for 10?",
          "ما الرقم الروماني الذي يعني 10؟",
          ["X", "V", "I", "L"],
          0, "rome_knowledge",
          "In Roman numerals, X means 10 and V means 5.",
          "في الأرقام الرومانية، X تعني 10 و V تعني 5.",
          "The Roman numeral for 10 is X.",
          "الرقم الروماني الذي يعني 10 هو X."),
    ]
    s01 = quiz_stage(r, 1, q01, ["rome_knowledge"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (1, 3), (1, 2), (5, 6)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 roads: 3 are made of stone. "
                           "3 arches: 1 is broken. "
                           "2 towers: 1 is tall. "
                           "6 coins: 5 are silver. "
                           "Match each fraction to the pie that shows it.",
                           "4 طرق: 3 منها مصنوعة من الحجر. "
                           "و3 أقواس: 1 منها مكسور. "
                           "وبرجان: 1 منهما طويل. "
                           "و6 عملات: 5 منها فضية. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("What did Roman roads help people do?",
          "فيما ساعدت الطرق الرومانية الناس؟",
          ["Travel and trade across the empire", "Fly to other lands",
           "Sail across the sea", "Hide from enemies"],
          0, "rome_knowledge",
          "Roman roads joined the far parts of the empire.",
          "ربطت الطرق الرومانية الأجزاء البعيدة من الإمبراطورية.",
          "Roman roads helped people travel and trade across the empire.",
          "ساعدت الطرق الرومانية الناس على السفر والتجارة عبر الإمبراطورية."),
        Q("Which numeral means 5?",
          "أي رقم يعني 5؟",
          ["V", "X", "I", "C"],
          0, "rome_knowledge",
          "V means 5, X means 10, I means 1 and C means 100.",
          "تعني V الرقم 5، و X الرقم 10، و I الرقم 1، و C الرقم 100.",
          "The Roman numeral V means 5.",
          "الرقم الروماني V يعني 5."),
        Q("What did Romans build to bring water into cities?",
          "ماذا بنى الرومان لجلب الماء إلى المدن؟",
          ["Aqueducts", "Pyramids", "Castles", "Theatres"],
          0, "rome_knowledge",
          "Aqueducts carried water over hills and valleys.",
          "حملت القنوات المائية الماء فوق التلال والوديان.",
          "Romans built aqueducts to bring water into cities.",
          "بنى الرومان القنوات المائية لجلب الماء إلى المدن."),
        Q("Who ruled the Roman Empire?",
          "من حكم الإمبراطورية الرومانية؟",
          ["An emperor", "A pharaoh", "A knight", "A guild master"],
          0, "rome_knowledge",
          "The Roman Empire was ruled by an emperor.",
          "حكم الإمبراطورية الرومانية إمبراطور.",
          "An emperor ruled the Roman Empire.",
          "حكم الإمبراطور الإمبراطورية الرومانية."),
    ]
    s03 = quiz_stage(r, 3, q03, ["rome_knowledge"])

    s04 = run_stage(r, 4, "multiple_of_3", 753, 5,
                    "Catch the multiples of 3! Rome was founded in 753 BCE — and 753 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! تأسست روما عام 753 قبل الميلاد — والعدد 753 من مضاعفات العدد 3.",
                    ["number_sense", "chronology"])

    q05_new = Q("What is the Roman numeral for 100?",
                "ما الرقم الروماني الذي يعني 100؟",
                ["C", "L", "X", "V"],
                0, "rome_knowledge",
                "C means 100, L means 50, X means 10 and V means 5.",
                "تعني C الرقم 100، و L الرقم 50، و X الرقم 10، و V الرقم 5.",
                "The Roman numeral for 100 is C.",
                "الرقم الروماني الذي يعني 100 هو C.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["rome_knowledge", "chronology"])

    q06 = [
        Q("Why did Romans build straight roads?",
          "لماذا بنى الرومان طرقاً مستقيمة؟",
          ["So soldiers and traders could travel fast", "So the roads looked pretty",
           "So horses could sleep", "So the roads never got wet"],
          0, "historical_reasoning",
          "Straight roads are the shortest way between two places.",
          "الطرق المستقيمة هي أقصر طريق بين مكانين.",
          "Romans built straight roads so soldiers and traders could travel fast.",
          "بنى الرومان طرقاً مستقيمة حتى يسافر الجنود والتجار بسرعة."),
        Q("Why do we still use Roman numerals today?",
          "لماذا ما زلنا نستخدم الأرقام الرومانية اليوم؟",
          ["On clocks, books and monuments", "To count money in shops",
           "To send messages", "To build roads"],
          0, "historical_reasoning",
          "Look at a clock face or the front of a book.",
          "انظر إلى وجه الساعة أو غلاف كتاب.",
          "We still see Roman numerals on clocks, books and monuments.",
          "ما زلنا نرى الأرقام الرومانية على الساعات والكتب والنصب التذكارية."),
        Q("Why was the Colosseum so big?",
          "لماذا كان الكولوسيوم كبيراً جداً؟",
          ["So thousands of people could watch", "So it could hold water",
           "So soldiers could live there", "So it could float"],
          0, "historical_reasoning",
          "The Colosseum could hold tens of thousands of people.",
          "كان الكولوسيوم يتسع لعشرات الآلاف من الناس.",
          "The Colosseum was so big so thousands of people could watch the games.",
          "كان الكولوسيوم كبيراً جداً حتى يشاهد آلاف الناس الألعاب."),
        Q("Why did aqueducts use high bridges?",
          "لماذا استخدمت القنوات المائية جسوراً عالية؟",
          ["So water could flow downhill into the city", "So people could walk on them",
           "So they looked tall", "So boats could pass under"],
          0, "historical_reasoning",
          "Water flows downhill, so aqueducts kept a gentle slope into the city.",
          "يتدفق الماء إلى أسفل، لذلك حافظت القنوات المائية على ميل خفيف نحو المدينة.",
          "High bridges let the water flow downhill into the city.",
          "سمحت الجسور العالية للماء بالتدفق إلى أسفل نحو المدينة."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(3, 6), (2, 4), (4, 4)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the shields are red?",
                                 "كم سُدساً من الدروع أحمر؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "6 shields: 3 are red. "
                           "4 columns: 2 are marble. "
                           "4 helmets: 4 are bronze. "
                           "Match the fractions, then answer the question.",
                           "6 دروع: 3 منها حمراء. "
                           "و4 أعمدة: 2 منها من الرخام. "
                           "و4 خوذات: 4 منها برونزية. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 10, 6,
                    "Catch the even numbers! The Roman numeral X means 10 — and 10 is even.",
                    "اجمع الأعداد الزوجية! الرقم الروماني X يعني 10 — والعدد 10 زوجي.",
                    ["number_sense", "rome_knowledge"])

    q09_new = Q("Which language did the Romans speak?",
                "أي لغة تحدث بها الرومان؟",
                ["Latin", "Greek", "Egyptian", "Arabic"],
                0, "rome_knowledge",
                "Latin was the language of Rome.",
                "كانت اللاتينية لغة روما.",
                "The Romans spoke Latin.",
                "تحدث الرومان باللغة اللاتينية.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["rome_knowledge", "historical_reasoning"])

    q10_new = Q("Rome was built on how many hills, in the old story?",
                "على كم تلاً بُنيت روما، حسب القصة القديمة؟",
                ["7", "3", "5", "10"],
                0, "rome_knowledge",
                "The old story says Rome was built on seven hills.",
                "تقول القصة القديمة إن روما بُنيت على سبعة تلال.",
                "In the old story, Rome was built on 7 hills.",
                "حسب القصة القديمة، بُنيت روما على 7 تلال.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["rome_knowledge", "chronology", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    q01 = [
        Q("Where did a knight live?",
          "أين كان يعيش الفارس؟",
          ["In a castle", "In a pyramid", "In a temple", "In a lighthouse"],
          0, "medieval_knowledge",
          "Knights lived in castles with high walls.",
          "كان الفرسان يعيشون في قلاع ذات جدران عالية.",
          "A knight lived in a castle.",
          "كان الفارس يعيش في قلعة."),
        Q("What did a blacksmith make?",
          "ماذا كان يصنع الحداد؟",
          ["Tools and horseshoes", "Bread and cakes", "Clothes and shoes", "Books and maps"],
          0, "medieval_knowledge",
          "A blacksmith worked with hot iron at the forge.",
          "كان الحداد يعمل بالحديد الساخن في الحدادة.",
          "A blacksmith made tools and horseshoes from iron.",
          "كان الحداد يصنع الأدوات وحدوات الخيول من الحديد."),
        Q("What was a guild?",
          "ما النقابة؟",
          ["A group of craftspeople in the same trade", "A kind of castle",
           "A ship for traders", "A king's crown"],
          0, "medieval_knowledge",
          "A guild joined people who did the same work.",
          "كانت النقابة تجمع الأشخاص الذين يقومون بنفس العمل.",
          "A guild was a group of craftspeople in the same trade.",
          "كانت النقابة مجموعة من الحرفيين في نفس المهنة."),
        Q("What did monks copy by hand?",
          "ماذا كان الرهبان ينسخون باليد؟",
          ["Books", "Maps of the sea", "Roman roads", "Gold coins"],
          0, "medieval_knowledge",
          "Before printing, every book was copied by hand.",
          "قبل الطباعة، كان كل كتاب يُنسخ باليد.",
          "Monks copied books by hand.",
          "كان الرهبان ينسخون الكتب باليد."),
    ]
    s01 = quiz_stage(r, 1, q01, ["medieval_knowledge"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 6), (1, 2), (1, 5)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 shields: 3 are painted red. "
                           "6 banners: 2 are blue. "
                           "2 helmets: 1 is silver. "
                           "5 candles: 1 is lit. "
                           "Match each fraction to the pie that shows it.",
                           "4 دروع: 3 منها مطلية بالأحمر. "
                           "و6 رايات: 2 منها زرقاء. "
                           "وخوذتان: 1 منهما فضية. "
                           "و5 شموع: 1 منها مضاءة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("Why did castles have high walls?",
          "لماذا كانت للقلاع جدران عالية؟",
          ["To protect the people inside", "To look pretty",
           "To keep out the rain", "To store grain"],
          0, "medieval_knowledge",
          "High walls kept enemies out.",
          "الجدران العالية كانت تُبعد الأعداء.",
          "Castles had high walls to protect the people inside.",
          "كانت للقلاع جدران عالية لحماية الناس في الداخل."),
        Q("What did traders carry between towns?",
          "ماذا كان التجار يحملون بين المدن؟",
          ["Cloth, spices and tools", "Telephones", "Airplanes", "Electric lights"],
          0, "medieval_knowledge",
          "Traders carried goods that towns needed.",
          "كان التجار يحملون بضائع تحتاجها المدن.",
          "Traders carried cloth, spices and tools between towns.",
          "كان التجار يحملون القماش والتوابل والأدوات بين المدن."),
        Q("What did a miller do?",
          "ماذا كان يفعل الطحّان؟",
          ["Ground grain into flour", "Built castles", "Made swords", "Sailed ships"],
          0, "medieval_knowledge",
          "A miller worked at a mill, grinding grain.",
          "كان الطحّان يعمل في الطاحونة، فيطحن الحبوب.",
          "A miller ground grain into flour.",
          "كان الطحّان يطحن الحبوب ليحوّلها إلى دقيق."),
        Q("Which of these is a medieval job?",
          "أي مما يلي مهنة من العصور الوسطى؟",
          ["Blacksmith", "Pilot", "Photographer", "Electrician"],
          0, "medieval_knowledge",
          "Blacksmiths worked in the Middle Ages; pilots and photographers came much later.",
          "عمل الحدادون في العصور الوسطى؛ أما الطيارون والمصورون فجاءوا بعد ذلك بكثير.",
          "Blacksmith is a medieval job.",
          "الحداد مهنة من العصور الوسطى."),
    ]
    s03 = quiz_stage(r, 3, q03, ["medieval_knowledge"])

    s04 = run_stage(r, 4, "even", 4, 5,
                    "Catch the even numbers! A castle has 4 towers — and 4 is even.",
                    "اجمع الأعداد الزوجية! للقلعة 4 أبراج — والعدد 4 زوجي.",
                    ["number_sense", "medieval_knowledge"])

    q05_new = Q("What did people use to grind grain?",
                "ماذا استخدم الناس لطحن الحبوب؟",
                ["A mill", "A printing press", "A steam engine", "A telephone"],
                0, "medieval_knowledge",
                "A mill ground grain into flour.",
                "كانت الطاحونة تطحن الحبوب لتحوّلها إلى دقيق.",
                "People used a mill to grind grain.",
                "استخدم الناس الطاحونة لطحن الحبوب.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["medieval_knowledge"])

    q06 = [
        Q("Why did towns grow near castles?",
          "لماذا نمت المدن قرب القلاع؟",
          ["People felt safe and could trade there", "Castles gave out free food",
           "Towns liked high walls", "Kings ordered towns to move"],
          0, "historical_reasoning",
          "People came to trade where they felt safe.",
          "كان الناس يأتون للتجارة حيث يشعرون بالأمان.",
          "Towns grew near castles because people felt safe and could trade there.",
          "نمت المدن قرب القلاع لأن الناس شعروا بالأمان وكان بإمكانهم التجارة هناك."),
        Q("Why did guilds set rules for their trade?",
          "لماذا وضعت النقابات قواعد لمهنها؟",
          ["To keep the work good and fair", "To hide their tools",
           "To stop all trade", "To make things cost more"],
          0, "historical_reasoning",
          "Rules helped every craftsperson do good work.",
          "ساعدت القواعد كل حرفي على تقديم عمل جيد.",
          "Guilds set rules to keep the work good and fair.",
          "وضعت النقابات قواعد للحفاظ على جودة العمل وعدالته."),
        Q("Why were books rare in the Middle Ages?",
          "لماذا كانت الكتب نادرة في العصور الوسطى؟",
          ["Each book was copied by hand", "Paper had not been invented",
           "Nobody could read", "Books were against the law"],
          0, "historical_reasoning",
          "Copying a book by hand took a very long time.",
          "كان نسخ كتاب باليد يستغرق وقتاً طويلاً جداً.",
          "Books were rare because each book was copied by hand.",
          "كانت الكتب نادرة لأن كل كتاب كان يُنسخ باليد."),
        Q("Why did knights wear armour?",
          "لماذا كان الفرسان يرتدون الدروع؟",
          ["To protect themselves in battle", "To look shiny",
           "To stay warm", "To carry water"],
          0, "historical_reasoning",
          "Armour is strong clothing that protects the body.",
          "الدروع ملابس قوية تحمي الجسم.",
          "Knights wore armour to protect themselves in battle.",
          "كان الفرسان يرتدون الدروع لحماية أنفسهم في المعركة."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(2, 3), (3, 4), (4, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the windows are open?",
                                 "كم سُدساً من النوافذ مفتوح؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "3 gates: 2 are closed. "
                           "4 towers: 3 are tall. "
                           "6 windows: 4 are open. "
                           "Match the fractions, then answer the question.",
                           "3 بوابات: 2 منها مغلقة. "
                           "و4 أبراج: 3 منها طويلة. "
                           "و6 نوافذ: 4 منها مفتوحة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, 6,
                    "Catch the multiples of 5! A hand has 5 fingers — and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! لليد 5 أصابع — والعدد 5 من مضاعفات العدد 5.",
                    ["number_sense", "medieval_knowledge"])

    q09_new = Q("What was the main food made from grain?",
                "ما الطعام الرئيسي المصنوع من الحبوب؟",
                ["Bread", "Rice pudding", "Pasta", "Cheese"],
                0, "medieval_knowledge",
                "Grain was ground into flour, and flour was baked into bread.",
                "كانت الحبوب تُطحن إلى دقيق، وكان الدقيق يُخبز إلى خبز.",
                "Bread was the main food made from grain.",
                "كان الخبز الطعام الرئيسي المصنوع من الحبوب.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["medieval_knowledge", "historical_reasoning"])

    q10_new = Q("A castle's tall tower where people could watch for enemies is called a...",
                "يُسمى برج القلعة الطويل الذي يراقب منه الناس الأعداء...",
                ["Keep", "Stable", "Bakery", "Market"],
                0, "medieval_knowledge",
                "The keep was the strongest tower of the castle.",
                "كان الحصن الداخلي أقوى أبراج القلعة.",
                "It is called a keep.",
                "يُسمى حصناً داخلياً (Keep).")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["medieval_knowledge", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    q01 = [
        Q("In which year did Columbus sail across the Atlantic?",
          "في أي عام أبحر كولومبوس عبر المحيط الأطلسي؟",
          ["1492", "1440", "1903", "776 BCE"],
          0, "chronology",
          "Columbus sailed in 1492.",
          "أبحر كولومبوس عام 1492.",
          "Columbus sailed across the Atlantic in 1492.",
          "أبحر كولومبوس عبر المحيط الأطلسي عام 1492."),
        Q("What helped sailors find their way at sea?",
          "ما الذي ساعد البحارة على إيجاد طريقهم في البحر؟",
          ["A compass", "A printing press", "A steam engine", "A telescope"],
          0, "exploration_knowledge",
          "A compass needle always points north.",
          "تشير إبرة البوصلة دائماً إلى الشمال.",
          "A compass helped sailors find their way at sea.",
          "ساعدت البوصلة البحارة على إيجاد طريقهم في البحر."),
        Q("What did explorers bring back on trade routes?",
          "ماذا جلب المستكشفون معهم على طرق التجارة؟",
          ["Spices and silk", "Telephones", "Cars", "Computers"],
          0, "exploration_knowledge",
          "Spices and silk were precious goods from far away.",
          "كانت التوابل والحرير بضائع ثمينة من بلاد بعيدة.",
          "Explorers brought back spices and silk on trade routes.",
          "جلب المستكشفون التوابل والحرير على طرق التجارة."),
        Q("What did old maps show?",
          "ماذا كانت تُظهر الخرائط القديمة؟",
          ["Lands, seas and trade routes", "The future", "The weather", "People's names"],
          0, "exploration_knowledge",
          "Maps showed the lands and seas people knew.",
          "أظهرت الخرائط الأراضي والبحار التي عرفها الناس.",
          "Old maps showed lands, seas and trade routes.",
          "أظهرت الخرائط القديمة الأراضي والبحار وطرق التجارة."),
    ]
    s01 = quiz_stage(r, 1, q01, ["exploration_knowledge"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 3), (1, 2), (1, 6)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 maps: 3 show sea routes. "
                           "3 ships: 2 have white sails. "
                           "2 compasses: 1 points north. "
                           "6 shells: 1 is pink. "
                           "Match each fraction to the pie that shows it.",
                           "4 خرائط: 3 منها تُظهر طرقاً بحرية. "
                           "و3 سفن: 2 منها ذات أشرعة بيضاء. "
                           "وبوصلتان: 1 منهما تشير إلى الشمال. "
                           "و6 أصداف: 1 منها وردية. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("Which voyage was the first to sail all the way around the world?",
          "أي رحلة كانت الأولى التي أبحرت حول العالم كله؟",
          ["Magellan's voyage", "Columbus's voyage", "A Viking raid", "A Roman road trip"],
          0, "exploration_knowledge",
          "Magellan's voyage (1519-1522) was the first to circle the world.",
          "كانت رحلة ماجلان (1519-1522) أول رحلة تدور حول العالم.",
          "Magellan's voyage was the first to sail all the way around the world.",
          "كانت رحلة ماجلان أول رحلة تبحر حول العالم كله."),
        Q("Why did explorers need maps?",
          "لماذا احتاج المستكشفون إلى الخرائط؟",
          ["To plan where to sail", "To find gold on land",
           "To talk to animals", "To build ships"],
          0, "exploration_knowledge",
          "Maps helped sailors plan their course.",
          "ساعدت الخرائط البحارة على تخطيط مسارهم.",
          "Explorers needed maps to plan where to sail.",
          "احتاج المستكشفون إلى الخرائط لتخطيط أماكن إبحارهم."),
        Q("What did sailors use the stars for?",
          "فيما استخدم البحارة النجوم؟",
          ["To find their direction at night", "To tell the time of day",
           "To cook their food", "To send messages home"],
          0, "exploration_knowledge",
          "At night, the stars showed sailors which way to go.",
          "في الليل، كانت النجوم تُظهر للبحارة الاتجاه الذي يسلكونه.",
          "Sailors used the stars to find their direction at night.",
          "استخدم البحارة النجوم لإيجاد اتجاههم في الليل."),
        Q("Which of these did explorers trade?",
          "أي مما يلي كان يتاجر به المستكشفون؟",
          ["Spices", "Electricity", "Plastic", "Petrol"],
          0, "exploration_knowledge",
          "Spices were one of the most traded goods.",
          "كانت التوابل من أكثر البضائع تداولاً.",
          "Explorers traded spices.",
          "كان المستكشفون يتاجرون بالتوابل."),
    ]
    s03 = quiz_stage(r, 3, q03, ["exploration_knowledge"])

    s04 = run_stage(r, 4, "multiple_of_5", 10, 5,
                    "Catch the multiples of 5! Columbus's voyage took about 10 weeks to cross the Atlantic — and 10 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! استغرقت رحلة كولومبوس نحو 10 أسابيع لعبور المحيط الأطلسي — والعدد 10 من مضاعفات العدد 5.",
                    ["number_sense", "chronology"])

    q05_new = Q("Which ocean did Columbus cross in 1492?",
                "أي محيط عبره كولومبوس عام 1492؟",
                ["The Atlantic Ocean", "The Pacific Ocean", "The Indian Ocean", "The Arctic Ocean"],
                0, "exploration_knowledge",
                "Columbus sailed west across the Atlantic.",
                "أبحر كولومبوس غرباً عبر المحيط الأطلسي.",
                "Columbus crossed the Atlantic Ocean in 1492.",
                "عبر كولومبوس المحيط الأطلسي عام 1492.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["exploration_knowledge", "chronology"])

    q06 = [
        Q("Why was the compass important for explorers?",
          "لماذا كانت البوصلة مهمة للمستكشفين؟",
          ["It showed direction even when land was out of sight", "It made ships faster",
           "It kept food fresh", "It found gold"],
          0, "historical_reasoning",
          "On the open sea there is no land to guide you — the compass does.",
          "في عرض البحر لا توجد أرض ترشدك — البوصلة تفعل ذلك.",
          "The compass was important because it showed direction even when land was out of sight.",
          "كانت البوصلة مهمة لأنها تُظهر الاتجاه حتى عندما لا تكون الأرض ظاهرة."),
        Q("Why did people trade spices?",
          "لماذا كان الناس يتاجرون بالتوابل؟",
          ["Spices made food tasty and kept it longer", "Spices were used to build ships",
           "Spices were the only food", "Spices made water clean"],
          0, "historical_reasoning",
          "Spices made plain food tasty, and some helped keep food longer.",
          "جعلت التوابل الطعام العادي لذيذاً، وبعضها ساعد على حفظ الطعام مدة أطول.",
          "People traded spices because they made food tasty and kept it longer.",
          "تاجر الناس بالتوابل لأنها جعلت الطعام لذيذاً وحافظت عليه مدة أطول."),
        Q("Why did explorers write about their voyages?",
          "لماذا كتب المستكشفون عن رحلاتهم؟",
          ["So others could learn the way", "To hide the new lands",
           "To make the sea smaller", "To sell their ships"],
          0, "historical_reasoning",
          "Written records let other sailors follow the same way.",
          "سمحت السجلات المكتوبة للبحارة الآخرين باتباع نفس الطريق.",
          "Explorers wrote about their voyages so others could learn the way.",
          "كتب المستكشفون عن رحلاتهم حتى يتعلم الآخرون الطريق."),
        Q("Why was sailing around the world a great achievement?",
          "لماذا كان الإبحار حول العالم إنجازاً عظيماً؟",
          ["It proved the world could be circled by sea", "It was the fastest trip ever",
           "It found a new ocean", "It ended all trade"],
          0, "historical_reasoning",
          "No one had ever sailed all the way around the world before.",
          "لم يسبق لأحد أن أبحر حول العالم كله من قبل.",
          "Sailing around the world proved the world could be circled by sea.",
          "أثبت الإبحار حول العالم أن العالم يمكن الإبحار حوله بحراً."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(5, 6), (2, 4), (1, 3)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the coins are gold?",
                                 "كم سُدساً من العملات ذهبي؟",
                                 ["4", "5", "3", "2"], 1),
                       instruction_override=(
                           "6 coins: 5 are gold. "
                           "4 flags: 2 are red. "
                           "3 spyglasses: 1 is brass. "
                           "Match the fractions, then answer the question.",
                           "6 عملات: 5 منها ذهبية. "
                           "و4 أعلام: 2 منها حمراء. "
                           "و3 مناظير: 1 منها نحاسي. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 1492, 6,
                    "Catch the even numbers! Columbus sailed in 1492 — and 1492 is even.",
                    "اجمع الأعداد الزوجية! أبحر كولومبوس عام 1492 — والعدد 1492 زوجي.",
                    ["number_sense", "chronology"])

    q09_new = Q("What did explorers use to measure time at sea?",
                "ماذا استخدم المستكشفون لقياس الوقت في البحر؟",
                ["An hourglass", "A telephone", "A camera", "A radio"],
                0, "exploration_knowledge",
                "Sailors turned an hourglass to measure the hours.",
                "كان البحارة يقلبون الساعة الرملية لقياس الساعات.",
                "Explorers used an hourglass to measure time at sea.",
                "استخدم المستكشفون الساعة الرملية لقياس الوقت في البحر.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["exploration_knowledge", "historical_reasoning"])

    q10_new = Q("Magellan's voyage began in which year?",
                "في أي عام بدأت رحلة ماجلان؟",
                ["1519", "1492", "1440", "1903"],
                0, "chronology",
                "Magellan's voyage began in 1519 and ended in 1522.",
                "بدأت رحلة ماجلان عام 1519 وانتهت عام 1522.",
                "Magellan's voyage began in 1519.",
                "بدأت رحلة ماجلان عام 1519.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["exploration_knowledge", "chronology", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    q01 = [
        Q("About when was the printing press invented?",
          "متى اختُرعت المطبعة تقريباً؟",
          ["About 1440", "About 1903", "About 776 BCE", "About 753 BCE"],
          0, "chronology",
          "The printing press came in the 1400s, before the telephone and the airplane.",
          "جاءت المطبعة في القرن الخامس عشر، قبل الهاتف والطائرة.",
          "The printing press was invented about 1440.",
          "اختُرعت المطبعة نحو عام 1440."),
        Q("Who built the first successful airplane?",
          "من بنى أول طائرة ناجحة؟",
          ["The Wright brothers", "Gutenberg", "Edison", "Bell"],
          0, "invention_knowledge",
          "Two brothers, Wilbur and Orville Wright, built the first airplane.",
          "بنى الأخوان ويلبر وأورفيل رايت أول طائرة.",
          "The Wright brothers built the first successful airplane.",
          "بنى الأخوان رايت أول طائرة ناجحة."),
        Q("In which year did the first airplane fly?",
          "في أي عام طارت أول طائرة؟",
          ["1903", "1440", "1876", "1492"],
          0, "chronology",
          "The first flight was in 1903.",
          "كانت أول رحلة طيران عام 1903.",
          "The first airplane flew in 1903.",
          "طارت أول طائرة عام 1903."),
        Q("What did the printing press do?",
          "ماذا فعلت المطبعة؟",
          ["Made many copies of books quickly", "Made the first cars",
           "Sent messages by wire", "Lit up houses"],
          0, "invention_knowledge",
          "Before printing, every book was copied by hand.",
          "قبل الطباعة، كان كل كتاب يُنسخ باليد.",
          "The printing press made many copies of books quickly.",
          "صنعت المطبعة نسخاً كثيرة من الكتب بسرعة."),
    ]
    s01 = quiz_stage(r, 1, q01, ["invention_knowledge"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 6), (1, 2), (1, 5)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 gears: 3 are made of brass. "
                           "6 bulbs: 2 are lit. "
                           "2 wings: 1 is wooden. "
                           "5 pages: 1 is printed. "
                           "Match each fraction to the pie that shows it.",
                           "4 تروس: 3 منها مصنوعة من النحاس الأصفر. "
                           "و6 مصابيح: 2 منها مضاءة. "
                           "وجناحان: 1 منهما خشبي. "
                           "و5 صفحات: 1 منها مطبوعة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("What did Edison's light bulb do?",
          "ماذا فعل مصباح إديسون الكهربائي؟",
          ["Gave light with electricity", "Made books",
           "Flew in the sky", "Carried water"],
          0, "invention_knowledge",
          "A light bulb turns electricity into light.",
          "يحوّل المصباح الكهربائي الكهرباء إلى ضوء.",
          "Edison's light bulb gave light with electricity.",
          "أعطى مصباح إديسون ضوءاً بالكهرباء."),
        Q("What did the telephone let people do?",
          "ماذا أتاح الهاتف للناس؟",
          ["Talk to people far away", "Fly across the sea",
           "Print books", "See in the dark"],
          0, "invention_knowledge",
          "The telephone, invented in 1876, carried voices over wires.",
          "نقل الهاتف، الذي اختُرع عام 1876، الأصوات عبر الأسلاك.",
          "The telephone let people talk to people far away.",
          "أتاح الهاتف للناس التحدث مع أشخاص بعيدين."),
        Q("About when was the wheel first used?",
          "متى استُخدمت العجلة لأول مرة تقريباً؟",
          ["About 3500 BCE", "About 1903", "About 1440", "About 1492"],
          0, "chronology",
          "The wheel is one of the oldest inventions — about 3500 BCE.",
          "العجلة من أقدم الاختراعات — نحو عام 3500 قبل الميلاد.",
          "The wheel was first used about 3500 BCE.",
          "استُخدمت العجلة لأول مرة نحو عام 3500 قبل الميلاد."),
        Q("What did the steam engine power?",
          "ماذا كانت تشغّل آلة البخار؟",
          ["Trains and factories", "Airplanes", "Telephones", "Light bulbs"],
          0, "invention_knowledge",
          "Steam engines pulled trains and drove machines in factories.",
          "كانت آلات البخار تجر القطارات وتشغّل الآلات في المصانع.",
          "The steam engine powered trains and factories.",
          "كانت آلة البخار تشغّل القطارات والمصانع."),
    ]
    s03 = quiz_stage(r, 3, q03, ["invention_knowledge", "chronology"])

    s04 = run_stage(r, 4, "even", 12, 5,
                    "Catch the even numbers! The first flight lasted 12 seconds — and 12 is even.",
                    "اجمع الأعداد الزوجية! استمرت أول رحلة طيران 12 ثانية — والعدد 12 زوجي.",
                    ["number_sense", "chronology"])

    q05_new = Q("Which invention came first?",
                "أي اختراع جاء أولاً؟",
                ["The wheel", "The telephone", "The airplane", "The light bulb"],
                0, "chronology",
                "The wheel is about 3500 BCE — far older than the telephone, the light bulb or the airplane.",
                "العجلة من نحو عام 3500 قبل الميلاد — أي أقدم بكثير من الهاتف والمصباح والطائرة.",
                "The wheel came first — about 3500 BCE.",
                "العجلة جاءت أولاً — نحو عام 3500 قبل الميلاد.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["invention_knowledge", "chronology"])

    q06 = [
        Q("Why was the printing press important?",
          "لماذا كانت المطبعة مهمة؟",
          ["Books became cheaper, so more people could read", "Books became heavier",
           "Books became secret", "Books became shorter"],
          0, "historical_reasoning",
          "Printing made books cheap enough for many people to own.",
          "جعلت الطباعة الكتب رخيصة بما يكفي ليملكها كثير من الناس.",
          "The printing press was important because books became cheaper, so more people could read.",
          "كانت المطبعة مهمة لأن الكتب أصبحت أرخص، فتمكن عدد أكبر من الناس من القراءة."),
        Q("Why did the airplane change the world?",
          "لماذا غيّرت الطائرة العالم؟",
          ["People could travel far in hours", "People stopped using ships",
           "People stopped reading", "People stopped farming"],
          0, "historical_reasoning",
          "A trip that took weeks by ship could take hours by air.",
          "رحلة كانت تستغرق أسابيع بالسفينة أصبحت تستغرق ساعات بالطائرة.",
          "The airplane changed the world because people could travel far in hours.",
          "غيّرت الطائرة العالم لأن الناس أصبحوا يسافرون بعيداً في ساعات."),
        Q("Why do inventors test their ideas many times?",
          "لماذا يختبر المخترعون أفكارهم مرات كثيرة؟",
          ["To find what works and fix what does not", "To make the idea secret",
           "To make the idea cost more", "To hide mistakes"],
          0, "historical_reasoning",
          "Testing shows what works and what needs fixing.",
          "يُظهر الاختبار ما يعمل وما يحتاج إلى إصلاح.",
          "Inventors test their ideas many times to find what works and fix what does not.",
          "يختبر المخترعون أفكارهم مرات كثيرة ليعرفوا ما يعمل ويصلحوا ما لا يعمل."),
        Q("Why was electric light better than candles?",
          "لماذا كان الضوء الكهربائي أفضل من الشموع؟",
          ["It was brighter and safer", "It was cheaper to make",
           "It never needed power", "It worked without wires"],
          0, "historical_reasoning",
          "Candles can fall and start fires; electric light is steadier.",
          "يمكن أن تسقط الشموع وتشعل الحرائق؛ أما الضوء الكهربائي فأكثر ثباتاً.",
          "Electric light was brighter and safer than candles.",
          "كان الضوء الكهربائي أكثر سطوعاً وأماناً من الشموع."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(2, 3), (1, 4), (4, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the screws are silver?",
                                 "كم سُدساً من البراغي فضي؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "3 keys: 2 are brass. "
                           "4 wheels: 1 is wooden. "
                           "6 screws: 4 are silver. "
                           "Match the fractions, then answer the question.",
                           "3 مفاتيح: 2 منها نحاسية. "
                           "و4 عجلات: 1 منها خشبية. "
                           "و6 براغي: 4 منها فضية. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 1440, 6,
                    "Catch the multiples of 3! The printing press was invented about 1440 — and 1440 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! اختُرعت المطبعة نحو عام 1440 — والعدد 1440 من مضاعفات العدد 3.",
                    ["number_sense", "chronology"])

    q09_new = Q("Who improved the steam engine?",
                "من حسّن آلة البخار؟",
                ["James Watt", "Gutenberg", "Edison", "The Wright brothers"],
                0, "invention_knowledge",
                "James Watt improved the steam engine in the 1770s.",
                "حسّن جيمس واط آلة البخار في سبعينيات القرن الثامن عشر.",
                "James Watt improved the steam engine.",
                "حسّن جيمس واط آلة البخار.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["invention_knowledge", "historical_reasoning"])

    q10_new = Q("The telephone was invented in which year?",
                "في أي عام اختُرع الهاتف؟",
                ["1876", "1903", "1440", "1492"],
                0, "chronology",
                "Alexander Graham Bell's telephone came in 1876.",
                "جاء هاتف ألكسندر غراهام بيل عام 1876.",
                "The telephone was invented in 1876.",
                "اختُرع الهاتف عام 1876.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["invention_knowledge", "chronology", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    q01 = [
        Q("Which country is home to the Great Wall?",
          "أي دولة يقع فيها سور الصين العظيم؟",
          ["China", "Egypt", "Greece", "Italy"],
          0, "heritage_knowledge",
          "The Great Wall is in China.",
          "يقع سور الصين العظيم في الصين.",
          "The Great Wall is in China.",
          "يقع سور الصين العظيم في الصين."),
        Q("What is Diwali?",
          "ما ديوالي؟",
          ["A festival of lights in India", "A harvest festival in Egypt",
           "A new year in Rome", "A sea festival in Greece"],
          0, "heritage_knowledge",
          "Diwali is a festival of lights celebrated in India.",
          "ديوالي مهرجان للأضواء يُحتفل به في الهند.",
          "Diwali is a festival of lights in India.",
          "ديوالي مهرجان للأضواء في الهند."),
        Q("Where is the Eiffel Tower?",
          "أين يقع برج إيفل؟",
          ["Paris, France", "Rome, Italy", "London, England", "Cairo, Egypt"],
          0, "heritage_knowledge",
          "The Eiffel Tower stands in Paris, the capital of France.",
          "يقف برج إيفل في باريس، عاصمة فرنسا.",
          "The Eiffel Tower is in Paris, France.",
          "يقع برج إيفل في باريس، فرنسا."),
        Q("What is the Taj Mahal?",
          "ما تاج محل؟",
          ["A famous building in India", "A pyramid in Egypt",
           "A castle in England", "A temple in Greece"],
          0, "heritage_knowledge",
          "The Taj Mahal is a famous white building in India.",
          "تاج محل مبنى أبيض مشهور في الهند.",
          "The Taj Mahal is a famous building in India.",
          "تاج محل مبنى مشهور في الهند."),
    ]
    s01 = quiz_stage(r, 1, q01, ["heritage_knowledge"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 3), (1, 2), (1, 6)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 lanterns: 3 are lit. "
                           "3 drums: 2 are painted. "
                           "2 masks: 1 is gold. "
                           "6 flags: 1 is red. "
                           "Match each fraction to the pie that shows it.",
                           "4 فوانيس: 3 منها مضاءة. "
                           "و3 طبول: 2 منها مطلية. "
                           "وقناعان: 1 منهما ذهبي. "
                           "و6 أعلام: 1 منها أحمر. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("What do people celebrate at Chinese New Year?",
          "بماذا يحتفل الناس في رأس السنة الصينية؟",
          ["The start of a new year", "The end of winter",
           "A royal birthday", "A harvest"],
          0, "heritage_knowledge",
          "Chinese New Year celebrates the start of a new year.",
          "يحتفل رأس السنة الصينية ببداية سنة جديدة.",
          "People celebrate the start of a new year at Chinese New Year.",
          "يحتفل الناس ببداية سنة جديدة في رأس السنة الصينية."),
        Q("Which landmark is in Egypt?",
          "أي معلم يقع في مصر؟",
          ["The pyramids of Giza", "The Eiffel Tower", "The Great Wall", "The Taj Mahal"],
          0, "heritage_knowledge",
          "The pyramids of Giza stand in Egypt.",
          "تقف أهرامات الجيزة في مصر.",
          "The pyramids of Giza are in Egypt.",
          "تقع أهرامات الجيزة في مصر."),
        Q("What is a festival?",
          "ما المهرجان؟",
          ["A special celebration", "A kind of food", "A type of house", "A new road"],
          0, "heritage_knowledge",
          "A festival is a special celebration.",
          "المهرجان احتفال خاص.",
          "A festival is a special celebration.",
          "المهرجان احتفال خاص."),
        Q("Which of these is a world heritage site?",
          "أي مما يلي موقع تراث عالمي؟",
          ["The Great Wall of China", "A new shopping mall", "A car park", "A phone shop"],
          0, "heritage_knowledge",
          "World heritage sites are special places protected for everyone.",
          "مواقع التراث العالمي أماكن خاصة محمية للجميع.",
          "The Great Wall of China is a world heritage site.",
          "سور الصين العظيم موقع تراث عالمي."),
    ]
    s03 = quiz_stage(r, 3, q03, ["heritage_knowledge"])

    s04 = run_stage(r, 4, "multiple_of_3", 15, 5,
                    "Catch the multiples of 3! Chinese New Year lasts about 15 days — and 15 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! يستمر رأس السنة الصينية نحو 15 يوماً — والعدد 15 من مضاعفات العدد 3.",
                    ["number_sense", "heritage_knowledge"])

    q05_new = Q("In which year was the Eiffel Tower finished?",
                "في أي عام اكتمل بناء برج إيفل؟",
                ["1889", "1903", "1440", "1492"],
                0, "chronology",
                "The Eiffel Tower was finished in 1889.",
                "اكتمل بناء برج إيفل عام 1889.",
                "The Eiffel Tower was finished in 1889.",
                "اكتمل بناء برج إيفل عام 1889.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["heritage_knowledge", "chronology"])

    q06 = [
        Q("Why do we protect old buildings and places?",
          "لماذا نحمي المباني والأماكن القديمة؟",
          ["They are part of our shared history", "They are worth a lot of money",
           "They are the tallest buildings", "They are the newest buildings"],
          0, "historical_reasoning",
          "Old places are part of the story of all people.",
          "الأماكن القديمة جزء من قصة كل الناس.",
          "We protect old buildings and places because they are part of our shared history.",
          "نحمي المباني والأماكن القديمة لأنها جزء من تاريخنا المشترك."),
        Q("Why do different cultures have different festivals?",
          "لماذا تختلف مهرجانات الثقافات المختلفة؟",
          ["Each culture has its own stories and traditions", "Each culture has different weather",
           "Each culture speaks one language", "Each culture has the same food"],
          0, "historical_reasoning",
          "Festivals grow from each culture's own stories and traditions.",
          "تنمو المهرجانات من قصص كل ثقافة وتقاليدها.",
          "Different cultures have different festivals because each has its own stories and traditions.",
          "تختلف مهرجانات الثقافات لأن لكل ثقافة قصصها وتقاليدها الخاصة."),
        Q("Why do people travel to see landmarks?",
          "لماذا يسافر الناس لرؤية المعالم؟",
          ["To learn about other cultures", "To buy new clothes",
           "To find gold", "To build new houses"],
          0, "historical_reasoning",
          "Seeing a landmark helps us learn about the people who made it.",
          "رؤية معلم تساعدنا على التعلم عن الناس الذين صنعوه.",
          "People travel to see landmarks to learn about other cultures.",
          "يسافر الناس لرؤية المعالم للتعلم عن ثقافات أخرى."),
        Q("Why is it good to learn about other cultures?",
          "لماذا من الجيد التعلم عن ثقافات أخرى؟",
          ["It helps us understand and respect each other", "It helps us forget our own culture",
           "It makes all cultures the same", "It stops all festivals"],
          0, "historical_reasoning",
          "Learning about others helps us understand them.",
          "التعلم عن الآخرين يساعدنا على فهمهم.",
          "Learning about other cultures helps us understand and respect each other.",
          "التعلم عن ثقافات أخرى يساعدنا على فهم بعضنا واحترام بعضنا."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(5, 6), (2, 4), (1, 3)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the beads are blue?",
                                 "كم سُدساً من الخرز أزرق؟",
                                 ["4", "5", "3", "2"], 1),
                       instruction_override=(
                           "6 beads: 5 are blue. "
                           "4 ribbons: 2 are red. "
                           "3 fans: 1 is open. "
                           "Match the fractions, then answer the question.",
                           "6 خرزات: 5 منها زرقاء. "
                           "و4 أشرطة: 2 منها حمراء. "
                           "و3 مراوح: 1 منها مفتوحة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 20, 6,
                    "Catch the even numbers! The Taj Mahal took about 20 years to build — and 20 is even.",
                    "اجمع الأعداد الزوجية! استغرق بناء تاج محل نحو 20 سنة — والعدد 20 زوجي.",
                    ["number_sense", "chronology"])

    q09_new = Q("The Taj Mahal was built in which country?",
                "في أي دولة بُني تاج محل؟",
                ["India", "China", "Egypt", "France"],
                0, "heritage_knowledge",
                "The Taj Mahal stands in India.",
                "يقف تاج محل في الهند.",
                "The Taj Mahal was built in India.",
                "بُني تاج محل في الهند.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["heritage_knowledge", "historical_reasoning"])

    q10_new = Q("Which of these is a festival of lights?",
                "أي مما يلي مهرجان للأضواء؟",
                ["Diwali", "Chinese New Year", "The Olympics", "A harvest fair"],
                0, "heritage_knowledge",
                "Diwali is the festival of lights in India.",
                "ديوالي هو مهرجان الأضواء في الهند.",
                "Diwali is a festival of lights.",
                "ديوالي مهرجان للأضواء.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["heritage_knowledge", "chronology", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    q01 = [
        Q("What is an artifact?",
          "ما القطعة الأثرية؟",
          ["An object made by people long ago", "A new toy",
           "A kind of animal", "A story in a book"],
          0, "artifact_evidence",
          "Artifacts are old objects people made and used.",
          "القطع الأثرية أشياء قديمة صنعها الناس واستخدموها.",
          "An artifact is an object made by people long ago.",
          "القطعة الأثرية شيء صنعه الناس منذ زمن بعيد."),
        Q("What is a primary source?",
          "ما المصدر الأولي؟",
          ["Something made at the time it describes", "A story told 100 years later",
           "A copy of a copy", "A guess about the past"],
          0, "source_analysis",
          "A primary source comes from the time it describes.",
          "المصدر الأولي يأتي من الزمن الذي يصفه.",
          "A primary source is something made at the time it describes.",
          "المصدر الأولي شيء صُنع في الزمن الذي يصفه."),
        Q("What does an archaeologist do?",
          "ماذا يفعل عالم الآثار؟",
          ["Digs up and studies old objects", "Builds new houses",
           "Paints pictures", "Sails ships"],
          0, "artifact_evidence",
          "Archaeologists dig up old objects and study them.",
          "ينقّب علماء الآثار عن الأشياء القديمة ويدرسونها.",
          "An archaeologist digs up and studies old objects.",
          "ينقّب عالم الآثار عن الأشياء القديمة ويدرسها."),
        Q("Which of these is evidence about the past?",
          "أي مما يلي دليل على الماضي؟",
          ["A letter written in 1903", "A story about the future",
           "A new phone", "A dream"],
          0, "source_analysis",
          "A letter from 1903 is real evidence from that time.",
          "رسالة من عام 1903 دليل حقيقي من ذلك الزمن.",
          "A letter written in 1903 is evidence about the past.",
          "رسالة كُتبت عام 1903 دليل على الماضي."),
    ]
    s01 = quiz_stage(r, 1, q01, ["artifact_evidence", "source_analysis"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 6), (1, 2), (1, 5)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 shards: 3 are painted. "
                           "6 coins: 2 are gold. "
                           "2 seals: 1 is broken. "
                           "5 beads: 1 is blue. "
                           "Match each fraction to the pie that shows it.",
                           "4 شظايا: 3 منها مطلية. "
                           "و6 عملات: 2 منها ذهبية. "
                           "وخاتمان: 1 منهما مكسور. "
                           "و5 خرزات: 1 منها زرقاء. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("Why is a diary from 1903 a good source?",
          "لماذا تُعد مذكرات من عام 1903 مصدراً جيداً؟",
          ["It was written at the time", "It is very old",
           "It is written by hand", "It is in a museum"],
          0, "source_analysis",
          "A diary written at the time tells us what life was really like.",
          "المذكرات المكتوبة في وقتها تخبرنا كيف كانت الحياة حقاً.",
          "A diary from 1903 is a good source because it was written at the time.",
          "تُعد مذكرات من عام 1903 مصدراً جيداً لأنها كُتبت في ذلك الوقت."),
        Q("What can a broken pot tell us?",
          "ماذا يمكن أن يخبرنا به وعاء مكسور؟",
          ["What people ate and how they made things", "The exact year it broke",
           "Who broke it", "What it cost"],
          0, "artifact_evidence",
          "A pot's shape and clay tell us about food and craft.",
          "شكل الوعاء وطينه يخبراننا عن الطعام والحرفة.",
          "A broken pot can tell us what people ate and how they made things.",
          "يمكن أن يخبرنا الوعاء المكسور بما أكله الناس وكيف صنعوا الأشياء."),
        Q("Which is the best evidence for how people lived?",
          "ما أفضل دليل على كيفية عيش الناس؟",
          ["Objects they used every day", "Stories made up later",
           "Pictures drawn today", "Guesses from a film"],
          0, "source_analysis",
          "Everyday objects show real life, not stories.",
          "الأشياء اليومية تُظهر الحياة الحقيقية، وليس القصص.",
          "Objects people used every day are the best evidence for how they lived.",
          "الأشياء التي استخدمها الناس كل يوم هي أفضل دليل على كيفية عيشهم."),
        Q("What does 'cause and effect' mean?",
          "ماذا يعني «السبب والنتيجة»؟",
          ["One thing makes another thing happen", "Two things happen at the same time",
           "One thing hides another", "Two things look the same"],
          0, "cause_effect",
          "A cause is why something happened; an effect is what happened.",
          "السبب هو لماذا حدث شيء؛ والنتيجة هي ما حدث.",
          "'Cause and effect' means one thing makes another thing happen.",
          "«السبب والنتيجة» تعني أن شيئاً يجعل شيئاً آخر يحدث."),
    ]
    s03 = quiz_stage(r, 3, q03, ["source_analysis", "artifact_evidence", "cause_effect"])

    s04 = run_stage(r, 4, "even", 4, 5,
                    "Catch the even numbers! An archaeologist found 4 old coins in one dig — and 4 is even.",
                    "اجمع الأعداد الزوجية! وجد عالم آثار 4 عملات قديمة في حفرية واحدة — والعدد 4 زوجي.",
                    ["number_sense", "artifact_evidence"])

    q05_new = Q("Which of these is a secondary source?",
                "أي مما يلي مصدر ثانوي؟",
                ["A history book written today", "A letter from 1903",
                 "A photo from 1903", "A coin from 1903"],
                0, "source_analysis",
                "A secondary source is made later, using primary sources.",
                "المصدر الثانوي يُصنع لاحقاً، باستخدام المصادر الأولية.",
                "A history book written today is a secondary source.",
                "كتاب التاريخ المكتوب اليوم مصدر ثانوي.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["artifact_evidence", "source_analysis"])

    q06 = [
        Q("Why do historians compare many sources?",
          "لماذا يقارن المؤرخون مصادر كثيرة؟",
          ["One source can be wrong or incomplete", "Many sources are prettier",
           "Many sources are easier to read", "One source is always a lie"],
          0, "historical_reasoning",
          "One source may miss something or get it wrong.",
          "قد يفوت مصدر واحد شيئاً أو يخطئ فيه.",
          "Historians compare many sources because one source can be wrong or incomplete.",
          "يقارن المؤرخون مصادر كثيرة لأن مصدراً واحداً قد يكون خاطئاً أو ناقصاً."),
        Q("Why might two people describe the same event differently?",
          "لماذا قد يصف شخصان الحدث نفسه بشكل مختلف؟",
          ["They saw it from different sides", "One of them is always lying",
           "Events change when told", "They were in different years"],
          0, "historical_reasoning",
          "Two people can see the same event from different places.",
          "يمكن لشخصين رؤية الحدث نفسه من مكانين مختلفين.",
          "Two people might describe the same event differently because they saw it from different sides.",
          "قد يصف شخصان الحدث نفسه بشكل مختلف لأنهما رأياه من جهتين مختلفتين."),
        Q("Why is a copy of a letter weaker evidence than the letter itself?",
          "لماذا تُعد نسخة من رسالة دليلاً أضعف من الرسالة نفسها؟",
          ["Copies can change words by mistake", "Copies are always fake",
           "Copies are too new", "Copies are hard to read"],
          0, "historical_reasoning",
          "Each copy can add a small mistake.",
          "كل نسخة قد تضيف خطأ صغيراً.",
          "A copy is weaker evidence because copies can change words by mistake.",
          "النسخة دليل أضعف لأن النسخ قد يغيّر الكلمات بالخطأ."),
        Q("Why does the order of layers in a dig matter?",
          "لماذا يهم ترتيب الطبقات في الحفرية؟",
          ["Deeper layers are usually older", "Deeper layers are always gold",
           "Deeper layers are easier to dig", "Deeper layers are newer"],
          0, "historical_reasoning",
          "New soil piles on top of old soil, so deeper layers are usually older.",
          "تتراكم التربة الجديدة فوق التربة القديمة، فالطبقات الأعمق عادة أقدم.",
          "The order of layers matters because deeper layers are usually older.",
          "يهم ترتيب الطبقات لأن الطبقات الأعمق عادة أقدم."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(2, 3), (1, 4), (4, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the tools are made of stone?",
                                 "كم سُدساً من الأدوات مصنوع من الحجر؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "3 scrolls: 2 are open. "
                           "4 pots: 1 is whole. "
                           "6 tools: 4 are made of stone. "
                           "Match the fractions, then answer the question.",
                           "3 لفائف: 2 منها مفتوحة. "
                           "و4 قدور: 1 منها سليم. "
                           "و6 أدوات: 4 منها مصنوعة من الحجر. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, 6,
                    "Catch the multiples of 5! A dig found 5 layers of earth — and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! وجدت حفرية 5 طبقات من التراب — والعدد 5 من مضاعفات العدد 5.",
                    ["number_sense", "artifact_evidence"])

    q09_new = Q("What do we call the study of old objects?",
                "ماذا نسمي دراسة الأشياء القديمة؟",
                ["Archaeology", "Astronomy", "Geology", "Biology"],
                0, "artifact_evidence",
                "Archaeology is the study of old objects and places.",
                "علم الآثار هو دراسة الأشياء والأماكن القديمة.",
                "The study of old objects is called archaeology.",
                "تُسمى دراسة الأشياء القديمة علم الآثار.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["artifact_evidence", "source_analysis", "historical_reasoning"])

    q10_new = Q("The Rosetta Stone helped people do what?",
                "فيما ساعد حجر رشيد الناس؟",
                ["Read hieroglyphs", "Build pyramids", "Sail the Nile", "Count years"],
                0, "source_analysis",
                "The Rosetta Stone, found in 1799, has the same words in hieroglyphs and Greek.",
                "حجر رشيد، الذي عُثر عليه عام 1799، يحمل نفس الكلمات بالهيروغليفية واليونانية.",
                "The Rosetta Stone helped people read hieroglyphs.",
                "ساعد حجر رشيد الناس على قراءة الهيروغليفية.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["artifact_evidence", "source_analysis", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    q01 = [
        Q("Which event happened first?",
          "أي حدث وقع أولاً؟",
          ["The first Olympic Games (776 BCE)", "The printing press (about 1440)",
           "The first flight (1903)", "Columbus sails (1492)"],
          0, "timeline_mastery",
          "776 BCE is before 1440, 1492 and 1903.",
          "عام 776 قبل الميلاد قبل أعوام 1440 و1492 و1903.",
          "The first Olympic Games (776 BCE) happened first.",
          "الألعاب الأولمبية الأولى (776 قبل الميلاد) وقعت أولاً."),
        Q("Which came after the pyramids were built?",
          "أي مما يلي جاء بعد بناء الأهرامات؟",
          ["The first Olympic Games", "The first wheel", "The pyramids", "The first humans"],
          0, "timeline_mastery",
          "The pyramids were built about 2560 BCE; the first Olympics were in 776 BCE.",
          "بُنيت الأهرامات نحو عام 2560 قبل الميلاد؛ أما الألعاب الأولمبية الأولى فكانت عام 776 قبل الميلاد.",
          "The first Olympic Games came after the pyramids were built.",
          "الألعاب الأولمبية الأولى جاءت بعد بناء الأهرامات."),
        Q("What does BCE mean?",
          "ماذا يعني «BCE»؟",
          ["Before the Common Era", "Before the Current Event",
           "Between Centuries Early", "Before the Calendar Ends"],
          0, "timeline_mastery",
          "BCE means 'Before the Common Era' — years before year 1.",
          "تعني «BCE» «قبل الحقبة العامة» — أي السنوات قبل السنة الأولى.",
          "BCE means 'Before the Common Era'.",
          "تعني «BCE» «قبل الحقبة العامة»."),
        Q("Which of these is the oldest?",
          "أي مما يلي الأقدم؟",
          ["The wheel (about 3500 BCE)", "The Great Pyramid (about 2560 BCE)",
           "The Colosseum (about 80 CE)", "The printing press (about 1440)"],
          0, "timeline_mastery",
          "3500 BCE is earlier than 2560 BCE, 80 CE and 1440.",
          "عام 3500 قبل الميلاد أقدم من عام 2560 قبل الميلاد وعام 80 وعام 1440.",
          "The wheel (about 3500 BCE) is the oldest.",
          "العجلة (نحو عام 3500 قبل الميلاد) هي الأقدم."),
    ]
    s01 = quiz_stage(r, 1, q01, ["timeline_mastery", "chronology"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (2, 3), (1, 2), (1, 6)]),
                       ["fraction_recognition", "artifact_counting"],
                       instruction_override=(
                           "4 events: 3 happened before year 1. "
                           "3 dates: 2 are BCE. "
                           "2 eras: 1 is called BCE. "
                           "6 cards: 1 shows the year 1903. "
                           "Match each fraction to the pie that shows it.",
                           "4 أحداث: 3 منها وقعت قبل السنة الأولى. "
                           "و3 تواريخ: 2 منها قبل الميلاد. "
                           "وعصران: 1 منهما يُسمى قبل الميلاد. "
                           "و6 بطاقات: 1 منها تُظهر عام 1903. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q03 = [
        Q("Put these in order: Rome founded, first Olympics, first flight.",
          "رتّب هذه الأحداث: تأسيس روما، الألعاب الأولمبية الأولى، أول رحلة طيران.",
          ["First Olympics, Rome founded, first flight",
           "Rome founded, first Olympics, first flight",
           "First flight, Rome founded, first Olympics",
           "First Olympics, first flight, Rome founded"],
          0, "timeline_mastery",
          "First Olympics 776 BCE, Rome founded 753 BCE, first flight 1903.",
          "الألعاب الأولمبية الأولى عام 776 قبل الميلاد، وتأسيس روما عام 753 قبل الميلاد، وأول رحلة طيران عام 1903.",
          "The order is: first Olympics, Rome founded, first flight.",
          "الترتيب هو: الألعاب الأولمبية الأولى، ثم تأسيس روما، ثم أول رحلة طيران."),
        Q("How many years are there between 776 BCE and 753 BCE?",
          "كم سنة بين عام 776 قبل الميلاد وعام 753 قبل الميلاد؟",
          ["23", "33", "13", "43"],
          0, "timeline_mastery",
          "776 - 753 = 23.",
          "776 - 753 = 23.",
          "There are 23 years between 776 BCE and 753 BCE.",
          "هناك 23 سنة بين عام 776 قبل الميلاد وعام 753 قبل الميلاد."),
        Q("Which happened in the same century as the printing press?",
          "أي مما يلي حدث في نفس قرن المطبعة؟",
          ["Columbus sails (1492)", "The first flight (1903)",
           "The first Olympics (776 BCE)", "Rome founded (753 BCE)"],
          0, "timeline_mastery",
          "The printing press (about 1440) and Columbus (1492) are both in the 1400s.",
          "المطبعة (نحو عام 1440) وكولومبوس (1492) كلاهما في القرن الخامس عشر.",
          "Columbus sails (1492) happened in the same century as the printing press.",
          "أبحر كولومبوس (1492) في نفس قرن المطبعة."),
        Q("What year is 100 years after 1903?",
          "ما السنة التي تأتي بعد 100 سنة من عام 1903؟",
          ["2003", "1803", "1904", "2000"],
          0, "timeline_mastery",
          "1903 + 100 = 2003.",
          "1903 + 100 = 2003.",
          "100 years after 1903 is 2003.",
          "بعد 100 سنة من عام 1903 تأتي سنة 2003."),
    ]
    s03 = quiz_stage(r, 3, q03, ["timeline_mastery", "chronology"])

    s04 = run_stage(r, 4, "multiple_of_3", 3, 5,
                    "Catch the multiples of 3! There are 3 big pyramids at Giza — and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! هناك 3 أهرامات كبيرة في الجيزة — والعدد 3 من مضاعفات العدد 3.",
                    ["number_sense", "timeline_mastery"])

    q05_new = Q("Which is older: the Great Wall or the Eiffel Tower?",
                "أيهما أقدم: سور الصين العظيم أم برج إيفل؟",
                ["The Great Wall", "The Eiffel Tower",
                 "They are the same age", "Neither is old"],
                0, "timeline_mastery",
                "The Great Wall was built over many centuries, long before the Eiffel Tower in 1889.",
                "بُني سور الصين العظيم على مدى قرون كثيرة، قبل برج إيفل عام 1889 بزمن طويل.",
                "The Great Wall is older than the Eiffel Tower.",
                "سور الصين العظيم أقدم من برج إيفل.")
    s05 = quiz_stage(r, 5, [vary(q01[0], 1), vary(q01[1], 2), vary(q03[0], 3),
                            vary(q03[1], 1), q05_new],
                     ["timeline_mastery", "chronology"])

    q06 = [
        Q("Why do historians use timelines?",
          "لماذا يستخدم المؤرخون الخطوط الزمنية؟",
          ["To see the order and gaps between events", "To make events longer",
           "To hide old events", "To change the past"],
          0, "historical_reasoning",
          "A timeline shows order and how far apart events are.",
          "يُظهر الخط الزمني الترتيب والمسافات بين الأحداث.",
          "Historians use timelines to see the order and gaps between events.",
          "يستخدم المؤرخون الخطوط الزمنية لرؤية ترتيب الأحداث والمسافات بينها."),
        Q("Why is 1 BCE followed by 1 CE?",
          "لماذا يأتي عام 1 بعد عام 1 قبل الميلاد مباشرة؟",
          ["There is no year 0 in this system", "Year 0 was lost",
           "Years restart every 100 years", "BCE years count backwards"],
          0, "historical_reasoning",
          "Our calendar goes straight from 1 BCE to 1 CE — there is no year 0.",
          "تقويمنا ينتقل مباشرة من عام 1 قبل الميلاد إلى عام 1 — لا يوجد عام 0.",
          "1 BCE is followed by 1 CE because there is no year 0 in this system.",
          "يأتي عام 1 بعد عام 1 قبل الميلاد مباشرة لأنه لا يوجد عام 0 في هذا النظام."),
        Q("Why do we say 'about' before old dates?",
          "لماذا نقول «نحو» قبل التواريخ القديمة؟",
          ["Old dates are often not exact", "Old dates are always wrong",
           "Old dates change every year", "Old dates are secret"],
          0, "historical_reasoning",
          "For very old events we often know the time only roughly.",
          "بالنسبة للأحداث القديمة جداً، غالباً ما نعرف وقتها تقريباً فقط.",
          "We say 'about' before old dates because old dates are often not exact.",
          "نقول «نحو» قبل التواريخ القديمة لأن التواريخ القديمة غالباً ليست دقيقة."),
        Q("Why does the order of events matter in history?",
          "لماذا يهم ترتيب الأحداث في التاريخ؟",
          ["Causes come before their effects", "Old events are always bigger",
           "New events are always better", "Order makes events shorter"],
          0, "historical_reasoning",
          "A cause must come before the effect it makes.",
          "يجب أن يأتي السبب قبل النتيجة التي يسببها.",
          "The order of events matters because causes come before their effects.",
          "يهم ترتيب الأحداث لأن الأسباب تأتي قبل نتائجها."),
    ]
    s06 = quiz_stage(r, 6, q06, ["historical_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(5, 6), (2, 4), (1, 3)]),
                       ["fraction_recognition", "fraction_multi_step", "artifact_counting"],
                       followup=("How many sixths of the timelines are in the right order?",
                                 "كم سُدساً من الخطوط الزمنية مرتبة ترتيباً صحيحاً؟",
                                 ["4", "5", "3", "2"], 1),
                       instruction_override=(
                           "6 timelines: 5 are in the right order. "
                           "4 maps: 2 show Rome. "
                           "3 clocks: 1 shows noon. "
                           "Match the fractions, then answer the question.",
                           "6 خطوط زمنية: 5 منها مرتبة ترتيباً صحيحاً. "
                           "و4 خرائط: 2 منها تُظهر روما. "
                           "و3 ساعات: 1 منها تُظهر الظهر. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 1492, 6,
                    "Catch the even numbers! Columbus sailed in 1492 — and 1492 is even.",
                    "اجمع الأعداد الزوجية! أبحر كولومبوس عام 1492 — والعدد 1492 زوجي.",
                    ["number_sense", "chronology"])

    q09_new = Q("How many years passed between the printing press (about 1440) and the first flight (1903)?",
                "كم سنة مرت بين المطبعة (نحو عام 1440) وأول رحلة طيران (1903)؟",
                ["About 463", "About 363", "About 563", "About 263"],
                0, "chronology",
                "1903 - 1440 = 463.",
                "1903 - 1440 = 463.",
                "About 463 years passed between the printing press and the first flight.",
                "مرت نحو 463 سنة بين المطبعة وأول رحلة طيران.")
    s09 = quiz_stage(r, 9, [vary(q01[2], 2), vary(q01[3], 1), vary(q03[2], 3),
                            vary(q03[3], 2), vary(q06[1], 1), q09_new],
                     ["timeline_mastery", "chronology", "historical_reasoning"])

    q10_new = Q("Which event is closest to today?",
                "أي حدث هو الأقرب إلى اليوم؟",
                ["The first flight (1903)", "The printing press (about 1440)",
                 "Columbus sails (1492)", "The first Olympics (776 BCE)"],
                0, "timeline_mastery",
                "1903 is the most recent of these dates.",
                "عام 1903 هو أحدث هذه التواريخ.",
                "The first flight (1903) is closest to today.",
                "أول رحلة طيران (1903) هي الأقرب إلى اليوم.")
    s10 = quiz_stage(r, 10, [vary(q01[0], 3), vary(q01[1], 1), vary(q03[0], 2),
                             vary(q03[1], 3), vary(q06[0], 2), q10_new],
                     ["timeline_mastery", "chronology", "historical_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


BUILDERS = {1: region1, 2: region2, 3: region3, 4: region4, 5: region5,
            6: region6, 7: region7, 8: region8, 9: region9, 10: region10}


# ---------------------------------------------------------------- main
def main():
    all_stages = []
    for r in range(1, 11):
        meta = REGIONS[r]
        assert meta["id"] not in RESERVED, "region id collides: %s" % meta["id"]
        L("REGION.HISTORY.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.HISTORY.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "history_r%d_s%02d" % (r, i)
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.HISTORY.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "history", "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # Write the flat locale fragment (same format as data/l10n.json).
    frag_dir = os.path.join(ROOT, "data", "l10n_fragments")
    os.makedirs(frag_dir, exist_ok=True)
    frag_path = os.path.join(frag_dir, "history.json")
    with open(frag_path, "w", encoding="utf-8") as f:
        json.dump(L10N, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    print("wrote %s (%d keys)" % (frag_path, len(L10N)))
    # Self-check: every referenced locale key exists in the fragment,
    # non-empty in both languages; no placeholder text anywhere.
    ids = [st["stage_id"] for st in all_stages]
    assert len(set(ids)) == len(ids) == 100, "stage id problem"
    bad = [t for t in ("TODO", "XXX", "Lorem", "placeholder", "TBD")
           if any(t in v["en"] or t in v["ar"] for v in L10N.values())]
    assert not bad, "placeholder text found: %s" % bad
    for st in all_stages:
        for lk in st["locale_keys"].values():
            assert lk in L10N, "missing locale key %s" % lk
            assert L10N[lk]["ar"] and L10N[lk]["en"], "empty locale %s" % lk
        content = st.get("content", {})
        for q in content.get("questions", []):
            for kk in ("text_key", "hint_key", "explanation_key"):
                assert q[kk] in L10N, "missing key %s" % q[kk]
            assert len(set(q["options"])) == len(q["options"]), "dup options %s" % q["id"]
            assert 0 <= q["correct_index"] < len(q["options"])
        for p in content.get("pairs", []):
            assert (p["target"]["filled"], p["target"]["total"]) in ALLOWED_PIES, \
                "bad pie %s" % p
        if "rule_key" in content:
            assert content["rule_key"] in L10N
            assert content["rule"] in ("even", "multiple_of_3", "multiple_of_5")
        fu = content.get("followup", {})
        if fu:
            assert fu["text_key"] in L10N
    print("OK: 100 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

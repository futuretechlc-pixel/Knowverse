#!/usr/bin/env python3
"""Generate KNOWVERSE Geography Kingdom regions 1-10 (data + locales).

Authoritative content source for Geography R1..R10. Run from the project root:
    python3 tools/gen_geography_regions.py
Writes data/kingdoms/geography/region01.json .. region10.json and the flat
locale fragment data/l10n_fragments/geography.json (all new keys, AR+EN).
It does NOT touch data/l10n.json or data/kingdoms.json (the coordinator
merges the fragment and wires the regions in).

GDD GAP (documented): the GDD/TDD v1.0 defines the Geography Kingdom
learning outcomes (maps, continents, countries, capitals, landforms,
oceans, climate, navigation, spatial reasoning), signature environments
(map islands, ocean routes, mountain regions, climate zones, a globe
observatory), the activity set (Map Explorer, Country Finder, Capital
Challenge, Ocean Adventure, Mountain Climber, Flag Match, World
Navigator, Climate Puzzle, Geography Race, Earth Guardian) and the story
(reconnect the world map by navigating routes and interpreting geographic
clues), but it does NOT define per-region themes for Geography regions
1-10. The mapping below is therefore the documented local choice,
following the doc's outcome/activity list in order with rising
difficulty, the section 6.2 ten-stage pattern, and section 6.4 (every
stage varies >= 2 dimensions: objective, content set, interaction,
narrative context -- never just a number):

    R1  map_islands       What is a map: directions, compass, symbols,
                          scale (Map Explorer). Guardian: Map Explorer.
    R2  continents        The seven continents. Guardian of Continents.
    R3  oceans_seas       The five oceans and seas. Ocean Guardian.
    R4  landforms         Mountains, valleys, deserts, rivers, islands.
                          Mountain Climber.
    R5  countries_flags   Countries and flags. Flag Master.
    R6  capitals          Capitals of the world. Capital Master.
    R7  climate_zones     Climate zones, weather, seasons. Climate Keeper.
    R8  navigation        Navigation, routes, globe skills. World Navigator.
    R9  rivers_lakes      Great rivers and lakes of the world.
                          River Guardian.
    R10 globe_observatory Earth Guardian: mixed mastery of the whole
                          kingdom. Earth Guardian.

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the
Language/Science generators: quiz options and puzzle pieces are literal
data strings. Country and capital names are proper names, identical in
both languages by design. Where English words are needed (compass, north,
desert...), the options ARE the learning content and the question / hint /
explanation locale keys (AR+EN) make the task clear in both language
modes; the Arabic question text names the concept in Arabic and gives the
English word in parentheses so the child can connect the two.

Puzzle fractions are framed via counts in the subject: each puzzle
instruction enumerates a small set (4 compass directions, 4 oceans, 6
flags...) and states how many of the set have a property; every count is
checked true while authoring and the generator asserts the fraction is
in the allowed pie set. Number Run rules are framed by a count the child
just computed (e.g. 5 of the 7 continents touch the Northern Hemisphere,
so multiples of 5; 2 of the 7 continents are the Americas, so even).

FACTS CHECKED WHILE AUTHORING (no invented facts, approximations worded
as "about"): 7 continents; 5 oceans (Pacific largest, Arctic smallest
and coldest, Southern around Antarctica, Indian between Africa and
Australia, Atlantic between Europe/Africa and the Americas); capitals
current and correct (Cairo/Egypt, Paris/France, Tokyo/Japan,
Canberra/Australia, Ottawa/Canada, Brasilia/Brazil, London/UK,
Berlin/Germany, Rome/Italy, Madrid/Spain, Beijing/China, New
Delhi/India, Moscow/Russia -- the last is used only as a distractor);
Mount Everest tallest mountain; Sahara largest hot desert; Nile longest
river, Amazon longest in South America, Yangtze longest in Asia, Danube
flows through many European countries; Lake Baikal deepest lake, Lake
Victoria largest lake in Africa, Caspian Sea largest lake by area
(salty); 5 of the 7 continents touch the Northern Hemisphere (all but
Australia and Antarctica); the Pacific, Atlantic and Indian are the
three largest oceans; Canberra was built as Australia's capital between
Sydney and Melbourne; Brasilia was built in 1960 as Brazil's planned
capital inland. Contested capitals are avoided entirely.

Modeled on tools/gen_language_regions.py (same L() helper, stage
builders, _place/_opts4 helpers) and tools/gen_science_regions.py.
Difficulty is DIFF[seq] + (region_number - 1), capped at 5. Fall speed
280 for R1 rising to ~397 for R10, +40 on s08. Quiz stages have exactly
4 questions, completion {minimum_correct: 3, required_actions: 4}.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "geography"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="map_islands", name_en="Map Islands",
            name_ar="جزر الخرائط", age="7_9", fall=280,
            topic_en="what a map is",
            topic_ar="ما هي الخريطة",
            desc_en="What is a map: directions, compass, symbols and scale — 10 stages",
            desc_ar="ما هي الخريطة: الاتجاهات والبوصلة والرموز والمقياس — 10 مراحل",
            guardian_en="Map Explorer", guardian_ar="مستكشف الخرائط",
            skill="map_reading"),
    2: dict(id="continents", name_en="Continents",
            name_ar="القارات", age="7_9", fall=293,
            topic_en="the seven continents",
            topic_ar="القارات السبع",
            desc_en="The seven continents: the big pieces of land on Earth — 10 stages",
            desc_ar="القارات السبع: قطع اليابسة الكبيرة على الأرض — 10 مراحل",
            guardian_en="Guardian of Continents", guardian_ar="حارس القارات",
            skill="continent_knowledge"),
    3: dict(id="oceans_seas", name_en="Oceans and Seas",
            name_ar="المحيطات والبحار", age="7_9", fall=306,
            topic_en="the five oceans and seas",
            topic_ar="المحيطات الخمسة والبحار",
            desc_en="The five oceans and seas: the great waters of the world — 10 stages",
            desc_ar="المحيطات الخمسة والبحار: مياه العالم العظيمة — 10 مراحل",
            guardian_en="Ocean Guardian", guardian_ar="حارس المحيطات",
            skill="ocean_knowledge"),
    4: dict(id="landforms", name_en="Landforms",
            name_ar="التضاريس", age="10_12", fall=319,
            topic_en="mountains, valleys, deserts, rivers and islands",
            topic_ar="الجبال والوديان والصحارى والأنهار والجزر",
            desc_en="Landforms: mountains, valleys, deserts, rivers and islands — 10 stages",
            desc_ar="التضاريس: الجبال والوديان والصحارى والأنهار والجزر — 10 مراحل",
            guardian_en="Mountain Climber", guardian_ar="متسلق الجبال",
            skill="landform_knowledge"),
    5: dict(id="countries_flags", name_en="Countries and Flags",
            name_ar="الدول والأعلام", age="10_12", fall=332,
            topic_en="countries and flags",
            topic_ar="الدول والأعلام",
            desc_en="Countries and flags: recognise a country by its flag — 10 stages",
            desc_ar="الدول والأعلام: تعرّف على الدولة من علمها — 10 مراحل",
            guardian_en="Flag Master", guardian_ar="سيد الأعلام",
            skill="flag_matching"),
    6: dict(id="capitals", name_en="Capitals",
            name_ar="العواصم", age="10_12", fall=345,
            topic_en="capitals of the world",
            topic_ar="عواصم العالم",
            desc_en="Capitals of the world: the capital city of each country — 10 stages",
            desc_ar="عواصم العالم: عاصمة كل دولة — 10 مراحل",
            guardian_en="Capital Master", guardian_ar="سيد العواصم",
            skill="capital_knowledge"),
    7: dict(id="climate_zones", name_en="Climate Zones",
            name_ar="المناطق المناخية", age="10_12", fall=358,
            topic_en="climate zones, weather and seasons",
            topic_ar="المناطق المناخية والطقس والفصول",
            desc_en="Climate zones, weather and seasons: hot, cold, dry and rainy — 10 stages",
            desc_ar="المناطق المناخية والطقس والفصول: حار وبارد وجاف وممطر — 10 مراحل",
            guardian_en="Climate Keeper", guardian_ar="حارس المناخ",
            skill="climate_knowledge"),
    8: dict(id="navigation", name_en="Navigation",
            name_ar="الملاحة", age="10_12", fall=371,
            topic_en="navigation, routes and globe skills",
            topic_ar="الملاحة والطرق ومهارات الكرة الأرضية",
            desc_en="Navigation, routes and globe skills: find your way around Earth — 10 stages",
            desc_ar="الملاحة والطرق ومهارات الكرة الأرضية: اعرف طريقك حول الأرض — 10 مراحل",
            guardian_en="World Navigator", guardian_ar="ملّاح العالم",
            skill="navigation"),
    9: dict(id="rivers_lakes", name_en="Rivers and Lakes",
            name_ar="الأنهار والبحيرات", age="13_14", fall=384,
            topic_en="great rivers and lakes of the world",
            topic_ar="أنهار العالم وبحيراته العظيمة",
            desc_en="Great rivers and lakes of the world: the waters that shape life — 10 stages",
            desc_ar="أنهار العالم وبحيراته العظيمة: المياه التي تشكّل الحياة — 10 مراحل",
            guardian_en="River Guardian", guardian_ar="حارس الأنهار",
            skill="river_knowledge"),
    10: dict(id="globe_observatory", name_en="Globe Observatory",
             name_ar="مرصد الكرة الأرضية", age="13_14", fall=397,
             topic_en="the whole Geography Kingdom",
             topic_ar="مملكة الجغرافيا كلها",
             desc_en="Earth Guardian: mixed mastery of the whole kingdom — 10 stages",
             desc_ar="حارس الأرض: مراجعة شاملة لمملكة الجغرافيا كلها — 10 مراحل",
             guardian_en="Earth Guardian", guardian_ar="حارس الأرض",
             skill="geography_mastery"),
}

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 4), (4, 6), (5, 6)]

# Number-run item sets (10 items, exactly 5 or 6 good items, need 5).
RUN_ITEMS = {
    "even": [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],          # 6 good
    "multiple_of_3": [3, 7, 9, 4, 12, 8, 15, 5, 21, 10],  # 5 good
    "multiple_of_5": [5, 7, 10, 4, 15, 8, 20, 6, 25, 9],  # 5 good
}


# ---------------------------------------------------------------- helpers
def _place(options, correct, seed):
    """Place `correct` at a deterministic varying index; options unique."""
    assert correct not in options, "correct already in options: %s" % correct
    assert len(set(options)) == len(options), "duplicate options: %s" % options
    idx = seed % (len(options) + 1)
    out = list(options)
    out.insert(idx, correct)
    assert len(set(out)) == len(out), "duplicate after insert: %s" % out
    return out, idx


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


def Q(t):
    """Build a QSpec from a tuple:
    (text_en, text_ar, correct, d1, d2, d3, skill,
     hint_en, hint_ar, exp_en, exp_ar, seed).
    The correct answer is placed at a deterministic varying index."""
    (te, ta, correct, d1, d2, d3, skill, he, ha, ee, ea, seed) = t
    options, ci = _place([str(d1), str(d2), str(d3)], str(correct), seed)
    return QSpec(te, ta, options, ci, skill, he, ha, ee, ea)


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Tap the correct answer."),
    2: ("Match the fractions", "Match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use geography in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer geography puzzles", "Match the fractions, then answer the follow-up question."),
    8: ("A fast geography challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("طابق الكسور", "طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدم الجغرافيا في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز الجغرافيا الأطول", "طابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع في الجغرافيا", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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
    return min(5, _DIFF[seq] + r - 1)


def _lk(r, seq, suffix):
    return "STAGE.GEOGRAPHY.R%d.S%02d.%s" % (r, seq, suffix)


def quiz_stage(r, seq, questions, skills):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    assert len(questions) == 4, "quiz stage r%d s%d needs 4 questions" % (r, seq)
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
          "You defeated the %s! The world map is whole again!" % meta["guardian_en"],
          "هزمت %s! خريطة العالم أصبحت كاملة من جديد!" % meta["guardian_ar"])
    return {"stage_id": "geography_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "quiz", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": lk, "mechanic": mech,
            "content": {"questions": qs},
            "completion": {"minimum_correct": 3, "required_actions": 4},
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
    return {"stage_id": "geography_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content,
            "completion": {"minimum_correct": n - 1 if n <= 5 else n - 2,
                           "required_actions": n},
            "reward_policy": "standard_stage", "content_version": 1}


def check_rule_count(rule, n):
    """The number-run rule must match the framing count n."""
    if rule == "even":
        assert n % 2 == 0, "rule even but count is %d" % n
    elif rule == "multiple_of_3":
        assert n % 3 == 0, "rule multiple_of_3 but count is %d" % n
    elif rule == "multiple_of_5":
        assert n % 5 == 0, "rule multiple_of_5 but count is %d" % n
    else:
        raise AssertionError("unknown rule %s" % rule)


def run_stage(r, seq, rule, count, rule_en, rule_ar, skills):
    check_rule_count(rule, count)
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    L(_lk(r, seq, "RULE"), rule_en, rule_ar)
    assert rule in ("even", "multiple_of_3", "multiple_of_5"), "unknown rule %s" % rule
    items = RUN_ITEMS[rule]
    need_correct = 5
    good = sum(1 for it in items
               if (rule == "even" and it % 2 == 0)
               or (rule == "multiple_of_3" and it % 3 == 0)
               or (rule == "multiple_of_5" and it % 5 == 0))
    assert len(items) >= 6 and good >= need_correct, \
        "run stage r%d s%d: only %d good items, need %d" % (r, seq, good, need_correct)
    fall = REGIONS[r]["fall"] + (40.0 if seq == 8 else 0.0)
    return {"stage_id": "geography_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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


def remix(pool, picks, seed0):
    """Rebuild questions from the pool tuples with new correct positions.
    picks: list of (pool_index, seed)."""
    return [Q(pool[i][:11] + (seed,)) for (i, seed) in picks]


# ================================================================ REGION 1
def region1():
    r = 1
    # s01 pool: introduce maps.
    A = [
        ("What is a map?",
         "ما هي الخريطة؟",
         "A drawing of a place", "A kind of food", "A song", "A toy car",
         "map_reading",
         "A map shows us a place from above.",
         "الخريطة تُظهر لنا مكاناً من الأعلى.",
         "A map is a drawing of a place — it shows roads, rivers and houses from above.",
         "الخريطة رسم لمكان — تُظهر الطرق والأنهار والبيوت من الأعلى."),
        ("Which direction is at the top of a compass rose?",
         "أي اتجاه يوجد في أعلى وردة البوصلة؟",
         "North", "South", "East", "West",
         "map_reading",
         "The top of a compass rose points to the cold North Pole.",
         "أعلى وردة البوصلة يشير إلى القطب الشمالي البارد.",
         "North is at the top of a compass rose.",
         "اتجاه الشمال (North) يوجد في أعلى وردة البوصلة."),
        ("What does the blue colour on a map usually show?",
         "ماذا يُظهر اللون الأزرق على الخريطة عادةً؟",
         "Water", "Mountains", "Roads", "Deserts",
         "map_reading",
         "Think of the sea — what colour is it on a map?",
         "فكّر في البحر — ما لونه على الخريطة؟",
         "Blue on a map usually shows water: seas, rivers and lakes.",
         "اللون الأزرق على الخريطة يُظهر الماء عادةً: البحار والأنهار والبحيرات."),
        ("How many main directions are on a compass rose?",
         "كم عدد الاتجاهات الرئيسية في وردة البوصلة؟",
         "4", "2", "6", "8",
         "map_reading",
         "Count them: north, east, south and west.",
         "عُدّها: الشمال والشرق والجنوب والغرب.",
         "There are 4 main directions: north, east, south and west.",
         "هناك 4 اتجاهات رئيسية: الشمال والشرق والجنوب والغرب."),
    ]
    # s03 pool: practise maps.
    B = [
        ("What is a compass (البوصلة) used for?",
         "ما استخدام البوصلة (Compass)؟",
         "Finding directions", "Cooking food", "Telling the time", "Measuring rain",
         "map_reading",
         "A compass has a needle that points north.",
         "للبوصلة إبرة تشير إلى الشمال.",
         "A compass is used for finding directions — its needle points north.",
         "البوصلة تُستخدم لمعرفة الاتجاهات — إبرتها تشير إلى الشمال."),
        ("What does a map key (مفتاح الخريطة) do?",
         "ماذا يفعل مفتاح الخريطة (Key)؟",
         "It explains the symbols", "It locks the map", "It makes the map bigger", "It colours the sea",
         "map_reading",
         "A key is like a small dictionary for the map.",
         "المفتاح مثل قاموس صغير للخريطة.",
         "A map key explains what each symbol on the map means.",
         "مفتاح الخريطة يشرح معنى كل رمز على الخريطة."),
        ("Which of these is a map symbol for a river?",
         "أيٌّ من هذه رموز الخريطة يدل على نهر؟",
         "A blue wavy line", "A red square", "A black star", "A green circle",
         "map_reading",
         "Rivers are water, and water is blue on a map.",
         "الأنهار ماء، والماء أزرق على الخريطة.",
         "A blue wavy line is the map symbol for a river.",
         "الخط الأزرق المتموّج هو رمز الخريطة للنهر."),
        ("What does the scale on a map tell us?",
         "ماذا يخبرنا المقياس على الخريطة؟",
         "How far things really are", "How old the map is", "Who made the map", "What colour to use",
         "map_reading",
         "The scale turns small map distances into real distances.",
         "المقياس يحوّل المسافات الصغيرة على الخريطة إلى مسافات حقيقية.",
         "The scale tells us how far things really are in the real world.",
         "المقياس يخبرنا كم تبعد الأشياء حقاً في العالم الحقيقي."),
    ]
    # s06 pool: reason about maps.
    C = [
        ("Why do maps use symbols instead of real pictures?",
         "لماذا تستخدم الخرائط الرموز بدلاً من الصور الحقيقية؟",
         "Symbols are small and clear", "Symbols are prettier", "Real pictures are too heavy", "Maps cannot show pictures",
         "geographic_reasoning",
         "A tiny picture of a real house would be too small to see.",
         "صورة حقيقية صغيرة لبيت ستكون صغيرة جداً لا تُرى.",
         "Symbols are small and clear, so a whole town can fit on one map.",
         "الرموز صغيرة وواضحة، فيمكن أن تتسع مدينة كاملة على خريطة واحدة."),
        ("Why does a compass rose have a north arrow?",
         "لماذا يوجد في وردة البوصلة سهم يشير إلى الشمال؟",
         "So we know which way is north", "So the map looks nice", "So we can count", "So the map is bigger",
         "geographic_reasoning",
         "Without north, we would not know which way the map faces.",
         "بدون الشمال لن نعرف في أي اتجاه تواجه الخريطة.",
         "The north arrow shows us which way is north, so we can read the map the right way round.",
         "سهم الشمال يُظهر لنا اتجاه الشمال، لنقرأ الخريطة بالطريقة الصحيحة."),
        ("Why is the sea blue on most maps?",
         "لماذا يكون البحر أزرق على معظم الخرائط؟",
         "Blue helps us see water quickly", "The sea is always blue", "Blue is the only colour", "Maps must be blue",
         "geographic_reasoning",
         "Colours on a map help our eyes find things fast.",
         "الألوان على الخريطة تساعد أعيننا على إيجاد الأشياء بسرعة.",
         "Blue helps us see water quickly — our eyes find the sea at once.",
         "اللون الأزرق يساعدنا على رؤية الماء بسرعة — فأعيننا تجد البحر فوراً."),
        ("Why do we need a map key?",
         "لماذا نحتاج إلى مفتاح الخريطة؟",
         "To understand what the symbols mean", "To open the map", "To fold the map", "To count the islands",
         "geographic_reasoning",
         "Symbols are secret codes until someone explains them.",
         "الرموز شفرات سرية حتى يشرحها لنا أحد.",
         "We need a map key to understand what the symbols mean.",
         "نحتاج إلى مفتاح الخريطة لنفهم معنى الرموز."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["map_reading"])
    # Puzzle: 4 compass directions (north, east, south, west).
    # 1 of 4 is north; 2 of 4 are east and west; 3 of 4 are not south;
    # 4 of 4 are directions on a compass rose.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["map_reading", "fraction_recognition"],
                       instruction_override=(
                           "A compass rose has 4 main directions: north, east, south, west. "
                           "1 of the 4 is north. 2 of the 4 are east and west. "
                           "3 of the 4 are not south. 4 of the 4 are directions on a compass rose. "
                           "Match each fraction to the pie that shows it.",
                           "وردة البوصلة فيها 4 اتجاهات رئيسية: الشمال والشرق والجنوب والغرب. "
                           "اتجاه 1 من 4 هو الشمال. واتجاهان من 4 هما الشرق والغرب. "
                           "و3 اتجاهات من 4 ليست الجنوب. و4 من 4 هي اتجاهات على وردة البوصلة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["map_reading"])
    s04 = run_stage(r, 4, "even", 4,
                    "Catch the even numbers! A compass rose has 4 main directions, and 4 is even.",
                    "اجمع الأعداد الزوجية! وردة البوصلة فيها 4 اتجاهات رئيسية، والعدد 4 زوجي.",
                    ["number_sense", "map_reading"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["map_reading"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 4 compass directions again, different fractions.
    # 1 of 2 halves: north+south are 2 of 4 = 1/2; 1 of 4 is east;
    # 3 of 4 are not west.
    s07 = puzzle_stage(r, 7, [("1/2", 1, 2), ("1/4", 1, 4), ("3/4", 3, 4)],
                       ["map_reading", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many quarters of the compass directions point north or south?",
                                 "كم ربعاً من اتجاهات البوصلة يشير إلى الشمال أو الجنوب؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "A compass rose has 4 main directions: north, east, south, west. "
                           "North and south are 2 of the 4 directions — that is 1 of 2 halves. "
                           "1 of the 4 is east. 3 of the 4 are not west. "
                           "Match the fractions, then answer the question.",
                           "وردة البوصلة فيها 4 اتجاهات رئيسية: الشمال والشرق والجنوب والغرب. "
                           "الشمال والجنوب اتجاهان من 4 — أي نصف الاتجاهات. "
                           "واتجاه 1 من 4 هو الشرق. و3 اتجاهات من 4 ليست الغرب. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3,
                    "Catch the multiples of 3! A map has 3 main parts: a title, a key and a compass rose.",
                    "اجمع مضاعفات العدد 3! الخريطة فيها 3 أجزاء رئيسية: عنوان ومفتاح ووردة بوصلة.",
                    ["number_sense", "map_reading"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["map_reading", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["map_reading", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
def region2():
    r = 2
    A = [
        ("How many continents are there on Earth?",
         "كم عدد القارات على الأرض؟",
         "7", "5", "4", "10",
         "continent_knowledge",
         "Count them on a globe: Asia, Africa, North America, South America, Europe, Australia, Antarctica.",
         "عُدّها على الكرة الأرضية: آسيا وأفريقيا وأمريكا الشمالية وأمريكا الجنوبية وأوروبا وأستراليا والقارة القطبية الجنوبية.",
         "There are 7 continents on Earth.",
         "هناك 7 قارات على الأرض."),
        ("Which is the largest continent?",
         "ما هي أكبر قارة؟",
         "Asia", "Africa", "Europe", "Australia",
         "continent_knowledge",
         "The largest continent is home to China, India and Russia.",
         "أكبر قارة هي موطن الصين والهند وروسيا.",
         "Asia is the largest continent.",
         "آسيا هي أكبر قارة."),
        ("Which continent is Egypt in?",
         "في أي قارة تقع مصر؟",
         "Africa", "Asia", "Europe", "South America",
         "continent_knowledge",
         "Egypt is in the north-east of this continent, next to the Mediterranean Sea.",
         "تقع مصر في الشمال الشرقي من هذه القارة، بجانب البحر المتوسط.",
         "Egypt is in Africa.",
         "تقع مصر في أفريقيا."),
        ("Which is the smallest continent?",
         "ما هي أصغر قارة؟",
         "Australia", "Asia", "Africa", "Europe",
         "continent_knowledge",
         "The smallest continent is also a country.",
         "أصغر قارة هي أيضاً دولة.",
         "Australia is the smallest continent.",
         "أستراليا هي أصغر قارة."),
    ]
    B = [
        ("Which continent is the coldest, covered in ice?",
         "أي قارة هي الأبرد، وتغطيها الثلوج؟",
         "Antarctica", "Africa", "Asia", "Australia",
         "continent_knowledge",
         "This continent is around the South Pole.",
         "هذه القارة حول القطب الجنوبي.",
         "Antarctica is the coldest continent — it is covered in ice around the South Pole.",
         "القارة القطبية الجنوبية (أنتاركتيكا) هي أبرد قارة — تغطيها الثلوج حول القطب الجنوبي."),
        ("Which two continents are called the Americas?",
         "ما القارتان اللتان تُسميان الأمريكتين؟",
         "North America and South America", "Asia and Africa", "Europe and Australia", "Africa and Europe",
         "continent_knowledge",
         "The Americas are the two continents on the west side of the Atlantic Ocean.",
         "الأمريكتان هما القارتان على الجانب الغربي من المحيط الأطلسي.",
         "North America and South America are called the Americas.",
         "أمريكا الشمالية وأمريكا الجنوبية تُسميان الأمريكتين."),
        ("Which continent is Brazil in?",
         "في أي قارة تقع البرازيل؟",
         "South America", "North America", "Africa", "Asia",
         "continent_knowledge",
         "Brazil is the biggest country in this continent, home to the Amazon rainforest.",
         "البرازيل أكبر دولة في هذه القارة، وموطن غابات الأمازون.",
         "Brazil is in South America.",
         "تقع البرازيل في أمريكا الجنوبية."),
        ("Which continent is France in?",
         "في أي قارة تقع فرنسا؟",
         "Europe", "Asia", "Africa", "Australia",
         "continent_knowledge",
         "France is next to Germany, Spain and Italy.",
         "فرنسا بجانب ألمانيا وإسبانيا وإيطاليا.",
         "France is in Europe.",
         "تقع فرنسا في أوروبا."),
    ]
    C = [
        ("Why is Antarctica so cold?",
         "لماذا القارة القطبية الجنوبية (أنتاركتيكا) باردة جداً؟",
         "It is around the South Pole, far from the Sun's warmth", "It is near the equator", "It has no mountains", "It is under the sea",
         "geographic_reasoning",
         "The South Pole gets very little direct sunlight.",
         "القطب الجنوبي يصله ضوء شمس مباشر قليل جداً.",
         "Antarctica is around the South Pole, where the Sun's rays are weak, so it stays frozen.",
         "أنتاركتيكا حول القطب الجنوبي، حيث أشعة الشمس ضعيفة، فتبقى متجمدة."),
        ("Why do we call Asia the largest continent?",
         "لماذا نسمي آسيا أكبر قارة؟",
         "It covers the most land", "It has the most oceans", "It is the coldest", "It has the most islands",
         "geographic_reasoning",
         "Largest means it covers the most land of all the continents.",
         "الأكبر تعني أنها تغطي أكبر مساحة من اليابسة بين القارات.",
         "Asia covers the most land of all the continents, so it is the largest.",
         "آسيا تغطي أكبر مساحة من اليابسة بين كل القارات، لذلك هي الأكبر."),
        ("Why is Australia called both a continent and a country?",
         "لماذا تُسمى أستراليا قارة ودولة معاً؟",
         "It is one big island country that is a whole continent", "It is the smallest ocean", "It has no cities", "It is in two oceans",
         "geographic_reasoning",
         "One country covers the whole continent — no other continent is like that.",
         "دولة واحدة تغطي القارة كلها — ولا قارة أخرى مثلها.",
         "Australia is one big island country that fills a whole continent.",
         "أستراليا دولة جزيرة كبيرة تملأ قارة كاملة."),
        ("Why do continents matter on a map?",
         "لماذا تهم القارات على الخريطة؟",
         "They help us find where countries are", "They make the map blue", "They hide the oceans", "They count the stars",
         "geographic_reasoning",
         "A continent is like a big chapter in the atlas — it groups countries together.",
         "القارة مثل فصل كبير في الأطلس — تجمع الدول معاً.",
         "Continents help us find where countries are — first find the continent, then the country.",
         "القارات تساعدنا على إيجاد الدول — نجد القارة أولاً ثم الدولة."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["continent_knowledge"])
    # Puzzle: 4 continents — Asia, Africa, North America, South America.
    # 1 of 4 is the largest (Asia); 2 of 4 are the Americas;
    # 3 of 4 are not Africa; 4 of 4 are continents.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["continent_knowledge", "fraction_recognition"],
                       instruction_override=(
                           "Look at these 4 continents: Asia, Africa, North America, South America. "
                           "1 of the 4 is the largest continent (Asia). "
                           "2 of the 4 are the Americas (North America and South America). "
                           "3 of the 4 are not Africa. 4 of the 4 are continents. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى هذه القارات الأربع: آسيا وأفريقيا وأمريكا الشمالية وأمريكا الجنوبية. "
                           "قارة 1 من 4 هي أكبر قارة (آسيا). "
                           "وقارتان من 4 هما الأمريكتان (أمريكا الشمالية وأمريكا الجنوبية). "
                           "و3 قارات من 4 ليست أفريقيا. و4 من 4 هي قارات. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["continent_knowledge"])
    s04 = run_stage(r, 4, "multiple_of_5", 5,
                    "Catch the multiples of 5! 5 of the 7 continents touch the Northern Hemisphere.",
                    "اجمع مضاعفات العدد 5! 5 قارات من 7 تلمس نصف الكرة الشمالي.",
                    ["number_sense", "continent_knowledge"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["continent_knowledge"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 6 continents — Asia, Africa, Europe, North America, South
    # America, Australia. 1 of 6 is the smallest (Australia); 2 of 6 are
    # the Americas; 3 of 6 are Asia, Africa and Europe (the Old World).
    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("3/6", 3, 6)],
                       ["continent_knowledge", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of these continents are the Americas?",
                                 "كم سُدساً من هذه القارات هي الأمريكتان؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Look at these 6 continents: Asia, Africa, Europe, North America, South America, Australia. "
                           "1 of the 6 is the smallest continent (Australia). "
                           "2 of the 6 are the Americas. "
                           "3 of the 6 are Asia, Africa and Europe. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى هذه القارات الست: آسيا وأفريقيا وأوروبا وأمريكا الشمالية وأمريكا الجنوبية وأستراليا. "
                           "قارة 1 من 6 هي أصغر قارة (أستراليا). "
                           "وقارتان من 6 هما الأمريكتان. "
                           "و3 قارات من 6 هي آسيا وأفريقيا وأوروبا. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 2,
                    "Catch the even numbers! 2 of the 7 continents are the Americas: North America and South America.",
                    "اجمع الأعداد الزوجية! قارتان من 7 هما الأمريكتان: أمريكا الشمالية وأمريكا الجنوبية.",
                    ["number_sense", "continent_knowledge"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["continent_knowledge", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["continent_knowledge", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    A = [
        ("How many oceans are there on Earth?",
         "كم عدد المحيطات على الأرض؟",
         "5", "4", "7", "3",
         "ocean_knowledge",
         "Count them: Pacific, Atlantic, Indian, Southern, Arctic.",
         "عُدّها: الهادئ والأطلسي والهندي والجنوبي والقطبي الشمالي.",
         "There are 5 oceans on Earth.",
         "هناك 5 محيطات على الأرض."),
        ("Which is the largest ocean?",
         "ما هو أكبر محيط؟",
         "Pacific", "Atlantic", "Indian", "Arctic",
         "ocean_knowledge",
         "The largest ocean is bigger than all the land on Earth put together.",
         "أكبر محيط أكبر من كل اليابسة على الأرض مجتمعة.",
         "The Pacific Ocean is the largest ocean.",
         "المحيط الهادئ هو أكبر محيط."),
        ("Which ocean is the coldest, around the North Pole?",
         "أي محيط هو الأبرد، حول القطب الشمالي؟",
         "Arctic", "Pacific", "Indian", "Atlantic",
         "ocean_knowledge",
         "This ocean is covered in ice for most of the year.",
         "هذا المحيط مغطى بالجليد معظم أيام السنة.",
         "The Arctic Ocean is the coldest ocean — it is around the North Pole.",
         "المحيط القطبي الشمالي هو أبرد محيط — إنه حول القطب الشمالي."),
        ("Which ocean is between Africa and Australia?",
         "أي محيط يقع بين أفريقيا وأستراليا؟",
         "Indian", "Pacific", "Atlantic", "Arctic",
         "ocean_knowledge",
         "Look at a globe: Africa, then this ocean, then Australia.",
         "انظر إلى الكرة الأرضية: أفريقيا، ثم هذا المحيط، ثم أستراليا.",
         "The Indian Ocean is between Africa and Australia.",
         "المحيط الهندي يقع بين أفريقيا وأستراليا."),
    ]
    B = [
        ("Which ocean is between Europe and Africa on one side and the Americas on the other?",
         "أي محيط يقع بين أوروبا وأفريقيا من جهة والأمريكتين من جهة أخرى؟",
         "Atlantic", "Pacific", "Indian", "Southern",
         "ocean_knowledge",
         "Ships cross this ocean to sail from Europe to America.",
         "تعبر السفن هذا المحيط للإبحار من أوروبا إلى أمريكا.",
         "The Atlantic Ocean is between Europe and Africa and the Americas.",
         "المحيط الأطلسي يقع بين أوروبا وأفريقيا والأمريكتين."),
        ("Which is the smallest ocean?",
         "ما هو أصغر محيط؟",
         "Arctic", "Indian", "Southern", "Pacific",
         "ocean_knowledge",
         "The smallest ocean is also the coldest one.",
         "أصغر محيط هو أيضاً أبرد محيط.",
         "The Arctic Ocean is the smallest ocean.",
         "المحيط القطبي الشمالي هو أصغر محيط."),
        ("Which ocean is around Antarctica?",
         "أي محيط يحيط بالقارة القطبية الجنوبية (أنتاركتيكا)؟",
         "Southern", "Arctic", "Indian", "Atlantic",
         "ocean_knowledge",
         "This ocean circles the cold continent at the bottom of the world.",
         "هذا المحيط يحيط بالقارة الباردة في أسفل العالم.",
         "The Southern Ocean is around Antarctica.",
         "المحيط الجنوبي يحيط بالقارة القطبية الجنوبية (أنتاركتيكا)."),
        ("What is a sea?",
         "ما هو البحر؟",
         "A smaller part of an ocean", "A very big river", "A lake in the desert", "A mountain of water",
         "ocean_knowledge",
         "A sea is smaller than an ocean and often near land.",
         "البحر أصغر من المحيط وغالباً ما يكون قرب اليابسة.",
         "A sea is a smaller part of an ocean, often near land — like the Mediterranean Sea.",
         "البحر جزء أصغر من المحيط، وغالباً قرب اليابسة — مثل البحر المتوسط."),
    ]
    C = [
        ("Why is the Pacific the largest ocean?",
         "لماذا المحيط الهادئ هو أكبر محيط؟",
         "It covers more of Earth than any other ocean", "It is the deepest lake", "It is the coldest", "It has the most islands",
         "geographic_reasoning",
         "Largest means it covers the biggest area of water.",
         "الأكبر تعني أنه يغطي أكبر مساحة من الماء.",
         "The Pacific covers more of Earth than any other ocean — it is wider than all the land put together.",
         "المحيط الهادئ يغطي من الأرض أكثر من أي محيط آخر — إنه أوسع من كل اليابسة مجتمعة."),
        ("Why is the Arctic Ocean so cold?",
         "لماذا المحيط القطبي الشمالي بارد جداً؟",
         "It is around the North Pole", "It is near the equator", "It is the smallest sea", "It has no water",
         "geographic_reasoning",
         "The North Pole gets very little warm sunlight.",
         "القطب الشمالي يصله ضوء شمس دافئ قليل جداً.",
         "The Arctic Ocean is around the North Pole, where the Sun's rays are weak, so its water is icy.",
         "المحيط القطبي الشمالي حول القطب الشمالي، حيث أشعة الشمس ضعيفة، فماؤه متجمد."),
        ("Why do sailors need to know the oceans?",
         "لماذا يحتاج البحّارة إلى معرفة المحيطات؟",
         "To plan safe routes across the water", "To count the fish", "To find mountains", "To make maps blue",
         "geographic_reasoning",
         "A sailor who knows the oceans knows where it is safe to sail.",
         "البحّار الذي يعرف المحيطات يعرف أين يكون الإبحار آمناً.",
         "Sailors need to know the oceans to plan safe routes across the water.",
         "يحتاج البحّارة إلى معرفة المحيطات لتخطيط طرق آمنة عبر الماء."),
        ("Why is the Southern Ocean cold?",
         "لماذا المحيط الجنوبي بارد؟",
         "It is around Antarctica, near the South Pole", "It is near the equator", "It is the smallest", "It is under the desert",
         "geographic_reasoning",
         "Water near the South Pole is icy cold.",
         "الماء قرب القطب الجنوبي بارد جداً.",
         "The Southern Ocean is around Antarctica, near the South Pole, so it is icy cold.",
         "المحيط الجنوبي حول القارة القطبية الجنوبية، قرب القطب الجنوبي، لذلك هو بارد جداً."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["ocean_knowledge"])
    # Puzzle: 4 oceans — Pacific, Atlantic, Indian, Arctic.
    # 1 of 4 is the largest (Pacific); 2 of 4 are the two largest
    # (Pacific, Atlantic); 3 of 4 are not the Arctic; 4 of 4 are oceans.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["ocean_knowledge", "fraction_recognition"],
                       instruction_override=(
                           "Look at these 4 oceans: Pacific, Atlantic, Indian, Arctic. "
                           "1 of the 4 is the largest ocean (Pacific). "
                           "2 of the 4 are the two largest oceans (Pacific and Atlantic). "
                           "3 of the 4 are not the Arctic Ocean. 4 of the 4 are oceans. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى هذه المحيطات الأربعة: الهادئ والأطلسي والهندي والقطبي الشمالي. "
                           "محيط 1 من 4 هو أكبر محيط (الهادئ). "
                           "ومحيطان من 4 هما أكبر محيطين (الهادئ والأطلسي). "
                           "و3 محيطات من 4 ليست المحيط القطبي الشمالي. و4 من 4 هي محيطات. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["ocean_knowledge"])
    s04 = run_stage(r, 4, "multiple_of_5", 5,
                    "Catch the multiples of 5! There are 5 oceans on Earth.",
                    "اجمع مضاعفات العدد 5! هناك 5 محيطات على الأرض.",
                    ["number_sense", "ocean_knowledge"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["ocean_knowledge"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 6 waters — Pacific, Atlantic, Indian, Arctic, Southern,
    # Mediterranean Sea. 1 of 6 is the smallest ocean (Arctic); 2 of 6
    # are the coldest oceans (Arctic, Southern); 3 of 6 are the three
    # largest oceans (Pacific, Atlantic, Indian).
    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("3/6", 3, 6)],
                       ["ocean_knowledge", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of these waters are the two coldest oceans?",
                                 "كم سُدساً من هذه المياه هي أبرد محيطين؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Look at these 6 waters: Pacific, Atlantic, Indian, Arctic, Southern and the Mediterranean Sea. "
                           "1 of the 6 is the smallest ocean (Arctic). "
                           "2 of the 6 are the coldest oceans (Arctic and Southern). "
                           "3 of the 6 are the three largest oceans (Pacific, Atlantic and Indian). "
                           "Match the fractions, then answer the question.",
                           "انظر إلى هذه المياه الست: الهادئ والأطلسي والهندي والقطبي الشمالي والجنوبي والبحر المتوسط. "
                           "محيط 1 من 6 هو أصغر محيط (القطبي الشمالي). "
                           "ومحيطان من 6 هما أبرد محيطين (القطبي الشمالي والجنوبي). "
                           "و3 من 6 هي أكبر 3 محيطات (الهادئ والأطلسي والهندي). "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 2,
                    "Catch the even numbers! 2 of the 5 oceans are the coldest: the Arctic and the Southern.",
                    "اجمع الأعداد الزوجية! محيطان من 5 هما الأبرد: القطبي الشمالي والجنوبي.",
                    ["number_sense", "ocean_knowledge"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["ocean_knowledge", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["ocean_knowledge", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    A = [
        ("Which landform is the highest?",
         "أي تضاريس هي الأعلى؟",
         "Mountain", "Valley", "Plain", "Desert",
         "landform_knowledge",
         "The highest landform rises high into the sky, with snow on top.",
         "أعلى التضاريس ترتفع عالياً في السماء، وعلى قمتها الثلج.",
         "A mountain is the highest landform.",
         "الجبل هو أعلى التضاريس."),
        ("Which landform is a low place between mountains?",
         "أي تضاريس هي مكان منخفض بين الجبال؟",
         "Valley", "Desert", "Island", "Hill",
         "landform_knowledge",
         "A river often flows through this low place.",
         "غالباً ما يجري نهر في هذا المكان المنخفض.",
         "A valley is a low place between mountains.",
         "الوادي هو مكان منخفض بين الجبال."),
        ("Which landform is a very dry place with little rain?",
         "أي تضاريس هي مكان جاف جداً وقليل المطر؟",
         "Desert", "River", "Lake", "Valley",
         "landform_knowledge",
         "This place has lots of sand and almost no rain.",
         "هذا المكان فيه رمال كثيرة ومطر قليل جداً.",
         "A desert is a very dry place with little rain.",
         "الصحراء مكان جاف جداً وقليل المطر."),
        ("Which landform is land with water all around it?",
         "أي تضاريس هي يابسة يحيط بها الماء من كل الجهات؟",
         "Island", "Mountain", "Plain", "Valley",
         "landform_knowledge",
         "To reach this land, you must cross water by boat.",
         "للوصول إلى هذه اليابسة يجب عبور الماء بالقارب.",
         "An island is land with water all around it.",
         "الجزيرة يابسة يحيط بها الماء من كل الجهات."),
    ]
    B = [
        ("Which landform is water that flows across land?",
         "أي تضاريس هي ماء يجري عبر اليابسة؟",
         "River", "Mountain", "Desert", "Plain",
         "landform_knowledge",
         "This water flows from high land down to the sea.",
         "هذا الماء يجري من اليابسة المرتفعة إلى البحر.",
         "A river is water that flows across land to the sea.",
         "النهر ماء يجري عبر اليابسة إلى البحر."),
        ("Which is the tallest mountain in the world?",
         "ما هو أعلى جبل في العالم؟",
         "Mount Everest", "Mount Kilimanjaro", "Mount Fuji", "Mount Blanc",
         "landform_knowledge",
         "The tallest mountain is in the Himalayas, between Nepal and China.",
         "أعلى جبل في جبال الهيمالايا، بين نيبال والصين.",
         "Mount Everest is the tallest mountain in the world.",
         "جبل إفرست هو أعلى جبل في العالم."),
        ("Which is the largest hot desert in the world?",
         "ما هي أكبر صحراء حارة في العالم؟",
         "Sahara", "Gobi", "Kalahari", "Atacama",
         "landform_knowledge",
         "The largest hot desert covers much of North Africa.",
         "أكبر صحراء حارة تغطي معظم شمال أفريقيا.",
         "The Sahara is the largest hot desert in the world.",
         "الصحراء الكبرى (Sahara) هي أكبر صحراء حارة في العالم."),
        ("Which landform is a flat area of land?",
         "أي تضاريس هي منطقة مستوية من اليابسة؟",
         "Plain", "Mountain", "Valley", "Island",
         "landform_knowledge",
         "This land is flat and open — good for farms.",
         "هذه اليابسة مستوية ومفتوحة — جيدة للمزارع.",
         "A plain is a flat area of land.",
         "السهل منطقة مستوية من اليابسة."),
    ]
    C = [
        ("Why are mountains cold at the top?",
         "لماذا تكون الجبال باردة في الأعلى؟",
         "The air is thinner and colder high up", "Mountains are near the sea", "Mountains are made of ice", "The Sun never shines there",
         "geographic_reasoning",
         "The higher you climb, the thinner and colder the air becomes.",
         "كلما صعدت أعلى، أصبح الهواء أخف وأبرد.",
         "High up a mountain the air is thinner and colder, so snow stays on the top.",
         "في أعلى الجبل يكون الهواء أخف وأبرد، فيبقى الثلج على القمة."),
        ("Why do rivers flow to the sea?",
         "لماذا تجري الأنهار إلى البحر؟",
         "Water flows downhill from high land to low land", "Rivers like the sea", "The wind pushes them", "The sea pulls them",
         "geographic_reasoning",
         "Water always runs from high places to low places.",
         "الماء يجري دائماً من الأماكن المرتفعة إلى الأماكن المنخفضة.",
         "Rivers flow downhill from high land to the low sea.",
         "الأنهار تجري من اليابسة المرتفعة إلى البحر المنخفض."),
        ("Why is the Sahara so dry?",
         "لماذا الصحراء الكبرى جافة جداً؟",
         "It gets very little rain", "It is near the North Pole", "It has no sand", "It is under the sea",
         "geographic_reasoning",
         "A desert is a place where almost no rain falls.",
         "الصحراء مكان لا يكاد يسقط فيه المطر.",
         "The Sahara gets very little rain, so it stays dry and sandy.",
         "الصحراء الكبرى يصلها مطر قليل جداً، فتبقى جافة ورملية."),
        ("Why is a valley good for farming?",
         "لماذا الوادي جيد للزراعة؟",
         "Rivers bring water and rich soil to valleys", "Valleys are very high", "Valleys have no water", "Valleys are deserts",
         "geographic_reasoning",
         "Crops need water and good soil — valleys have both.",
         "المحاصيل تحتاج إلى الماء والتربة الجيدة — والوديان فيها الاثنان.",
         "Rivers bring water and rich soil down into valleys, so crops grow well there.",
         "الأنهار تجلب الماء والتربة الغنية إلى الوديان، فتنمو المحاصيل جيداً هناك."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["landform_knowledge"])
    # Puzzle: 6 landforms — mountain, hill, valley, plain, desert, island.
    # 1 of 6 is the tallest (mountain); 2 of 6 are high land
    # (mountain, hill); 4 of 6 are not high land (valley, plain, desert,
    # island).
    s02 = puzzle_stage(r, 2, [("1/6", 1, 6), ("2/6", 2, 6), ("4/6", 4, 6)],
                       ["landform_knowledge", "fraction_recognition"],
                       instruction_override=(
                           "Look at these 6 landforms: mountain, hill, valley, plain, desert, island. "
                           "1 of the 6 is the tallest (mountain). "
                           "2 of the 6 are high land (mountain and hill). "
                           "4 of the 6 are not high land (valley, plain, desert and island). "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى هذه التضاريس الست: جبل وتل ووادٍ وسهل وصحراء وجزيرة. "
                           "تضاريس 1 من 6 هي الأطول (الجبل). "
                           "وتضاريس 2 من 6 هي يابسة مرتفعة (الجبل والتل). "
                           "و4 من 6 ليست يابسة مرتفعة (الوادي والسهل والصحراء والجزيرة). "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["landform_knowledge"])
    s04 = run_stage(r, 4, "multiple_of_3", 3,
                    "Catch the multiples of 3! 3 of the landforms we learned are mountain, hill and valley.",
                    "اجمع مضاعفات العدد 3! 3 من التضاريس التي تعلمناها هي الجبل والتل والوادي.",
                    ["number_sense", "landform_knowledge"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["landform_knowledge"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 4 landforms — mountain, desert, river, lake.
    # 1 of 4 is the driest (desert); 2 of 4 are water (river, lake);
    # 3 of 4 are not mountains.
    s07 = puzzle_stage(r, 7, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4)],
                       ["landform_knowledge", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many quarters of these landforms are water?",
                                 "كم ربعاً من هذه التضاريس هي ماء؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Look at these 4 landforms: mountain, desert, river, lake. "
                           "1 of the 4 is the driest (desert). "
                           "2 of the 4 are water (river and lake). "
                           "3 of the 4 are not mountains. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى هذه التضاريس الأربع: جبل وصحراء ونهر وبحيرة. "
                           "تضاريس 1 من 4 هي الأجف (الصحراء). "
                           "وتضاريس 2 من 4 هي ماء (النهر والبحيرة). "
                           "و3 من 4 ليست جبالاً. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 4,
                    "Catch the even numbers! We learned 4 landforms: mountain, valley, desert and river.",
                    "اجمع الأعداد الزوجية! تعلمنا 4 تضاريس: الجبل والوادي والصحراء والنهر.",
                    ["number_sense", "landform_knowledge"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["landform_knowledge", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["landform_knowledge", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    A = [
        ("Which country's flag is red, white and black with a golden eagle?",
         "أي دولة علمها أحمر وأبيض وأسود مع نسر ذهبي؟",
         "Egypt", "France", "Japan", "Brazil",
         "flag_matching",
         "This flag belongs to the country of the Nile and the pyramids.",
         "هذا العلم لدولة النيل والأهرامات.",
         "Egypt's flag is red, white and black with a golden eagle in the middle.",
         "علم مصر أحمر وأبيض وأسود مع نسر ذهبي في الوسط."),
        ("Which country's flag is blue, white and red stripes?",
         "أي دولة علمها خطوط زرقاء وبيضاء وحمراء؟",
         "France", "Japan", "Egypt", "Brazil",
         "flag_matching",
         "This flag belongs to the country of Paris and the Eiffel Tower.",
         "هذا العلم لدولة باريس وبرج إيفل.",
         "France's flag is blue, white and red stripes.",
         "علم فرنسا خطوط زرقاء وبيضاء وحمراء."),
        ("Which country's flag is white with a red circle?",
         "أي دولة علمها أبيض مع دائرة حمراء؟",
         "Japan", "Canada", "Italy", "France",
         "flag_matching",
         "The red circle on this flag is the Sun.",
         "الدائرة الحمراء على هذا العلم هي الشمس.",
         "Japan's flag is white with a red circle — the Sun.",
         "علم اليابان أبيض مع دائرة حمراء — الشمس."),
        ("Which country's flag is green and yellow with a blue circle?",
         "أي دولة علمها أخضر وأصفر مع دائرة زرقاء؟",
         "Brazil", "Egypt", "Japan", "Italy",
         "flag_matching",
         "This flag belongs to the biggest country in South America.",
         "هذا العلم لأكبر دولة في أمريكا الجنوبية.",
         "Brazil's flag is green and yellow with a blue circle.",
         "علم البرازيل أخضر وأصفر مع دائرة زرقاء."),
    ]
    B = [
        ("Which country's flag is red and white with a red maple leaf?",
         "أي دولة علمها أحمر وأبيض مع ورقة قيقب حمراء؟",
         "Canada", "Japan", "Egypt", "France",
         "flag_matching",
         "The maple leaf is the symbol of this cold northern country.",
         "ورقة القيقب هي رمز هذه الدولة الشمالية الباردة.",
         "Canada's flag is red and white with a red maple leaf.",
         "علم كندا أحمر وأبيض مع ورقة قيقب حمراء."),
        ("Which country's flag is green, white and red stripes?",
         "أي دولة علمها خطوط خضراء وبيضاء وحمراء؟",
         "Italy", "France", "Brazil", "Japan",
         "flag_matching",
         "This flag belongs to the country of Rome and pizza.",
         "هذا العلم لدولة روما والبيتزا.",
         "Italy's flag is green, white and red stripes.",
         "علم إيطاليا خطوط خضراء وبيضاء وحمراء."),
        ("Which country's flag is red with a white crescent and star?",
         "أي دولة علمها أحمر مع هلال ونجمة بيضاء؟",
         "Turkey", "Egypt", "Italy", "Canada",
         "flag_matching",
         "This flag belongs to the country where Europe meets Asia, with the city of Istanbul.",
         "هذا العلم لدولة تلتقي فيها أوروبا بآسيا، وفيها مدينة إسطنبول.",
         "Turkey's flag is red with a white crescent and star.",
         "علم تركيا أحمر مع هلال ونجمة بيضاء."),
        ("Which country's flag is red and white stripes with white stars on blue?",
         "أي دولة علمها خطوط حمراء وبيضاء مع نجوم بيضاء على الأزرق؟",
         "United States", "Canada", "France", "Brazil",
         "flag_matching",
         "This flag belongs to the country of New York and Washington.",
         "هذا العلم لدولة نيويورك وواشنطن.",
         "The United States flag is red and white stripes with white stars on blue.",
         "علم الولايات المتحدة خطوط حمراء وبيضاء مع نجوم بيضاء على الأزرق."),
    ]
    C = [
        ("Why do countries have flags?",
         "لماذا للدول أعلام؟",
         "So people can recognise their country", "To make clothes", "To count the stars", "To find water",
         "geographic_reasoning",
         "A flag is like a country's picture — you can spot it from far away.",
         "العلم مثل صورة الدولة — يمكنك تمييزه من بعيد.",
         "Flags help people recognise their country — at games, on ships and at borders.",
         "الأعلام تساعد الناس على تمييز دولتهم — في الألعاب وعلى السفن وعند الحدود."),
        ("Why does Japan's flag have a red circle?",
         "لماذا يوجد في علم اليابان دائرة حمراء؟",
         "The circle is the Sun", "It is a mountain", "It is an apple", "It is the Moon",
         "geographic_reasoning",
         "Japan is called the Land of the Rising Sun.",
         "تُسمى اليابان أرض الشمس المشرقة.",
         "The red circle on Japan's flag is the Sun — Japan is the Land of the Rising Sun.",
         "الدائرة الحمراء على علم اليابان هي الشمس — فاليابان أرض الشمس المشرقة."),
        ("Why does Canada's flag have a maple leaf?",
         "لماذا يوجد في علم كندا ورقة قيقب؟",
         "The maple leaf is a symbol of Canada", "It is a flower", "It is a star", "It is a river",
         "geographic_reasoning",
         "Maple trees grow all over Canada.",
         "أشجار القيقب تنمو في كل أنحاء كندا.",
         "The maple leaf is a symbol of Canada — maple trees grow all over the country.",
         "ورقة القيقب رمز لكندا — فأشجار القيقب تنمو في كل أنحاء الدولة."),
        ("Why are flags useful at the Olympics?",
         "لماذا الأعلام مفيدة في الألعاب الأولمبية؟",
         "They show which country each athlete is from", "They make the stadium bigger", "They count the medals", "They show the weather",
         "geographic_reasoning",
         "At the Olympics, athletes from many countries compete together.",
         "في الأولمبياد يتنافس رياضيون من دول كثيرة معاً.",
         "Flags show which country each athlete is from, so fans can cheer for their team.",
         "الأعلام تُظهر من أي دولة كل رياضي، فيشجع المشجعون فريقهم."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["flag_matching"])
    # Puzzle: 4 flags — Egypt, France, Japan, Brazil.
    # 1 of 4 has a circle (Japan); 2 of 4 have blue (France, Brazil);
    # 3 of 4 have red (Egypt, France, Japan); 4 of 4 are flags.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["flag_matching", "fraction_recognition"],
                       instruction_override=(
                           "Look at these 4 flags: Egypt, France, Japan, Brazil. "
                           "1 of the 4 has a circle (Japan). "
                           "2 of the 4 have blue (France and Brazil). "
                           "3 of the 4 have red (Egypt, France and Japan). "
                           "4 of the 4 are flags. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى هذه الأعلام الأربعة: مصر وفرنسا واليابان والبرازيل. "
                           "علم 1 من 4 فيه دائرة (اليابان). "
                           "وعلمان من 4 فيهما الأزرق (فرنسا والبرازيل). "
                           "و3 أعلام من 4 فيها الأحمر (مصر وفرنسا واليابان). "
                           "و4 من 4 هي أعلام. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["flag_matching"])
    s04 = run_stage(r, 4, "even", 4,
                    "Catch the even numbers! We learned 4 flags: Egypt, France, Japan and Brazil.",
                    "اجمع الأعداد الزوجية! تعلمنا 4 أعلام: مصر وفرنسا واليابان والبرازيل.",
                    ["number_sense", "flag_matching"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["flag_matching"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 6 flags — Egypt, France, Japan, Brazil, Canada, Italy.
    # 1 of 6 has a maple leaf (Canada); 2 of 6 have green (Brazil, Italy);
    # 5 of 6 have red (all but Brazil).
    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("5/6", 5, 6)],
                       ["flag_matching", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of these flags have red?",
                                 "كم سُدساً من هذه الأعلام فيه اللون الأحمر؟",
                                 ["5", "3", "4", "2"], 0),
                       instruction_override=(
                           "Look at these 6 flags: Egypt, France, Japan, Brazil, Canada, Italy. "
                           "1 of the 6 has a maple leaf (Canada). "
                           "2 of the 6 have green (Brazil and Italy). "
                           "5 of the 6 have red (all but Brazil). "
                           "Match the fractions, then answer the question.",
                           "انظر إلى هذه الأعلام الستة: مصر وفرنسا واليابان والبرازيل وكندا وإيطاليا. "
                           "علم 1 من 6 فيه ورقة قيقب (كندا). "
                           "وعلمان من 6 فيهما الأخضر (البرازيل وإيطاليا). "
                           "و5 أعلام من 6 فيها الأحمر (كلها ما عدا البرازيل). "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", 5,
                    "Catch the multiples of 5! 5 of the 6 flags we saw have red.",
                    "اجمع مضاعفات العدد 5! 5 أعلام من 6 التي رأيناها فيها اللون الأحمر.",
                    ["number_sense", "flag_matching"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["flag_matching", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["flag_matching", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    A = [
        ("What is the capital of Egypt?",
         "ما هي عاصمة مصر؟",
         "Cairo", "Paris", "Tokyo", "Rome",
         "capital_knowledge",
         "The capital of Egypt is the biggest city in the Arab world, on the River Nile.",
         "عاصمة مصر هي أكبر مدينة في العالم العربي، على نهر النيل.",
         "Cairo is the capital of Egypt.",
         "القاهرة هي عاصمة مصر."),
        ("What is the capital of France?",
         "ما هي عاصمة فرنسا؟",
         "Paris", "London", "Berlin", "Madrid",
         "capital_knowledge",
         "The capital of France is home to the Eiffel Tower.",
         "عاصمة فرنسا موطن برج إيفل.",
         "Paris is the capital of France.",
         "باريس هي عاصمة فرنسا."),
        ("What is the capital of Japan?",
         "ما هي عاصمة اليابان؟",
         "Tokyo", "Beijing", "New Delhi", "Seoul",
         "capital_knowledge",
         "The capital of Japan is one of the biggest cities in the world.",
         "عاصمة اليابان من أكبر مدن العالم.",
         "Tokyo is the capital of Japan.",
         "طوكيو هي عاصمة اليابان."),
        ("What is the capital of Australia?",
         "ما هي عاصمة أستراليا؟",
         "Canberra", "Sydney", "Melbourne", "Perth",
         "capital_knowledge",
         "The capital of Australia is not Sydney — it is a smaller city built to be the capital.",
         "عاصمة أستراليا ليست سيدني — بل مدينة أصغر بُنيت لتكون العاصمة.",
         "Canberra is the capital of Australia.",
         "كانبرا هي عاصمة أستراليا."),
    ]
    B = [
        ("What is the capital of Canada?",
         "ما هي عاصمة كندا؟",
         "Ottawa", "Toronto", "Vancouver", "Montreal",
         "capital_knowledge",
         "The capital of Canada is not Toronto — it is Ottawa.",
         "عاصمة كندا ليست تورونتو — بل أوتاوا.",
         "Ottawa is the capital of Canada.",
         "أوتاوا هي عاصمة كندا."),
        ("What is the capital of Brazil?",
         "ما هي عاصمة البرازيل؟",
         "Brasília", "Rio de Janeiro", "São Paulo", "Salvador",
         "capital_knowledge",
         "The capital of Brazil was built in 1960 as a new planned city.",
         "عاصمة البرازيل بُنيت عام 1960 كمدينة جديدة مخططة.",
         "Brasília is the capital of Brazil.",
         "برازيليا هي عاصمة البرازيل."),
        ("What is the capital of the United Kingdom?",
         "ما هي عاصمة المملكة المتحدة؟",
         "London", "Paris", "Dublin", "Edinburgh",
         "capital_knowledge",
         "The capital of the United Kingdom is on the River Thames.",
         "عاصمة المملكة المتحدة على نهر التايمز.",
         "London is the capital of the United Kingdom.",
         "لندن هي عاصمة المملكة المتحدة."),
        ("What is the capital of Germany?",
         "ما هي عاصمة ألمانيا؟",
         "Berlin", "Munich", "Hamburg", "Vienna",
         "capital_knowledge",
         "The capital of Germany is its biggest city, in the north-east of the country.",
         "عاصمة ألمانيا هي أكبر مدنها، في الشمال الشرقي من الدولة.",
         "Berlin is the capital of Germany.",
         "برلين هي عاصمة ألمانيا."),
    ]
    C = [
        ("Why does every country have a capital city?",
         "لماذا لكل دولة عاصمة؟",
         "It is where the government works", "It is the biggest city", "It is the oldest city", "It has the most people",
         "geographic_reasoning",
         "A capital is not always the biggest city — it is where the leaders work.",
         "العاصمة ليست دائماً أكبر مدينة — بل هي حيث يعمل القادة.",
         "A capital is where the government works and the country's leaders meet.",
         "العاصمة هي حيث تعمل الحكومة ويجتمع قادة الدولة."),
        ("Why is Canberra the capital of Australia and not Sydney?",
         "لماذا كانبرا هي عاصمة أستراليا وليست سيدني؟",
         "Australia chose a new city between Sydney and Melbourne", "Sydney is too small", "Canberra is older", "Sydney is not in Australia",
         "geographic_reasoning",
         "Sydney and Melbourne both wanted to be the capital, so a new city was built between them.",
         "أرادت سيدني وملبورن أن تكونا العاصمة، فبُنيت مدينة جديدة بينهما.",
         "Australia built Canberra as its capital, between Sydney and Melbourne.",
         "بنت أستراليا كانبرا لتكون عاصمتها، بين سيدني وملبورن."),
        ("Why is Brasília the capital of Brazil and not Rio de Janeiro?",
         "لماذا برازيليا هي عاصمة البرازيل وليست ريو دي جانيرو؟",
         "Brazil built a new capital inland", "Rio is too cold", "Brasília is older", "Rio is not in Brazil",
         "geographic_reasoning",
         "Brazil wanted a capital in the middle of the country, not on the coast.",
         "أرادت البرازيل عاصمة في وسط الدولة، لا على الساحل.",
         "Brazil built Brasília inland in 1960 as a new planned capital.",
         "بنت البرازيل برازيليا في الداخل عام 1960 كعاصمة جديدة مخططة."),
        ("Why do we learn capitals?",
         "لماذا نتعلم العواصم؟",
         "They help us find countries and talk about the world", "They make maps bigger", "They count the people", "They show the weather",
         "geographic_reasoning",
         "Knowing a capital is like knowing a country's home address.",
         "معرفة العاصمة مثل معرفة عنوان بيت الدولة.",
         "Capitals help us find countries on a map and talk about the world.",
         "العواصم تساعدنا على إيجاد الدول على الخريطة والحديث عن العالم."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["capital_knowledge"])
    # Puzzle: 4 capitals — Cairo, Paris, Tokyo, Canberra.
    # 1 of 4 is in Africa (Cairo); 2 of 4 start with C (Cairo, Canberra);
    # 3 of 4 are not in Europe (Cairo, Tokyo, Canberra); 4 of 4 are capitals.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["capital_knowledge", "fraction_recognition"],
                       instruction_override=(
                           "Look at these 4 capitals: Cairo, Paris, Tokyo, Canberra. "
                           "1 of the 4 is in Africa (Cairo). "
                           "2 of the 4 start with the letter C (Cairo and Canberra). "
                           "3 of the 4 are not in Europe (Cairo, Tokyo and Canberra). "
                           "4 of the 4 are capitals. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى هذه العواصم الأربع: القاهرة وباريس وطوكيو وكانبرا. "
                           "عاصمة 1 من 4 في أفريقيا (القاهرة). "
                           "وعاصمتان من 4 تبدآن بحرف C (القاهرة وكانبرا). "
                           "و3 عواصم من 4 ليست في أوروبا (القاهرة وطوكيو وكانبرا). "
                           "و4 من 4 هي عواصم. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["capital_knowledge"])
    s04 = run_stage(r, 4, "multiple_of_3", 3,
                    "Catch the multiples of 3! 3 of the 4 capitals we saw are not in Europe: Cairo, Tokyo and Canberra.",
                    "اجمع مضاعفات العدد 3! 3 عواصم من 4 التي رأيناها ليست في أوروبا: القاهرة وطوكيو وكانبرا.",
                    ["number_sense", "capital_knowledge"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["capital_knowledge"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 6 capitals — Cairo, Paris, Tokyo, Canberra, Ottawa, Brasilia.
    # 1 of 6 is in South America (Brasilia); 2 of 6 start with C
    # (Cairo, Canberra); 5 of 6 are not in Europe (all but Paris).
    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("5/6", 5, 6)],
                       ["capital_knowledge", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of these capitals are not in Europe?",
                                 "كم سُدساً من هذه العواصم ليست في أوروبا؟",
                                 ["5", "3", "4", "2"], 0),
                       instruction_override=(
                           "Look at these 6 capitals: Cairo, Paris, Tokyo, Canberra, Ottawa, Brasilia. "
                           "1 of the 6 is in South America (Brasilia). "
                           "2 of the 6 start with the letter C (Cairo and Canberra). "
                           "5 of the 6 are not in Europe (all but Paris). "
                           "Match the fractions, then answer the question.",
                           "انظر إلى هذه العواصم الست: القاهرة وباريس وطوكيو وكانبرا وأوتاوا وبرازيليا. "
                           "عاصمة 1 من 6 في أمريكا الجنوبية (برازيليا). "
                           "وعاصمتان من 6 تبدآن بحرف C (القاهرة وكانبرا). "
                           "و5 عواصم من 6 ليست في أوروبا (كلها ما عدا باريس). "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 2,
                    "Catch the even numbers! 2 of the capitals we saw start with C: Cairo and Canberra.",
                    "اجمع الأعداد الزوجية! عاصمتان من التي رأيناها تبدآن بحرف C: القاهرة وكانبرا.",
                    ["number_sense", "capital_knowledge"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["capital_knowledge", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["capital_knowledge", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    A = [
        ("Which climate zone is the coldest?",
         "أي منطقة مناخية هي الأبرد؟",
         "Polar", "Tropical", "Desert", "Temperate",
         "climate_knowledge",
         "The coldest zone is around the North and South Poles, covered in ice.",
         "أبرد منطقة حول القطبين الشمالي والجنوبي، وتغطيها الثلوج.",
         "The polar zone is the coldest climate zone.",
         "المنطقة القطبية هي أبرد منطقة مناخية."),
        ("Which climate zone is very hot and dry?",
         "أي منطقة مناخية حارة جداً وجافة؟",
         "Desert", "Polar", "Tropical", "Temperate",
         "climate_knowledge",
         "This zone has lots of sand and almost no rain.",
         "هذه المنطقة فيها رمال كثيرة ومطر قليل جداً.",
         "The desert zone is very hot and dry.",
         "المنطقة الصحراوية حارة جداً وجافة."),
        ("Which climate zone is hot and rainy, near the equator?",
         "أي منطقة مناخية حارة وممطرة، قرب خط الاستواء؟",
         "Tropical", "Polar", "Desert", "Temperate",
         "climate_knowledge",
         "Rainforests grow in this hot, rainy zone near the equator.",
         "تنمو الغابات المطيرة في هذه المنطقة الحارة الممطرة قرب خط الاستواء.",
         "The tropical zone is hot and rainy, near the equator.",
         "المنطقة الاستوائية حارة وممطرة، قرب خط الاستواء."),
        ("Which season is the coldest in most places?",
         "أي فصل هو الأبرد في معظم الأماكن؟",
         "Winter", "Summer", "Spring", "Autumn",
         "climate_knowledge",
         "In this season, days are short and snow may fall.",
         "في هذا الفصل تكون الأيام قصيرة وقد يتساقط الثلج.",
         "Winter is the coldest season in most places.",
         "الشتاء هو أبرد فصل في معظم الأماكن."),
    ]
    B = [
        ("Where is the polar climate?",
         "أين يوجد المناخ القطبي؟",
         "Near the North and South Poles", "Near the equator", "In the desert", "In the rainforest",
         "climate_knowledge",
         "The polar climate is at the very top and bottom of the world.",
         "المناخ القطبي في أعلى العالم وأسفله تماماً.",
         "The polar climate is near the North and South Poles.",
         "المناخ القطبي يوجد قرب القطبين الشمالي والجنوبي."),
        ("What is the weather like in a desert?",
         "كيف يكون الطقس في الصحراء؟",
         "Very hot and dry", "Cold and snowy", "Rainy every day", "Always cloudy",
         "climate_knowledge",
         "Deserts get almost no rain, and the Sun is very strong.",
         "الصحارى لا يصلها مطر تقريباً، والشمس قوية جداً.",
         "A desert is very hot and dry.",
         "الصحراء حارة جداً وجافة."),
        ("What is the Amazon rainforest climate like?",
         "كيف يكون مناخ غابات الأمازون المطيرة؟",
         "Hot and rainy", "Cold and dry", "Snowy", "Hot and dry",
         "climate_knowledge",
         "Rain falls almost every day in the Amazon rainforest.",
         "المطر يسقط كل يوم تقريباً في غابات الأمازون المطيرة.",
         "The Amazon rainforest is hot and rainy.",
         "غابات الأمازون المطيرة حارة وممطرة."),
        ("Which season comes after summer?",
         "أي فصل يأتي بعد الصيف؟",
         "Autumn", "Winter", "Spring", "Summer",
         "climate_knowledge",
         "After the hot summer, leaves fall from the trees.",
         "بعد الصيف الحار، تتساقط أوراق الأشجار.",
         "Autumn comes after summer.",
         "الخريف يأتي بعد الصيف."),
    ]
    C = [
        ("Why is it cold at the poles?",
         "لماذا يكون الجو بارداً عند القطبين؟",
         "The Sun's rays hit the poles at a low angle, so they give little warmth", "The poles are far from the sea", "The poles have no land", "The Sun never rises there",
         "geographic_reasoning",
         "Sunlight spreads out over a big area at the poles, so it is weak.",
         "ضوء الشمس ينتشر على مساحة كبيرة عند القطبين، فيكون ضعيفاً.",
         "At the poles the Sun's rays hit at a low angle and spread out, so they give little warmth.",
         "عند القطبين تسقط أشعة الشمس بزاوية منخفضة وتنتشر، فتعطي دفئاً قليلاً."),
        ("Why is it hot near the equator?",
         "لماذا يكون الجو حاراً قرب خط الاستواء؟",
         "The Sun shines almost straight down there all year", "The equator is near the desert", "The equator is underground", "The Sun is closer to the equator",
         "geographic_reasoning",
         "Straight-down sunlight is strong sunlight.",
         "ضوء الشمس العمودي ضوء قوي.",
         "Near the equator the Sun shines almost straight down all year, so it is hot.",
         "قرب خط الاستواء تشرق الشمس عمودياً تقريباً طوال السنة، فيكون الجو حاراً."),
        ("Why do deserts get so little rain?",
         "لماذا يصل إلى الصحارى مطر قليل جداً؟",
         "Dry air sinks over deserts and clouds rarely form", "Deserts are too hot for clouds", "Deserts have no sand", "Rain cannot fall on sand",
         "geographic_reasoning",
         "Rain needs clouds, and clouds rarely form over deserts.",
         "المطر يحتاج إلى سحب، والسحب نادراً ما تتكون فوق الصحارى.",
         "Dry air sinks over deserts, so clouds rarely form and rain rarely falls.",
         "الهواء الجاف يهبط فوق الصحارى، فتتكون السحب نادراً ويسقط المطر نادراً."),
        ("Why do we have seasons?",
         "لماذا توجد الفصول؟",
         "Earth tilts as it goes around the Sun", "The Sun moves closer and farther", "The Moon changes the weather", "Earth spins faster in summer",
         "geographic_reasoning",
         "Earth leans to one side as it travels around the Sun.",
         "الأرض تميل إلى جانب واحد أثناء دورانها حول الشمس.",
         "Earth tilts as it goes around the Sun, so each place gets more or less sunlight through the year.",
         "الأرض تميل أثناء دورانها حول الشمس، فيصل إلى كل مكان ضوء شمس أكثر أو أقل خلال السنة."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["climate_knowledge"])
    # Puzzle: 4 climate zones — polar, desert, tropical, temperate.
    # 1 of 4 is the coldest (polar); 2 of 4 are hot (desert, tropical);
    # 3 of 4 are not polar; 4 of 4 are climate zones.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["climate_knowledge", "fraction_recognition"],
                       instruction_override=(
                           "Look at these 4 climate zones: polar, desert, tropical, temperate. "
                           "1 of the 4 is the coldest (polar). "
                           "2 of the 4 are hot (desert and tropical). "
                           "3 of the 4 are not polar. 4 of the 4 are climate zones. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى هذه المناطق المناخية الأربع: القطبية والصحراوية والاستوائية والمعتدلة. "
                           "منطقة 1 من 4 هي الأبرد (القطبية). "
                           "ومنطقتان من 4 حارتان (الصحراوية والاستوائية). "
                           "و3 مناطق من 4 ليست قطبية. و4 من 4 هي مناطق مناخية. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["climate_knowledge"])
    s04 = run_stage(r, 4, "even", 2,
                    "Catch the even numbers! 2 of the 4 climate zones are hot: desert and tropical.",
                    "اجمع الأعداد الزوجية! منطقتان من 4 مناخية حارتان: الصحراوية والاستوائية.",
                    ["number_sense", "climate_knowledge"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["climate_knowledge"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 4 seasons — spring, summer, autumn, winter.
    # 1 of 4 is the coldest (winter); 2 of 4 have long days
    # (spring, summer); 3 of 4 are not winter.
    s07 = puzzle_stage(r, 7, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4)],
                       ["climate_knowledge", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many quarters of the seasons have long days?",
                                 "كم ربعاً من الفصول فيها أيام طويلة؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Look at the 4 seasons: spring, summer, autumn, winter. "
                           "1 of the 4 is the coldest (winter). "
                           "2 of the 4 have long days (spring and summer). "
                           "3 of the 4 are not winter. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الفصول الأربعة: الربيع والصيف والخريف والشتاء. "
                           "فصل 1 من 4 هو الأبرد (الشتاء). "
                           "وفصلان من 4 فيهما أيام طويلة (الربيع والصيف). "
                           "و3 فصول من 4 ليست الشتاء. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", 5,
                    "Catch the multiples of 5! 5 of the 6 climate zones we saw are not polar.",
                    "اجمع مضاعفات العدد 5! 5 مناطق مناخية من 6 التي رأيناها ليست قطبية.",
                    ["number_sense", "climate_knowledge"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["climate_knowledge", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["climate_knowledge", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    A = [
        ("What does a compass help you find?",
         "ماذا تساعدك البوصلة على إيجاده؟",
         "Direction", "Time", "Temperature", "Distance",
         "navigation",
         "A compass needle always points north.",
         "إبرة البوصلة تشير دائماً إلى الشمال.",
         "A compass helps you find direction.",
         "البوصلة تساعدك على معرفة الاتجاه."),
        ("Which direction is opposite north?",
         "أي اتجاه عكس الشمال؟",
         "South", "East", "West", "North",
         "navigation",
         "North and south are on opposite sides of the compass rose.",
         "الشمال والجنوب على جهتين متقابلتين في وردة البوصلة.",
         "South is opposite north.",
         "الجنوب عكس الشمال."),
        ("What is a globe?",
         "ما هي الكرة الأرضية (Globe)؟",
         "A round model of Earth", "A kind of map book", "A big compass", "A star chart",
         "navigation",
         "A globe is round, just like Earth itself.",
         "الكرة الأرضية مستديرة، مثل الأرض نفسها تماماً.",
         "A globe is a round model of Earth.",
         "الكرة الأرضية نموذج مستدير للأرض."),
        ("Which tool shows your exact place using satellites?",
         "أي أداة تُظهر مكانك بدقة باستخدام الأقمار الصناعية؟",
         "GPS", "Compass", "Globe", "Map key",
         "navigation",
         "This tool talks to satellites in the sky to find where you are.",
         "هذه الأداة تتواصل مع الأقمار الصناعية في السماء لتعرف مكانك.",
         "GPS shows your exact place using satellites.",
         "نظام GPS يُظهر مكانك بدقة باستخدام الأقمار الصناعية."),
    ]
    B = [
        ("If you face north, which direction is on your right?",
         "إذا واجهت الشمال، فأي اتجاه يكون على يمينك؟",
         "East", "West", "South", "North",
         "navigation",
         "Stand up, face north, and look at your right hand.",
         "قف وواجه الشمال، وانظر إلى يدك اليمنى.",
         "If you face north, east is on your right.",
         "إذا واجهت الشمال، يكون الشرق على يمينك."),
        ("What does the North Star help sailors do?",
         "ماذا يساعد نجم الشمال البحّارة على فعله؟",
         "Find north at night", "Tell the time", "Find fish", "Measure rain",
         "navigation",
         "The North Star stays in the north all night long.",
         "نجم الشمال يبقى في الشمال طوال الليل.",
         "The North Star helps sailors find north at night.",
         "نجم الشمال يساعد البحّارة على إيجاد الشمال ليلاً."),
        ("Which is the shortest way to travel between two places?",
         "ما هو أقصر طريق للسفر بين مكانين؟",
         "A straight line", "A long curve", "A zigzag", "A circle",
         "navigation",
         "Draw a line between two dots — the straight one is the shortest.",
         "ارسم خطاً بين نقطتين — الخط المستقيم هو الأقصر.",
         "A straight line is the shortest way between two places.",
         "الخط المستقيم هو أقصر طريق بين مكانين."),
        ("What do sailors use to plan a route across the sea?",
         "ماذا يستخدم البحّارة لتخطيط طريق عبر البحر؟",
         "A map and a compass", "A clock only", "A telescope only", "A flag",
         "navigation",
         "Sailors need to know where they are going and which way is north.",
         "يحتاج البحّارة إلى معرفة وجهتهم وأين الشمال.",
         "Sailors use a map and a compass to plan a route across the sea.",
         "يستخدم البحّارة الخريطة والبوصلة لتخطيط طريق عبر البحر."),
    ]
    C = [
        ("Why do pilots and sailors plan routes before they travel?",
         "لماذا يخطط الطيارون والبحّارة للطرق قبل السفر؟",
         "To travel safely and save time and fuel", "To make the trip longer", "To count the stars", "To find new mountains",
         "geographic_reasoning",
         "A good plan keeps travellers safe and saves time.",
         "الخطة الجيدة تُبقي المسافرين آمنين وتوفر الوقت.",
         "Planning a route helps pilots and sailors travel safely and save time and fuel.",
         "تخطيط الطريق يساعد الطيارين والبحّارة على السفر بأمان وتوفير الوقت والوقود."),
        ("Why does a compass needle always point north?",
         "لماذا تشير إبرة البوصلة دائماً إلى الشمال؟",
         "Earth's magnetic field pulls the needle north", "The needle likes the cold", "The Sun pulls it", "The needle is heavy",
         "geographic_reasoning",
         "Earth acts like a giant magnet.",
         "الأرض تعمل مثل مغناطيس عملاق.",
         "Earth's magnetic field pulls the compass needle toward the north.",
         "المجال المغناطيسي للأرض يجذب إبرة البوصلة نحو الشمال."),
        ("Why is a globe better than a flat map for seeing the whole Earth?",
         "لماذا الكرة الأرضية أفضل من الخريطة المسطحة لرؤية الأرض كلها؟",
         "A globe shows Earth's true round shape", "A globe is bigger", "A globe is heavier", "A flat map has no oceans",
         "geographic_reasoning",
         "Earth is round, so a round model shows it truly.",
         "الأرض مستديرة، لذلك النموذج المستدير يُظهرها بشكل صحيح.",
         "A globe shows Earth's true round shape, while a flat map must stretch the land.",
         "الكرة الأرضية تُظهر الشكل المستدير الحقيقي للأرض، بينما الخريطة المسطحة تمدّ اليابسة."),
        ("Why do we use the Sun to find directions?",
         "لماذا نستخدم الشمس لمعرفة الاتجاهات؟",
         "The Sun rises in the east and sets in the west", "The Sun is always in the north", "The Sun never moves", "The Sun is the biggest star",
         "geographic_reasoning",
         "The Sun follows the same path across the sky every day.",
         "الشمس تسلك نفس المسار في السماء كل يوم.",
         "The Sun rises in the east and sets in the west, so it shows us directions.",
         "الشمس تشرق من الشرق وتغرب من الغرب، فتُظهر لنا الاتجاهات."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["navigation"])
    # Puzzle: 4 compass directions — north, east, south, west.
    # 1 of 4 is north; 2 of 4 are north and south; 3 of 4 are not east;
    # 4 of 4 are directions.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["navigation", "fraction_recognition"],
                       instruction_override=(
                           "A compass rose has 4 main directions: north, east, south, west. "
                           "1 of the 4 is north. 2 of the 4 are north and south. "
                           "3 of the 4 are not east. 4 of the 4 are directions. "
                           "Match each fraction to the pie that shows it.",
                           "وردة البوصلة فيها 4 اتجاهات رئيسية: الشمال والشرق والجنوب والغرب. "
                           "اتجاه 1 من 4 هو الشمال. واتجاهان من 4 هما الشمال والجنوب. "
                           "و3 اتجاهات من 4 ليست الشرق. و4 من 4 هي اتجاهات. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["navigation"])
    s04 = run_stage(r, 4, "multiple_of_3", 3,
                    "Catch the multiples of 3! 3 of the 6 cities on our trip are not in Europe or Africa.",
                    "اجمع مضاعفات العدد 3! 3 مدن من 6 في رحلتنا ليست في أوروبا أو أفريقيا.",
                    ["number_sense", "navigation"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["navigation"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 6 cities on a world trip — Cairo, Paris, Tokyo, Sydney,
    # New York, London. 1 of 6 is in Africa (Cairo); 2 of 6 are in Europe
    # (Paris, London); 3 of 6 are not in Europe or Africa (Tokyo, Sydney,
    # New York).
    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("3/6", 3, 6)],
                       ["navigation", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of these cities are in Europe?",
                                 "كم سُدساً من هذه المدن في أوروبا؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Look at these 6 cities on a world trip: Cairo, Paris, Tokyo, Sydney, New York, London. "
                           "1 of the 6 is in Africa (Cairo). "
                           "2 of the 6 are in Europe (Paris and London). "
                           "3 of the 6 are not in Europe or Africa (Tokyo, Sydney and New York). "
                           "Match the fractions, then answer the question.",
                           "انظر إلى هذه المدن الست في رحلة حول العالم: القاهرة وباريس وطوكيو وسيدني ونيويورك ولندن. "
                           "مدينة 1 من 6 في أفريقيا (القاهرة). "
                           "ومدينتان من 6 في أوروبا (باريس ولندن). "
                           "و3 مدن من 6 ليست في أوروبا أو أفريقيا (طوكيو وسيدني ونيويورك). "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 2,
                    "Catch the even numbers! 2 of the 6 cities on our trip are in Europe: Paris and London.",
                    "اجمع الأعداد الزوجية! مدينتان من 6 في رحلتنا في أوروبا: باريس ولندن.",
                    ["number_sense", "navigation"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["navigation", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["navigation", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    A = [
        ("Which is the longest river in the world?",
         "ما هو أطول نهر في العالم؟",
         "Nile", "Amazon", "Yangtze", "Danube",
         "river_knowledge",
         "The longest river flows through Egypt to the Mediterranean Sea.",
         "أطول نهر يجري عبر مصر إلى البحر المتوسط.",
         "The Nile is the longest river in the world.",
         "نهر النيل هو أطول نهر في العالم."),
        ("Which river flows through Egypt?",
         "أي نهر يجري عبر مصر؟",
         "Nile", "Amazon", "Danube", "Yangtze",
         "river_knowledge",
         "This river gives Egypt its water and its farms.",
         "هذا النهر يعطي مصر ماءها ومزارعها.",
         "The Nile flows through Egypt.",
         "نهر النيل يجري عبر مصر."),
        ("Which is the largest lake in Africa?",
         "ما هي أكبر بحيرة في أفريقيا؟",
         "Lake Victoria", "Lake Baikal", "Caspian Sea", "Lake Tanganyika",
         "river_knowledge",
         "The largest lake in Africa is shared by Uganda, Kenya and Tanzania.",
         "أكبر بحيرة في أفريقيا تشترك فيها أوغندا وكينيا وتنزانيا.",
         "Lake Victoria is the largest lake in Africa.",
         "بحيرة فيكتوريا هي أكبر بحيرة في أفريقيا."),
        ("Which is the deepest lake in the world?",
         "ما هي أعمق بحيرة في العالم؟",
         "Lake Baikal", "Lake Victoria", "Caspian Sea", "Lake Tanganyika",
         "river_knowledge",
         "The deepest lake is in Siberia, in Russia — it is more than 1,600 metres deep.",
         "أعمق بحيرة في سيبيريا، في روسيا — عمقها أكثر من 1600 متر.",
         "Lake Baikal is the deepest lake in the world.",
         "بحيرة بايكال هي أعمق بحيرة في العالم."),
    ]
    B = [
        ("Which river is the longest in South America?",
         "ما هو أطول نهر في أمريكا الجنوبية؟",
         "Amazon", "Nile", "Danube", "Yangtze",
         "river_knowledge",
         "This river flows through the biggest rainforest in the world.",
         "هذا النهر يجري عبر أكبر غابة مطيرة في العالم.",
         "The Amazon is the longest river in South America.",
         "نهر الأمازون هو أطول نهر في أمريكا الجنوبية."),
        ("Which river is the longest in Asia?",
         "ما هو أطول نهر في آسيا؟",
         "Yangtze", "Nile", "Amazon", "Danube",
         "river_knowledge",
         "This river flows across China to the Pacific Ocean.",
         "هذا النهر يجري عبر الصين إلى المحيط الهادئ.",
         "The Yangtze is the longest river in Asia.",
         "نهر اليانغتسي هو أطول نهر في آسيا."),
        ("Which river flows through many countries in Europe?",
         "أي نهر يجري عبر دول كثيرة في أوروبا؟",
         "Danube", "Nile", "Amazon", "Yangtze",
         "river_knowledge",
         "This river flows through Germany, Austria, Hungary and more, to the Black Sea.",
         "هذا النهر يجري عبر ألمانيا والنمسا والمجر وغيرها، إلى البحر الأسود.",
         "The Danube flows through many countries in Europe.",
         "نهر الدانوب يجري عبر دول كثيرة في أوروبا."),
        ("Which is the largest lake in the world by area?",
         "ما هي أكبر بحيرة في العالم من حيث المساحة؟",
         "Caspian Sea", "Lake Baikal", "Lake Victoria", "Lake Tanganyika",
         "river_knowledge",
         "The largest lake by area is salty, like a sea — that is why it is called a sea.",
         "أكبر بحيرة من حيث المساحة مالحة مثل البحر — لذلك تُسمى بحراً.",
         "The Caspian Sea is the largest lake in the world by area.",
         "بحر قزوين هو أكبر بحيرة في العالم من حيث المساحة."),
    ]
    C = [
        ("Why is the Nile important to Egypt?",
         "لماذا نهر النيل مهم لمصر؟",
         "It gives water for farming and life in a dry land", "It is the widest river", "It is the coldest river", "It flows to the Atlantic",
         "geographic_reasoning",
         "Most of Egypt is desert — without the Nile, there would be almost no water.",
         "معظم مصر صحراء — وبدون النيل لن يكون هناك ماء تقريباً.",
         "The Nile gives water for farming and life in Egypt's dry land.",
         "النيل يعطي الماء للزراعة والحياة في أرض مصر الجافة."),
        ("Why is Lake Baikal so deep?",
         "لماذا بحيرة بايكال عميقة جداً؟",
         "It sits in a deep crack in Earth's crust", "It is the widest lake", "It never freezes", "It is near the sea",
         "geographic_reasoning",
         "Earth's crust is slowly pulling apart under this lake, making a deep hole.",
         "قشرة الأرض تتباعد ببطء تحت هذه البحيرة، فتصنع حفرة عميقة.",
         "Lake Baikal sits in a deep crack in Earth's crust, so it is more than 1,600 metres deep.",
         "بحيرة بايكال تقع في شق عميق في قشرة الأرض، لذلك عمقها أكثر من 1600 متر."),
        ("Why do most big cities grow near rivers?",
         "لماذا تنمو معظم المدن الكبيرة قرب الأنهار؟",
         "Rivers give water, food and transport", "Rivers are pretty", "Rivers are cold", "Rivers hide cities",
         "geographic_reasoning",
         "People need water to drink and to farm, and boats to carry goods.",
         "الناس يحتاجون إلى الماء للشرب والزراعة، والقوارب لنقل البضائع.",
         "Rivers give cities water, food and transport, so people settle near them.",
         "الأنهار تعطي المدن الماء والطعام والنقل، فيستقر الناس قربها."),
        ("Why does the Amazon carry so much water?",
         "لماذا يحمل نهر الأمازون ماءً كثيراً جداً؟",
         "Rain falls almost every day in the rainforest", "It is the longest river", "It is near the sea", "It is the widest river",
         "geographic_reasoning",
         "The Amazon rainforest is one of the rainiest places on Earth.",
         "غابات الأمازون المطيرة من أكثر الأماكن مطراً على الأرض.",
         "Rain falls almost every day in the Amazon rainforest, so the river carries a huge amount of water.",
         "المطر يسقط كل يوم تقريباً في غابات الأمازون المطيرة، فيحمل النهر كمية هائلة من الماء."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["river_knowledge"])
    # Puzzle: 4 rivers — Nile, Amazon, Yangtze, Danube.
    # 1 of 4 is the longest (Nile); 2 of 4 are in Africa or South America
    # (Nile, Amazon); 3 of 4 are not in Europe (Nile, Amazon, Yangtze);
    # 4 of 4 are rivers.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["river_knowledge", "fraction_recognition"],
                       instruction_override=(
                           "Look at these 4 rivers: Nile, Amazon, Yangtze, Danube. "
                           "1 of the 4 is the longest river in the world (Nile). "
                           "2 of the 4 are in Africa or South America (Nile and Amazon). "
                           "3 of the 4 are not in Europe (Nile, Amazon and Yangtze). "
                           "4 of the 4 are rivers. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى هذه الأنهار الأربعة: النيل والأمازون واليانغتسي والدانوب. "
                           "نهر 1 من 4 هو أطول نهر في العالم (النيل). "
                           "ونهران من 4 في أفريقيا أو أمريكا الجنوبية (النيل والأمازون). "
                           "و3 أنهار من 4 ليست في أوروبا (النيل والأمازون واليانغتسي). "
                           "و4 من 4 هي أنهار. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["river_knowledge"])
    s04 = run_stage(r, 4, "even", 2,
                    "Catch the even numbers! 2 of the 4 rivers flow into seas: the Nile into the Mediterranean and the Danube into the Black Sea.",
                    "اجمع الأعداد الزوجية! نهران من 4 يصبان في بحار: النيل في البحر المتوسط والدانوب في البحر الأسود.",
                    ["number_sense", "river_knowledge"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["river_knowledge"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 6 water bodies — Nile, Amazon, Yangtze, Danube, Lake Baikal,
    # Caspian Sea. 1 of 6 is the deepest lake (Baikal); 2 of 6 are not
    # rivers (Baikal, Caspian); 3 of 6 are the three longest rivers
    # (Nile, Amazon, Yangtze).
    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("3/6", 3, 6)],
                       ["river_knowledge", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of these water bodies are not rivers?",
                                 "كم سُدساً من هذه المسطحات المائية ليست أنهاراً؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Look at these 6 water bodies: Nile, Amazon, Yangtze, Danube, Lake Baikal, Caspian Sea. "
                           "1 of the 6 is the deepest lake in the world (Lake Baikal). "
                           "2 of the 6 are not rivers (Lake Baikal and the Caspian Sea). "
                           "3 of the 6 are the three longest rivers in the world (Nile, Amazon and Yangtze). "
                           "Match the fractions, then answer the question.",
                           "انظر إلى هذه المسطحات المائية الست: النيل والأمازون واليانغتسي والدانوب وبحيرة بايكال وبحر قزوين. "
                           "مسطح 1 من 6 هو أعمق بحيرة في العالم (بحيرة بايكال). "
                           "ومسطحان من 6 ليستا نهرين (بحيرة بايكال وبحر قزوين). "
                           "و3 من 6 هي أطول 3 أنهار في العالم (النيل والأمازون واليانغتسي). "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3,
                    "Catch the multiples of 3! 3 of the 6 water bodies are the longest rivers: the Nile, the Amazon and the Yangtze.",
                    "اجمع مضاعفات العدد 3! 3 مسطحات من 6 هي أطول الأنهار: النيل والأمازون واليانغتسي.",
                    ["number_sense", "river_knowledge"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["river_knowledge", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["river_knowledge", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    A = [
        ("How many continents and oceans are there?",
         "كم عدد القارات والمحيطات؟",
         "7 continents and 5 oceans", "5 continents and 7 oceans", "7 continents and 7 oceans", "5 continents and 5 oceans",
         "geography_mastery",
         "Count the continents on a globe, then count the oceans.",
         "عُدّ القارات على الكرة الأرضية، ثم عُدّ المحيطات.",
         "There are 7 continents and 5 oceans.",
         "هناك 7 قارات و5 محيطات."),
        ("Which is the largest continent and the largest ocean?",
         "ما هي أكبر قارة وأكبر محيط؟",
         "Asia and the Pacific Ocean", "Africa and the Atlantic Ocean", "Europe and the Indian Ocean", "Australia and the Arctic Ocean",
         "geography_mastery",
         "The largest continent is home to China and India; the largest ocean is bigger than all the land put together.",
         "أكبر قارة موطن الصين والهند؛ وأكبر محيط أكبر من كل اليابسة مجتمعة.",
         "Asia is the largest continent and the Pacific is the largest ocean.",
         "آسيا هي أكبر قارة والمحيط الهادئ هو أكبر محيط."),
        ("What is the capital of Egypt?",
         "ما هي عاصمة مصر؟",
         "Cairo", "Paris", "Tokyo", "Canberra",
         "capital_knowledge",
         "The capital of Egypt is the biggest city in the Arab world, on the River Nile.",
         "عاصمة مصر هي أكبر مدينة في العالم العربي، على نهر النيل.",
         "Cairo is the capital of Egypt.",
         "القاهرة هي عاصمة مصر."),
        ("Which is the tallest mountain in the world?",
         "ما هو أعلى جبل في العالم؟",
         "Mount Everest", "Mount Kilimanjaro", "Mount Fuji", "Mount Blanc",
         "landform_knowledge",
         "The tallest mountain is in the Himalayas, between Nepal and China.",
         "أعلى جبل في جبال الهيمالايا، بين نيبال والصين.",
         "Mount Everest is the tallest mountain in the world.",
         "جبل إفرست هو أعلى جبل في العالم."),
    ]
    B = [
        ("Which ocean is between Africa and Australia?",
         "أي محيط يقع بين أفريقيا وأستراليا؟",
         "Indian", "Pacific", "Atlantic", "Arctic",
         "ocean_knowledge",
         "Look at a globe: Africa, then this ocean, then Australia.",
         "انظر إلى الكرة الأرضية: أفريقيا، ثم هذا المحيط، ثم أستراليا.",
         "The Indian Ocean is between Africa and Australia.",
         "المحيط الهندي يقع بين أفريقيا وأستراليا."),
        ("Which is the largest hot desert in the world?",
         "ما هي أكبر صحراء حارة في العالم؟",
         "Sahara", "Gobi", "Kalahari", "Atacama",
         "landform_knowledge",
         "The largest hot desert covers much of North Africa.",
         "أكبر صحراء حارة تغطي معظم شمال أفريقيا.",
         "The Sahara is the largest hot desert in the world.",
         "الصحراء الكبرى (Sahara) هي أكبر صحراء حارة في العالم."),
        ("What is the capital of Japan?",
         "ما هي عاصمة اليابان؟",
         "Tokyo", "Beijing", "New Delhi", "Seoul",
         "capital_knowledge",
         "The capital of Japan is one of the biggest cities in the world.",
         "عاصمة اليابان من أكبر مدن العالم.",
         "Tokyo is the capital of Japan.",
         "طوكيو هي عاصمة اليابان."),
        ("Which is the longest river in the world?",
         "ما هو أطول نهر في العالم؟",
         "Nile", "Amazon", "Yangtze", "Danube",
         "river_knowledge",
         "The longest river flows through Egypt to the Mediterranean Sea.",
         "أطول نهر يجري عبر مصر إلى البحر المتوسط.",
         "The Nile is the longest river in the world.",
         "نهر النيل هو أطول نهر في العالم."),
    ]
    C = [
        ("Why do we use maps, globes and compasses together?",
         "لماذا نستخدم الخرائط والكرات الأرضية والبوصلات معاً؟",
         "Each one helps us understand Earth in a different way", "They all show the same thing", "Globes are old", "Maps are wrong",
         "geographic_reasoning",
         "A map is flat and easy to carry, a globe is round and true, a compass shows direction.",
         "الخريطة مسطحة وسهلة الحمل، والكرة الأرضية مستديرة وحقيقية، والبوصلة تُظهر الاتجاه.",
         "Maps, globes and compasses each help us understand Earth in a different way.",
         "الخرائط والكرات الأرضية والبوصلات تساعدنا كل منها على فهم الأرض بطريقة مختلفة."),
        ("Why is geography important?",
         "لماذا الجغرافيا مهمة؟",
         "It helps us understand the world we live in", "It makes maps colourful", "It counts the countries", "It finds treasure",
         "geographic_reasoning",
         "Geography tells us where places are and why they are the way they are.",
         "الجغرافيا تخبرنا أين توجد الأماكن ولماذا هي كما هي.",
         "Geography helps us understand the world we live in — its lands, waters, climates and people.",
         "الجغرافيا تساعدنا على فهم العالم الذي نعيش فيه — أراضيه ومياهه ومناخه وشعوبه."),
        ("Why does Earth have different climates?",
         "لماذا توجد على الأرض مناخات مختلفة؟",
         "The Sun heats different places differently, and land and sea change the weather", "The Moon controls the weather", "Earth is flat", "The wind never changes",
         "geographic_reasoning",
         "The equator gets strong straight sunlight; the poles get weak slanted sunlight.",
         "خط الاستواء يصله ضوء شمس قوي عمودي؛ والقطبان يصلهما ضوء ضعيف مائل.",
         "The Sun heats different places differently, and land and sea change the weather — so climates differ.",
         "الشمس تُسخّن الأماكن المختلفة بشكل مختلف، واليابسة والبحر يغيّران الطقس — فتختلف المناخات."),
        ("Why is the Earth Guardian's map whole again?",
         "لماذا أصبحت خريطة حارس الأرض كاملة من جديد؟",
         "Because you reconnected the world by learning its places", "Because the map was never broken", "Because the oceans dried up", "Because the continents moved",
         "geographic_reasoning",
         "You travelled the whole kingdom: maps, continents, oceans, capitals and rivers.",
         "لقد سافرت عبر المملكة كلها: الخرائط والقارات والمحيطات والعواصم والأنهار.",
         "You reconnected the world map by learning its places — that is how the Earth Guardian was defeated.",
         "لقد أعدت ربط خريطة العالم بتعلم أماكنها — وهكذا هزمت حارس الأرض."),
    ]
    s01 = quiz_stage(r, 1, [Q(t + (s,)) for s, t in enumerate(A)], ["geography_mastery"])
    # Puzzle: 4 things — Asia, Pacific Ocean, Mount Everest, Sahara.
    # 1 of 4 is the largest continent (Asia); 2 of 4 are in Asia
    # (Asia, Mount Everest); 3 of 4 are not oceans (Asia, Everest, Sahara);
    # 4 of 4 are on Earth.
    s02 = puzzle_stage(r, 2, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["geography_mastery", "fraction_recognition"],
                       instruction_override=(
                           "Look at these 4 things: Asia, the Pacific Ocean, Mount Everest, the Sahara. "
                           "1 of the 4 is the largest continent (Asia). "
                           "2 of the 4 are in Asia (Asia and Mount Everest). "
                           "3 of the 4 are not oceans (Asia, Mount Everest and the Sahara). "
                           "4 of the 4 are on Earth. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى هذه الأشياء الأربعة: آسيا والمحيط الهادئ وجبل إفرست والصحراء الكبرى. "
                           "شيء 1 من 4 هو أكبر قارة (آسيا). "
                           "وشيئان من 4 في آسيا (آسيا وجبل إفرست). "
                           "و3 من 4 ليست محيطات (آسيا وجبل إفرست والصحراء الكبرى). "
                           "و4 من 4 على الأرض. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, [Q(t + (s + 1,)) for s, t in enumerate(B)], ["geography_mastery"])
    s04 = run_stage(r, 4, "multiple_of_5", 5,
                    "Catch the multiples of 5! 5 of the 7 continents touch the Northern Hemisphere.",
                    "اجمع مضاعفات العدد 5! 5 قارات من 7 تلمس نصف الكرة الشمالي.",
                    ["number_sense", "geography_mastery"])
    s05 = quiz_stage(r, 5, remix(A + B, [(0, 3), (5, 1), (2, 2), (7, 0)], 0),
                     ["geography_mastery"])
    s06 = quiz_stage(r, 6, [Q(t + (s + 2,)) for s, t in enumerate(C)],
                     ["geographic_reasoning"])
    # Puzzle: 6 things — Asia, Africa, Pacific, Atlantic, Sahara, Nile.
    # 1 of 6 is the largest ocean (Pacific); 2 of 6 are oceans
    # (Pacific, Atlantic); 3 of 6 are the biggest of their kind
    # (Asia the largest continent, Pacific the largest ocean, Sahara the
    # largest hot desert).
    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("3/6", 3, 6)],
                       ["geography_mastery", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of these things are oceans?",
                                 "كم سُدساً من هذه الأشياء هي محيطات؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Look at these 6 things: Asia, Africa, the Pacific Ocean, the Atlantic Ocean, the Sahara, the Nile. "
                           "1 of the 6 is the largest ocean (Pacific). "
                           "2 of the 6 are oceans (Pacific and Atlantic). "
                           "3 of the 6 are the biggest of their kind: Asia the largest continent, the Pacific the largest ocean, the Sahara the largest hot desert. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى هذه الأشياء الستة: آسيا وأفريقيا والمحيط الهادئ والمحيط الأطلسي والصحراء الكبرى والنيل. "
                           "شيء 1 من 6 هو أكبر محيط (الهادئ). "
                           "وشيئان من 6 هما محيطان (الهادئ والأطلسي). "
                           "و3 من 6 هي الأكبر من نوعها: آسيا أكبر قارة، والهادئ أكبر محيط، والصحراء الكبرى أكبر صحراء حارة. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 2,
                    "Catch the even numbers! 2 of the 6 things in our puzzle are oceans: the Pacific and the Atlantic.",
                    "اجمع الأعداد الزوجية! شيئان من 6 في لغزنا هما محيطان: الهادئ والأطلسي.",
                    ["number_sense", "geography_mastery"])
    s09 = quiz_stage(r, 9, remix(A + B + C, [(1, 1), (4, 3), (9, 0), (6, 2)], 0),
                     ["geography_mastery", "geographic_reasoning"])
    s10 = quiz_stage(r, 10, remix(A + B + C, [(3, 2), (0, 1), (10, 3), (5, 0)], 0),
                     ["geography_mastery", "geographic_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


BUILDERS = {1: region1, 2: region2, 3: region3, 4: region4, 5: region5,
            6: region6, 7: region7, 8: region8, 9: region9, 10: region10}

RESERVED = set("""number_forest addition_valley multiplication_meadow division_river
fraction_cavern decimal_desert geometry_city measure_mountain ratio_rapids
equation_tower discovery_lab matter_lab cell_gardens forces_field energy_valley
star_observatory electricity_lab body_systems experiment_station
machine_observatory letter_garden word_meadow rhyme_river story_forest
grammar_garden translation_town spelling_mountain reading_river word_workshop
tower_of_stories time_museum ancient_egypt ancient_greece ancient_rome
middle_ages explorers inventions world_cultures artifact_archive timeline_tower
animal_groups jungle_canopy savanna ocean_life wetlands polar_region
adaptations food_chains prehistoric_valley ecosystem robot_city sequences
algorithms binary_garden circuits debugging robots ai_explorer digital_safety
digital_observatory color_valley shape_studio patterns drawing_quest music_garden
rhythm_stage sculpture_garden design_studio art_history festival football_field
basketball_court olympics swimming_pool athletics_track team_games fair_play
fitness champions champion_arena clue_cottage mystery_museum pattern_lane
memory_house code_cottage logic_workshop mystery_observatory puzzle_mansion
evidence_lab final_case sense_garden skeleton muscles heart_mission lungs
digestion brain microbes wellness_machine health_guardian memory_garden
pattern_garden sequence_tower mirror_maze shape_rotation logic_arena attention
brain_maze genius_tournament ultimate_brain""".split())


def _fmt_l10n_entry(key, val):
    return json.dumps(key, ensure_ascii=False) + ": " + \
        json.dumps(val, ensure_ascii=False, sort_keys=True)


def main():
    all_stages = []
    for r in range(1, 11):
        meta = REGIONS[r]
        assert meta["id"] not in RESERVED, "region id collides with reserved: %s" % meta["id"]
        L("REGION.GEOGRAPHY.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.GEOGRAPHY.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "geography_r%d_s%02d" % (r, i)
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.GEOGRAPHY.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "geography", "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # Write the flat locale fragment (NOT data/l10n.json — coordinator merges).
    frag_dir = os.path.join(ROOT, "data", "l10n_fragments")
    os.makedirs(frag_dir, exist_ok=True)
    frag_path = os.path.join(frag_dir, "geography.json")
    lines = ["{"]
    for i, k in enumerate(sorted(L10N.keys())):
        comma = "," if i < len(L10N) - 1 else ""
        lines.append(_fmt_l10n_entry(k, L10N[k]) + comma)
    lines.append("}")
    with open(frag_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("l10n fragment: %d keys -> %s" % (len(L10N), frag_path))
    print("total stages: %d" % len(all_stages))
    return all_stages


def self_check():
    """Standalone validation of the written files (Python only, no Godot)."""
    import glob
    errors = []
    frag_path = os.path.join(ROOT, "data", "l10n_fragments", "geography.json")
    with open(frag_path, encoding="utf-8") as f:
        frag = json.load(f)
    files = sorted(glob.glob(os.path.join(ROOT, "data", "kingdoms", "geography", "region*.json")))
    assert len(files) == 10, "expected 10 region files, got %d" % len(files)
    stage_ids = set()
    n_stages = 0
    placeholders = ("TODO", "FIXME", "XXX", "Lorem")
    for path in files:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        assert doc["kingdom_id"] == "geography", path
        assert doc["region_id"] not in RESERVED, "reserved id: %s" % doc["region_id"]
        assert len(doc["stages"]) == 10, path
        seqs = [s["sequence_number"] for s in doc["stages"]]
        assert seqs == list(range(1, 11)), "bad sequences in %s: %s" % (path, seqs)
        for st in doc["stages"]:
            n_stages += 1
            assert st["stage_id"] not in stage_ids, "dup stage id %s" % st["stage_id"]
            stage_ids.add(st["stage_id"])
            assert st["skills"], "no skills %s" % st["stage_id"]
            assert st["content_version"] == 1
            assert st["reward_policy"] == ("guardian_stage" if st["sequence_number"] == 10 else "standard_stage")
            # every locale key exists with non-empty ar+en
            keys = []
            keys += list(st["locale_keys"].values())
            if st["template_id"] == "quiz":
                assert len(st["content"]["questions"]) == 4, st["stage_id"]
                for q in st["content"]["questions"]:
                    keys += [q["text_key"], q["hint_key"], q["explanation_key"]]
                    assert len(q["options"]) >= 2
                    assert len(set(q["options"])) == len(q["options"]), "dup options %s" % st["stage_id"]
                    assert 0 <= q["correct_index"] < len(q["options"])
                assert st["completion"] == {"minimum_correct": 3, "required_actions": 4}, st["stage_id"]
            elif st["template_id"] == "puzzle_drag_drop":
                assert len(st["content"]["pairs"]) >= 2, st["stage_id"]
                pieces = set()
                for p in st["content"]["pairs"]:
                    assert (p["target"]["filled"], p["target"]["total"]) in ALLOWED_PIES, \
                        "bad pie %s in %s" % (p["piece"], st["stage_id"])
                    assert 0 <= p["target"]["filled"] <= p["target"]["total"]
                    assert p["piece"] not in pieces
                    pieces.add(p["piece"])
                if "followup" in st["content"]:
                    keys.append(st["content"]["followup"]["text_key"])
                    fu = st["content"]["followup"]
                    assert len(set(fu["options"])) == len(fu["options"])
                    assert 0 <= fu["correct_index"] < len(fu["options"])
            elif st["template_id"] == "number_run":
                assert st["content"]["rule"] in ("even", "multiple_of_3", "multiple_of_5")
                assert len(st["content"]["items"]) >= 6
                rule = st["content"]["rule"]
                good = sum(1 for it in st["content"]["items"]
                           if (rule == "even" and it % 2 == 0)
                           or (rule == "multiple_of_3" and it % 3 == 0)
                           or (rule == "multiple_of_5" and it % 5 == 0))
                assert good >= st["content"]["need_correct"], st["stage_id"]
                keys.append(st["content"]["rule_key"])
                assert "fall_speed_base" in st["mechanic"]
            else:
                errors.append("unknown template %s" % st["template_id"])
            for k in keys:
                if k not in frag:
                    errors.append("missing locale key %s (stage %s)" % (k, st["stage_id"]))
                elif not frag[k].get("ar") or not frag[k].get("en"):
                    errors.append("empty locale %s" % k)
            blob = json.dumps(st, ensure_ascii=False)
            for ph in placeholders:
                if ph in blob:
                    errors.append("placeholder %s in %s" % (ph, st["stage_id"]))
    # every fragment key is referenced somewhere (no orphans)
    used = set()
    for path in files:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        for st in doc["stages"]:
            used.update(st["locale_keys"].values())
            if st["template_id"] == "quiz":
                for q in st["content"]["questions"]:
                    used.update([q["text_key"], q["hint_key"], q["explanation_key"]])
            elif st["template_id"] == "puzzle_drag_drop":
                if "followup" in st["content"]:
                    used.add(st["content"]["followup"]["text_key"])
            elif st["template_id"] == "number_run":
                used.add(st["content"]["rule_key"])
    # region NAME/DESC keys are referenced from kingdoms.json wiring, not
    # region files — count them as used too.
    for r in range(1, 11):
        used.add("REGION.GEOGRAPHY.R%d.NAME" % r)
        used.add("REGION.GEOGRAPHY.R%d.DESC" % r)
    orphans = sorted(set(frag) - used)
    if orphans:
        errors.append("orphan locale keys: %s" % orphans[:10])
    print("SELF-CHECK: %d region files, %d stages, %d unique stage ids, "
          "%d locale keys" % (len(files), n_stages, len(stage_ids), len(frag)))
    print("SELF-CHECK: %d errors" % len(errors))
    for e in errors[:20]:
        print("  ERROR: %s" % e)
    assert not errors, "self-check failed with %d errors" % len(errors)
    print("SELF-CHECK: PASS")


if __name__ == "__main__":
    main()
    self_check()

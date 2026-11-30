#!/usr/bin/env python3
"""Generate KNOWVERSE Science Kingdom Regions 2-10 (data + locales).

Authoritative content source for Science R2..R10. Run from the project root:
    python3 tools/gen_science_regions.py
Writes data/kingdoms/science/region02.json .. region10.json, merges the new
locale keys into data/l10n.json (existing keys untouched; aborts on a
collision with different text), and appends the 9 new region entries to the
science kingdom in data/kingdoms.json (compact single-line style preserved).

GDD GAP (documented): the GDD/TDD v1.0 defines the Science Kingdom learning
outcomes (scientific observation, physics, matter, energy, biology,
electricity, forces, experiments, scientific reasoning) and signature
environments (a safe discovery lab, energy valley, cell gardens, machine
observatory) and the story thread (stabilize the Research Station through
prediction, testing, explanation), but it does NOT define distinct themes
for Science regions 2-10. The mapping below is therefore the documented
local choice, following the doc's outcome list in order with rising
difficulty, the section 6.2 ten-stage pattern, and section 6.4 (every stage
varies >= 2 dimensions: objective, content set, interaction, narrative
context -- never just a number):

    R2  matter_lab        Matter: solids, liquids, gases; melting, freezing,
                          evaporation; water. Guardian of Matter.
    R3  cell_gardens      Living things: plants & animals, what living
                          things need, parts of a plant, habitats, simple
                          food chains. Guardian of Life.
    R4  forces_field      Forces & motion: push/pull, gravity, friction,
                          magnets, floating & sinking. Guardian of Forces.
    R5  energy_valley     Energy: light, sound, heat, the Sun as an energy
                          source, shadows, reflection. Guardian of Energy.
    R6  star_observatory  Earth & space: day & night, seasons, Moon phases,
                          planets, Sun and Earth. Guardian of Stars.
    R7  electricity_lab   Electricity: circuits, conductors & insulators,
                          static electricity, electrical safety.
                          Guardian of Sparks.
    R8  body_systems      Human body: bones, muscles, heart & blood,
                          breathing, digestion, brain & senses.
                          Guardian of the Body.
    R9  experiment_station Experiments & reasoning: fair tests, variables,
                          measuring, recording data, simple graphs,
                          conclusions. Guardian of Experiments.
    R10 machine_observatory Machines & the Research Station finale: simple
                          machines (lever, pulley, wheel), inventions,
                          mixed mastery review of the whole kingdom.
                          Master Scientist.

Every fact is checked for ages 7-14. Numbers that are approximations are
worded with "about" / "نحو": Earth's spin ~24 hours, Earth's orbit ~1 year,
about 1/2 of the Moon always lit by the Sun, about 1/2 of Earth in daylight
at any moment. Puzzle fractions are TRUE statements in the scenario written
in each puzzle stage's instruction (the same approach as Science R1's
fractions in nature): either a real "about" fact or a stated experiment
count (e.g. "3 of 4 seeds sprouted"). No fraction is used that is not true
in its scenario.

Puzzle pies use only the pies that exist: 1/2, 1/3, 1/4, 1/5, 1/6, 2/3,
2/4, 2/6, 3/4, 3/6, 4/6, 5/6, and 4/4 (a pie_4_4.png is being added by a
parallel art task -- the generator asserts the allowed set matches these).

Modeled on tools/gen_science_region1.py (same L() helper, stage builders,
merge logic) and tools/gen_math_regions.py (same multi-region REGIONS dict,
difficulty map, _place/_opts4 helpers, computed-answer asserts).
Quiz options are literal data strings, not locale keys (pre-existing slice
pattern, same as Math/Science R1).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "science"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    2: dict(id="matter_lab", name_en="Matter Lab",
            name_ar="مختبر المادة", age="7_9", base=2, fall=280,
            topic_en="matter: solids, liquids and gases",
            topic_ar="المادة: المواد الصلبة والسوائل والغازات",
            desc_en="Matter: solids, liquids and gases — 10 stages",
            desc_ar="المادة: المواد الصلبة والسوائل والغازات — 10 مراحل",
            guardian_en="Guardian of Matter", guardian_ar="حارس المادة",
            skill="matter_states"),
    3: dict(id="cell_gardens", name_en="Cell Gardens",
            name_ar="حدائق الخلايا", age="7_9", base=2, fall=290,
            topic_en="living things: plants and animals",
            topic_ar="الكائنات الحية: النباتات والحيوانات",
            desc_en="Living things: plants, animals and food chains — 10 stages",
            desc_ar="الكائنات الحية: النباتات والحيوانات والسلاسل الغذائية — 10 مراحل",
            guardian_en="Guardian of Life", guardian_ar="حارس الحياة",
            skill="living_things"),
    4: dict(id="forces_field", name_en="Forces Field",
            name_ar="حقل القوى", age="10_12", base=3, fall=300,
            topic_en="forces and motion",
            topic_ar="القوى والحركة",
            desc_en="Forces and motion: push, pull, gravity and friction — 10 stages",
            desc_ar="القوى والحركة: الدفع والسحب والجاذبية والاحتكاك — 10 مراحل",
            guardian_en="Guardian of Forces", guardian_ar="حارس القوى",
            skill="forces"),
    5: dict(id="energy_valley", name_en="Energy Valley",
            name_ar="وادي الطاقة", age="10_12", base=3, fall=310,
            topic_en="energy: light, sound and heat",
            topic_ar="الطاقة: الضوء والصوت والحرارة",
            desc_en="Energy: light, sound, heat and the Sun — 10 stages",
            desc_ar="الطاقة: الضوء والصوت والحرارة والشمس — 10 مراحل",
            guardian_en="Guardian of Energy", guardian_ar="حارس الطاقة",
            skill="energy"),
    6: dict(id="star_observatory", name_en="Star Observatory",
            name_ar="مرصد النجوم", age="10_12", base=3, fall=320,
            topic_en="Earth and space",
            topic_ar="الأرض والفضاء",
            desc_en="Earth and space: day and night, seasons and planets — 10 stages",
            desc_ar="الأرض والفضاء: الليل والنهار والفصول والكواكب — 10 مراحل",
            guardian_en="Guardian of Stars", guardian_ar="حارس النجوم",
            skill="earth_space"),
    7: dict(id="electricity_lab", name_en="Electricity Lab",
            name_ar="مختبر الكهرباء", age="10_12", base=4, fall=340,
            topic_en="electricity and circuits",
            topic_ar="الكهرباء والدوائر الكهربائية",
            desc_en="Electricity: circuits, conductors and safety — 10 stages",
            desc_ar="الكهرباء: الدوائر الكهربائية والموصلات والسلامة — 10 مراحل",
            guardian_en="Guardian of Sparks", guardian_ar="حارس الشرارات",
            skill="electricity"),
    8: dict(id="body_systems", name_en="Body Systems",
            name_ar="أنظمة الجسم", age="10_12", base=4, fall=350,
            topic_en="the human body",
            topic_ar="جسم الإنسان",
            desc_en="The human body: bones, heart, lungs and brain — 10 stages",
            desc_ar="جسم الإنسان: العظام والقلب والرئتان والدماغ — 10 مراحل",
            guardian_en="Guardian of the Body", guardian_ar="حارس الجسم",
            skill="human_body"),
    9: dict(id="experiment_station", name_en="Experiment Station",
            name_ar="محطة التجارب", age="13_14", base=4, fall=370,
            topic_en="experiments and scientific reasoning",
            topic_ar="التجارب والتفكير العلمي",
            desc_en="Experiments: fair tests, variables and conclusions — 10 stages",
            desc_ar="التجارب: الاختبارات العادلة والمتغيرات والاستنتاجات — 10 مراحل",
            guardian_en="Guardian of Experiments", guardian_ar="حارس التجارب",
            skill="experiment_design"),
    10: dict(id="machine_observatory", name_en="Machine Observatory",
             name_ar="مرصد الآلات", age="13_14", base=5, fall=400,
             topic_en="simple machines and the Research Station",
             topic_ar="الآلات البسيطة ومحطة الأبحاث",
             desc_en="Machines: levers, pulleys and the Research Station finale — 10 stages",
             desc_ar="الآلات: الروافع والبكرات ونهاية محطة الأبحاث — 10 مراحل",
             guardian_en="Master Scientist", guardian_ar="كبير العلماء",
             skill="scientific_reasoning"),
}

# Number-run rule per region (s04 rule, s08 rule): only even /
# multiple_of_3 / multiple_of_5, framed per region.
RUN_RULES = {
    2: ("even", "multiple_of_3"),
    3: ("multiple_of_5", "even"),
    4: ("multiple_of_3", "multiple_of_5"),
    5: ("even", "multiple_of_3"),
    6: ("multiple_of_5", "even"),
    7: ("multiple_of_3", "multiple_of_5"),
    8: ("even", "multiple_of_3"),
    9: ("multiple_of_5", "multiple_of_3"),
    10: ("even", "multiple_of_5"),
}

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 6), (5, 6), (4, 4)]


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


def _opts4(correct, d1, d2, d3, seed):
    """4 options: correct + 3 distractors (all distinct from correct)."""
    ds = []
    for d in (d1, d2, d3):
        s = str(d)
        if s != str(correct) and s not in ds:
            ds.append(s)
    assert len(ds) == 3, "need 3 distinct distractors for %s, got %s" % (correct, ds)
    return _place(ds, str(correct), seed)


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


def concept_q(text_en, text_ar, options, correct_index, skill,
              hint_en, hint_ar, exp_en, exp_ar):
    return QSpec(text_en, text_ar, options, correct_index, skill,
                 hint_en, hint_ar, exp_en, exp_ar)


def word_q(text_en, text_ar, answer, distractors, seed, skill,
           hint_en, hint_ar, exp_en, exp_ar):
    options, ci = _opts4(answer, distractors[0], distractors[1], distractors[2], seed)
    assert options[ci] == str(answer)
    return QSpec(text_en, text_ar, options, ci, skill,
                 hint_en, hint_ar, exp_en, exp_ar)


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "NOVA shows you {t} with a guided example. Tap the correct answer."),
    2: ("Spot fractions in {t}", "Look carefully and match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time."),
    4: ("Use {t} in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer {t} puzzles", "Two steps this time — match the fractions, then answer the follow-up question."),
    8: ("A fast {t} challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "نوفا تعرّفك على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("لاحظ الكسور في {t}", "انظر جيداً وطابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك."),
    4: ("استخدم {t} في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز {t} الأطول", "خطوتان هذه المرة — طابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع في {t}", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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


def _difficulty(r, seq):
    base = REGIONS[r]["base"]
    return min(5, base + {1: 0, 2: 0, 3: 0, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 1, 10: 2}[seq])


def _completion(n_questions):
    # Mirrors Science Region 1: 4Q -> 3, 5Q -> 4, 6Q -> 4.
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def _lk(r, seq, suffix):
    return "STAGE.SCIENCE.R%d.S%02d.%s" % (r, seq, suffix)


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
          "You defeated the %s! The Knowledge Book is closer to whole!" % meta["guardian_en"],
          "هزمت %s! كتاب المعرفة يقترب من الاكتمال!" % meta["guardian_ar"])
    return {"stage_id": "science_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    return {"stage_id": "science_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content, "completion": _completion(n),
            "reward_policy": "standard_stage", "content_version": 1}


def run_stage(r, seq, rule, items, need_correct, fall_speed, rule_en, rule_ar, skills):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    L(_lk(r, seq, "RULE"), rule_en, rule_ar)
    assert rule in ("even", "multiple_of_3", "multiple_of_5"), "unknown rule %s" % rule
    good = sum(1 for it in items
               if (rule == "even" and it % 2 == 0)
               or (rule == "multiple_of_3" and it % 3 == 0)
               or (rule == "multiple_of_5" and it % 5 == 0))
    assert len(items) >= 6 and good >= need_correct, \
        "run stage r%d s%d: only %d good items, need %d" % (r, seq, good, need_correct)
    return {"stage_id": "science_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "number_run", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "fall_speed_base": float(fall_speed)},
            "content": {"rule": rule, "rule_key": _lk(r, seq, "RULE"),
                        "items": items, "need_correct": need_correct},
            "completion": {"minimum_correct": need_correct,
                           "required_actions": need_correct + 1},
            "reward_policy": "standard_stage", "content_version": 1}


# ================================================================ REGION 2
def region2():
    r = 2
    s01 = quiz_stage(r, 1, [
        concept_q("Which of these is a solid?",
                  "أي مما يلي مادة صلبة؟",
                  ["A rock", "Water", "Air", "Steam"],
                  0, "matter_states",
                  "A solid keeps its shape when you pick it up.",
                  "المادة الصلبة تحافظ على شكلها عندما تمسكها.",
                  "A rock is a solid — it keeps its shape. Water is a liquid, air and steam are gases.",
                  "الصخرة مادة صلبة — تحافظ على شكلها. أما الماء فسائل، والهواء والبخار غازان."),
        concept_q("Which of these is a liquid?",
                  "أي مما يلي سائل؟",
                  ["Milk", "A stone", "Smoke", "Ice"],
                  0, "matter_states",
                  "A liquid can be poured.",
                  "السائل يمكن سكبه.",
                  "Milk is a liquid — you can pour it. A stone is a solid, smoke is a gas, ice is solid water.",
                  "الحليب سائل — يمكنك سكبه. أما الحجر فصلب، والدخان غاز، والثلج ماء صلب."),
        concept_q("Which of these is a gas?",
                  "أي مما يلي غاز؟",
                  ["Oxygen in the air", "Juice", "A spoon", "An ice cube"],
                  0, "matter_states",
                  "A gas spreads out to fill its container — you cannot see it or hold it.",
                  "الغاز ينتشر ليملأ وعاءه — لا يمكنك رؤيته أو الإمساك به.",
                  "Oxygen in the air is a gas. Juice is a liquid, a spoon and an ice cube are solids.",
                  "الأكسجين في الهواء غاز. أما العصير فسائل، والملعقة ومكعب الثلج فمادتان صلبتان."),
        concept_q("What happens to water when it freezes?",
                  "ماذا يحدث للماء عندما يتجمد؟",
                  ["It becomes ice", "It becomes steam", "It disappears", "It becomes a rock"],
                  0, "matter_states",
                  "Freezing turns liquid water into solid water.",
                  "التجمد يحوّل الماء السائل إلى ماء صلب.",
                  "When water freezes, it becomes ice — solid water.",
                  "عندما يتجمد الماء يتحول إلى ثلج — ماء صلب."),
    ], ["matter_states"])

    s02 = puzzle_stage(r, 2, [("3/4", 3, 4), ("1/2", 1, 2),
                              ("2/3", 2, 3), ("1/5", 1, 5)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "In the Matter Lab, 3 of 4 ice cubes melted. "
                           "1 of 2 glasses of water was poured away. "
                           "2 of 3 cups of juice were drunk. "
                           "1 of 5 bottles of water froze. "
                           "Match each fraction to the pie that shows it.",
                           "في مختبر المادة، ذاب 3 من 4 مكعبات ثلج. "
                           "وسُكب كوب واحد من كوبَي ماء. "
                           "وشُرب كوبان من 3 أكواب عصير. "
                           "وتجمدت زجاجة واحدة من 5 زجاجات ماء. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Ice is water in which state?",
                  "الثلج ماء في أي حالة؟",
                  ["Solid", "Liquid", "Gas", "Steam"],
                  0, "matter_states",
                  "Ice is hard and keeps its shape.",
                  "الثلج صلب ويحافظ على شكله.",
                  "Ice is solid water.",
                  "الثلج ماء صلب."),
        concept_q("Steam is water in which state?",
                  "البخار ماء في أي حالة؟",
                  ["Gas", "Solid", "Liquid", "Ice"],
                  0, "matter_states",
                  "Steam rises into the air and spreads out.",
                  "البخار يصعد في الهواء وينتشر.",
                  "Steam is water as a gas.",
                  "البخار ماء في حالة غازية."),
        concept_q("What do we call water changing into steam?",
                  "ماذا نسمي تحول الماء إلى بخار؟",
                  ["Evaporation", "Freezing", "Melting", "Condensing"],
                  0, "matter_states",
                  "The liquid turns into a gas and rises into the air.",
                  "السائل يتحول إلى غاز ويصعد في الهواء.",
                  "Water changing into steam is called evaporation.",
                  "تحول الماء إلى بخار يسمى التبخر."),
        concept_q("What happens when ice melts?",
                  "ماذا يحدث عندما يذوب الثلج؟",
                  ["It becomes liquid water", "It becomes steam",
                   "It disappears", "It becomes a rock"],
                  0, "matter_states",
                  "Melting turns a solid into a liquid.",
                  "الانصهار يحوّل المادة الصلبة إلى سائل.",
                  "When ice melts, it becomes liquid water.",
                  "عندما يذوب الثلج يتحول إلى ماء سائل."),
    ], ["matter_states"])

    s04 = run_stage(r, 4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6], 5, 280.0,
                    "Catch the even numbers — matter samples come in pairs!",
                    "اجمع الأعداد الزوجية — عينات المادة تأتي في أزواج!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which of these can you pour?",
                  "أي مما يلي يمكنك سكبه؟",
                  ["Water", "A rock", "A book", "A chair"],
                  0, "matter_states",
                  "Only liquids flow and can be poured.",
                  "السوائل فقط هي التي تنساب ويمكن سكبها.",
                  "Water is a liquid, so you can pour it. Rocks, books and chairs are solids.",
                  "الماء سائل، لذا يمكنك سكبه. أما الصخرة والكتاب والكرسي فمواد صلبة."),
        concept_q("What is melting?",
                  "ما الانصهار؟",
                  ["A solid turning into a liquid", "A liquid turning into a gas",
                   "A gas turning into a solid", "Water disappearing"],
                  0, "matter_states",
                  "Think of ice in the Sun.",
                  "فكّر في الثلج تحت الشمس.",
                  "Melting is a solid turning into a liquid — like ice becoming water.",
                  "الانصهار هو تحول المادة الصلبة إلى سائل — مثل تحول الثلج إلى ماء."),
        concept_q("Which state is air?",
                  "الهواء في أي حالة؟",
                  ["Gas", "Liquid", "Solid", "Ice"],
                  0, "matter_states",
                  "Air fills the whole room — you cannot pick it up.",
                  "الهواء يملأ الغرفة كلها — لا يمكنك الإمساك به.",
                  "Air is a gas.",
                  "الهواء غاز."),
        concept_q("What happens to water when it gets very cold?",
                  "ماذا يحدث للماء عندما يبرد جداً؟",
                  ["It freezes into ice", "It boils", "It evaporates", "It disappears"],
                  0, "matter_states",
                  "Very cold water becomes solid.",
                  "الماء البارد جداً يصبح صلباً.",
                  "Very cold water freezes into ice.",
                  "الماء البارد جداً يتجمد ويتحول إلى ثلج."),
        concept_q("How many states of matter did you learn in the Matter Lab?",
                  "كم حالة للمادة تعلمتها في مختبر المادة؟",
                  ["Three: solid, liquid and gas", "Two", "Four", "One"],
                  0, "matter_states",
                  "Count them: solid, liquid, gas.",
                  "عدّها: صلبة، سائلة، غازية.",
                  "Three states: solid, liquid and gas.",
                  "ثلاث حالات: صلبة وسائلة وغازية."),
    ], ["matter_states"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why does ice melt in your hand?",
                  "لماذا يذوب الثلج في يدك؟",
                  ["Your hand warms it", "Your hand is cold",
                   "The ice is afraid", "Your hand pushes it"],
                  0, "scientific_reasoning",
                  "What does your warm hand give the ice?",
                  "ماذا تعطي يدك الدافئة للثلج؟",
                  "Your hand warms the ice, so it melts into water.",
                  "يدك تدفئ الثلج، فيذوب ويتحول إلى ماء."),
        concept_q("Why does steam rise from hot tea?",
                  "لماذا يصعد البخار من الشاي الساخن؟",
                  ["Hot water turns into gas and rises",
                   "The tea is angry", "The cup pushes it", "The air is cold"],
                  0, "scientific_reasoning",
                  "Hot water changes into a gas.",
                  "الماء الساخن يتحول إلى غاز.",
                  "Hot water evaporates into steam, a gas, and the gas rises.",
                  "الماء الساخن يتبخر إلى بخار، وهو غاز، فيصعد إلى الأعلى."),
        concept_q("Why can you pour juice but not a rock?",
                  "لماذا يمكنك سكب العصير ولا يمكنك سكب الصخرة؟",
                  ["Juice is a liquid and liquids flow", "Juice is lighter",
                   "Rocks are magic", "Juice is a gas"],
                  0, "scientific_reasoning",
                  "Liquids flow; solids keep their shape.",
                  "السوائل تنساب؛ أما المواد الصلبة فتحافظ على شكلها.",
                  "Juice is a liquid, and liquids flow. A rock is a solid and keeps its shape.",
                  "العصير سائل، والسوائل تنساب. أما الصخرة فمادة صلبة تحافظ على شكلها."),
        concept_q("Why does water disappear from a puddle on a sunny day?",
                  "لماذا يختفي الماء من بركة صغيرة في يوم مشمس؟",
                  ["It evaporates into the air", "It sinks into the sky",
                   "The Sun drinks it", "It turns into ice"],
                  0, "scientific_reasoning",
                  "The Sun's heat turns the water into a gas.",
                  "حرارة الشمس تحوّل الماء إلى غاز.",
                  "The Sun's heat evaporates the puddle water into the air.",
                  "حرارة الشمس تُبخّر ماء البركة فيتحول إلى بخار في الهواء."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many quarters of the ice cubes melted?",
                                 "كم ربعاً من مكعبات الثلج ذاب؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "In the experiment, 3 of 4 ice cubes melted. "
                           "Match the quarter fractions, then answer: how many quarters is that?",
                           "في التجربة، ذاب 3 من 4 مكعبات ثلج. "
                           "طابق كسور الأرباع، ثم أجب: كم ربعاً هذا؟"))

    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 320.0,
                    "Catch the multiples of 3 — three states of matter, faster!",
                    "اجمع مضاعفات العدد 3 — ثلاث حالات للمادة، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which of these is a solid?",
                  "أي مما يلي مادة صلبة؟",
                  ["Water", "A rock", "Air", "Steam"],
                  1, "matter_states",
                  "A solid keeps its shape when you pick it up.",
                  "المادة الصلبة تحافظ على شكلها عندما تمسكها.",
                  "A rock is a solid — it keeps its shape. Water is a liquid, air and steam are gases.",
                  "الصخرة مادة صلبة — تحافظ على شكلها. أما الماء فسائل، والهواء والبخار غازان."),
        concept_q("Steam is water in which state?",
                  "البخار ماء في أي حالة؟",
                  ["Solid", "Liquid", "Gas", "Ice"],
                  2, "matter_states",
                  "Steam rises into the air and spreads out.",
                  "البخار يصعد في الهواء وينتشر.",
                  "Steam is water as a gas.",
                  "البخار ماء في حالة غازية."),
        concept_q("What do we call water changing into steam?",
                  "ماذا نسمي تحول الماء إلى بخار؟",
                  ["Freezing", "Melting", "Evaporation", "Condensing"],
                  2, "matter_states",
                  "The liquid turns into a gas and rises into the air.",
                  "السائل يتحول إلى غاز ويصعد في الهواء.",
                  "Water changing into steam is called evaporation.",
                  "تحول الماء إلى بخار يسمى التبخر."),
        concept_q("What happens when ice melts?",
                  "ماذا يحدث عندما يذوب الثلج؟",
                  ["It becomes steam", "It becomes liquid water",
                   "It disappears", "It becomes a rock"],
                  1, "matter_states",
                  "Melting turns a solid into a liquid.",
                  "الانصهار يحوّل المادة الصلبة إلى سائل.",
                  "When ice melts, it becomes liquid water.",
                  "عندما يذوب الثلج يتحول إلى ماء سائل."),
        concept_q("Which of these can you pour?",
                  "أي مما يلي يمكنك سكبه؟",
                  ["A rock", "A book", "Water", "A chair"],
                  2, "matter_states",
                  "Only liquids flow and can be poured.",
                  "السوائل فقط هي التي تنساب ويمكن سكبها.",
                  "Water is a liquid, so you can pour it. Rocks, books and chairs are solids.",
                  "الماء سائل، لذا يمكنك سكبه. أما الصخرة والكتاب والكرسي فمواد صلبة."),
        concept_q("Why does ice melt in your hand?",
                  "لماذا يذوب الثلج في يدك؟",
                  ["Your hand is cold", "Your hand warms it",
                   "The ice is afraid", "Your hand pushes it"],
                  1, "scientific_reasoning",
                  "What does your warm hand give the ice?",
                  "ماذا تعطي يدك الدافئة للثلج؟",
                  "Your hand warms the ice, so it melts into water.",
                  "يدك تدفئ الثلج، فيذوب ويتحول إلى ماء."),
    ], ["matter_states", "scientific_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which state of matter has a fixed shape?",
                  "أي حالة من حالات المادة لها شكل ثابت؟",
                  ["Solid", "Liquid", "Gas", "Steam"],
                  0, "matter_states",
                  "Think of a rock — its shape never changes on its own.",
                  "فكّر في الصخرة — شكلها لا يتغير من تلقاء نفسه.",
                  "A solid has a fixed shape. Liquids take the shape of their container, and gases spread out.",
                  "المادة الصلبة لها شكل ثابت. أما السوائل فتأخذ شكل وعائها، والغازات تنتشر."),
        concept_q("What is water vapour?",
                  "ما بخار الماء؟",
                  ["Water as a gas", "Water as ice", "Water as a liquid", "Frozen water"],
                  0, "matter_states",
                  "Water vapour is invisible — it is in the air around you.",
                  "بخار الماء غير مرئي — إنه في الهواء من حولك.",
                  "Water vapour is water as a gas.",
                  "بخار الماء هو الماء في حالة غازية."),
        concept_q("What happens when water boils?",
                  "ماذا يحدث عندما يغلي الماء؟",
                  ["It turns into steam", "It freezes", "It disappears forever", "It turns into ice"],
                  0, "matter_states",
                  "Boiling water makes lots of bubbles of gas.",
                  "الماء المغلي يصنع فقاعات كثيرة من الغاز.",
                  "When water boils, it turns into steam.",
                  "عندما يغلي الماء يتحول إلى بخار."),
        concept_q("Which of these is a liquid?",
                  "أي مما يلي سائل؟",
                  ["Honey", "A stone", "Smoke", "A balloon"],
                  0, "matter_states",
                  "It flows slowly and can be poured.",
                  "إنه ينساب ببطء ويمكن سكبه.",
                  "Honey is a liquid — it flows and can be poured.",
                  "العسل سائل — ينساب ويمكن سكبه."),
        concept_q("What do we call a gas turning back into a liquid?",
                  "ماذا نسمي تحول الغاز مرة أخرى إلى سائل؟",
                  ["Condensation", "Melting", "Freezing", "Evaporation"],
                  0, "matter_states",
                  "Think of tiny drops of water on a cold glass.",
                  "فكّر في قطرات الماء الصغيرة على كوب بارد.",
                  "A gas turning back into a liquid is called condensation.",
                  "تحول الغاز مرة أخرى إلى سائل يسمى التكاثف."),
        concept_q("Ice, water and steam are all the same thing in different states. What is it?",
                  "الثلج والماء والبخار كلها الشيء نفسه في حالات مختلفة. ما هو؟",
                  ["Water", "Air", "Milk", "Sand"],
                  0, "matter_states",
                  "Ice melts into it, and it boils into steam.",
                  "الثلج يذوب فيه، وهو يغلي ليتحول إلى بخار.",
                  "Ice, water and steam are all water — solid, liquid and gas.",
                  "الثلج والماء والبخار كلها ماء — صلب وسائل وغاز."),
    ], ["matter_states"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    s01 = quiz_stage(r, 1, [
        concept_q("What do plants need to grow?",
                  "ماذا تحتاج النباتات لتنمو؟",
                  ["Sunlight, water and air", "Toys", "A dark room", "Cold ice"],
                  0, "living_things",
                  "Plants make their own food from light, water and air.",
                  "النباتات تصنع غذاءها بنفسها من الضوء والماء والهواء.",
                  "Plants need sunlight, water and air to grow and make their food.",
                  "تحتاج النباتات إلى ضوء الشمس والماء والهواء لتنمو وتصنع غذاءها."),
        concept_q("Which part of a plant takes in water from the soil?",
                  "أي جزء من النبات يمتص الماء من التربة؟",
                  ["Roots", "Leaves", "Flowers", "Fruit"],
                  0, "living_things",
                  "It grows down into the soil.",
                  "إنه ينمو إلى الأسفل داخل التربة.",
                  "Roots take in water from the soil.",
                  "الجذور تمتص الماء من التربة."),
        concept_q("Which of these is living?",
                  "أي مما يلي كائن حي؟",
                  ["A dog", "A rock", "A chair", "A toy"],
                  0, "living_things",
                  "Living things grow and need food and water.",
                  "الكائنات الحية تنمو وتحتاج إلى غذاء وماء.",
                  "A dog is living — it grows, eats and drinks. Rocks, chairs and toys do not.",
                  "الكلب كائن حي — ينمو ويأكل ويشرب. أما الصخرة والكرسي واللعبة فلا."),
        concept_q("What do plants make with sunlight?",
                  "ماذا تصنع النباتات بضوء الشمس؟",
                  ["Their food", "Toys", "Water", "Rocks"],
                  0, "living_things",
                  "Sunlight helps plants make the food they need to grow.",
                  "ضوء الشمس يساعد النباتات على صنع الغذاء الذي تحتاجه لتنمو.",
                  "Plants use sunlight to make their food.",
                  "تستخدم النباتات ضوء الشمس لصنع غذائها."),
    ], ["living_things"])

    s02 = puzzle_stage(r, 2, [("3/4", 3, 4), ("1/2", 1, 2),
                              ("2/3", 2, 3), ("1/6", 1, 6)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "In the garden, 3 of 4 seeds sprouted. "
                           "1 of 2 flowers opened. "
                           "2 of 3 leaves were green. "
                           "1 of 6 plants had fruit. "
                           "Match each fraction to the pie that shows it.",
                           "في الحديقة، نبتت 3 من 4 بذور. "
                           "وتفتحت زهرة واحدة من زهرتين. "
                           "وكانت ورقتان من 3 أوراق خضراوين. "
                           "وكان لنبتة واحدة من 6 نباتات ثمار. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Which part of a plant catches sunlight?",
                  "أي جزء من النبات يلتقط ضوء الشمس؟",
                  ["Leaves", "Roots", "Stem", "Seeds"],
                  0, "living_things",
                  "The flat green parts face the Sun.",
                  "الأجزاء الخضراء المسطحة تواجه الشمس.",
                  "Leaves catch sunlight so the plant can make its food.",
                  "الأوراق تلتقط ضوء الشمس ليصنع النبات غذاءه."),
        concept_q("What holds a plant up?",
                  "ما الذي يُبقي النبات منتصباً؟",
                  ["Stem", "Flower", "Leaf", "Root"],
                  0, "living_things",
                  "It stands tall like a pole.",
                  "إنه يقف شامخاً مثل العمود.",
                  "The stem holds the plant up.",
                  "الساق تُبقي النبات منتصباً."),
        concept_q("What do animals need to live?",
                  "ماذا تحتاج الحيوانات لتعيش؟",
                  ["Food, water and air", "Toys and books", "A house only", "A television"],
                  0, "living_things",
                  "Like you, animals need to eat, drink and breathe.",
                  "مثلُك، تحتاج الحيوانات إلى الأكل والشرب والتنفس.",
                  "Animals need food, water and air to live.",
                  "تحتاج الحيوانات إلى الغذاء والماء والهواء لتعيش."),
        concept_q("Where does a plant get water?",
                  "من أين يحصل النبات على الماء؟",
                  ["From the soil through its roots", "From its flowers",
                   "From the sky only", "From its leaves"],
                  0, "living_things",
                  "The roots drink from the soil.",
                  "الجذور تشرب من التربة.",
                  "A plant gets water from the soil through its roots.",
                  "يحصل النبات على الماء من التربة عن طريق جذوره."),
    ], ["living_things"])

    s04 = run_stage(r, 4, "multiple_of_5", [5, 7, 10, 3, 15, 8, 20, 11, 25, 6, 30, 9],
                    5, 290.0,
                    "Catch the multiples of 5 — five senses, five petals, count by 5s!",
                    "اجمع مضاعفات العدد 5 — خمس حواس وخمس بتلات، عدّ بالخمسات!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which part of a plant makes seeds?",
                  "أي جزء من النبات يصنع البذور؟",
                  ["Flower", "Root", "Stem", "Leaf"],
                  0, "living_things",
                  "The colourful part that bees visit.",
                  "الجزء الملون الذي يزوره النحل.",
                  "The flower makes seeds.",
                  "الزهرة تصنع البذور."),
        concept_q("Which animal lives in water?",
                  "أي حيوان يعيش في الماء؟",
                  ["A fish", "A dog", "A bird", "A cat"],
                  0, "living_things",
                  "It breathes in water and swims with fins.",
                  "إنه يتنفس في الماء ويسبح بزعانفه.",
                  "A fish lives in water.",
                  "السمكة تعيش في الماء."),
        concept_q("What do living things do that non-living things do not?",
                  "ماذا تفعل الكائنات الحية ولا تفعله الأشياء غير الحية؟",
                  ["Grow", "Stay still", "Shine", "Float"],
                  0, "living_things",
                  "A plant gets taller; a rock never does.",
                  "النبات يزداد طولاً؛ أما الصخرة فلا.",
                  "Living things grow — non-living things do not.",
                  "الكائنات الحية تنمو — أما الأشياء غير الحية فلا."),
        concept_q("What does a plant need from the Sun?",
                  "ماذا يحتاج النبات من الشمس؟",
                  ["Light to make food", "Heat to sleep", "Wind to fly", "Rain to drink"],
                  0, "living_things",
                  "Sunlight is the plant's kitchen.",
                  "ضوء الشمس هو مطبخ النبات.",
                  "A plant needs sunlight to make its food.",
                  "يحتاج النبات إلى ضوء الشمس لصنع غذائه."),
        concept_q("Which is a habitat?",
                  "أي مما يلي موطن (بيئة معيشة)؟",
                  ["A pond where frogs live", "A toy box", "A classroom", "A car"],
                  0, "living_things",
                  "A habitat is the place where a living thing lives.",
                  "الموطن هو المكان الذي يعيش فيه الكائن الحي.",
                  "A pond where frogs live is a habitat.",
                  "البركة التي تعيش فيها الضفادع موطن."),
    ], ["living_things"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do plants need leaves?",
                  "لماذا تحتاج النباتات إلى الأوراق؟",
                  ["Leaves catch sunlight to make food", "Leaves are pretty",
                   "Leaves hold the plant", "Leaves drink water"],
                  0, "scientific_reasoning",
                  "Leaves are the plant's sunlight catchers.",
                  "الأوراق هي ملتقطات ضوء الشمس للنبات.",
                  "Leaves catch sunlight so the plant can make its food.",
                  "الأوراق تلتقط ضوء الشمس ليصنع النبات غذاءه."),
        concept_q("Why do animals need food?",
                  "لماذا تحتاج الحيوانات إلى الغذاء؟",
                  ["Food gives them energy to live and grow", "Food makes them sleep",
                   "Food makes them blue", "Food is a toy"],
                  0, "scientific_reasoning",
                  "Food is fuel for the body.",
                  "الغذاء وقود للجسم.",
                  "Food gives animals energy to live, move and grow.",
                  "الغذاء يعطي الحيوانات طاقة لتعيش وتتحرك وتنمو."),
        concept_q("Why do roots grow down into the soil?",
                  "لماذا تنمو الجذور إلى الأسفل داخل التربة؟",
                  ["To take in water", "To find toys", "To hide from the Sun", "To make flowers"],
                  0, "scientific_reasoning",
                  "Water is in the soil, not in the sky.",
                  "الماء في التربة، وليس في السماء.",
                  "Roots grow down into the soil to take in water.",
                  "تنمو الجذور إلى الأسفل داخل التربة لتمتص الماء."),
        concept_q("Why does a seed need water to sprout?",
                  "لماذا تحتاج البذرة إلى الماء لتنبت؟",
                  ["Water wakes the seed up to grow", "Water paints the seed",
                   "Water makes it heavy", "Water hides it"],
                  0, "scientific_reasoning",
                  "A dry seed sleeps; water wakes it up.",
                  "البذرة الجافة نائمة؛ والماء يوقظها.",
                  "Water wakes the seed up so it can start to grow.",
                  "الماء يوقظ البذرة لتبدأ في النمو."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("3/6", 3, 6)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the seeds sprouted?",
                                 "كم سدساً من البذور نبت؟",
                                 ["2", "3", "4", "6"], 1),
                       instruction_override=(
                           "In the garden, 3 of 6 seeds sprouted. "
                           "Match the sixths, then answer: how many sixths is that?",
                           "في الحديقة، نبتت 3 من 6 بذور. "
                           "طابق الأسداس، ثم أجب: كم سدساً هذا؟"))

    s08 = run_stage(r, 8, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 22, 11],
                    6, 330.0,
                    "Catch the even numbers — pairs of leaves, pairs of wings, faster!",
                    "اجمع الأعداد الزوجية — أزواج من الأوراق وأزواج من الأجنحة، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What do plants need to grow?",
                  "ماذا تحتاج النباتات لتنمو؟",
                  ["Toys", "Sunlight, water and air", "A dark room", "Cold ice"],
                  1, "living_things",
                  "Plants make their own food from light, water and air.",
                  "النباتات تصنع غذاءها بنفسها من الضوء والماء والهواء.",
                  "Plants need sunlight, water and air to grow and make their food.",
                  "تحتاج النباتات إلى ضوء الشمس والماء والهواء لتنمو وتصنع غذاءها."),
        concept_q("Which part of a plant takes in water from the soil?",
                  "أي جزء من النبات يمتص الماء من التربة؟",
                  ["Leaves", "Flowers", "Roots", "Fruit"],
                  2, "living_things",
                  "It grows down into the soil.",
                  "إنه ينمو إلى الأسفل داخل التربة.",
                  "Roots take in water from the soil.",
                  "الجذور تمتص الماء من التربة."),
        concept_q("Which part of a plant catches sunlight?",
                  "أي جزء من النبات يلتقط ضوء الشمس؟",
                  ["Roots", "Stem", "Leaves", "Seeds"],
                  2, "living_things",
                  "The flat green parts face the Sun.",
                  "الأجزاء الخضراء المسطحة تواجه الشمس.",
                  "Leaves catch sunlight so the plant can make its food.",
                  "الأوراق تلتقط ضوء الشمس ليصنع النبات غذاءه."),
        concept_q("Which part of a plant makes seeds?",
                  "أي جزء من النبات يصنع البذور؟",
                  ["Root", "Stem", "Flower", "Leaf"],
                  2, "living_things",
                  "The colourful part that bees visit.",
                  "الجزء الملون الذي يزوره النحل.",
                  "The flower makes seeds.",
                  "الزهرة تصنع البذور."),
        concept_q("Which animal lives in water?",
                  "أي حيوان يعيش في الماء؟",
                  ["A dog", "A bird", "A fish", "A cat"],
                  2, "living_things",
                  "It breathes in water and swims with fins.",
                  "إنه يتنفس في الماء ويسبح بزعانفه.",
                  "A fish lives in water.",
                  "السمكة تعيش في الماء."),
        concept_q("Why do plants need leaves?",
                  "لماذا تحتاج النباتات إلى الأوراق؟",
                  ["Leaves are pretty", "Leaves catch sunlight to make food",
                   "Leaves hold the plant", "Leaves drink water"],
                  1, "scientific_reasoning",
                  "Leaves are the plant's sunlight catchers.",
                  "الأوراق هي ملتقطات ضوء الشمس للنبات.",
                  "Leaves catch sunlight so the plant can make its food.",
                  "الأوراق تلتقط ضوء الشمس ليصنع النبات غذاءه."),
    ], ["living_things", "scientific_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which food chain is in the right order?",
                  "أي سلسلة غذائية مرتبة ترتيباً صحيحاً؟",
                  ["Grass → rabbit → fox", "Fox → rabbit → grass",
                   "Rabbit → grass → fox", "Grass → fox → rabbit"],
                  0, "living_things",
                  "The plant is eaten first, then the plant-eater is eaten.",
                  "النبات يُؤكل أولاً، ثم يُؤكل آكل النبات.",
                  "Grass is eaten by the rabbit, and the rabbit is eaten by the fox.",
                  "العشب يأكله الأرنب، والأرنب يأكله الثعلب."),
        concept_q("What is a food chain?",
                  "ما السلسلة الغذائية؟",
                  ["Who eats whom in nature", "A chain made of food",
                   "A recipe", "A kind of plant"],
                  0, "living_things",
                  "It shows how living things feed on each other.",
                  "إنها توضح كيف تتغذى الكائنات الحية على بعضها.",
                  "A food chain shows who eats whom in nature.",
                  "السلسلة الغذائية توضح مَن يأكل مَن في الطبيعة."),
        concept_q("Which animal eats plants?",
                  "أي حيوان يأكل النباتات؟",
                  ["A rabbit", "A lion", "A fox", "An eagle"],
                  0, "living_things",
                  "Rabbits munch grass and leaves.",
                  "الأرانب تقضم العشب والأوراق.",
                  "A rabbit eats plants.",
                  "الأرنب يأكل النباتات."),
        concept_q("What do bees do for flowers?",
                  "ماذا يفعل النحل للزهور؟",
                  ["They carry pollen so seeds can grow", "They eat the flowers",
                   "They paint the flowers", "They hide the flowers"],
                  0, "living_things",
                  "Bees carry tiny yellow dust from flower to flower.",
                  "النحل يحمل غباراً أصفر صغيراً من زهرة إلى زهرة.",
                  "Bees carry pollen from flower to flower, so seeds can grow.",
                  "النحل ينقل حبوب اللقاح من زهرة إلى زهرة، فتنمو البذور."),
        concept_q("What do living things need that non-living things do not?",
                  "ماذا تحتاج الكائنات الحية ولا تحتاجه الأشياء غير الحية؟",
                  ["Food, water and air", "A shape", "A colour", "A place"],
                  0, "living_things",
                  "A rock needs nothing to stay a rock.",
                  "الصخرة لا تحتاج إلى شيء لتبقى صخرة.",
                  "Living things need food, water and air to live and grow.",
                  "تحتاج الكائنات الحية إلى الغذاء والماء والهواء لتعيش وتنمو."),
        concept_q("Which part of a plant grows underground?",
                  "أي جزء من النبات ينمو تحت الأرض؟",
                  ["Roots", "Leaves", "Flowers", "Fruit"],
                  0, "living_things",
                  "It takes in water from the soil.",
                  "إنه يمتص الماء من التربة.",
                  "Roots grow underground.",
                  "الجذور تنمو تحت الأرض."),
    ], ["living_things"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    s01 = quiz_stage(r, 1, [
        concept_q("What is a force?",
                  "ما القوة؟",
                  ["A push or a pull", "A kind of energy", "A type of magnet", "A sound"],
                  0, "forces",
                  "You use one every time you push a door or pull a drawer.",
                  "تستخدم واحدة كلما دفعت باباً أو سحبت درجاً.",
                  "A force is a push or a pull.",
                  "القوة دفع أو سحب."),
        concept_q("What force pulls things down to Earth?",
                  "ما القوة التي تسحب الأشياء إلى الأسفل نحو الأرض؟",
                  ["Gravity", "Magnetism", "Friction", "Light"],
                  0, "forces",
                  "It is why dropped things fall down, not up.",
                  "ولهذا تسقط الأشياء المتساقطة إلى الأسفل، وليس إلى الأعلى.",
                  "Gravity pulls things down to Earth.",
                  "الجاذبية تسحب الأشياء إلى الأسفل نحو الأرض."),
        concept_q("Which of these is a push?",
                  "أي مما يلي دفع؟",
                  ["Pushing a swing", "Holding a book still", "Watching TV", "Sleeping"],
                  0, "forces",
                  "A push moves something away from you.",
                  "الدفع يحرّك الشيء بعيداً عنك.",
                  "Pushing a swing is a push — it moves the swing away from you.",
                  "دفع الأرجوحة دفع — يحرّك الأرجوحة بعيداً عنك."),
        concept_q("What does friction do?",
                  "ماذا يفعل الاحتكاك؟",
                  ["It slows things down", "It makes things faster",
                   "It lifts things up", "It makes things invisible"],
                  0, "forces",
                  "Rub your hands together — you feel it working.",
                  "افرك يديك معاً — ستشعر به يعمل.",
                  "Friction slows things down.",
                  "الاحتكاك يُبطئ الأشياء."),
    ], ["forces"])

    s02 = puzzle_stage(r, 2, [("1/2", 1, 2), ("3/4", 3, 4),
                              ("2/6", 2, 6), ("1/5", 1, 5)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "In the Forces Field, 1 of 2 ramps was steep. "
                           "3 of 4 toy cars stopped on the rough ground. "
                           "2 of 6 magnets stuck to the fridge. "
                           "1 of 5 balls was made of iron. "
                           "Match each fraction to the pie that shows it.",
                           "في حقل القوى، كان منحدر واحد من منحدرين شديد الانحدار. "
                           "وتوقفت 3 من 4 سيارات لعب على الأرض الخشنة. "
                           "والتصق مغناطيسان من 6 مغناطيسات بالثلاجة. "
                           "وكانت كرة واحدة من 5 كرات مصنوعة من الحديد. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Which force pulls a ball back to the ground after you throw it up?",
                  "أي قوة تسحب الكرة إلى الأرض بعد أن ترميها إلى الأعلى؟",
                  ["Gravity", "Friction", "Magnetism", "Sound"],
                  0, "forces",
                  "The same force that pulls dropped things down.",
                  "إنها القوة نفسها التي تسحب الأشياء المتساقطة إلى الأسفل.",
                  "Gravity pulls the ball back down to the ground.",
                  "الجاذبية تسحب الكرة إلى الأسفل نحو الأرض."),
        concept_q("What slows a bicycle down when you press the brakes?",
                  "ماذا يُبطئ الدراجة عندما تضغط على الفرامل؟",
                  ["Friction", "Gravity", "Magnetism", "Light"],
                  0, "forces",
                  "The brake pads rub against the wheels.",
                  "وسادات الفرامل تحتك بالعجلات.",
                  "Friction between the brakes and the wheels slows the bicycle down.",
                  "الاحتكاك بين الفرامل والعجلات يُبطئ الدراجة."),
        concept_q("Which of these is a pull?",
                  "أي مما يلي سحب؟",
                  ["Pulling a door open", "Pushing a box", "Kicking a ball", "Throwing a stone"],
                  0, "forces",
                  "A pull moves something towards you.",
                  "السحب يحرّك الشيء نحوك.",
                  "Pulling a door open is a pull — it moves the door towards you.",
                  "سحب الباب لفتحه سحب — يحرّك الباب نحوك."),
        concept_q("What do magnets attract?",
                  "ماذا تجذب المغناطيسات؟",
                  ["Iron and steel", "Wood", "Plastic", "Glass"],
                  0, "forces",
                  "Think of what sticks to a fridge magnet.",
                  "فكّر فيما يلتصق بمغناطيس الثلاجة.",
                  "Magnets attract iron and steel.",
                  "المغناطيسات تجذب الحديد والفولاذ."),
    ], ["forces"])

    s04 = run_stage(r, 4, "multiple_of_3", [3, 4, 6, 7, 9, 5, 12, 8, 15, 11, 18, 2],
                    5, 300.0,
                    "Catch the multiples of 3 — forces come in threes: push, pull and gravity!",
                    "اجمع مضاعفات العدد 3 — القوى تأتي في ثلاثات: دفع وسحب وجاذبية!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Why does a ball roll further on smooth ice than on rough grass?",
                  "لماذا تتدحرج الكرة أبعد على الجليد الأملس منها على العشب الخشن؟",
                  ["Less friction on ice", "More gravity on ice",
                   "Ice is warmer", "Grass is magic"],
                  0, "forces",
                  "Rough surfaces grip more than smooth ones.",
                  "الأسطح الخشنة تمسك أكثر من الأسطح الملساء.",
                  "There is less friction on smooth ice, so the ball keeps rolling.",
                  "الاحتكاك أقل على الجليد الأملس، فتستمر الكرة في التدحرج."),
        concept_q("Which magnet pole repels the north pole of another magnet?",
                  "أي قطب مغناطيسي يتنافر مع القطب الشمالي لمغناطيس آخر؟",
                  ["North", "South", "East", "West"],
                  0, "forces",
                  "Like poles push each other away.",
                  "الأقطاب المتشابهة تتنافر.",
                  "A north pole repels another north pole.",
                  "القطب الشمالي يتنافر مع قطب شمالي آخر."),
        concept_q("What happens when you drop a stone and a feather together on the Moon?",
                  "ماذا يحدث عندما تُسقط حجراً وريشة معاً على سطح القمر؟",
                  ["They land together", "The stone lands first",
                   "The feather lands first", "They float away"],
                  0, "forces",
                  "On the Moon there is no air to slow the feather down.",
                  "على القمر لا يوجد هواء يُبطئ الريشة.",
                  "On the Moon there is no air, so nothing slows the feather — both land together.",
                  "على القمر لا يوجد هواء، فلا شيء يُبطئ الريشة — فيهبطان معاً."),
        concept_q("What force makes a boat float?",
                  "ما القوة التي تجعل القارب يطفو؟",
                  ["The water pushes the boat up", "Gravity pushes it up",
                   "Friction pushes it up", "Magnetism pushes it up"],
                  0, "forces",
                  "The water pushes up while gravity pulls down.",
                  "الماء يدفع إلى الأعلى بينما الجاذبية تسحب إلى الأسفل.",
                  "The water pushes the boat up — that push is stronger than gravity pulling it down.",
                  "الماء يدفع القارب إلى الأعلى — وهذا الدفع أقوى من سحب الجاذبية إلى الأسفل."),
        concept_q("What is weight?",
                  "ما الوزن؟",
                  ["The pull of gravity on an object", "How big an object is",
                   "How fast an object falls", "The colour of an object"],
                  0, "forces",
                  "Your weight is how hard gravity pulls you down.",
                  "وزنك هو مقدار سحب الجاذبية لك إلى الأسفل.",
                  "Weight is the pull of gravity on an object.",
                  "الوزن هو سحب الجاذبية للجسم."),
    ], ["forces"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do cars need brakes?",
                  "لماذا تحتاج السيارات إلى فرامل؟",
                  ["Friction in the brakes slows the wheels", "Brakes make the car faster",
                   "Brakes push the car up", "Brakes are pretty"],
                  0, "scientific_reasoning",
                  "Brakes rub against the wheels to slow them.",
                  "الفرامل تحتك بالعجلات لتُبطئها.",
                  "Friction in the brakes slows the wheels down.",
                  "الاحتكاك في الفرامل يُبطئ العجلات."),
        concept_q("Why does a magnet stick to a fridge?",
                  "لماذا يلتصق المغناطيس بالثلاجة؟",
                  ["The fridge door is made of steel", "The fridge is cold",
                   "The magnet is heavy", "The fridge is magic"],
                  0, "scientific_reasoning",
                  "Magnets stick to iron and steel.",
                  "المغناطيسات تلتصق بالحديد والفولاذ.",
                  "The fridge door is made of steel, and magnets attract steel.",
                  "باب الثلاجة مصنوع من الفولاذ، والمغناطيسات تجذب الفولاذ."),
        concept_q("Why does a ball slow down when it rolls on grass?",
                  "لماذا تُبطئ الكرة عندما تتدحرج على العشب؟",
                  ["Friction with the grass", "Gravity pushes it up",
                   "The grass is green", "The air is cold"],
                  0, "scientific_reasoning",
                  "The grass grips the ball as it rolls.",
                  "العشب يمسك بالكرة أثناء تدحرجها.",
                  "Friction between the ball and the grass slows it down.",
                  "الاحتكاك بين الكرة والعشب يُبطئها."),
        concept_q("Why does the Moon stay near Earth?",
                  "لماذا يبقى القمر قريباً من الأرض؟",
                  ["Earth's gravity holds it", "The Moon is tied",
                   "The Sun pushes it", "The Moon is heavy"],
                  0, "scientific_reasoning",
                  "Earth's gravity pulls the Moon and keeps it in orbit.",
                  "جاذبية الأرض تسحب القمر وتُبقيه في مداره.",
                  "Earth's gravity holds the Moon in orbit around Earth.",
                  "جاذبية الأرض تُبقي القمر في مداره حول الأرض."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("1/4", 1, 4), ("2/4", 2, 4), ("4/4", 4, 4)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many quarters of the toy cars stopped?",
                                 "كم ربعاً من سيارات اللعب توقف؟",
                                 ["2", "3", "4", "1"], 2),
                       instruction_override=(
                           "In the test, 4 of 4 toy cars stopped on the rough ground. "
                           "Match the quarter fractions, then answer: how many quarters is that?",
                           "في الاختبار، توقفت 4 من 4 سيارات لعب على الأرض الخشنة. "
                           "طابق كسور الأرباع، ثم أجب: كم ربعاً هذا؟"))

    s08 = run_stage(r, 8, "multiple_of_5", [5, 3, 10, 7, 15, 4, 20, 9, 25, 6, 30, 8],
                    6, 340.0,
                    "Catch the multiples of 5 — five forces at work, faster!",
                    "اجمع مضاعفات العدد 5 — خمس قوى تعمل، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What is a force?",
                  "ما القوة؟",
                  ["A kind of energy", "A push or a pull", "A type of magnet", "A sound"],
                  1, "forces",
                  "You use one every time you push a door or pull a drawer.",
                  "تستخدم واحدة كلما دفعت باباً أو سحبت درجاً.",
                  "A force is a push or a pull.",
                  "القوة دفع أو سحب."),
        concept_q("What force pulls things down to Earth?",
                  "ما القوة التي تسحب الأشياء إلى الأسفل نحو الأرض؟",
                  ["Magnetism", "Friction", "Gravity", "Light"],
                  2, "forces",
                  "It is why dropped things fall down, not up.",
                  "ولهذا تسقط الأشياء المتساقطة إلى الأسفل، وليس إلى الأعلى.",
                  "Gravity pulls things down to Earth.",
                  "الجاذبية تسحب الأشياء إلى الأسفل نحو الأرض."),
        concept_q("What do magnets attract?",
                  "ماذا تجذب المغناطيسات؟",
                  ["Wood", "Plastic", "Iron and steel", "Glass"],
                  2, "forces",
                  "Think of what sticks to a fridge magnet.",
                  "فكّر فيما يلتصق بمغناطيس الثلاجة.",
                  "Magnets attract iron and steel.",
                  "المغناطيسات تجذب الحديد والفولاذ."),
        concept_q("What does friction do?",
                  "ماذا يفعل الاحتكاك؟",
                  ["It makes things faster", "It lifts things up",
                   "It slows things down", "It makes things invisible"],
                  2, "forces",
                  "Rub your hands together — you feel it working.",
                  "افرك يديك معاً — ستشعر به يعمل.",
                  "Friction slows things down.",
                  "الاحتكاك يُبطئ الأشياء."),
        concept_q("Which magnet pole repels the north pole of another magnet?",
                  "أي قطب مغناطيسي يتنافر مع القطب الشمالي لمغناطيس آخر؟",
                  ["South", "East", "North", "West"],
                  2, "forces",
                  "Like poles push each other away.",
                  "الأقطاب المتشابهة تتنافر.",
                  "A north pole repels another north pole.",
                  "القطب الشمالي يتنافر مع قطب شمالي آخر."),
        concept_q("Why does a ball roll further on smooth ice than on rough grass?",
                  "لماذا تتدحرج الكرة أبعد على الجليد الأملس منها على العشب الخشن؟",
                  ["More gravity on ice", "Less friction on ice",
                   "Ice is warmer", "Grass is magic"],
                  1, "scientific_reasoning",
                  "Rough surfaces grip more than smooth ones.",
                  "الأسطح الخشنة تمسك أكثر من الأسطح الملساء.",
                  "There is less friction on smooth ice, so the ball keeps rolling.",
                  "الاحتكاك أقل على الجليد الأملس، فتستمر الكرة في التدحرج."),
    ], ["forces", "scientific_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which surface has the most friction?",
                  "أي سطح له أكبر احتكاك؟",
                  ["Sandpaper", "Ice", "Glass", "A polished floor"],
                  0, "forces",
                  "The roughest surface grips the most.",
                  "السطح الأخشن يمسك أكثر.",
                  "Sandpaper is rough, so it has the most friction.",
                  "ورق الصنفرة خشن، لذا له أكبر احتكاك."),
        concept_q("What happens to two south poles of magnets?",
                  "ماذا يحدث لقطبَي جنوب لمغناطيسين؟",
                  ["They push each other away", "They stick together",
                   "Nothing happens", "They disappear"],
                  0, "forces",
                  "Like poles always repel.",
                  "الأقطاب المتشابهة تتنافر دائماً.",
                  "Two south poles push each other away — like poles repel.",
                  "قطبا الجنوب يدفعان بعضهما بعيداً — الأقطاب المتشابهة تتنافر."),
        concept_q("If you push a box with the same force on ice and on carpet, where does it go further?",
                  "إذا دفعت صندوقاً بنفس القوة على الجليد وعلى السجادة، فأين يذهب أبعد؟",
                  ["On ice", "On carpet", "The same distance", "It does not move"],
                  0, "forces",
                  "Less friction means it keeps sliding.",
                  "احتكاك أقل يعني أنه يستمر في الانزلاق.",
                  "On ice — there is less friction, so the box slides further.",
                  "على الجليد — الاحتكاك أقل، فينزلق الصندوق أبعد."),
        concept_q("What force makes a parachute fall slowly?",
                  "ما القوة التي تجعل المظلة تسقط ببطء؟",
                  ["Air resistance", "Gravity", "Magnetism", "Friction with the ground"],
                  0, "forces",
                  "The wide parachute pushes against the air.",
                  "المظلة الواسعة تدفع الهواء.",
                  "Air resistance pushes up against the parachute and slows its fall.",
                  "مقاومة الهواء تدفع المظلة إلى الأعلى وتُبطئ سقوطها."),
        concept_q("Which of these is a push?",
                  "أي مما يلي دفع؟",
                  ["Holding a book still", "Pushing a swing", "Watching TV", "Sleeping"],
                  1, "forces",
                  "A push moves something away from you.",
                  "الدفع يحرّك الشيء بعيداً عنك.",
                  "Pushing a swing is a push — it moves the swing away from you.",
                  "دفع الأرجوحة دفع — يحرّك الأرجوحة بعيداً عنك."),
        concept_q("Why does the Moon stay near Earth?",
                  "لماذا يبقى القمر قريباً من الأرض؟",
                  ["The Moon is tied", "Earth's gravity holds it",
                   "The Sun pushes it", "The Moon is heavy"],
                  1, "scientific_reasoning",
                  "Earth's gravity pulls the Moon and keeps it in orbit.",
                  "جاذبية الأرض تسحب القمر وتُبقيه في مداره.",
                  "Earth's gravity holds the Moon in orbit around Earth.",
                  "جاذبية الأرض تُبقي القمر في مداره حول الأرض."),
    ], ["forces", "scientific_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    s01 = quiz_stage(r, 1, [
        concept_q("What is the main source of energy for Earth?",
                  "ما المصدر الرئيسي للطاقة على الأرض؟",
                  ["The Sun", "The Moon", "The wind", "A battery"],
                  0, "energy",
                  "It gives us light and heat every day.",
                  "إنها تعطينا الضوء والحرارة كل يوم.",
                  "The Sun is the main source of energy for Earth.",
                  "الشمس هي المصدر الرئيسي للطاقة على الأرض."),
        concept_q("Which of these gives off light?",
                  "أي مما يلي يصدر ضوءاً؟",
                  ["A lamp", "A stone", "A book", "A cup"],
                  0, "energy",
                  "Switch it on and the room lights up.",
                  "شغّله وستضيء الغرفة.",
                  "A lamp gives off light.",
                  "المصباح يصدر ضوءاً."),
        concept_q("What do we call energy that moves as waves you can hear?",
                  "ماذا نسمي الطاقة التي تتحرك في موجات يمكنك سماعها؟",
                  ["Sound", "Light", "Heat", "Electricity"],
                  0, "energy",
                  "You hear it with your ears.",
                  "تسمعها بأذنيك.",
                  "Sound is energy that moves as waves you can hear.",
                  "الصوت طاقة تتحرك في موجات يمكنك سماعها."),
        concept_q("What makes a shadow?",
                  "ما الذي يصنع الظل؟",
                  ["An object blocking light", "An object making light",
                   "The Sun hiding", "The wind"],
                  0, "energy",
                  "Stand in front of a lamp and look at the wall behind you.",
                  "قف أمام مصباح وانظر إلى الجدار خلفك.",
                  "A shadow is made when an object blocks light.",
                  "الظل يصنع عندما يحجب جسم ما الضوء."),
    ], ["energy"])

    s02 = puzzle_stage(r, 2, [("1/2", 1, 2), ("3/4", 3, 4),
                              ("2/3", 2, 3), ("5/6", 5, 6)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "In Energy Valley, 1 of 2 lamps was on. "
                           "3 of 4 mirrors reflected the light. "
                           "2 of 3 drums made a loud sound. "
                           "5 of 6 solar panels faced the Sun. "
                           "Match each fraction to the pie that shows it.",
                           "في وادي الطاقة، كان مصباح واحد من مصباحين مضاءً. "
                           "وعكست 3 من 4 مرايا الضوء. "
                           "وأصدر طبلان من 3 طبول صوتاً عالياً. "
                           "وكانت 5 من 6 ألواح شمسية مواجهة للشمس. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What is heat?",
                  "ما الحرارة؟",
                  ["Energy that makes things warmer", "A kind of light",
                   "A sound", "A gas"],
                  0, "energy",
                  "You feel it from a fire or from the Sun.",
                  "تشعر بها من النار أو من الشمس.",
                  "Heat is energy that makes things warmer.",
                  "الحرارة طاقة تجعل الأشياء أدفأ."),
        concept_q("Which of these uses light energy?",
                  "أي مما يلي يستخدم طاقة الضوء؟",
                  ["A solar panel", "A drum", "A bicycle", "A spoon"],
                  0, "energy",
                  "It catches sunlight and turns it into electricity.",
                  "إنه يلتقط ضوء الشمس ويحوّله إلى كهرباء.",
                  "A solar panel uses light energy from the Sun.",
                  "اللوح الشمسي يستخدم طاقة الضوء من الشمس."),
        concept_q("What happens to light when it hits a mirror?",
                  "ماذا يحدث للضوء عندما يصطدم بمرآة؟",
                  ["It reflects", "It disappears", "It turns into sound", "It goes through"],
                  0, "energy",
                  "A mirror bounces light back.",
                  "المرآة ترتد الضوء.",
                  "Light reflects off a mirror.",
                  "الضوء ينعكس عن المرآة."),
        concept_q("Which sound is louder?",
                  "أي صوت أعلى؟",
                  ["A drum", "A whisper", "A ticking clock", "A falling leaf"],
                  0, "energy",
                  "Think of which one you can hear from far away.",
                  "فكّر في أيها يمكنك سماعه من بعيد.",
                  "A drum is louder than a whisper, a ticking clock or a falling leaf.",
                  "الطبل أعلى صوتاً من الهمس أو دقات الساعة أو سقوط ورقة."),
    ], ["energy"])

    s04 = run_stage(r, 4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6], 5, 310.0,
                    "Catch the even numbers — light and sound travel in pairs of waves!",
                    "اجمع الأعداد الزوجية — الضوء والصوت يسافران في أزواج من الموجات!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Why is the Sun the main energy source for Earth?",
                  "لماذا تعد الشمس المصدر الرئيسي للطاقة على الأرض؟",
                  ["It gives Earth light and heat", "It is a planet",
                   "It is made of rock", "It orbits Earth"],
                  0, "energy",
                  "Almost all light and heat on Earth comes from the Sun.",
                  "يكاد كل الضوء والحرارة على الأرض يأتيان من الشمس.",
                  "The Sun gives Earth light and heat — that is why it is the main energy source.",
                  "الشمس تعطي الأرض الضوء والحرارة — ولهذا هي المصدر الرئيسي للطاقة."),
        concept_q("What travels faster, light or sound?",
                  "ما الأسرع، الضوء أم الصوت؟",
                  ["Light", "Sound", "They are the same", "Heat"],
                  0, "energy",
                  "Think of lightning and thunder.",
                  "فكّر في البرق والرعد.",
                  "Light travels much faster than sound.",
                  "الضوء يسافر أسرع بكثير من الصوت."),
        concept_q("What do solar panels do?",
                  "ماذا تفعل الألواح الشمسية؟",
                  ["Turn sunlight into electricity", "Make sunlight",
                   "Store sound", "Make heat only"],
                  0, "energy",
                  "They catch the Sun's light and change it.",
                  "إنها تلتقط ضوء الشمس وتحوّله.",
                  "Solar panels turn sunlight into electricity.",
                  "الألواح الشمسية تحوّل ضوء الشمس إلى كهرباء."),
        concept_q("When does your shadow get longer?",
                  "متى يصبح ظلك أطول؟",
                  ["When the Sun is low", "When the Sun is high", "At noon", "In the dark"],
                  0, "energy",
                  "Think of your shadow in the early morning.",
                  "فكّر في ظلك في الصباح الباكر.",
                  "When the Sun is low in the sky, your shadow gets longer.",
                  "عندما تكون الشمس منخفضة في السماء، يصبح ظلك أطول."),
        concept_q("What is sound?",
                  "ما الصوت؟",
                  ["Vibrations travelling through air", "Light waves", "Heat", "A force"],
                  0, "energy",
                  "Pluck a guitar string and watch it shake.",
                  "اعزف على وتر غيتار وانظر إليه وهو يهتز.",
                  "Sound is vibrations travelling through the air to your ears.",
                  "الصوت اهتزازات تسافر عبر الهواء إلى أذنيك."),
    ], ["energy"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why can you see lightning before you hear thunder?",
                  "لماذا ترى البرق قبل أن تسمع الرعد؟",
                  ["Light travels faster than sound", "Sound travels faster than light",
                   "Thunder is quieter", "Lightning is closer"],
                  0, "scientific_reasoning",
                  "Light reaches your eyes almost at once; sound takes longer.",
                  "الضوء يصل إلى عينيك فوراً تقريباً؛ أما الصوت فيستغرق وقتاً أطول.",
                  "Light travels much faster than sound, so you see the lightning first.",
                  "الضوء يسافر أسرع بكثير من الصوت، فترى البرق أولاً."),
        concept_q("Why does a black shirt feel hotter in the Sun than a white shirt?",
                  "لماذا تشعر بقميص أسود أنه أسخن في الشمس من قميص أبيض؟",
                  ["Black absorbs more light", "Black reflects more light",
                   "White absorbs more", "The Sun likes black"],
                  0, "scientific_reasoning",
                  "Dark colours soak up light; light colours bounce it away.",
                  "الألوان الداكنة تمتص الضوء؛ أما الألوان الفاتحة فتعكسه.",
                  "Black absorbs more sunlight and turns it into heat.",
                  "الأسود يمتص ضوء الشمس أكثر ويحوّله إلى حرارة."),
        concept_q("Why can you hear someone in the next room but not see them?",
                  "لماذا يمكنك سماع شخص في الغرفة المجاورة ولا يمكنك رؤيته؟",
                  ["Sound passes through the wall but light is blocked",
                   "Sound is brighter than light",
                   "The wall is transparent to sound only",
                   "Light is too slow"],
                  0, "scientific_reasoning",
                  "Sound vibrations pass through solid walls; light cannot.",
                  "اهتزازات الصوت تمر عبر الجدران الصلبة؛ أما الضوء فلا يستطيع.",
                  "Sound vibrations pass through the wall, but the wall blocks light.",
                  "اهتزازات الصوت تمر عبر الجدار، لكن الجدار يحجب الضوء."),
        concept_q("Why does a mirror show your face?",
                  "لماذا تُظهر المرآة وجهك؟",
                  ["It reflects light", "It makes light", "It absorbs light", "It bends sound"],
                  0, "scientific_reasoning",
                  "Light bounces off the mirror and into your eyes.",
                  "الضوء يرتد عن المرآة ويدخل عينيك.",
                  "A mirror reflects light, so you see your face in it.",
                  "المرآة تعكس الضوء، فترى وجهك فيها."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("2/6", 2, 6), ("3/6", 3, 6), ("4/6", 4, 6)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the solar panels faced the Sun?",
                                 "كم سدساً من الألواح الشمسية كان مواجهاً للشمس؟",
                                 ["2", "3", "4", "6"], 2),
                       instruction_override=(
                           "In the valley, 4 of 6 solar panels faced the Sun. "
                           "Match the sixths, then answer: how many sixths is that?",
                           "في الوادي، كانت 4 من 6 ألواح شمسية مواجهة للشمس. "
                           "طابق الأسداس، ثم أجب: كم سدساً هذا؟"))

    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 350.0,
                    "Catch the multiples of 3 — three kinds of energy: light, sound and heat, faster!",
                    "اجمع مضاعفات العدد 3 — ثلاثة أنواع من الطاقة: ضوء وصوت وحرارة، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What is the main source of energy for Earth?",
                  "ما المصدر الرئيسي للطاقة على الأرض؟",
                  ["The Moon", "The Sun", "The wind", "A battery"],
                  1, "energy",
                  "It gives us light and heat every day.",
                  "إنها تعطينا الضوء والحرارة كل يوم.",
                  "The Sun is the main source of energy for Earth.",
                  "الشمس هي المصدر الرئيسي للطاقة على الأرض."),
        concept_q("What happens to light when it hits a mirror?",
                  "ماذا يحدث للضوء عندما يصطدم بمرآة؟",
                  ["It disappears", "It reflects", "It turns into sound", "It goes through"],
                  1, "energy",
                  "A mirror bounces light back.",
                  "المرآة ترتد الضوء.",
                  "Light reflects off a mirror.",
                  "الضوء ينعكس عن المرآة."),
        concept_q("What do solar panels do?",
                  "ماذا تفعل الألواح الشمسية؟",
                  ["Make sunlight", "Turn sunlight into electricity",
                   "Store sound", "Make heat only"],
                  1, "energy",
                  "They catch the Sun's light and change it.",
                  "إنها تلتقط ضوء الشمس وتحوّله.",
                  "Solar panels turn sunlight into electricity.",
                  "الألواح الشمسية تحوّل ضوء الشمس إلى كهرباء."),
        concept_q("What travels faster, light or sound?",
                  "ما الأسرع، الضوء أم الصوت؟",
                  ["Sound", "Light", "They are the same", "Heat"],
                  1, "energy",
                  "Think of lightning and thunder.",
                  "فكّر في البرق والرعد.",
                  "Light travels much faster than sound.",
                  "الضوء يسافر أسرع بكثير من الصوت."),
        concept_q("What is sound?",
                  "ما الصوت؟",
                  ["Light waves", "Vibrations travelling through air", "Heat", "A force"],
                  1, "energy",
                  "Pluck a guitar string and watch it shake.",
                  "اعزف على وتر غيتار وانظر إليه وهو يهتز.",
                  "Sound is vibrations travelling through the air to your ears.",
                  "الصوت اهتزازات تسافر عبر الهواء إلى أذنيك."),
        concept_q("Why can you see lightning before you hear thunder?",
                  "لماذا ترى البرق قبل أن تسمع الرعد؟",
                  ["Sound travels faster than light", "Light travels faster than sound",
                   "Thunder is quieter", "Lightning is closer"],
                  1, "scientific_reasoning",
                  "Light reaches your eyes almost at once; sound takes longer.",
                  "الضوء يصل إلى عينيك فوراً تقريباً؛ أما الصوت فيستغرق وقتاً أطول.",
                  "Light travels much faster than sound, so you see the lightning first.",
                  "الضوء يسافر أسرع بكثير من الصوت، فترى البرق أولاً."),
    ], ["energy", "scientific_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which of these is a source of light?",
                  "أي مما يلي مصدر للضوء؟",
                  ["The Sun", "The Moon", "A mirror", "A stone"],
                  0, "energy",
                  "It makes its own light; the Moon only reflects it.",
                  "إنها تصنع ضوءها بنفسها؛ أما القمر فيعكسه فقط.",
                  "The Sun makes its own light. The Moon only reflects sunlight.",
                  "الشمس تصنع ضوءها بنفسها. أما القمر فيعكس ضوء الشمس فقط."),
        concept_q("What do we call light bouncing off a surface?",
                  "ماذا نسمي ارتداد الضوء عن سطح؟",
                  ["Reflection", "Refraction", "Evaporation", "Absorption"],
                  0, "energy",
                  "Think of a mirror bouncing light back.",
                  "فكّر في مرآة ترتد الضوء.",
                  "Light bouncing off a surface is called reflection.",
                  "ارتداد الضوء عن سطح يسمى الانعكاس."),
        concept_q("Which material lets light through?",
                  "أي مادة تسمح بمرور الضوء؟",
                  ["Clear glass", "Wood", "Metal", "Cardboard"],
                  0, "energy",
                  "You can see through it.",
                  "يمكنك الرؤية من خلالها.",
                  "Clear glass lets light through — that is why windows are made of glass.",
                  "الزجاج الشفاف يسمح بمرور الضوء — ولهذا تُصنع النوافذ من الزجاج."),
        concept_q("What is the main energy source of a torch?",
                  "ما المصدر الرئيسي للطاقة في المصباح اليدوي؟",
                  ["A battery", "The Sun", "Sound", "Heat"],
                  0, "energy",
                  "It stores the energy the torch uses.",
                  "إنه يخزّن الطاقة التي يستخدمها المصباح.",
                  "A battery gives the torch its energy.",
                  "البطارية تعطي المصباح اليدوي طاقته."),
        concept_q("What makes a shadow?",
                  "ما الذي يصنع الظل؟",
                  ["An object making light", "An object blocking light",
                   "The Sun hiding", "The wind"],
                  1, "energy",
                  "Stand in front of a lamp and look at the wall behind you.",
                  "قف أمام مصباح وانظر إلى الجدار خلفك.",
                  "A shadow is made when an object blocks light.",
                  "الظل يصنع عندما يحجب جسم ما الضوء."),
        concept_q("When does your shadow get longer?",
                  "متى يصبح ظلك أطول؟",
                  ["When the Sun is high", "At noon", "When the Sun is low", "In the dark"],
                  2, "energy",
                  "Think of your shadow in the early morning.",
                  "فكّر في ظلك في الصباح الباكر.",
                  "When the Sun is low in the sky, your shadow gets longer.",
                  "عندما تكون الشمس منخفضة في السماء، يصبح ظلك أطول."),
    ], ["energy"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    s01 = quiz_stage(r, 1, [
        concept_q("What causes day and night?",
                  "ما الذي يسبب الليل والنهار؟",
                  ["Earth spinning", "The Sun moving around Earth",
                   "The Moon moving", "Clouds moving"],
                  0, "earth_space",
                  "Earth turns around once every day.",
                  "الأرض تدور حول نفسها مرة كل يوم.",
                  "Earth spinning causes day and night — your side faces the Sun or turns away from it.",
                  "دوران الأرض يسبب الليل والنهار — فجانبك يواجه الشمس أو يدير ظهره لها."),
        concept_q("What is the Moon?",
                  "ما القمر؟",
                  ["Earth's natural satellite", "A star", "A planet", "A comet"],
                  0, "earth_space",
                  "It travels around Earth.",
                  "إنه يدور حول الأرض.",
                  "The Moon is Earth's natural satellite — it orbits Earth.",
                  "القمر هو التابع الطبيعي للأرض — يدور حول الأرض."),
        concept_q("Which planet do we live on?",
                  "على أي كوكب نعيش؟",
                  ["Earth", "Mars", "Venus", "Jupiter"],
                  0, "earth_space",
                  "It is the only planet we know with life.",
                  "إنه الكوكب الوحيد الذي نعرف أن عليه حياة.",
                  "We live on Earth.",
                  "نعيش على كوكب الأرض."),
        concept_q("What is the Sun?",
                  "ما الشمس؟",
                  ["A star", "A planet", "A moon", "A comet"],
                  0, "earth_space",
                  "It is a huge ball of hot glowing gas.",
                  "إنها كرة ضخمة من الغاز المتوهج الساخن.",
                  "The Sun is a star.",
                  "الشمس نجم."),
    ], ["earth_space"])

    s02 = puzzle_stage(r, 2, [("1/2", 1, 2), ("3/4", 3, 4),
                              ("1/5", 1, 5), ("2/3", 2, 3)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "About 1/2 of the Moon is always lit by the Sun. "
                           "At the observatory, 1 of 2 telescopes pointed at the Moon. "
                           "3 of 4 star charts were finished. "
                           "1 of 5 rockets was ready to launch. "
                           "2 of 3 nights were clear. "
                           "Match each fraction to the pie that shows it.",
                           "نحو 1/2 من القمر مضاء دائماً بالشمس. "
                           "وفي المرصد، كان تلسكوب واحد من تلسكوبين موجهاً نحو القمر. "
                           "وكانت 3 من 4 خرائط نجوم منتهية. "
                           "وكان صاروخ واحد من 5 صواريخ جاهزاً للإطلاق. "
                           "وكانت ليلتان من 3 ليالٍ صافيتين. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("How long does Earth take to spin once?",
                  "كم يستغرق دوران الأرض حول نفسها مرة واحدة؟",
                  ["About 24 hours", "About 7 days", "About 1 year", "About 1 month"],
                  0, "earth_space",
                  "One spin makes one day and one night.",
                  "دورة واحدة تصنع يوماً واحداً وليلة واحدة.",
                  "Earth takes about 24 hours to spin once.",
                  "تستغرق الأرض نحو 24 ساعة لتدور حول نفسها مرة واحدة."),
        concept_q("How long does Earth take to go around the Sun?",
                  "كم تستغرق الأرض للدوران حول الشمس؟",
                  ["About 1 year", "About 1 day", "About 1 month", "About 1 week"],
                  0, "earth_space",
                  "One trip around the Sun makes one year.",
                  "رحلة واحدة حول الشمس تصنع سنة واحدة.",
                  "Earth takes about 1 year to go around the Sun.",
                  "تستغرق الأرض نحو سنة واحدة للدوران حول الشمس."),
        concept_q("What causes the seasons?",
                  "ما الذي يسبب الفصول؟",
                  ["Earth's tilt as it moves around the Sun", "The Moon moving closer",
                   "The Sun getting hotter", "Clouds moving"],
                  0, "earth_space",
                  "Earth leans as it travels around the Sun.",
                  "الأرض تميل أثناء دورانها حول الشمس.",
                  "Earth is tilted as it moves around the Sun, and that tilt causes the seasons.",
                  "الأرض مائلة أثناء دورانها حول الشمس، وهذا الميل يسبب الفصول."),
        concept_q("Which planet is closest to the Sun?",
                  "أي كوكب أقرب إلى الشمس؟",
                  ["Mercury", "Venus", "Earth", "Mars"],
                  0, "earth_space",
                  "It is the smallest planet too.",
                  "إنه أصغر كوكب أيضاً.",
                  "Mercury is the closest planet to the Sun.",
                  "عطارد هو أقرب كوكب إلى الشمس."),
    ], ["earth_space"])

    s04 = run_stage(r, 4, "multiple_of_5", [5, 7, 10, 3, 15, 8, 20, 11, 25, 6, 30, 9],
                    5, 320.0,
                    "Catch the multiples of 5 — five planets you can see with your eyes!",
                    "اجمع مضاعفات العدد 5 — خمسة كواكب يمكنك رؤيتها بعينيك!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("What is a full Moon?",
                  "ما البدر (القمر المكتمل)؟",
                  ["The whole face of the Moon we see is lit", "The Moon is closest to Earth",
                   "The Moon is new", "The Moon is a star"],
                  0, "earth_space",
                  "At full Moon, the side facing us is fully lit.",
                  "عند البدر، يكون الجانب المواجه لنا مضاءً بالكامل.",
                  "A full Moon is when the whole face of the Moon we see is lit.",
                  "البدر هو عندما يكون وجه القمر الذي نراه مضاءً بالكامل."),
        concept_q("Which planet is known as the Red Planet?",
                  "أي كوكب يُعرف بالكوكب الأحمر؟",
                  ["Mars", "Venus", "Jupiter", "Saturn"],
                  0, "earth_space",
                  "It looks red because of rusty dust on its surface.",
                  "يبدو أحمر بسبب الغبار الصدئ على سطحه.",
                  "Mars is known as the Red Planet.",
                  "المريخ يُعرف بالكوكب الأحمر."),
        concept_q("What do we call the path Earth takes around the Sun?",
                  "ماذا نسمي المسار الذي تسلكه الأرض حول الشمس؟",
                  ["An orbit", "A spin", "A season", "A phase"],
                  0, "earth_space",
                  "Planets and moons travel on these paths.",
                  "الكواكب والأقمار تسافر في هذه المسارات.",
                  "The path Earth takes around the Sun is called an orbit.",
                  "المسار الذي تسلكه الأرض حول الشمس يسمى مداراً."),
        concept_q("How many planets are in our Solar System?",
                  "كم عدد الكواكب في مجموعتنا الشمسية؟",
                  ["8", "9", "7", "10"],
                  0, "earth_space",
                  "Count them: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune.",
                  "عدّها: عطارد، الزهرة، الأرض، المريخ، المشتري، زحل، أورانوس، نبتون.",
                  "There are 8 planets in our Solar System.",
                  "هناك 8 كواكب في مجموعتنا الشمسية."),
        concept_q("What is the biggest planet?",
                  "ما أكبر كوكب؟",
                  ["Jupiter", "Saturn", "Earth", "Mars"],
                  0, "earth_space",
                  "It is so big that all the other planets could fit inside it.",
                  "إنه كبير جداً حتى إن كل الكواكب الأخرى يمكن أن تتسع داخله.",
                  "Jupiter is the biggest planet.",
                  "المشتري هو أكبر كوكب."),
    ], ["earth_space"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do we see the Moon change shape?",
                  "لماذا نرى القمر يتغير شكله؟",
                  ["We see different amounts of its lit side", "The Moon changes shape",
                   "Clouds cut it", "The Sun moves it"],
                  0, "scientific_reasoning",
                  "About half of the Moon is always lit — we just see different amounts of it.",
                  "نحو نصف القمر مضاء دائماً — نحن فقط نرى مقادير مختلفة منه.",
                  "We see different amounts of the Moon's lit side as it moves around Earth.",
                  "نرى مقادير مختلفة من الجانب المضاء للقمر أثناء دورانه حول الأرض."),
        concept_q("Why is it dark at night?",
                  "لماذا يكون الظلام في الليل؟",
                  ["Our side of Earth faces away from the Sun", "The Sun goes out",
                   "The Moon blocks the Sun", "The sky turns black"],
                  0, "scientific_reasoning",
                  "Earth keeps turning, and your side turns away from the Sun.",
                  "الأرض تستمر في الدوران، وجانبك يدير ظهره للشمس.",
                  "At night, our side of Earth faces away from the Sun.",
                  "في الليل، يكون جانبنا من الأرض مواجهاً بعيداً عن الشمس."),
        concept_q("Why does the Sun look bigger than other stars?",
                  "لماذا تبدو الشمس أكبر من النجوم الأخرى؟",
                  ["It is much closer to us", "It is the biggest star",
                   "It is the hottest star", "It is the only star"],
                  0, "scientific_reasoning",
                  "The Sun is our nearest star — the others are far, far away.",
                  "الشمس هي أقرب نجم إلينا — أما النجوم الأخرى فبعيدة جداً جداً.",
                  "The Sun looks bigger because it is much closer to us than other stars.",
                  "تبدو الشمس أكبر لأنها أقرب إلينا بكثير من النجوم الأخرى."),
        concept_q("Why do we have seasons?",
                  "لماذا توجد الفصول؟",
                  ["Earth is tilted", "The Sun moves closer and further",
                   "The Moon changes", "Earth spins faster"],
                  0, "scientific_reasoning",
                  "The tilt means each part of Earth leans towards the Sun for part of the year.",
                  "الميل يعني أن كل جزء من الأرض يميل نحو الشمس في جزء من السنة.",
                  "Earth is tilted, so different parts of Earth get more sunlight at different times of the year.",
                  "الأرض مائلة، فأجزاء مختلفة من الأرض تحصل على ضوء شمس أكثر في أوقات مختلفة من السنة."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many seasons are there in a year?",
                                 "كم عدد فصول السنة؟",
                                 ["2", "3", "4", "6"], 2),
                       instruction_override=(
                           "There are 4 seasons in a year. "
                           "Match the quarter fractions, then answer: how many seasons are there in a year?",
                           "هناك 4 فصول في السنة. "
                           "طابق كسور الأرباع، ثم أجب: كم عدد فصول السنة؟"))

    s08 = run_stage(r, 8, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 22, 11],
                    6, 360.0,
                    "Catch the even numbers — even the stars come in pairs, faster!",
                    "اجمع الأعداد الزوجية — حتى النجوم تأتي في أزواج، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What causes day and night?",
                  "ما الذي يسبب الليل والنهار؟",
                  ["The Sun moving around Earth", "Earth spinning",
                   "The Moon moving", "Clouds moving"],
                  1, "earth_space",
                  "Earth turns around once every day.",
                  "الأرض تدور حول نفسها مرة كل يوم.",
                  "Earth spinning causes day and night — your side faces the Sun or turns away from it.",
                  "دوران الأرض يسبب الليل والنهار — فجانبك يواجه الشمس أو يدير ظهره لها."),
        concept_q("How long does Earth take to spin once?",
                  "كم يستغرق دوران الأرض حول نفسها مرة واحدة؟",
                  ["About 7 days", "About 24 hours", "About 1 year", "About 1 month"],
                  1, "earth_space",
                  "One spin makes one day and one night.",
                  "دورة واحدة تصنع يوماً واحداً وليلة واحدة.",
                  "Earth takes about 24 hours to spin once.",
                  "تستغرق الأرض نحو 24 ساعة لتدور حول نفسها مرة واحدة."),
        concept_q("Which planet is closest to the Sun?",
                  "أي كوكب أقرب إلى الشمس؟",
                  ["Venus", "Mercury", "Earth", "Mars"],
                  1, "earth_space",
                  "It is the smallest planet too.",
                  "إنه أصغر كوكب أيضاً.",
                  "Mercury is the closest planet to the Sun.",
                  "عطارد هو أقرب كوكب إلى الشمس."),
        concept_q("How many planets are in our Solar System?",
                  "كم عدد الكواكب في مجموعتنا الشمسية؟",
                  ["9", "7", "8", "10"],
                  2, "earth_space",
                  "Count them: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune.",
                  "عدّها: عطارد، الزهرة، الأرض، المريخ، المشتري، زحل، أورانوس، نبتون.",
                  "There are 8 planets in our Solar System.",
                  "هناك 8 كواكب في مجموعتنا الشمسية."),
        concept_q("What is the biggest planet?",
                  "ما أكبر كوكب؟",
                  ["Saturn", "Earth", "Jupiter", "Mars"],
                  2, "earth_space",
                  "It is so big that all the other planets could fit inside it.",
                  "إنه كبير جداً حتى إن كل الكواكب الأخرى يمكن أن تتسع داخله.",
                  "Jupiter is the biggest planet.",
                  "المشتري هو أكبر كوكب."),
        concept_q("Why is it dark at night?",
                  "لماذا يكون الظلام في الليل؟",
                  ["The Sun goes out", "Our side of Earth faces away from the Sun",
                   "The Moon blocks the Sun", "The sky turns black"],
                  1, "scientific_reasoning",
                  "Earth keeps turning, and your side turns away from the Sun.",
                  "الأرض تستمر في الدوران، وجانبك يدير ظهره للشمس.",
                  "At night, our side of Earth faces away from the Sun.",
                  "في الليل، يكون جانبنا من الأرض مواجهاً بعيداً عن الشمس."),
    ], ["earth_space", "scientific_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which planet has rings?",
                  "أي كوكب له حلقات؟",
                  ["Saturn", "Mars", "Venus", "Mercury"],
                  0, "earth_space",
                  "Its rings are made of ice and rock.",
                  "حلقاته مصنوعة من الجليد والصخور.",
                  "Saturn has beautiful rings around it.",
                  "زحل له حلقات جميلة حوله."),
        concept_q("What is a star?",
                  "ما النجم؟",
                  ["A huge ball of hot glowing gas", "A small rock", "A planet", "A moon"],
                  0, "earth_space",
                  "The Sun is one — it makes its own light and heat.",
                  "الشمس واحد منها — تصنع ضوءها وحرارتها بنفسها.",
                  "A star is a huge ball of hot glowing gas.",
                  "النجم كرة ضخمة من الغاز المتوهج الساخن."),
        concept_q("What force keeps planets in orbit?",
                  "ما القوة التي تُبقي الكواكب في مداراتها؟",
                  ["Gravity", "Friction", "Magnetism", "Light"],
                  0, "forces",
                  "The Sun's pull holds the planets near it.",
                  "سحب الشمس يُبقي الكواكب قريبة منها.",
                  "Gravity keeps the planets in orbit around the Sun.",
                  "الجاذبية تُبقي الكواكب في مداراتها حول الشمس."),
        concept_q("Which is the hottest planet?",
                  "أي كوكب هو الأسخن؟",
                  ["Venus", "Mercury", "Mars", "Earth"],
                  0, "earth_space",
                  "It is not the closest to the Sun — its thick clouds trap the heat.",
                  "إنه ليس الأقرب إلى الشمس — فسحبه السميكة تحبس الحرارة.",
                  "Venus is the hottest planet — its thick clouds trap the Sun's heat.",
                  "الزهرة هي أسخن كوكب — فسحبه السميكة تحبس حرارة الشمس."),
        concept_q("What is the Moon?",
                  "ما القمر؟",
                  ["A star", "Earth's natural satellite", "A planet", "A comet"],
                  1, "earth_space",
                  "It travels around Earth.",
                  "إنه يدور حول الأرض.",
                  "The Moon is Earth's natural satellite — it orbits Earth.",
                  "القمر هو التابع الطبيعي للأرض — يدور حول الأرض."),
        concept_q("What causes the seasons?",
                  "ما الذي يسبب الفصول؟",
                  ["The Moon moving closer", "Earth's tilt as it moves around the Sun",
                   "The Sun getting hotter", "Clouds moving"],
                  1, "earth_space",
                  "Earth leans as it travels around the Sun.",
                  "الأرض تميل أثناء دورانها حول الشمس.",
                  "Earth is tilted as it moves around the Sun, and that tilt causes the seasons.",
                  "الأرض مائلة أثناء دورانها حول الشمس، وهذا الميل يسبب الفصول."),
    ], ["earth_space", "forces"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    s01 = quiz_stage(r, 1, [
        concept_q("What does a battery do?",
                  "ماذا تفعل البطارية؟",
                  ["It stores energy and gives electricity", "It makes light only",
                   "It stores water", "It makes sound"],
                  0, "electricity",
                  "A torch stops working when its battery runs out.",
                  "المصباح اليدوي يتوقف عن العمل عندما تنفد بطاريته.",
                  "A battery stores energy and gives electricity to a circuit.",
                  "البطارية تخزّن الطاقة وتعطي الكهرباء للدائرة الكهربائية."),
        concept_q("What is needed for a bulb to light in a circuit?",
                  "ما المطلوب ليضيء المصباح في الدائرة الكهربائية؟",
                  ["A complete loop of wire", "A broken wire", "No battery", "An open switch"],
                  0, "electricity",
                  "Electricity must flow all the way around.",
                  "يجب أن تسري الكهرباء في كل الدائرة.",
                  "A bulb lights only when the circuit is a complete loop.",
                  "المصباح يضيء فقط عندما تكون الدائرة حلقة كاملة."),
        concept_q("Which of these conducts electricity?",
                  "أي مما يلي يوصّل الكهرباء؟",
                  ["A metal spoon", "A wooden spoon", "A plastic ruler", "A rubber band"],
                  0, "electricity",
                  "Metals let electricity pass through them.",
                  "المعادن تسمح بمرور الكهرباء.",
                  "A metal spoon conducts electricity.",
                  "الملعقة المعدنية توصّل الكهرباء."),
        concept_q("What is static electricity?",
                  "ما الكهرباء الساكنة؟",
                  ["Electric charge that stays on a surface", "Electricity in a wire",
                   "A kind of magnet", "Light from the Sun"],
                  0, "electricity",
                  "Rub a balloon on your hair and it sticks to the wall.",
                  "افرك بالوناً على شعرك وسيلتصق بالجدار.",
                  "Static electricity is electric charge that stays on a surface.",
                  "الكهرباء الساكنة هي شحنة كهربائية تبقى على سطح ما."),
    ], ["electricity"])

    s02 = puzzle_stage(r, 2, [("3/4", 3, 4), ("1/2", 1, 2),
                              ("2/3", 2, 3), ("5/6", 5, 6)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "In the Electricity Lab, 3 of 4 bulbs lit up. "
                           "1 of 2 switches was closed. "
                           "2 of 3 wires were connected. "
                           "5 of 6 batteries were charged. "
                           "Match each fraction to the pie that shows it.",
                           "في مختبر الكهرباء، أضاءت 3 من 4 مصابيح. "
                           "وكان مفتاح واحد من مفتاحين مغلقاً. "
                           "ووُصل سلكان من 3 أسلاك. "
                           "وكانت 5 من 6 بطاريات مشحونة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What is a conductor?",
                  "ما الموصل؟",
                  ["A material that lets electricity pass", "A material that blocks electricity",
                   "A kind of battery", "A type of switch"],
                  0, "electricity",
                  "Copper wires are conductors.",
                  "أسلاك النحاس موصلات.",
                  "A conductor is a material that lets electricity pass through it.",
                  "الموصل مادة تسمح بمرور الكهرباء."),
        concept_q("What is an insulator?",
                  "ما العازل؟",
                  ["A material that blocks electricity", "A material that lets electricity pass",
                   "A metal wire", "A battery"],
                  0, "electricity",
                  "Plastic covers on wires are insulators.",
                  "الأغطية البلاستيكية على الأسلاك عوازل.",
                  "An insulator is a material that blocks electricity.",
                  "العازل مادة تمنع مرور الكهرباء."),
        concept_q("Which of these is an insulator?",
                  "أي مما يلي عازل؟",
                  ["Rubber", "Copper", "Iron", "Steel"],
                  0, "electricity",
                  "It is used to cover wires so they are safe to touch.",
                  "يُستخدم لتغطية الأسلاك حتى تكون آمنة عند لمسها.",
                  "Rubber is an insulator — it blocks electricity.",
                  "المطاط عازل — يمنع مرور الكهرباء."),
        concept_q("What does a switch do?",
                  "ماذا يفعل المفتاح الكهربائي؟",
                  ["It opens or closes a circuit", "It makes batteries",
                   "It stores electricity", "It makes wires longer"],
                  0, "electricity",
                  "Flip it one way and the bulb lights; flip it back and it goes out.",
                  "اقلبه في اتجاه فيضيء المصباح؛ واقلبه مرة أخرى فينطفئ.",
                  "A switch opens or closes a circuit.",
                  "المفتاح الكهربائي يفتح الدائرة الكهربائية أو يغلقها."),
    ], ["electricity"])

    s04 = run_stage(r, 4, "multiple_of_3", [3, 4, 6, 7, 9, 5, 12, 8, 15, 11, 18, 2],
                    5, 340.0,
                    "Catch the multiples of 3 — three parts of a circuit: battery, wire and bulb!",
                    "اجمع مضاعفات العدد 3 — ثلاثة أجزاء للدائرة: بطارية وسلك ومصباح!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Why does a bulb go out when the wire is cut?",
                  "لماذا ينطفئ المصباح عندما يُقطع السلك؟",
                  ["The circuit is broken", "The battery is empty",
                   "The bulb is tired", "The wire is cold"],
                  0, "electricity",
                  "Electricity can no longer flow all the way around.",
                  "الكهرباء لم تعد تستطيع السريان في كل الدائرة.",
                  "Cutting the wire breaks the circuit, so electricity stops flowing.",
                  "قطع السلك يكسر الدائرة، فتتوقف الكهرباء عن السريان."),
        concept_q("What happens if you touch a plug with wet hands?",
                  "ماذا يحدث إذا لمست قابساً كهربائياً بيدين مبللتين؟",
                  ["You could get a serious electric shock", "Nothing happens",
                   "The plug gets colder", "The light gets brighter"],
                  0, "electricity",
                  "Water helps electricity travel — never touch plugs with wet hands.",
                  "الماء يساعد الكهرباء على السريان — لا تلمس القوابس أبداً بيدين مبللتين.",
                  "Water conducts electricity, so you could get a serious electric shock.",
                  "الماء يوصّل الكهرباء، فقد تتعرض لصدمة كهربائية خطيرة."),
        concept_q("Which metal is used in most wires?",
                  "أي معدن يُستخدم في معظم الأسلاك؟",
                  ["Copper", "Wood", "Plastic", "Glass"],
                  0, "electricity",
                  "It is a very good conductor.",
                  "إنه موصل جيد جداً للكهرباء.",
                  "Most wires are made of copper.",
                  "معظم الأسلاك مصنوعة من النحاس."),
        concept_q("What does the word 'circuit' mean?",
                  "ماذا تعني كلمة «دائرة كهربائية»؟",
                  ["A loop that electricity flows around", "A straight line",
                   "A battery", "A switch"],
                  0, "electricity",
                  "Electricity goes around and around the loop.",
                  "الكهرباء تدور حول الحلقة مراراً وتكراراً.",
                  "A circuit is a loop that electricity flows around.",
                  "الدائرة الكهربائية حلقة تسري الكهرباء حولها."),
        concept_q("What makes your hair stand up when you rub a balloon on it?",
                  "ما الذي يجعل شعرك يقف عندما تفرك بالوناً عليه؟",
                  ["Static electricity", "Magnetism", "Gravity", "Heat"],
                  0, "electricity",
                  "Rubbing puts electric charge on the balloon.",
                  "الفرك يضع شحنة كهربائية على البالون.",
                  "Static electricity from rubbing the balloon makes your hair stand up.",
                  "الكهرباء الساكنة من فرك البالون تجعل شعرك يقف."),
    ], ["electricity"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why are electric wires covered in plastic?",
                  "لماذا تُغطى الأسلاك الكهربائية بالبلاستيك؟",
                  ["Plastic is an insulator and keeps us safe", "Plastic is pretty",
                   "Plastic makes wires stronger", "Plastic makes electricity faster"],
                  0, "scientific_reasoning",
                  "Plastic blocks electricity from reaching your hands.",
                  "البلاستيك يمنع الكهرباء من الوصول إلى يديك.",
                  "Plastic is an insulator, so it stops electricity from reaching us.",
                  "البلاستيك عازل، فيمنع الكهرباء من الوصول إلينا."),
        concept_q("Why does a torch need a battery?",
                  "لماذا يحتاج المصباح اليدوي إلى بطارية؟",
                  ["The battery gives the electricity", "The battery is heavy",
                   "The battery is shiny", "The battery holds the bulb"],
                  0, "scientific_reasoning",
                  "Without a battery, there is no electricity to light the bulb.",
                  "بدون بطارية، لا توجد كهرباء لإضاءة المصباح.",
                  "The battery gives the electricity that lights the bulb.",
                  "البطارية تعطي الكهرباء التي تضيء المصباح."),
        concept_q("Why do we use metal wires and not wooden wires?",
                  "لماذا نستخدم الأسلاك المعدنية وليس الأسلاك الخشبية؟",
                  ["Metal conducts electricity, wood does not", "Wood is too heavy",
                   "Metal is cheaper", "Wood is too long"],
                  0, "scientific_reasoning",
                  "Electricity flows through metal but not through wood.",
                  "الكهرباء تسري في المعدن ولا تسري في الخشب.",
                  "Metal is a conductor and wood is an insulator.",
                  "المعدن موصل والخشب عازل."),
        concept_q("Why should you never put a metal fork in a toaster?",
                  "لماذا يجب ألا تضع شوكة معدنية في محمصة الخبز أبداً؟",
                  ["Metal conducts electricity and you could get a shock",
                   "The fork would melt", "The toaster would get cold",
                   "The fork is too big"],
                  0, "scientific_reasoning",
                  "Metal lets electricity flow into your hand.",
                  "المعدن يسمح للكهرباء بالسريان إلى يدك.",
                  "A metal fork conducts electricity, so you could get a serious shock.",
                  "الشوكة المعدنية توصّل الكهرباء، فقد تتعرض لصدمة خطيرة."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("3/6", 3, 6), ("5/6", 5, 6)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the batteries were charged?",
                                 "كم سدساً من البطاريات كان مشحوناً؟",
                                 ["3", "4", "5", "6"], 2),
                       instruction_override=(
                           "In the lab, 5 of 6 batteries were charged. "
                           "Match the sixths, then answer: how many sixths is that?",
                           "في المختبر، كانت 5 من 6 بطاريات مشحونة. "
                           "طابق الأسداس، ثم أجب: كم سدساً هذا؟"))

    s08 = run_stage(r, 8, "multiple_of_5", [5, 3, 10, 7, 15, 4, 20, 9, 25, 6, 30, 8],
                    6, 380.0,
                    "Catch the multiples of 5 — five sparks in the lab, faster!",
                    "اجمع مضاعفات العدد 5 — خمس شرارات في المختبر، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What does a battery do?",
                  "ماذا تفعل البطارية؟",
                  ["It makes light only", "It stores energy and gives electricity",
                   "It stores water", "It makes sound"],
                  1, "electricity",
                  "A torch stops working when its battery runs out.",
                  "المصباح اليدوي يتوقف عن العمل عندما تنفد بطاريته.",
                  "A battery stores energy and gives electricity to a circuit.",
                  "البطارية تخزّن الطاقة وتعطي الكهرباء للدائرة الكهربائية."),
        concept_q("Which of these conducts electricity?",
                  "أي مما يلي يوصّل الكهرباء؟",
                  ["A wooden spoon", "A plastic ruler", "A metal spoon", "A rubber band"],
                  2, "electricity",
                  "Metals let electricity pass through them.",
                  "المعادن تسمح بمرور الكهرباء.",
                  "A metal spoon conducts electricity.",
                  "الملعقة المعدنية توصّل الكهرباء."),
        concept_q("What is an insulator?",
                  "ما العازل؟",
                  ["A material that lets electricity pass", "A material that blocks electricity",
                   "A metal wire", "A battery"],
                  1, "electricity",
                  "Plastic covers on wires are insulators.",
                  "الأغطية البلاستيكية على الأسلاك عوازل.",
                  "An insulator is a material that blocks electricity.",
                  "العازل مادة تمنع مرور الكهرباء."),
        concept_q("What does a switch do?",
                  "ماذا يفعل المفتاح الكهربائي؟",
                  ["It makes batteries", "It stores electricity",
                   "It opens or closes a circuit", "It makes wires longer"],
                  2, "electricity",
                  "Flip it one way and the bulb lights; flip it back and it goes out.",
                  "اقلبه في اتجاه فيضيء المصباح؛ واقلبه مرة أخرى فينطفئ.",
                  "A switch opens or closes a circuit.",
                  "المفتاح الكهربائي يفتح الدائرة الكهربائية أو يغلقها."),
        concept_q("Why does a bulb go out when the wire is cut?",
                  "لماذا ينطفئ المصباح عندما يُقطع السلك؟",
                  ["The battery is empty", "The circuit is broken",
                   "The bulb is tired", "The wire is cold"],
                  1, "electricity",
                  "Electricity can no longer flow all the way around.",
                  "الكهرباء لم تعد تستطيع السريان في كل الدائرة.",
                  "Cutting the wire breaks the circuit, so electricity stops flowing.",
                  "قطع السلك يكسر الدائرة، فتتوقف الكهرباء عن السريان."),
        concept_q("Why are electric wires covered in plastic?",
                  "لماذا تُغطى الأسلاك الكهربائية بالبلاستيك؟",
                  ["Plastic is pretty", "Plastic is an insulator and keeps us safe",
                   "Plastic makes wires stronger", "Plastic makes electricity faster"],
                  1, "scientific_reasoning",
                  "Plastic blocks electricity from reaching your hands.",
                  "البلاستيك يمنع الكهرباء من الوصول إلى يديك.",
                  "Plastic is an insulator, so it stops electricity from reaching us.",
                  "البلاستيك عازل، فيمنع الكهرباء من الوصول إلينا."),
    ], ["electricity", "scientific_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("What is current?",
                  "ما التيار الكهربائي؟",
                  ["Electricity flowing through a wire", "A kind of battery",
                   "A switch", "A magnet"],
                  0, "electricity",
                  "It is electricity on the move.",
                  "إنها الكهرباء أثناء تحركها.",
                  "Current is electricity flowing through a wire.",
                  "التيار الكهربائي هو الكهرباء السارية في سلك."),
        concept_q("Which of these is a source of electricity?",
                  "أي مما يلي مصدر للكهرباء؟",
                  ["A battery", "A switch", "A wire", "A bulb"],
                  0, "electricity",
                  "It gives the circuit its energy.",
                  "إنها تعطي الدائرة طاقتها.",
                  "A battery is a source of electricity.",
                  "البطارية مصدر للكهرباء."),
        concept_q("What happens when a switch is open?",
                  "ماذا يحدث عندما يكون المفتاح الكهربائي مفتوحاً؟",
                  ["The circuit is broken and the bulb is off", "The bulb gets brighter",
                   "The battery charges", "Nothing changes"],
                  0, "electricity",
                  "An open switch leaves a gap in the loop.",
                  "المفتاح المفتوح يترك فجوة في الحلقة.",
                  "An open switch breaks the circuit, so the bulb goes off.",
                  "المفتاح المفتوح يكسر الدائرة، فينطفئ المصباح."),
        concept_q("Which of these would make a bulb brighter?",
                  "أي مما يلي يجعل المصباح أكثر سطوعاً؟",
                  ["Adding another battery", "Adding another bulb",
                   "Making the wire longer", "Opening the switch"],
                  0, "electricity",
                  "More energy in the circuit means a brighter bulb.",
                  "طاقة أكبر في الدائرة تعني مصباحاً أكثر سطوعاً.",
                  "Adding another battery gives the bulb more energy.",
                  "إضافة بطارية أخرى تعطي المصباح طاقة أكبر."),
        concept_q("What is static electricity?",
                  "ما الكهرباء الساكنة؟",
                  ["Electricity in a wire", "Electric charge that stays on a surface",
                   "A kind of magnet", "Light from the Sun"],
                  1, "electricity",
                  "Rub a balloon on your hair and it sticks to the wall.",
                  "افرك بالوناً على شعرك وسيلتصق بالجدار.",
                  "Static electricity is electric charge that stays on a surface.",
                  "الكهرباء الساكنة هي شحنة كهربائية تبقى على سطح ما."),
        concept_q("Which of these is an insulator?",
                  "أي مما يلي عازل؟",
                  ["Copper", "Rubber", "Iron", "Steel"],
                  1, "electricity",
                  "It is used to cover wires so they are safe to touch.",
                  "يُستخدم لتغطية الأسلاك حتى تكون آمنة عند لمسها.",
                  "Rubber is an insulator — it blocks electricity.",
                  "المطاط عازل — يمنع مرور الكهرباء."),
    ], ["electricity"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    s01 = quiz_stage(r, 1, [
        concept_q("What do bones do?",
                  "ماذا تفعل العظام؟",
                  ["They support the body and protect organs", "They pump blood",
                   "They help us breathe", "They digest food"],
                  0, "human_body",
                  "Your skeleton is the frame that holds you up.",
                  "هيكلك العظمي هو الإطار الذي يُبقيك منتصباً.",
                  "Bones support the body and protect organs like the brain and heart.",
                  "العظام تدعم الجسم وتحمي أعضاء مثل الدماغ والقلب."),
        concept_q("What pumps blood around the body?",
                  "ما الذي يضخ الدم في جميع أنحاء الجسم؟",
                  ["The heart", "The lungs", "The stomach", "The brain"],
                  0, "human_body",
                  "You can feel it beating in your chest.",
                  "يمكنك أن تشعر بنبضه في صدرك.",
                  "The heart pumps blood around the body.",
                  "القلب يضخ الدم في جميع أنحاء الجسم."),
        concept_q("What do we use to breathe in air?",
                  "ماذا نستخدم لاستنشاق الهواء؟",
                  ["Lungs", "Stomach", "Heart", "Bones"],
                  0, "human_body",
                  "They fill with air every time you breathe in.",
                  "تمتلئان بالهواء كلما استنشقت.",
                  "We breathe in air with our lungs.",
                  "نستنشق الهواء برئتينا."),
        concept_q("Which part of the body controls everything?",
                  "أي جزء من الجسم يتحكم في كل شيء؟",
                  ["The brain", "The heart", "The stomach", "The bones"],
                  0, "human_body",
                  "It tells your arms to move and helps you remember.",
                  "إنه يأمر ذراعيك بالتحرك ويساعدك على التذكر.",
                  "The brain controls the body.",
                  "الدماغ يتحكم في الجسم."),
    ], ["human_body"])

    s02 = puzzle_stage(r, 2, [("1/2", 1, 2), ("2/3", 2, 3),
                              ("3/4", 3, 4), ("5/6", 5, 6)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "In the Body Lab, 1 of 2 lungs was shown in the model. "
                           "2 of 3 muscles in the model were arm muscles. "
                           "3 of 4 bones in the model were long bones. "
                           "5 of 6 teeth in the model were molars. "
                           "Match each fraction to the pie that shows it.",
                           "في مختبر الجسم، ظهرت رئة واحدة من رئتين في النموذج. "
                           "وكانت عضلتان من 3 عضلات في النموذج عضلتَي ذراع. "
                           "وكانت 3 من 4 عظام في النموذج عظاماً طويلة. "
                           "وكانت 5 من 6 أسنان في النموذج أضراساً. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What do muscles do?",
                  "ماذا تفعل العضلات؟",
                  ["They pull bones to move the body", "They pump blood",
                   "They make food", "They protect the brain"],
                  0, "human_body",
                  "Muscles pull on bones to make you move.",
                  "العضلات تسحب العظام لتجعلك تتحرك.",
                  "Muscles pull bones to move the body.",
                  "العضلات تسحب العظام لتحريك الجسم."),
        concept_q("What carries oxygen around the body?",
                  "ما الذي ينقل الأكسجين في جميع أنحاء الجسم؟",
                  ["Blood", "Water", "Air", "Food"],
                  0, "human_body",
                  "The heart pumps it to every part of you.",
                  "القلب يضخه إلى كل جزء منك.",
                  "Blood carries oxygen around the body.",
                  "الدم ينقل الأكسجين في جميع أنحاء الجسم."),
        concept_q("Where does digestion start?",
                  "أين يبدأ الهضم؟",
                  ["In the mouth", "In the stomach", "In the lungs", "In the heart"],
                  0, "human_body",
                  "Your teeth break food into small pieces first.",
                  "أسنانك تكسر الطعام إلى قطع صغيرة أولاً.",
                  "Digestion starts in the mouth, where teeth break food up.",
                  "الهضم يبدأ في الفم، حيث تكسر الأسنان الطعام."),
        concept_q("What do the lungs take from the air?",
                  "ماذا تأخذ الرئتان من الهواء؟",
                  ["Oxygen", "Carbon dioxide", "Water", "Food"],
                  0, "human_body",
                  "Your body needs this gas to live.",
                  "جسمك يحتاج إلى هذا الغاز ليعيش.",
                  "The lungs take oxygen from the air.",
                  "الرئتان تأخذان الأكسجين من الهواء."),
    ], ["human_body"])

    s04 = run_stage(r, 4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6], 5, 350.0,
                    "Catch the even numbers — two lungs, two arms, two legs!",
                    "اجمع الأعداد الزوجية — رئتان وذراعان وساقان!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("How many chambers does the heart have?",
                  "كم حجرة في القلب؟",
                  ["4", "2", "3", "1"],
                  0, "human_body",
                  "Two on the left and two on the right.",
                  "حجرتان على اليسار وحجرتان على اليمين.",
                  "The heart has 4 chambers.",
                  "القلب به 4 حجرات."),
        concept_q("What protects the brain?",
                  "ما الذي يحمي الدماغ؟",
                  ["The skull", "The ribs", "The spine", "The skin"],
                  0, "human_body",
                  "It is the hard bone around your head.",
                  "إنه العظم الصلب حول رأسك.",
                  "The skull protects the brain.",
                  "الجمجمة تحمي الدماغ."),
        concept_q("What do we breathe out?",
                  "ماذا نخرج مع الزفير؟",
                  ["Carbon dioxide", "Oxygen", "Water", "Food"],
                  0, "human_body",
                  "It is the gas your body no longer needs.",
                  "إنه الغاز الذي لم يعد جسمك يحتاجه.",
                  "We breathe out carbon dioxide.",
                  "نخرج ثاني أكسيد الكربون مع الزفير."),
        concept_q("Which organ helps us think and remember?",
                  "أي عضو يساعدنا على التفكير والتذكر؟",
                  ["The brain", "The heart", "The liver", "The stomach"],
                  0, "human_body",
                  "It is inside your skull.",
                  "إنه داخل جمجمتك.",
                  "The brain helps us think, learn and remember.",
                  "الدماغ يساعدنا على التفكير والتعلم والتذكر."),
        concept_q("What do bones and muscles work together to do?",
                  "ماذا تعمل العظام والعضلات معاً؟",
                  ["Move the body", "Pump blood", "Digest food", "Breathe"],
                  0, "human_body",
                  "Muscles pull on bones, and bones move.",
                  "العضلات تسحب العظام، فتتحرك العظام.",
                  "Bones and muscles work together to move the body.",
                  "العظام والعضلات تعملان معاً لتحريك الجسم."),
    ], ["human_body"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why does your heart beat faster when you run?",
                  "لماذا ينبض قلبك أسرع عندما تجري؟",
                  ["Your muscles need more oxygen", "Your heart is tired",
                   "Your blood is cold", "Your lungs stop"],
                  0, "scientific_reasoning",
                  "Running muscles work harder and need more fuel.",
                  "العضلات التي تجري تعمل بجد وتحتاج إلى وقود أكثر.",
                  "Running muscles need more oxygen, so the heart pumps faster to deliver it.",
                  "عضلات الجري تحتاج إلى أكسجين أكثر، فيضخ القلب أسرع ليوصل إليها."),
        concept_q("Why do we need to eat food?",
                  "لماذا نحتاج إلى أكل الطعام؟",
                  ["Food gives energy and helps us grow", "Food makes us sleepy",
                   "Food is fun", "Food makes bones soft"],
                  0, "scientific_reasoning",
                  "Food is fuel for the body, like petrol for a car.",
                  "الطعام وقود للجسم، مثل البنزين للسيارة.",
                  "Food gives us energy and helps us grow.",
                  "الطعام يعطينا الطاقة ويساعدنا على النمو."),
        concept_q("Why do we chew food?",
                  "لماذا نمضغ الطعام؟",
                  ["To break it into small pieces for digestion", "To make it taste bad",
                   "To make it bigger", "To warm it up"],
                  0, "scientific_reasoning",
                  "Small pieces are easier for the stomach to digest.",
                  "القطع الصغيرة أسهل على المعدة في الهضم.",
                  "Chewing breaks food into small pieces so digestion can work.",
                  "المضغ يكسر الطعام إلى قطع صغيرة حتى يعمل الهضم."),
        concept_q("Why do we need bones?",
                  "لماذا نحتاج إلى العظام؟",
                  ["They hold the body up and protect organs", "They pump blood",
                   "They help us think", "They make food"],
                  0, "scientific_reasoning",
                  "Without bones, your body would be a soft pile.",
                  "بدون عظام، سيكون جسمك كومة لينة.",
                  "Bones hold the body up and protect organs like the brain and heart.",
                  "العظام تُبقي الجسم منتصباً وتحمي أعضاء مثل الدماغ والقلب."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("1/4", 1, 4), ("2/4", 2, 4), ("4/4", 4, 4)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many chambers does the heart have in total?",
                                 "كم عدد حجرات القلب في المجموع؟",
                                 ["2", "3", "4", "6"], 2),
                       instruction_override=(
                           "The heart has 4 chambers. "
                           "Match the quarter fractions, then answer: how many chambers does the heart have?",
                           "القلب به 4 حجرات. "
                           "طابق كسور الأرباع، ثم أجب: كم عدد حجرات القلب؟"))

    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 390.0,
                    "Catch the multiples of 3 — three meals a day keep the body going, faster!",
                    "اجمع مضاعفات العدد 3 — ثلاث وجبات في اليوم تُبقي الجسم نشيطاً، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What do bones do?",
                  "ماذا تفعل العظام؟",
                  ["They pump blood", "They support the body and protect organs",
                   "They help us breathe", "They digest food"],
                  1, "human_body",
                  "Your skeleton is the frame that holds you up.",
                  "هيكلك العظمي هو الإطار الذي يُبقيك منتصباً.",
                  "Bones support the body and protect organs like the brain and heart.",
                  "العظام تدعم الجسم وتحمي أعضاء مثل الدماغ والقلب."),
        concept_q("What pumps blood around the body?",
                  "ما الذي يضخ الدم في جميع أنحاء الجسم؟",
                  ["The lungs", "The heart", "The stomach", "The brain"],
                  1, "human_body",
                  "You can feel it beating in your chest.",
                  "يمكنك أن تشعر بنبضه في صدرك.",
                  "The heart pumps blood around the body.",
                  "القلب يضخ الدم في جميع أنحاء الجسم."),
        concept_q("What do muscles do?",
                  "ماذا تفعل العضلات؟",
                  ["They pump blood", "They make food", "They pull bones to move the body",
                   "They protect the brain"],
                  2, "human_body",
                  "Muscles pull on bones to make you move.",
                  "العضلات تسحب العظام لتجعلك تتحرك.",
                  "Muscles pull bones to move the body.",
                  "العضلات تسحب العظام لتحريك الجسم."),
        concept_q("What do the lungs take from the air?",
                  "ماذا تأخذ الرئتان من الهواء؟",
                  ["Carbon dioxide", "Oxygen", "Water", "Food"],
                  1, "human_body",
                  "Your body needs this gas to live.",
                  "جسمك يحتاج إلى هذا الغاز ليعيش.",
                  "The lungs take oxygen from the air.",
                  "الرئتان تأخذان الأكسجين من الهواء."),
        concept_q("How many chambers does the heart have?",
                  "كم حجرة في القلب؟",
                  ["2", "3", "1", "4"],
                  3, "human_body",
                  "Two on the left and two on the right.",
                  "حجرتان على اليسار وحجرتان على اليمين.",
                  "The heart has 4 chambers.",
                  "القلب به 4 حجرات."),
        concept_q("Why does your heart beat faster when you run?",
                  "لماذا ينبض قلبك أسرع عندما تجري؟",
                  ["Your heart is tired", "Your muscles need more oxygen",
                   "Your blood is cold", "Your lungs stop"],
                  1, "scientific_reasoning",
                  "Running muscles work harder and need more fuel.",
                  "العضلات التي تجري تعمل بجد وتحتاج إلى وقود أكثر.",
                  "Running muscles need more oxygen, so the heart pumps faster to deliver it.",
                  "عضلات الجري تحتاج إلى أكسجين أكثر، فيضخ القلب أسرع ليوصل إليها."),
    ], ["human_body", "scientific_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which sense helps you see?",
                  "أي حاسة تساعدك على الرؤية؟",
                  ["Sight", "Hearing", "Taste", "Smell"],
                  0, "human_body",
                  "You use your eyes for this sense.",
                  "تستخدم عينيك في هذه الحاسة.",
                  "Sight helps you see.",
                  "حاسة البصر تساعدك على الرؤية."),
        concept_q("What is the row of bones down your back called?",
                  "ماذا يسمى صف العظام على طول ظهرك؟",
                  ["The spine", "The skull", "The ribs", "The jaw"],
                  0, "human_body",
                  "It is the line of bones down your back.",
                  "إنه صف العظام على طول ظهرك.",
                  "The backbone is called the spine.",
                  "صف العظام على طول ظهرك يسمى العمود الفقري."),
        concept_q("Which organ cleans the blood?",
                  "أي عضو ينقّي الدم؟",
                  ["The kidneys", "The heart", "The lungs", "The stomach"],
                  0, "human_body",
                  "They filter waste out of the blood.",
                  "إنهما تصفّيان الفضلات من الدم.",
                  "The kidneys filter waste out of the blood.",
                  "الكليتان تصفّيان الفضلات من الدم."),
        concept_q("What do we call the tubes that carry blood?",
                  "ماذا نسمي الأنابيب التي تحمل الدم؟",
                  ["Blood vessels", "Nerves", "Bones", "Muscles"],
                  0, "human_body",
                  "The heart pumps blood through them all over the body.",
                  "القلب يضخ الدم عبرها في جميع أنحاء الجسم.",
                  "The tubes that carry blood are called blood vessels.",
                  "الأنابيب التي تحمل الدم تسمى الأوعية الدموية."),
        concept_q("What protects the brain?",
                  "ما الذي يحمي الدماغ؟",
                  ["The ribs", "The skull", "The spine", "The skin"],
                  1, "human_body",
                  "It is the hard bone around your head.",
                  "إنه العظم الصلب حول رأسك.",
                  "The skull protects the brain.",
                  "الجمجمة تحمي الدماغ."),
        concept_q("What do we breathe out?",
                  "ماذا نخرج مع الزفير؟",
                  ["Oxygen", "Carbon dioxide", "Water", "Food"],
                  1, "human_body",
                  "It is the gas your body no longer needs.",
                  "إنه الغاز الذي لم يعد جسمك يحتاجه.",
                  "We breathe out carbon dioxide.",
                  "نخرج ثاني أكسيد الكربون مع الزفير."),
    ], ["human_body"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    s01 = quiz_stage(r, 1, [
        concept_q("What is a fair test?",
                  "ما الاختبار العادل؟",
                  ["A test where only one thing changes", "A test where everything changes",
                   "A test with no plan", "A test with no result"],
                  0, "experiment_design",
                  "If everything changes, you cannot tell what caused the result.",
                  "إذا تغير كل شيء، لا يمكنك معرفة ما سبب النتيجة.",
                  "A fair test changes only one thing and keeps everything else the same.",
                  "الاختبار العادل يغيّر شيئاً واحداً فقط ويُبقي كل شيء آخر كما هو."),
        concept_q("What is a variable?",
                  "ما المتغير؟",
                  ["Something that can change in an experiment", "Something that never changes",
                   "A result", "A tool"],
                  0, "experiment_design",
                  "The amount of water, the light, the temperature — these can all change.",
                  "كمية الماء والضوء ودرجة الحرارة — كلها يمكن أن تتغير.",
                  "A variable is something that can change in an experiment.",
                  "المتغير شيء يمكن أن يتغير في التجربة."),
        concept_q("What do scientists measure in an experiment?",
                  "ماذا يقيس العلماء في التجربة؟",
                  ["What changes", "What they like", "The colour of the sky", "Nothing"],
                  0, "experiment_design",
                  "They measure the thing they expect to change.",
                  "إنهم يقيسون الشيء الذي يتوقعون تغيره.",
                  "Scientists measure what changes in the experiment.",
                  "العلماء يقيسون ما يتغير في التجربة."),
        concept_q("Why do scientists repeat experiments?",
                  "لماذا يكرر العلماء التجارب؟",
                  ["To check the results are reliable", "To waste time",
                   "To make more mess", "To use more tools"],
                  0, "experiment_design",
                  "One result could be a mistake; repeated results can be trusted.",
                  "نتيجة واحدة قد تكون خطأ؛ أما النتائج المتكررة فيمكن الوثوق بها.",
                  "Scientists repeat experiments to check their results are reliable.",
                  "العلماء يكررون التجارب للتحقق من أن نتائجهم موثوقة."),
    ], ["experiment_design"])

    s02 = puzzle_stage(r, 2, [("3/4", 3, 4), ("1/2", 1, 2),
                              ("2/6", 2, 6), ("5/6", 5, 6)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "In the Experiment Station, 3 of 4 results were the same. "
                           "1 of 2 groups was the control group. "
                           "2 of 6 measurements were wrong. "
                           "5 of 6 plants in the test grew taller. "
                           "Match each fraction to the pie that shows it.",
                           "في محطة التجارب، كانت 3 من 4 نتائج متشابهة. "
                           "وكانت مجموعة واحدة من مجموعتين هي المجموعة الضابطة. "
                           "وكان قياسان من 6 قياسات خاطئين. "
                           "ونمت 5 من 6 نباتات في الاختبار أطول. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What is the thing you change on purpose called?",
                  "ماذا يسمى الشيء الذي تغيّره عن قصد؟",
                  ["The independent variable", "The result", "The control", "The conclusion"],
                  0, "experiment_design",
                  "It is the one thing you choose to change in a fair test.",
                  "إنه الشيء الوحيد الذي تختار تغييره في الاختبار العادل.",
                  "The thing you change on purpose is the independent variable.",
                  "الشيء الذي تغيّره عن قصد يسمى المتغير المستقل."),
        concept_q("What is the thing you measure called?",
                  "ماذا يسمى الشيء الذي تقيسه؟",
                  ["The dependent variable", "The independent variable",
                   "The control", "The prediction"],
                  0, "experiment_design",
                  "It is the result that depends on what you changed.",
                  "إنها النتيجة التي تعتمد على ما غيّرته.",
                  "The thing you measure is the dependent variable.",
                  "الشيء الذي تقيسه يسمى المتغير التابع."),
        concept_q("What stays the same in a fair test?",
                  "ما الذي يبقى كما هو في الاختبار العادل؟",
                  ["All the other variables", "The result", "Nothing", "The prediction"],
                  0, "experiment_design",
                  "Only one thing changes; everything else is kept the same.",
                  "شيء واحد فقط يتغير؛ وكل شيء آخر يبقى كما هو.",
                  "In a fair test, all the other variables stay the same.",
                  "في الاختبار العادل، تبقى كل المتغيرات الأخرى كما هي."),
        concept_q("What is a control group?",
                  "ما المجموعة الضابطة؟",
                  ["A group you do not change, for comparison", "A group with the most plants",
                   "A group that always wins", "A group with no scientist"],
                  0, "experiment_design",
                  "You compare the changed group with the unchanged group.",
                  "تقارن المجموعة المُغيَّرة بالمجموعة غير المُغيَّرة.",
                  "A control group is a group you do not change, so you can compare it with the tested group.",
                  "المجموعة الضابطة مجموعة لا تغيّرها، لتقارنها بالمجموعة المُختبَرة."),
    ], ["experiment_design"])

    s04 = run_stage(r, 4, "multiple_of_5", [5, 7, 10, 3, 15, 8, 20, 11, 25, 6, 30, 9],
                    5, 370.0,
                    "Catch the multiples of 5 — five careful measurements!",
                    "اجمع مضاعفات العدد 5 — خمسة قياسات دقيقة!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("What should you do after collecting results?",
                  "ماذا يجب أن تفعل بعد جمع النتائج؟",
                  ["Record them and look for a pattern", "Throw them away",
                   "Hide them", "Guess a new result"],
                  0, "experiment_design",
                  "Good scientists write results down and study them.",
                  "العلماء الجيدون يكتبون النتائج ويدرسونها.",
                  "Record your results and look for a pattern.",
                  "سجّل نتائجك وابحث عن نمط فيها."),
        concept_q("What is a conclusion?",
                  "ما الاستنتاج؟",
                  ["What the results tell you", "The first guess",
                   "The tools you used", "The question you asked"],
                  0, "experiment_design",
                  "It is the answer your results give you.",
                  "إنه الجواب الذي تعطيك إياه نتائجك.",
                  "A conclusion is what the results tell you.",
                  "الاستنتاج هو ما تخبرك به النتائج."),
        concept_q("Why do scientists write down every measurement?",
                  "لماذا يكتب العلماء كل قياس؟",
                  ["So others can check their work", "To fill pages",
                   "To make the experiment longer", "To hide mistakes"],
                  0, "experiment_design",
                  "Science is shared — others must be able to check it.",
                  "العلم يُشارَك — يجب أن يستطيع الآخرون التحقق منه.",
                  "Scientists write measurements down so others can check their work.",
                  "العلماء يكتبون القياسات ليستطيع الآخرون التحقق من عملهم."),
        concept_q("Which graph is best for showing how a plant grew over 10 days?",
                  "أي رسم بياني أفضل لعرض نمو نبات على مدى 10 أيام؟",
                  ["A line graph", "A pie chart", "A bar chart of colours", "A picture"],
                  0, "experiment_design",
                  "A line shows change over time.",
                  "الخط يوضح التغير مع مرور الوقت.",
                  "A line graph shows how something changes over time.",
                  "الرسم البياني الخطي يوضح كيف يتغير شيء ما مع مرور الوقت."),
        concept_q("What is a hypothesis?",
                  "ما الفرضية؟",
                  ["An idea you can test", "A proven fact", "A tool", "A result"],
                  0, "experiment_design",
                  "It is a smart guess you can test with an experiment.",
                  "إنها تخمين ذكي يمكنك اختباره بتجربة.",
                  "A hypothesis is an idea you can test.",
                  "الفرضية فكرة يمكنك اختبارها."),
    ], ["experiment_design"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why must only one variable change in a fair test?",
                  "لماذا يجب أن يتغير متغير واحد فقط في الاختبار العادل؟",
                  ["So you know what caused the result", "To make the test shorter",
                   "To use fewer tools", "To make it fun"],
                  0, "scientific_reasoning",
                  "If two things change, you cannot tell which one caused the result.",
                  "إذا تغير شيئان، لا يمكنك معرفة أيهما سبب النتيجة.",
                  "Changing only one variable tells you what caused the result.",
                  "تغيير متغير واحد فقط يخبرك بما سبب النتيجة."),
        concept_q("Why do scientists use a control group?",
                  "لماذا يستخدم العلماء مجموعة ضابطة؟",
                  ["To compare and see the real effect", "To make the test harder",
                   "To use more plants", "To win a prize"],
                  0, "scientific_reasoning",
                  "Without a comparison, you cannot tell if your change did anything.",
                  "بدون مقارنة، لا يمكنك معرفة ما إذا كان تغييرك قد أحدث أي أثر.",
                  "A control group lets you compare and see the real effect of your change.",
                  "المجموعة الضابطة تتيح لك المقارنة ورؤية الأثر الحقيقي لتغييرك."),
        concept_q("Why is it important to measure carefully?",
                  "لماذا من المهم القياس بدقة؟",
                  ["Wrong measurements give wrong conclusions", "Measuring is fun",
                   "Tools are expensive", "Scientists like numbers"],
                  0, "scientific_reasoning",
                  "Conclusions are only as good as the measurements behind them.",
                  "الاستنتاجات جيدة بقدر جودة القياسات التي تستند إليها.",
                  "Wrong measurements lead to wrong conclusions.",
                  "القياسات الخاطئة تؤدي إلى استنتاجات خاطئة."),
        concept_q("Why do scientists share their results?",
                  "لماذا يشارك العلماء نتائجهم؟",
                  ["So others can test and learn from them", "To show off",
                   "To hide mistakes", "To win prizes"],
                  0, "scientific_reasoning",
                  "Science grows when everyone can check and build on results.",
                  "العلم ينمو عندما يستطيع الجميع التحقق من النتائج والبناء عليها.",
                  "Sharing results lets others test them and learn from them.",
                  "مشاركة النتائج تتيح للآخرين اختبارها والتعلم منها."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("2/4", 2, 4), ("3/4", 3, 4), ("4/4", 4, 4)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many quarters of the results were the same?",
                                 "كم ربعاً من النتائج كان متشابهاً؟",
                                 ["2", "3", "4", "1"], 2),
                       instruction_override=(
                           "In the test, 4 of 4 results were the same. "
                           "Match the quarter fractions, then answer: how many quarters is that?",
                           "في الاختبار، كانت 4 من 4 نتائج متشابهة. "
                           "طابق كسور الأرباع، ثم أجب: كم ربعاً هذا؟"))

    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 410.0,
                    "Catch the multiples of 3 — three repeats make a result you can trust, faster!",
                    "اجمع مضاعفات العدد 3 — ثلاثة تكرارات تصنع نتيجة موثوقة، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What is a fair test?",
                  "ما الاختبار العادل؟",
                  ["A test where everything changes", "A test where only one thing changes",
                   "A test with no plan", "A test with no result"],
                  1, "experiment_design",
                  "If everything changes, you cannot tell what caused the result.",
                  "إذا تغير كل شيء، لا يمكنك معرفة ما سبب النتيجة.",
                  "A fair test changes only one thing and keeps everything else the same.",
                  "الاختبار العادل يغيّر شيئاً واحداً فقط ويُبقي كل شيء آخر كما هو."),
        concept_q("What is the thing you change on purpose called?",
                  "ماذا يسمى الشيء الذي تغيّره عن قصد؟",
                  ["The result", "The independent variable", "The control", "The conclusion"],
                  1, "experiment_design",
                  "It is the one thing you choose to change in a fair test.",
                  "إنه الشيء الوحيد الذي تختار تغييره في الاختبار العادل.",
                  "The thing you change on purpose is the independent variable.",
                  "الشيء الذي تغيّره عن قصد يسمى المتغير المستقل."),
        concept_q("What is the thing you measure called?",
                  "ماذا يسمى الشيء الذي تقيسه؟",
                  ["The independent variable", "The dependent variable",
                   "The control", "The prediction"],
                  1, "experiment_design",
                  "It is the result that depends on what you changed.",
                  "إنها النتيجة التي تعتمد على ما غيّرته.",
                  "The thing you measure is the dependent variable.",
                  "الشيء الذي تقيسه يسمى المتغير التابع."),
        concept_q("What is a conclusion?",
                  "ما الاستنتاج؟",
                  ["The first guess", "What the results tell you",
                   "The tools you used", "The question you asked"],
                  1, "experiment_design",
                  "It is the answer your results give you.",
                  "إنه الجواب الذي تعطيك إياه نتائجك.",
                  "A conclusion is what the results tell you.",
                  "الاستنتاج هو ما تخبرك به النتائج."),
        concept_q("What is a hypothesis?",
                  "ما الفرضية؟",
                  ["A proven fact", "An idea you can test", "A tool", "A result"],
                  1, "experiment_design",
                  "It is a smart guess you can test with an experiment.",
                  "إنها تخمين ذكي يمكنك اختبارها بتجربة.",
                  "A hypothesis is an idea you can test.",
                  "الفرضية فكرة يمكنك اختبارها."),
        concept_q("Why do scientists repeat experiments?",
                  "لماذا يكرر العلماء التجارب؟",
                  ["To waste time", "To check the results are reliable",
                   "To make more mess", "To use more tools"],
                  1, "experiment_design",
                  "One result could be a mistake; repeated results can be trusted.",
                  "نتيجة واحدة قد تكون خطأ؛ أما النتائج المتكررة فيمكن الوثوق بها.",
                  "Scientists repeat experiments to check their results are reliable.",
                  "العلماء يكررون التجارب للتحقق من أن نتائجهم موثوقة."),
    ], ["experiment_design"])

    s10 = quiz_stage(r, 10, [
        concept_q("What is the first step of an experiment?",
                  "ما الخطوة الأولى في التجربة؟",
                  ["Ask a question", "Write a conclusion", "Buy tools", "Tell everyone"],
                  0, "scientific_method",
                  "Every experiment starts with something you want to find out.",
                  "كل تجربة تبدأ بشيء تريد اكتشافه.",
                  "An experiment starts with a question.",
                  "التجربة تبدأ بسؤال."),
        concept_q("What does 'repeatable' mean?",
                  "ماذا تعني كلمة «قابل للتكرار»؟",
                  ["Others can do the same test and get similar results",
                   "The test is long", "The test is fun", "The test uses many tools"],
                  0, "scientific_method",
                  "Good science works again when someone else tries it.",
                  "العلم الجيد يعمل مرة أخرى عندما يجربه شخص آخر.",
                  "Repeatable means others can do the same test and get similar results.",
                  "قابل للتكرار يعني أن الآخرين يستطيعون إجراء الاختبار نفسه والحصول على نتائج مشابهة."),
        concept_q("A scientist tests 3 types of soil. What must stay the same?",
                  "عالِمة تختبر 3 أنواع من التربة. ماذا يجب أن يبقى كما هو؟",
                  ["The amount of water and light", "The type of soil",
                   "The results", "The plants"],
                  0, "experiment_design",
                  "Only the soil changes — everything else stays the same.",
                  "التربة فقط هي التي تتغير — وكل شيء آخر يبقى كما هو.",
                  "The amount of water and light must stay the same for a fair test.",
                  "يجب أن تبقى كمية الماء والضوء كما هي لاختبار عادل."),
        concept_q("Which is a good conclusion?",
                  "أي مما يلي استنتاج جيد؟",
                  ["Plants in sunlight grew taller than plants in shade",
                   "Plants are nice", "The Sun is hot", "I like plants"],
                  0, "experiment_design",
                  "A good conclusion says what the results showed.",
                  "الاستنتاج الجيد يقول ما أظهرته النتائج.",
                  "A good conclusion reports what the results showed.",
                  "الاستنتاج الجيد يذكر ما أظهرته النتائج."),
        concept_q("Why must only one variable change in a fair test?",
                  "لماذا يجب أن يتغير متغير واحد فقط في الاختبار العادل؟",
                  ["To make the test shorter", "So you know what caused the result",
                   "To use fewer tools", "To make it fun"],
                  1, "scientific_reasoning",
                  "If two things change, you cannot tell which one caused the result.",
                  "إذا تغير شيئان، لا يمكنك معرفة أيهما سبب النتيجة.",
                  "Changing only one variable tells you what caused the result.",
                  "تغيير متغير واحد فقط يخبرك بما سبب النتيجة."),
        concept_q("What should you do after collecting results?",
                  "ماذا يجب أن تفعل بعد جمع النتائج؟",
                  ["Throw them away", "Record them and look for a pattern",
                   "Hide them", "Guess a new result"],
                  1, "experiment_design",
                  "Good scientists write results down and study them.",
                  "العلماء الجيدون يكتبون النتائج ويدرسونها.",
                  "Record your results and look for a pattern.",
                  "سجّل نتائجك وابحث عن نمط فيها."),
    ], ["scientific_method", "experiment_design", "scientific_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    s01 = quiz_stage(r, 1, [
        concept_q("What is a simple machine?",
                  "ما الآلة البسيطة؟",
                  ["A tool that makes work easier", "A robot", "A computer", "An engine"],
                  0, "scientific_reasoning",
                  "A seesaw, a ramp and a pulley are all simple machines.",
                  "الأرجوحة المتوازنة والمنحدر والبكرة كلها آلات بسيطة.",
                  "A simple machine is a tool that makes work easier.",
                  "الآلة البسيطة أداة تجعل العمل أسهل."),
        concept_q("Which of these is a lever?",
                  "أي مما يلي رافعة؟",
                  ["A seesaw", "A wheel", "A rope", "A screw"],
                  0, "scientific_reasoning",
                  "It turns around a pivot to lift something.",
                  "إنها تدور حول نقطة ارتكاز لرفع شيء ما.",
                  "A seesaw is a lever — it turns around a pivot.",
                  "الأرجوحة المتوازنة رافعة — تدور حول نقطة ارتكاز."),
        concept_q("Which simple machine helps lift heavy things with a rope?",
                  "أي آلة بسيطة تساعد على رفع الأشياء الثقيلة بحبل؟",
                  ["A pulley", "A lever", "A wedge", "A screw"],
                  0, "scientific_reasoning",
                  "It is a wheel with a rope running over it.",
                  "إنها عجلة يمر عليها حبل.",
                  "A pulley is a wheel with a rope over it, used to lift heavy things.",
                  "البكرة عجلة يمر عليها حبل، وتُستخدم لرفع الأشياء الثقيلة."),
        concept_q("What does a wheel and axle do?",
                  "ماذا يفعل العجل والمحور؟",
                  ["It helps things move and turn", "It cuts things",
                   "It lifts water", "It makes light"],
                  0, "scientific_reasoning",
                  "Think of a bicycle wheel or a door handle.",
                  "فكّر في عجلة دراجة أو مقبض باب.",
                  "A wheel and axle helps things move and turn.",
                  "العجل والمحور يساعدان الأشياء على الحركة والدوران."),
    ], ["scientific_reasoning"])

    s02 = puzzle_stage(r, 2, [("1/2", 1, 2), ("3/4", 3, 4),
                              ("2/3", 2, 3), ("5/6", 5, 6)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "At the Machine Observatory, 1 of 2 levers lifted the load. "
                           "3 of 4 wheels turned smoothly. "
                           "2 of 3 pulleys held the weight. "
                           "5 of 6 machines in the station were working. "
                           "Match each fraction to the pie that shows it.",
                           "في مرصد الآلات، رفعت رافعة واحدة من رافعتين الحمل. "
                           "ودارت 3 من 4 عجلات بسلاسة. "
                           "وتحملت بكرتان من 3 بكرات الوزن. "
                           "وكانت 5 من 6 آلات في المحطة تعمل. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Which simple machine is a ramp?",
                  "أي آلة بسيطة هي المنحدر؟",
                  ["An inclined plane", "A lever", "A pulley", "A wedge"],
                  0, "scientific_reasoning",
                  "It is a flat surface that slopes upwards.",
                  "إنه سطح مستوٍ يميل إلى الأعلى.",
                  "A ramp is an inclined plane.",
                  "المنحدر سطح مائل."),
        concept_q("What does a screw do?",
                  "ماذا يفعل البرغي؟",
                  ["It holds things together", "It cuts wood", "It lifts water", "It makes sound"],
                  0, "scientific_reasoning",
                  "Turn it and it fastens two pieces together.",
                  "أدره فيثبّت قطعتين معاً.",
                  "A screw holds things together.",
                  "البرغي يثبّت الأشياء معاً."),
        concept_q("Which simple machine splits things apart?",
                  "أي آلة بسيطة تشق الأشياء؟",
                  ["A wedge", "A pulley", "A wheel", "A lever"],
                  0, "scientific_reasoning",
                  "Think of an axe or a knife.",
                  "فكّر في الفأس أو السكين.",
                  "A wedge splits things apart.",
                  "الإسفين يشق الأشياء."),
        concept_q("What is an invention?",
                  "ما الاختراع؟",
                  ["A new tool or machine someone creates", "An old machine",
                   "A kind of experiment", "A star"],
                  0, "scientific_reasoning",
                  "Someone thinks of it, builds it and tests it.",
                  "شخص ما يفكر فيه ويبنيه ويختبره.",
                  "An invention is a new tool or machine someone creates.",
                  "الاختراع أداة أو آلة جديدة يبتكرها شخص ما."),
    ], ["scientific_reasoning"])

    s04 = run_stage(r, 4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6], 5, 400.0,
                    "Catch the even numbers — machines work in pairs of gears!",
                    "اجمع الأعداد الزوجية — الآلات تعمل في أزواج من التروس!",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which simple machine would help you move a heavy box up to a truck?",
                  "أي آلة بسيطة تساعدك على نقل صندوق ثقيل إلى شاحنة؟",
                  ["A ramp", "A screw", "A wedge", "A pulley"],
                  0, "scientific_reasoning",
                  "Roll or slide the box up the slope instead of lifting it.",
                  "دحرج الصندوق أو اسحبه على المنحدر بدلاً من رفعه.",
                  "A ramp lets you slide the heavy box up instead of lifting it.",
                  "المنحدر يتيح لك انزلاق الصندوق الثقيل إلى الأعلى بدلاً من رفعه."),
        concept_q("What force does a lever help you overcome?",
                  "ما القوة التي تساعدك الرافعة على التغلب عليها؟",
                  ["Gravity", "Friction", "Magnetism", "Sound"],
                  0, "forces",
                  "Lifting means working against the pull of Earth.",
                  "الرفع يعني العمل ضد سحب الأرض.",
                  "A lever helps you lift against gravity.",
                  "الرافعة تساعدك على الرفع ضد الجاذبية."),
        concept_q("What is the load in a lever?",
                  "ما الحمل في الرافعة؟",
                  ["The thing you are lifting", "The lever itself",
                   "The pivot", "The force you push with"],
                  0, "scientific_reasoning",
                  "It is the heavy thing you want to move.",
                  "إنه الشيء الثقيل الذي تريد تحريكه.",
                  "The load is the thing you are lifting.",
                  "الحمل هو الشيء الذي ترفعه."),
        concept_q("What is the pivot of a lever called?",
                  "ماذا يسمى محور ارتكاز الرافعة؟",
                  ["The fulcrum", "The load", "The effort", "The wheel"],
                  0, "scientific_reasoning",
                  "The lever turns around this point.",
                  "الرافعة تدور حول هذه النقطة.",
                  "The pivot of a lever is called the fulcrum.",
                  "محور ارتكاز الرافعة يسمى نقطة الارتكاز."),
        concept_q("Which of these uses a wheel and axle?",
                  "أي مما يلي يستخدم العجل والمحور؟",
                  ["A bicycle", "A knife", "A screw", "A ramp"],
                  0, "scientific_reasoning",
                  "Its wheels turn around their axles.",
                  "عجلاتها تدور حول محاورها.",
                  "A bicycle uses wheels and axles.",
                  "الدراجة تستخدم العجلات والمحاور."),
    ], ["scientific_reasoning", "forces"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why does a ramp make lifting easier?",
                  "لماذا يجعل المنحدر الرفع أسهل؟",
                  ["It spreads the work over a longer distance", "It makes the box lighter",
                   "It removes gravity", "It pushes the box"],
                  0, "scientific_reasoning",
                  "A long gentle slope is easier than a short steep lift.",
                  "المنحدر الطويل اللطيف أسهل من الرفع القصير الحاد.",
                  "A ramp spreads the work over a longer distance, so each push is easier.",
                  "المنحدر يوزع العمل على مسافة أطول، فيكون كل دفع أسهل."),
        concept_q("Why do pulleys help lift heavy loads?",
                  "لماذا تساعد البكرات على رفع الأحمال الثقيلة؟",
                  ["They change the direction of the force and share the load",
                   "They make the load lighter", "They remove friction", "They use electricity"],
                  0, "scientific_reasoning",
                  "Pulling down is easier than lifting up, and more ropes share the weight.",
                  "السحب إلى الأسفل أسهل من الرفع إلى الأعلى، والحبال الأكثر تتقاسم الوزن.",
                  "Pulleys change the direction of the force and share the load between ropes.",
                  "البكرات تغيّر اتجاه القوة وتتقاسم الحمل بين الحبال."),
        concept_q("Why is a wedge sharp?",
                  "لماذا يكون الإسفين حاداً؟",
                  ["To split things apart with less force", "To look nice",
                   "To be heavy", "To float"],
                  0, "scientific_reasoning",
                  "A sharp edge pushes into things and splits them.",
                  "الحافة الحادة تدخل في الأشياء وتشقها.",
                  "A sharp wedge splits things apart with less force.",
                  "الإسفين الحاد يشق الأشياء بقوة أقل."),
        concept_q("Why do scientists test their inventions?",
                  "لماذا يختبر العلماء اختراعاتهم؟",
                  ["To find problems and make them better", "To break them",
                   "To show off", "To use more materials"],
                  0, "scientific_reasoning",
                  "Testing shows what works and what needs fixing.",
                  "الاختبار يوضح ما يعمل وما يحتاج إلى إصلاح.",
                  "Scientists test inventions to find problems and make them better.",
                  "العلماء يختبرون الاختراعات لاكتشاف المشاكل وتحسينها."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("5/6", 5, 6)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the machines were working?",
                                 "كم سدساً من الآلات كان يعمل؟",
                                 ["2", "3", "5", "6"], 2),
                       instruction_override=(
                           "At the station, 5 of 6 machines were working. "
                           "Match the sixths, then answer: how many sixths is that?",
                           "في المحطة، كانت 5 من 6 آلات تعمل. "
                           "طابق الأسداس، ثم أجب: كم سدساً هذا؟"))

    s08 = run_stage(r, 8, "multiple_of_5", [5, 3, 10, 7, 15, 4, 20, 9, 25, 6, 30, 8],
                    6, 440.0,
                    "Catch the multiples of 5 — five machines, five stars, faster!",
                    "اجمع مضاعفات العدد 5 — خمس آلات وخمس نجوم، وأسرع!",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which state of matter is steam?",
                  "البخار ماء في أي حالة؟",
                  ["Liquid", "Gas", "Solid", "Ice"],
                  1, "matter_states",
                  "Steam rises into the air and spreads out.",
                  "البخار يصعد في الهواء وينتشر.",
                  "Steam is water as a gas.",
                  "البخار ماء في حالة غازية."),
        concept_q("What force pulls the Moon around Earth?",
                  "ما القوة التي تسحب القمر حول الأرض؟",
                  ["Friction", "Gravity", "Magnetism", "Light"],
                  1, "forces",
                  "Earth's pull holds the Moon in orbit.",
                  "سحب الأرض يُبقي القمر في مداره.",
                  "Gravity pulls the Moon around Earth.",
                  "الجاذبية تسحب القمر حول الأرض."),
        concept_q("Which planet is closest to the Sun?",
                  "أي كوكب أقرب إلى الشمس؟",
                  ["Venus", "Earth", "Mercury", "Mars"],
                  2, "earth_space",
                  "It is the smallest planet too.",
                  "إنه أصغر كوكب أيضاً.",
                  "Mercury is the closest planet to the Sun.",
                  "عطارد هو أقرب كوكب إلى الشمس."),
        concept_q("What does a fair test change?",
                  "ماذا يغيّر الاختبار العادل؟",
                  ["Everything", "Only one thing", "Nothing", "The results"],
                  1, "experiment_design",
                  "If everything changes, you cannot tell what caused the result.",
                  "إذا تغير كل شيء، لا يمكنك معرفة ما سبب النتيجة.",
                  "A fair test changes only one thing.",
                  "الاختبار العادل يغيّر شيئاً واحداً فقط."),
        concept_q("What do plants need to make food?",
                  "ماذا تحتاج النباتات لصنع الغذاء؟",
                  ["Toys and books", "Sunlight, water and air", "Darkness", "Ice"],
                  1, "living_things",
                  "Plants make their own food from light, water and air.",
                  "النباتات تصنع غذاءها بنفسها من الضوء والماء والهواء.",
                  "Plants need sunlight, water and air to make their food.",
                  "تحتاج النباتات إلى ضوء الشمس والماء والهواء لصنع غذائها."),
        concept_q("Which simple machine is a seesaw?",
                  "أي آلة بسيطة هي الأرجوحة المتوازنة؟",
                  ["A pulley", "A lever", "A wheel", "A wedge"],
                  1, "scientific_reasoning",
                  "It turns around a pivot to lift something.",
                  "إنها تدور حول نقطة ارتكاز لرفع شيء ما.",
                  "A seesaw is a lever — it turns around a pivot.",
                  "الأرجوحة المتوازنة رافعة — تدور حول نقطة ارتكاز."),
    ], ["matter_states", "forces", "earth_space", "experiment_design",
        "living_things", "scientific_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which state of matter is steam?",
                  "البخار ماء في أي حالة؟",
                  ["Gas", "Solid", "Liquid", "Ice"],
                  0, "matter_states",
                  "Steam rises into the air and spreads out.",
                  "البخار يصعد في الهواء وينتشر.",
                  "Steam is water as a gas.",
                  "البخار ماء في حالة غازية."),
        concept_q("What force pulls the Moon around Earth?",
                  "ما القوة التي تسحب القمر حول الأرض؟",
                  ["Gravity", "Friction", "Magnetism", "Light"],
                  0, "forces",
                  "Earth's pull holds the Moon in orbit.",
                  "سحب الأرض يُبقي القمر في مداره.",
                  "Gravity pulls the Moon around Earth.",
                  "الجاذبية تسحب القمر حول الأرض."),
        concept_q("Which planet is closest to the Sun?",
                  "أي كوكب أقرب إلى الشمس؟",
                  ["Mercury", "Venus", "Earth", "Mars"],
                  0, "earth_space",
                  "It is the smallest planet too.",
                  "إنه أصغر كوكب أيضاً.",
                  "Mercury is the closest planet to the Sun.",
                  "عطارد هو أقرب كوكب إلى الشمس."),
        concept_q("What does a fair test change?",
                  "ماذا يغيّر الاختبار العادل؟",
                  ["Only one thing", "Everything", "Nothing", "The results"],
                  0, "experiment_design",
                  "If everything changes, you cannot tell what caused the result.",
                  "إذا تغير كل شيء، لا يمكنك معرفة ما سبب النتيجة.",
                  "A fair test changes only one thing.",
                  "الاختبار العادل يغيّر شيئاً واحداً فقط."),
        concept_q("What do plants need to make food?",
                  "ماذا تحتاج النباتات لصنع الغذاء؟",
                  ["Sunlight, water and air", "Toys and books", "Darkness", "Ice"],
                  0, "living_things",
                  "Plants make their own food from light, water and air.",
                  "النباتات تصنع غذاءها بنفسها من الضوء والماء والهواء.",
                  "Plants need sunlight, water and air to make their food.",
                  "تحتاج النباتات إلى ضوء الشمس والماء والهواء لصنع غذائها."),
        concept_q("Which simple machine is a seesaw?",
                  "أي آلة بسيطة هي الأرجوحة المتوازنة؟",
                  ["A lever", "A pulley", "A wheel", "A wedge"],
                  0, "scientific_reasoning",
                  "It turns around a pivot to lift something.",
                  "إنها تدور حول نقطة ارتكاز لرفع شيء ما.",
                  "A seesaw is a lever — it turns around a pivot.",
                  "الأرجوحة المتوازنة رافعة — تدور حول نقطة ارتكاز."),
    ], ["matter_states", "forces", "earth_space", "experiment_design",
        "living_things", "scientific_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ emitters
BUILDERS = {2: region2, 3: region3, 4: region4, 5: region5,
            6: region6, 7: region7, 8: region8, 9: region9, 10: region10}


def _fmt_l10n_entry(key, val):
    return '%s: {"ar": %s, "en": %s}' % (
        json.dumps(key, ensure_ascii=False),
        json.dumps(val["ar"], ensure_ascii=False),
        json.dumps(val["en"], ensure_ascii=False))


def main():
    all_stages = []
    for r in range(2, 11):
        meta = REGIONS[r]
        L("REGION.SCIENCE.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.SCIENCE.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "science_r%d_s%02d" % (r, i)
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.SCIENCE.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "science", "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # Merge locales (existing keys untouched; abort on collision with different text).
    l10n_path = os.path.join(ROOT, "data", "l10n.json")
    with open(l10n_path, encoding="utf-8") as f:
        existing = json.load(f)
    n_before = len(existing)
    for k, v in L10N.items():
        if k in existing:
            assert existing[k] == v, "locale collision with different text: %s" % k
    existing.update(L10N)
    lines = ["{"]
    for i, k in enumerate(sorted(existing.keys())):
        comma = "," if i < len(existing) - 1 else ""
        lines.append(_fmt_l10n_entry(k, existing[k]) + comma)
    lines.append("}")
    with open(l10n_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("l10n: %d existing + %d new = %d keys" % (
        n_before, len(L10N), len(existing)))
    # Update data/kingdoms.json: append the 9 new region entries to the
    # science kingdom, preserving the file's compact single-line style.
    kingdoms_path = os.path.join(ROOT, "data", "kingdoms.json")
    with open(kingdoms_path, encoding="utf-8") as f:
        kingdoms = json.load(f)
    science = None
    for k in kingdoms["kingdoms"]:
        if k["kingdom_id"] == "science":
            science = k
            break
    assert science is not None, "science kingdom missing from kingdoms.json"
    assert [reg["region_id"] for reg in science["regions"]] == ["discovery_lab"], \
        "science regions already updated: %s" % [reg["region_id"] for reg in science["regions"]]
    for r in range(2, 11):
        meta = REGIONS[r]
        science["regions"].append({
            "background": "bg_%s" % meta["id"],
            "desc_key": "REGION.SCIENCE.R%d.DESC" % r,
            "medallion": "region_%s" % meta["id"],
            "name_key": "REGION.SCIENCE.R%d.NAME" % r,
            "region_id": meta["id"]})
    assert [reg["region_id"] for reg in science["regions"]] == \
        ["discovery_lab"] + [REGIONS[r]["id"] for r in range(2, 11)], \
        "science region order broken"
    with open(kingdoms_path, "w", encoding="utf-8") as f:
        f.write(json.dumps(kingdoms, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":")) + "\n")
    print("kingdoms.json: science now lists %d regions" % len(science["regions"]))
    # Global sanity: unique stage ids across the whole project, every
    # referenced locale key exists.
    project_ids = []
    for kdir in ("math", "science"):
        d = os.path.join(ROOT, "data", "kingdoms", kdir)
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".json"):
                with open(os.path.join(d, fn), encoding="utf-8") as f:
                    doc = json.load(f)
                project_ids += [st["stage_id"] for st in doc["stages"]]
    assert len(set(project_ids)) == len(project_ids), "duplicate stage id in project"
    print("project stage ids unique: %d total" % len(project_ids))
    ids = [st["stage_id"] for st in all_stages]
    assert len(set(ids)) == len(ids) == 90, "stage id problem"
    for st in all_stages:
        for lk in st["locale_keys"].values():
            assert lk in existing, "missing locale key %s" % lk
        content = st.get("content", {})
        for q in content.get("questions", []):
            for kk in ("text_key", "hint_key", "explanation_key"):
                assert q[kk] in existing, "missing key %s" % q[kk]
            assert q["options"][q["correct_index"]] is not None
        if "rule_key" in content:
            assert content["rule_key"] in existing
        fu = content.get("followup", {})
        if fu:
            assert fu["text_key"] in existing
    print("OK: 90 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

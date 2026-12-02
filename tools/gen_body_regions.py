#!/usr/bin/env python3
"""Generate KNOWVERSE Body Kingdom Regions 1-10 (data + locales).

Authoritative content source for Body R1..R10. Run from the project root:
    python3 tools/gen_body_regions.py
Writes data/kingdoms/body/region01.json .. region10.json and the flat
locale fragment data/l10n_fragments/body.json (all new keys, AR+EN).
It does NOT touch data/l10n.json or data/kingdoms.json (the coordinator
merges the fragment and wires the regions in).

GDD GAP (documented): the GDD/TDD v1.0 defines the Human Body Kingdom
learning outcomes (body systems, senses, bones, muscles, heart, lungs,
nutrition, hygiene, health literacy), signature environments (a friendly
educational body-lab through metaphorical environments), the activity
set (Body Explorer, Heart Mission, Food Detective, Healthy Plate,
Skeleton Builder, Sense Challenge, Microbe Defender, Body Systems,
Health Quiz, Guardian of Health) and the story (restore the Wellness
Machine by understanding how body systems work together), but it does
NOT define per-region themes for the Body Kingdom. The mapping below
is therefore the documented local choice, following the doc's
outcome/activity list in order with rising difficulty, the section 6.2
ten-stage pattern, and section 6.4 (every stage varies >= 2 dimensions:
objective, content set, interaction, narrative context -- never just a
number):

    R1  sense_garden      The five senses (Sense Challenge): see, hear,
                          smell, taste, touch; sense organs. Sense
                          Explorer. Ages 7-9.
    R2  skeleton          Bones and the skeleton (Skeleton Builder):
                          206 adult bones, about 300 at birth, longest
                          bone, ribs, spine, smallest ear bone. Skeleton
                          Builder. Ages 7-9.
    R3  muscles           Muscles and movement (Body Explorer): pulling
                          bones, pairs, the heart muscle, getting
                          stronger. Muscle Coach. Ages 7-9.
    R4  heart_mission     Heart and blood (Heart Mission): the heart as
                          a muscle, about 100,000 beats a day, fist-sized,
                          arteries/veins, pulse. Heart Guardian. 10-12.
    R5  lungs             Breathing and lungs (Body Explorer): diaphragm,
                          windpipe, nose warming air, chest rising.
                          Breath Keeper. Ages 10-12.
    R6  digestion         Digestion and the healthy plate (Food
                          Detective / Healthy Plate): mouth -> stomach ->
                          intestines, 32 teeth, 5 food groups, water.
                          Food Detective. Ages 10-12.
    R7  brain             Brain and nerves (Body Explorer): nerves carry
                          messages, cerebrum/cerebellum/brain stem,
                          memory and sleep. Brain Guide. Ages 10-12.
    R8  microbes          Microbes, germs, hygiene, handwashing (Microbe
                          Defender): germs too small to see, soap and
                          water, 20 seconds, cover coughs. Microbe
                          Defender. Ages 13-14.
    R9  wellness_machine  How the body systems work together (Body
                          Systems): bones+muscles move, lungs give blood
                          oxygen, blood feeds muscles, brain tells
                          muscles to move. Systems Master. Ages 13-14.
    R10 health_guardian   Guardian of Health: mixed mastery of the whole
                          kingdom. Guardian of Health. Ages 13-14.

DEEPER, NOT SCIENCE R8: Science Kingdom Region 8 ("Body Systems",
region_id body_systems) already covers bones, muscles, heart & blood,
breathing and digestion at a basic level (what bones do, what pumps
blood, what lungs take from air, heart chambers, why we chew, why the
heart beats faster when we run, kidneys, blood vessels, the spine).
This kingdom goes deeper and different -- senses, nutrition, hygiene,
microbes, and systems-working-together -- and none of its quiz
questions copies a Science R8 question. Where a fact overlaps (e.g.
the heart is a muscle), the question is asked from a different angle.
This kingdom's systems region uses region_id "wellness_machine", not
"body_systems".

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the
Language/Science generators: quiz options and puzzle pieces are
literal data strings. Body-part names, food names, numbers and short
phrases are identical in both language modes by design; the question,
hint and explanation (locale keys, AR+EN) make the task clear in both
modes. Puzzle fractions are framed via counts in the subject that the
instruction states and the generator asserts (e.g. "2 of 4 limbs are
arms", "1 of 5 food groups is fruit"); every count used was checked
true while authoring:

    senses: 5 senses; 6 sense organs on the head (2 eyes, 2 ears,
      1 nose, 1 tongue); 4 first tastes (sweet, sour, salty, bitter).
    skeleton: 4 limbs (2 arms, 2 legs); 3 arm bones (1 upper, 2 in
      the forearm); 4 leg bones (1 thigh, 1 knee, 2 in the lower
      leg); 5 digits on a hand (4 fingers, 1 thumb).
    muscles: pairs (1 of 2 pulls one way); 3 muscle jobs (move, hold
      up, keep warm); 3 muscle kinds (skeletal, smooth, cardiac);
      6 big moving body parts (2 arms, 2 legs, head, trunk).
    heart: 4 chambers (2 on the left); 2 sides; 3 kinds of blood
      vessels (arteries, veins, capillaries); 3 parts of blood
      (red cells, white cells, platelets).
    lungs: 2 lungs; 3 breathing jobs (oxygen in, carbon dioxide
      out, speaking); 4 breath helpers (nose, mouth, windpipe,
      lungs; 3 of 4 move air).
    digestion: 5 food groups; 3 main digestion parts (mouth,
      stomach, intestines); a healthy plate has 4 groups and is
      half vegetables and fruits.
    brain: 2 halves; 3 main parts (cerebrum, cerebellum, brain
      stem); 4 brain jobs (think, remember, feel, move).
    microbes: 5 handwashing steps (wet, soap, scrub, rinse, dry);
      4 handwashing times (before eating, after the toilet, after
      playing outside, after coughing); 3 germ fighters (soap,
      water, scrubbing).
    systems: 6 body systems (bones, muscles, blood, breathing,
      digestion, brain); 4 work even when you sleep.

FACTS USED (all checked, "about" where they vary): an adult skeleton
has 206 bones; a baby is born with about 300 bones; the spine is made
of about 33 small bones; the heart beats about 100,000 times a day;
digestion order is mouth -> stomach -> intestines; we have 5 senses;
adults have 32 teeth; you have about 600 muscles; the smallest bone
is a tiny bone in the ear. Health advice is safe and general only
(wash hands, eat vegetables, drink water, sleep well, brush teeth) --
no medical diagnosis, treatment, or symptom content.

Number Run rules are framed honestly via a count the child just
computed (e.g. 5 senses -> multiple_of_5; 206 bones -> even).
Difficulty: the task brief's literal "+(region_number - 1)" would put
R10 at difficulty 10-12, outside the 1-5 scale every other kingdom
uses, so this generator follows the Science generator's capped scheme
instead (base per region + per-stage offset, min 5). Fall speed rises
280 (R1) to 395 (R10), +40 on s08.

Modeled on tools/gen_language_regions.py (same L() helper, stage
builders, _place/_opts4 helpers) and tools/gen_science_regions.py
(same multi-region REGIONS dict and difficulty/fall scheme).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "body"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="sense_garden", name_en="Sense Garden",
            name_ar="حديقة الحواس", age="7_9", base=1, fall=280,
            topic_en="the five senses",
            topic_ar="الحواس الخمس",
            desc_en="The five senses: see, hear, smell, taste and touch — 10 stages",
            desc_ar="الحواس الخمس: النظر والسمع والشم والتذوق واللمس — 10 مراحل",
            guardian_en="Sense Explorer", guardian_ar="مستكشف الحواس",
            skill="senses"),
    2: dict(id="skeleton", name_en="Skeleton",
            name_ar="الهيكل العظمي", age="7_9", base=2, fall=290,
            topic_en="bones and the skeleton",
            topic_ar="العظام والهيكل العظمي",
            desc_en="Bones and the skeleton: 206 bones that hold you up — 10 stages",
            desc_ar="العظام والهيكل العظمي: 206 عظمة تحمل جسمك — 10 مراحل",
            guardian_en="Skeleton Builder", guardian_ar="بانِي الهيكل العظمي",
            skill="skeleton"),
    3: dict(id="muscles", name_en="Muscles",
            name_ar="العضلات", age="7_9", base=2, fall=300,
            topic_en="muscles and movement",
            topic_ar="العضلات والحركة",
            desc_en="Muscles and movement: pull, stretch and grow strong — 10 stages",
            desc_ar="العضلات والحركة: الشد والتمدد والقوة — 10 مراحل",
            guardian_en="Muscle Coach", guardian_ar="مدرب العضلات",
            skill="muscles"),
    4: dict(id="heart_mission", name_en="Heart Mission",
            name_ar="مهمة القلب", age="10_12", base=3, fall=310,
            topic_en="the heart and blood",
            topic_ar="القلب والدم",
            desc_en="Heart and blood: the muscle that pumps all day — 10 stages",
            desc_ar="القلب والدم: العضلة التي تضخ طوال اليوم — 10 مراحل",
            guardian_en="Heart Guardian", guardian_ar="حارس القلب",
            skill="heart_blood"),
    5: dict(id="lungs", name_en="Lungs",
            name_ar="الرئتان", age="10_12", base=3, fall=320,
            topic_en="breathing and lungs",
            topic_ar="التنفس والرئتان",
            desc_en="Breathing and lungs: air in, oxygen to your blood — 10 stages",
            desc_ar="التنفس والرئتان: الهواء يدخل والأكسجين يصل إلى دمك — 10 مراحل",
            guardian_en="Breath Keeper", guardian_ar="حارس النفس",
            skill="breathing"),
    6: dict(id="digestion", name_en="Digestion",
            name_ar="الهضم", age="10_12", base=3, fall=335,
            topic_en="digestion and the healthy plate",
            topic_ar="الهضم والطبق الصحي",
            desc_en="Digestion and the healthy plate: food detective — 10 stages",
            desc_ar="الهضم والطبق الصحي: محقق الطعام — 10 مراحل",
            guardian_en="Food Detective", guardian_ar="محقق الطعام",
            skill="digestion"),
    7: dict(id="brain", name_en="Brain",
            name_ar="الدماغ", age="10_12", base=4, fall=350,
            topic_en="the brain and nerves",
            topic_ar="الدماغ والأعصاب",
            desc_en="Brain and nerves: messages, memory and balance — 10 stages",
            desc_ar="الدماغ والأعصاب: الرسائل والذاكرة والتوازن — 10 مراحل",
            guardian_en="Brain Guide", guardian_ar="مرشد الدماغ",
            skill="brain_nerves"),
    8: dict(id="microbes", name_en="Microbes",
            name_ar="الجراثيم", age="13_14", base=4, fall=365,
            topic_en="microbes, germs and hygiene",
            topic_ar="الجراثيم والنظافة",
            desc_en="Microbes, germs and hygiene: wash, cover, stay healthy — 10 stages",
            desc_ar="الجراثيم والنظافة: اغسل وغطِّ وابقَ بصحة جيدة — 10 مراحل",
            guardian_en="Microbe Defender", guardian_ar="مدافع الجراثيم",
            skill="microbes"),
    9: dict(id="wellness_machine", name_en="Wellness Machine",
            name_ar="آلة العافية", age="13_14", base=4, fall=380,
            topic_en="how the body systems work together",
            topic_ar="كيف تعمل أنظمة الجسم معاً",
            desc_en="How the body systems work together — 10 stages",
            desc_ar="كيف تعمل أنظمة الجسم معاً — 10 مراحل",
            guardian_en="Systems Master", guardian_ar="سيد الأنظمة",
            skill="body_systems"),
    10: dict(id="health_guardian", name_en="Health Guardian",
             name_ar="حارس الصحة", age="13_14", base=5, fall=395,
             topic_en="the whole Body Kingdom",
             topic_ar="مملكة الجسم كلها",
             desc_en="Guardian of Health: mixed mastery of the whole kingdom — 10 stages",
             desc_ar="حارس الصحة: مراجعة شاملة لمملكة الجسم كلها — 10 مراحل",
             guardian_en="Guardian of Health", guardian_ar="حارس الصحة",
             skill="body_mastery"),
}

# Reserved region ids (existing + the other kingdoms' suggested ids).
# None of the Body ids above may collide with these.
RESERVED = set("""number_forest addition_valley multiplication_meadow division_river
fraction_cavern decimal_desert geometry_city measure_mountain ratio_rapids
equation_tower discovery_lab matter_lab cell_gardens forces_field
energy_valley star_observatory electricity_lab body_systems
experiment_station machine_observatory letter_garden word_meadow
rhyme_river story_forest grammar_garden translation_town spelling_mountain
reading_river word_workshop tower_of_stories time_museum ancient_egypt
ancient_greece ancient_rome middle_ages explorers inventions world_cultures
artifact_archive timeline_tower map_islands continents oceans_seas landforms
countries_flags capitals climate_zones navigation rivers_lakes
globe_observatory animal_groups jungle_canopy savanna ocean_life wetlands
polar_region adaptations food_chains prehistoric_valley ecosystem robot_city
sequences algorithms binary_garden circuits debugging robots ai_explorer
digital_safety digital_observatory color_valley shape_studio patterns
drawing_quest music_garden rhythm_stage sculpture_garden design_studio
art_history festival football_field basketball_court olympics swimming_pool
athletics_track team_games fair_play fitness champions champion_arena
clue_cottage mystery_museum pattern_lane memory_house code_cottage
logic_workshop mystery_observatory puzzle_mansion evidence_lab final_case
memory_garden pattern_garden sequence_tower mirror_maze shape_rotation
logic_arena attention brain_maze genius_tournament ultimate_brain""".split())
assert not (set(m["id"] for m in REGIONS.values()) & RESERVED), \
    "body region id collides with reserved list"

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 4), (4, 6), (5, 6)]

# Number-run rule per region (s04 rule, s08 rule): only even /
# multiple_of_3 / multiple_of_5, framed per region by a body count.
RUN_RULES = {
    1: ("multiple_of_5", "even"),
    2: ("even", "multiple_of_3"),
    3: ("even", "multiple_of_5"),
    4: ("even", "multiple_of_5"),
    5: ("even", "multiple_of_3"),
    6: ("multiple_of_3", "even"),
    7: ("multiple_of_3", "multiple_of_5"),
    8: ("multiple_of_5", "even"),
    9: ("multiple_of_3", "multiple_of_5"),
    10: ("even", "multiple_of_3"),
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


def Q(text_en, text_ar, correct, d1, d2, d3, skill,
      hint_en, hint_ar, exp_en, exp_ar, seed):
    """Build a QSpec from correct + 3 distractors, placed by seed."""
    options, ci = _opts4(correct, d1, d2, d3, seed)
    return QSpec(text_en, text_ar, options, ci, skill,
                 hint_en, hint_ar, exp_en, exp_ar)


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Tap the correct answer."),
    2: ("Count and match", "Count the body parts, then match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use your body smarts in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer body puzzles", "Match the fractions, then answer the follow-up question."),
    8: ("A fast body-count challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("عُدّ وطابق", "عُدّ أجزاء الجسم، ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدم ذكاء جسمك في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز الجسم الأطول", "طابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع في عدّ الجسم", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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


_SEQ_OFF = {1: 0, 2: 0, 3: 0, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 1, 10: 2}


def _difficulty(r, seq):
    # Mirrors the Science generator: region base + per-stage offset, capped at 5.
    return min(5, REGIONS[r]["base"] + _SEQ_OFF[seq])


def _completion(n_questions):
    # Mirrors Language Region 1 / Science Region 2 sample: 4Q -> 3/4,
    # 5Q -> 4/5, 6Q -> 4/6.
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def _lk(r, seq, suffix):
    return "STAGE.BODY.R%d.S%02d.%s" % (r, seq, suffix)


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
          "You defeated the %s! One part of the Wellness Machine is fixed!" % meta["guardian_en"],
          "هزمت %s! تم إصلاح جزء من آلة العافية!" % meta["guardian_ar"])
    return {"stage_id": "body_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    return {"stage_id": "body_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    assert rule == RUN_RULES[r][0 if seq == 4 else 1], \
        "run rule mismatch r%d s%d: %s" % (r, seq, rule)
    good = sum(1 for it in items
               if (rule == "even" and it % 2 == 0)
               or (rule == "multiple_of_3" and it % 3 == 0)
               or (rule == "multiple_of_5" and it % 5 == 0))
    assert len(items) >= 6 and good >= need_correct, \
        "run stage r%d s%d: only %d good items, need %d" % (r, seq, good, need_correct)
    return {"stage_id": "body_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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


def _qs(table, idxs, seed_base):
    """Build QSpecs from question-table rows `idxs`, seeds vary placement."""
    return [Q(*table[i], seed_base + 7 * k + 3) for k, i in enumerate(idxs)]


# ================================================================ REGION 1
R1_Q = [
    ("How many senses do you have?",
     "كم حاسة لديك؟",
     "5", "3", "4", "6", "senses",
     "Count them: see, hear, smell, taste, touch.",
     "عُدّها: النظر والسمع والشم والتذوق واللمس.",
     "You have 5 senses.",
     "لديك 5 حواس."),
    ("Which sense helps you see a rainbow?",
     "أي حاسة تساعدك على رؤية قوس قزح؟",
     "Sight", "Hearing", "Taste", "Smell", "senses",
     "Seeing is the sense of your eyes.",
     "الرؤية هي حاسة العينين.",
     "Sight is the sense that helps you see.",
     "حاسة النظر هي التي تساعدك على الرؤية."),
    ("Which sense helps you hear music?",
     "أي حاسة تساعدك على سماع الموسيقى؟",
     "Hearing", "Sight", "Taste", "Touch", "senses",
     "Music is a sound, and sounds are for your ears.",
     "الموسيقى صوت، والأصوات للأذنين.",
     "Hearing is the sense that helps you hear music.",
     "حاسة السمع هي التي تساعدك على سماع الموسيقى."),
    ("Which sense helps you smell flowers?",
     "أي حاسة تساعدك على شم رائحة الزهور؟",
     "Smell", "Sight", "Hearing", "Taste", "senses",
     "Smells go into your nose.",
     "الروائح تدخل إلى أنفك.",
     "Smell is the sense that helps you smell flowers.",
     "حاسة الشم هي التي تساعدك على شم رائحة الزهور."),
    ("Which sense helps you taste an apple?",
     "أي حاسة تساعدك على تذوق التفاح؟",
     "Taste", "Smell", "Hearing", "Sight", "senses",
     "Tasting happens in your mouth.",
     "التذوق يحدث في فمك.",
     "Taste is the sense that helps you taste an apple.",
     "حاسة التذوق هي التي تساعدك على تذوق التفاح."),
    ("Which sense tells you if water is hot or cold?",
     "أي حاسة تخبرك إن كان الماء ساخناً أم بارداً؟",
     "Touch", "Taste", "Smell", "Sight", "senses",
     "Feeling hot and cold happens through your skin.",
     "الشعور بالحرارة والبرودة يحدث عبر جلدك.",
     "Touch tells you if water is hot or cold.",
     "حاسة اللمس تخبرك إن كان الماء ساخناً أم بارداً."),
    ("Which part of your body do you use to see?",
     "أي جزء من جسمك تستخدمه للرؤية؟",
     "Eyes", "Ears", "Nose", "Tongue", "senses",
     "You see with the two round parts on your face.",
     "أنت ترى بالجزأين المستديرين في وجهك.",
     "You see with your eyes.",
     "أنت ترى بعينيك."),
    ("Which part of your body do you use to hear?",
     "أي جزء من جسمك تستخدمه للسمع؟",
     "Ears", "Eyes", "Nose", "Tongue", "senses",
     "You hear with the parts on the sides of your head.",
     "أنت تسمع بالجزأين على جانبي رأسك.",
     "You hear with your ears.",
     "أنت تسمع بأذنيك."),
    ("Why do we have two ears?",
     "لماذا لدينا أذنان؟",
     "To tell where a sound comes from", "To see better", "To taste food", "To smell flowers", "sense_reasoning",
     "Two ears hear a sound a little differently.",
     "الأذنان تسمعان الصوت بشكل مختلف قليلاً.",
     "Two ears help you tell where a sound comes from.",
     "الأذنان تساعدانك على معرفة مصدر الصوت."),
    ("Why can you hear in the dark?",
     "لماذا تستطيع أن تسمع في الظلام؟",
     "Hearing does not need light", "Ears glow in the dark", "Sound needs light", "Eyes hear sounds", "sense_reasoning",
     "Think: do your ears need light to work?",
     "فكّر: هل تحتاج أذناك إلى الضوء لتعملا؟",
     "Hearing does not need light, so you can hear in the dark.",
     "السمع لا يحتاج إلى الضوء، لذا تستطيع أن تسمع في الظلام."),
    ("Why do you close your eyes when something is too bright?",
     "لماذا تغمض عينيك عندما يكون الضوء ساطعاً جداً؟",
     "To protect your eyes", "To hear better", "To taste more", "To smell more", "sense_reasoning",
     "Bright light can hurt your eyes.",
     "الضوء الساطع قد يؤذي عينيك.",
     "You close your eyes to protect them from bright light.",
     "تغمض عينيك لحمايتهما من الضوء الساطع."),
    ("Why do your ears also help you balance?",
     "لماذا تساعدك أذناك أيضاً على التوازن؟",
     "The inside of your ear helps you stay steady", "Ears are strong", "Ears hold your head", "Ears hear the ground", "sense_reasoning",
     "Deep inside your ear there is a part that feels balance.",
     "في عمق أذنك جزء يشعر بالتوازن.",
     "The inside of your ear helps you stay steady and keep your balance.",
     "الجزء الداخلي من أذنك يساعدك على الثبات والحفاظ على توازنك."),
]


def region1():
    r = 1
    s01 = quiz_stage(r, 1, _qs(R1_Q, [0, 1, 2, 3], 100), ["senses"])
    s02 = puzzle_stage(r, 2, [("2/6", 2, 6), ("1/6", 1, 6), ("1/5", 1, 5), ("1/2", 1, 2)],
                       ["senses", "fraction_recognition"],
                       instruction_override=(
                           "On your head you have 6 sense organs: 2 eyes, 2 ears, 1 nose and 1 tongue. "
                           "2 of 6 sense organs are eyes. 1 of 6 sense organs is the nose. "
                           "You have 5 senses. 1 of 5 senses is touch. "
                           "When you wink, 1 of 2 eyes is closed. "
                           "Match each fraction to the pie that shows it.",
                           "على رأسك 6 أعضاء حسية: عينان وأذنان وأنف ولسان. "
                           "2 من 6 أعضاء حسية هي العينان. و1 من 6 أعضاء حسية هو الأنف. "
                           "لديك 5 حواس. و1 من 5 حواس هي اللمس. "
                           "عندما تغمز، تكون 1 من عينيك الاثنتين مغلقة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R1_Q, [4, 5, 6, 7], 200), ["senses"])
    s04 = run_stage(r, 4, "multiple_of_5", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9],
                    5, 280.0,
                    "Catch the multiples of 5! You have 5 senses, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! لديك 5 حواس، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "senses"])
    s05 = quiz_stage(r, 5, _qs(R1_Q, [0, 1, 4, 5, 8], 300), ["senses", "sense_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R1_Q, [8, 9, 10, 11], 400), ["sense_reasoning"])
    s07 = puzzle_stage(r, 7, [("3/6", 3, 6), ("4/6", 4, 6), ("1/4", 1, 4)],
                       ["senses", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 sense organs on the head are eyes and ears?",
                                 "كم عدد أعضاء الحس الستة الموجودة على الرأس التي هي عينان وأذنان؟",
                                 ["2", "3", "4", "1"], 2),
                       instruction_override=(
                           "On your head you have 6 sense organs: 2 eyes, 2 ears, 1 nose and 1 tongue. "
                           "3 of 6 sense organs are for hearing and smell: 2 ears and 1 nose. "
                           "4 of 6 sense organs are eyes and ears. "
                           "There are 4 first tastes: sweet, sour, salty and bitter. "
                           "1 of 4 tastes is sweet. "
                           "Match the fractions, then answer the question.",
                           "على رأسك 6 أعضاء حسية: عينان وأذنان وأنف ولسان. "
                           "3 من 6 أعضاء حسية للسمع والشم: أذنان وأنف. "
                           "و4 من 6 أعضاء حسية هي العينان والأذنان. "
                           "وهناك 4 مذاقات أولى: حلو وحامض ومالح ومُرّ. "
                           "و1 من 4 مذاقات هو الحلو. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 18, 11],
                    6, 320.0,
                    "Catch the even numbers! You have 2 eyes, and 2 is even.",
                    "اجمع الأعداد الزوجية! لديك عينان، والعدد 2 زوجي.",
                    ["number_sense", "senses"])
    s09 = quiz_stage(r, 9, _qs(R1_Q, [0, 2, 4, 6, 9, 11], 500), ["senses", "sense_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R1_Q, [1, 3, 5, 7, 8, 10], 600), ["senses", "sense_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
R2_Q = [
    ("About how many bones does an adult have?",
     "كم عظمة لدى الشخص البالغ تقريباً؟",
     "206", "106", "306", "26", "skeleton",
     "It is more than 200.",
     "إنها أكثر من 200.",
     "An adult has about 206 bones.",
     "لدى الشخص البالغ نحو 206 عظام."),
    ("About how many bones is a baby born with?",
     "كم عظمة يولد بها الطفل تقريباً؟",
     "300", "206", "100", "50", "skeleton",
     "A baby has more bones than an adult.",
     "الطفل لديه عظام أكثر من البالغ.",
     "A baby is born with about 300 bones.",
     "يولد الطفل بنحو 300 عظمة."),
    ("Which bone is the longest and strongest in your body?",
     "أي عظمة هي الأطول والأقوى في جسمك؟",
     "Thigh bone", "Arm bone", "Rib", "Finger bone", "skeleton",
     "It is the big bone in your leg.",
     "إنها العظمة الكبيرة في ساقك.",
     "The thigh bone is the longest and strongest bone in your body.",
     "عظمة الفخذ هي أطول وأقوى عظمة في جسمك."),
    ("What do ribs protect?",
     "ماذا تحمي الأضلاع؟",
     "Heart and lungs", "Brain", "Stomach", "Legs", "skeleton",
     "Ribs make a cage around your chest.",
     "الأضلاع تصنع قفصاً حول صدرك.",
     "Ribs protect your heart and lungs.",
     "الأضلاع تحمي قلبك ورئتيك."),
    ("Which bones make a cage around your chest?",
     "أي عظام تصنع قفصاً حول صدرك؟",
     "Ribs", "Skull", "Spine bones", "Finger bones", "skeleton",
     "They curve around your chest like a cage.",
     "إنها تنحني حول صدرك مثل القفص.",
     "Ribs make a cage around your chest.",
     "الأضلاع تصنع قفصاً حول صدرك."),
    ("What is the spine made of?",
     "مما يتكون العمود الفقري؟",
     "Many small bones", "One long bone", "Muscle", "Skin", "skeleton",
     "Your back can bend because it is made of many pieces.",
     "ظهرك يستطيع الانحناء لأنه مصنوع من قطع كثيرة.",
     "The spine is made of many small bones.",
     "العمود الفقري مصنوع من عظام صغيرة كثيرة."),
    ("About how many small bones make up the spine?",
     "كم عظمة صغيرة يتكون منها العمود الفقري تقريباً؟",
     "33", "12", "206", "5", "skeleton",
     "It is more than 30.",
     "إنها أكثر من 30.",
     "The spine is made of about 33 small bones.",
     "يتكون العمود الفقري من نحو 33 عظمة صغيرة."),
    ("Which is the smallest bone in your body?",
     "أي عظمة هي الأصغر في جسمك؟",
     "A tiny bone in the ear", "A toe bone", "A finger bone", "A rib", "skeleton",
     "It is so small it helps you hear.",
     "إنها صغيرة جداً لدرجة أنها تساعدك على السمع.",
     "The smallest bone is a tiny bone in your ear.",
     "أصغر عظمة هي عظمة صغيرة جداً في أذنك."),
    ("Why do babies have more bones than adults?",
     "لماذا لدى الأطفال عظام أكثر من البالغين؟",
     "Some bones join together as you grow", "Babies grow extra bones", "Adults lose bones when they run", "Bones melt away", "skeleton_reasoning",
     "Think about what happens to bones as a baby grows up.",
     "فكّر فيما يحدث للعظام مع نمو الطفل.",
     "Some bones join together as you grow, so adults have fewer bones.",
     "بعض العظام تلتحم معاً أثناء نموك، لذا لدى البالغين عظام أقل."),
    ("Why are bones hard?",
     "لماذا العظام صلبة؟",
     "Hard bones hold your body up", "So they can bend like rubber", "So you can swim", "So they stay warm", "skeleton_reasoning",
     "What would happen to your body if bones were soft like jelly?",
     "ماذا سيحدث لجسمك لو كانت العظام طرية مثل الهلام؟",
     "Hard bones hold your body up and keep its shape.",
     "العظام الصلبة تحمل جسمك وتحافظ على شكله."),
    ("Why is the skeleton like the frame of a house?",
     "لماذا يشبه الهيكل العظمي إطار البيت؟",
     "It holds everything up and gives shape", "It makes the house warm", "It paints the walls", "It cooks the food", "skeleton_reasoning",
     "What does the frame of a house do?",
     "ماذا يفعل إطار البيت؟",
     "Like a house frame, the skeleton holds everything up and gives the body its shape.",
     "مثل إطار البيت، الهيكل العظمي يحمل كل شيء ويعطي الجسم شكله."),
    ("Why do broken bones heal?",
     "لماذا تلتئم العظام المكسورة؟",
     "Your body makes new bone to fix the break", "Bones grow back like hair", "The break disappears by itself", "Bones are made of jelly", "skeleton_reasoning",
     "Your body can fix itself when a bone breaks.",
     "جسمك يستطيع إصلاح نفسه عندما تنكسر عظمة.",
     "Your body makes new bone to fix the break.",
     "جسمك يصنع عظمة جديدة لإصلاح الكسر."),
]


def region2():
    r = 2
    s01 = quiz_stage(r, 1, _qs(R2_Q, [0, 1, 2, 3], 100), ["skeleton"])
    s02 = puzzle_stage(r, 2, [("2/4", 2, 4), ("1/4", 1, 4), ("2/3", 2, 3), ("1/2", 1, 2)],
                       ["skeleton", "fraction_recognition"],
                       instruction_override=(
                           "You have 4 limbs: 2 arms and 2 legs. "
                           "2 of 4 limbs are arms. 1 of 4 limbs is your left arm. "
                           "Your arm has 3 bones: 1 upper-arm bone and 2 forearm bones. "
                           "2 of 3 arm bones are in the forearm. "
                           "1 of 2 legs is your left leg. "
                           "Match each fraction to the pie that shows it.",
                           "لديك 4 أطراف: ذراعان وساقان. "
                           "2 من 4 أطراف هي الذراعان. و1 من 4 أطراف هي ذراعك اليسرى. "
                           "ذراعك فيها 3 عظام: عظمة واحدة في الجزء العلوي وعظمتان في الساعد. "
                           "2 من 3 عظام الذراع في الساعد. "
                           "و1 من ساقيك الاثنتين هي الساق اليسرى. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R2_Q, [4, 5, 6, 7], 200), ["skeleton"])
    s04 = run_stage(r, 4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],
                    5, 290.0,
                    "Catch the even numbers! An adult has about 206 bones, and 206 is even.",
                    "اجمع الأعداد الزوجية! لدى البالغ نحو 206 عظام، والعدد 206 زوجي.",
                    ["number_sense", "skeleton"])
    s05 = quiz_stage(r, 5, _qs(R2_Q, [0, 1, 3, 4, 8], 300), ["skeleton", "skeleton_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R2_Q, [8, 9, 10, 11], 400), ["skeleton_reasoning"])
    s07 = puzzle_stage(r, 7, [("1/5", 1, 5), ("2/4", 2, 4), ("1/3", 1, 3)],
                       ["skeleton", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 4 leg bones are in the lower leg?",
                                 "كم عدد عظام الساق الأربعة الموجودة في الجزء السفلي من الساق؟",
                                 ["1", "2", "3", "4"], 1),
                       instruction_override=(
                           "A hand has 5 digits: 4 fingers and 1 thumb. "
                           "1 of 5 digits is the thumb. "
                           "Your leg has 4 bones: 1 thigh bone, 1 knee bone and 2 lower-leg bones. "
                           "2 of 4 leg bones are in the lower leg. "
                           "Your arm has 3 bones. 1 of 3 arm bones is the upper-arm bone. "
                           "Match the fractions, then answer the question.",
                           "اليد فيها 5 أصابع: 4 أصابع وإبهام واحد. "
                           "1 من 5 أصابع هو الإبهام. "
                           "ساقك فيها 4 عظام: عظمة فخذ وعظمة ركبة وعظمتان في الجزء السفلي من الساق. "
                           "2 من 4 عظام الساق في الجزء السفلي. "
                           "وذراعك فيها 3 عظام. و1 من 3 عظام الذراع هي عظمة الجزء العلوي. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 330.0,
                    "Catch the multiples of 3! Your arm has 3 bones, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! ذراعك فيها 3 عظام، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "skeleton"])
    s09 = quiz_stage(r, 9, _qs(R2_Q, [0, 2, 5, 6, 9, 10], 500), ["skeleton", "skeleton_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R2_Q, [1, 3, 4, 7, 8, 11], 600), ["skeleton", "skeleton_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
R3_Q = [
    ("How do your muscles move your arm?",
     "كيف تحرك عضلاتك ذراعك؟",
     "They pull on the bones", "They push the bones away", "They fill with air", "They turn into bone", "muscles",
     "Muscles pull, they do not push.",
     "العضلات تشد، ولا تدفع.",
     "Muscles move your arm by pulling on the bones.",
     "العضلات تحرك ذراعك عن طريق الشد على العظام."),
    ("What happens to your muscles when you play and exercise a lot?",
     "ماذا يحدث لعضلاتك عندما تلعب وتتمرن كثيراً؟",
     "They get stronger", "They get smaller", "They turn into bone", "They stop working", "muscles",
     "Playing and exercise make your body stronger.",
     "اللعب والتمرين يجعلان جسمك أقوى.",
     "When you play and exercise a lot, your muscles get stronger.",
     "عندما تلعب وتتمرن كثيراً، تصبح عضلاتك أقوى."),
    ("Which muscle works all day and night without stopping?",
     "أي عضلة تعمل طوال النهار والليل دون توقف؟",
     "Heart", "Arm muscle", "Leg muscle", "Finger muscle", "muscles",
     "It keeps beating even while you sleep.",
     "إنها تستمر في النبض حتى أثناء نومك.",
     "The heart is the muscle that works all day and night.",
     "القلب هو العضلة التي تعمل طوال النهار والليل."),
    ("About how many muscles do you have?",
     "كم عضلة لديك تقريباً؟",
     "About 600", "About 60", "About 60,000", "About 6", "muscles",
     "It is hundreds, not tens.",
     "إنها بالمئات وليست بالعشرات.",
     "You have about 600 muscles.",
     "لديك نحو 600 عضلة."),
    ("What do muscles work in?",
     "كيف تعمل العضلات؟",
     "In pairs", "Alone", "In threes", "Never together", "muscles",
     "One muscle pulls one way, and another pulls back.",
     "عضلة تشد في اتجاه، وأخرى تشد في الاتجاه المعاكس.",
     "Muscles work in pairs.",
     "العضلات تعمل في أزواج."),
    ("Which muscles help you smile?",
     "أي عضلات تساعدك على الابتسام؟",
     "Face muscles", "Leg muscles", "Arm muscles", "Toe muscles", "muscles",
     "Smiling moves your face.",
     "الابتسام يحرك وجهك.",
     "Face muscles help you smile.",
     "عضلات الوجه تساعدك على الابتسام."),
    ("What helps your muscles grow strong?",
     "ما الذي يساعد عضلاتك على أن تصبح قوية؟",
     "Food, exercise and rest", "Only sleeping", "Only watching TV", "Only drinking juice", "muscles",
     "Muscles need good food, moving and rest.",
     "العضلات تحتاج إلى طعام جيد وحركة وراحة.",
     "Food, exercise and rest help your muscles grow strong.",
     "الطعام والتمرين والراحة تساعد عضلاتك على أن تصبح قوية."),
    ("Which muscle helps you chew food?",
     "أي عضلة تساعدك على مضغ الطعام؟",
     "Jaw muscle", "Toe muscle", "Finger muscle", "Ear muscle", "muscles",
     "Chewing moves your jaw.",
     "المضغ يحرك فكك.",
     "The jaw muscle helps you chew food.",
     "عضلة الفك تساعدك على مضغ الطعام."),
    ("Why do muscles work in pairs?",
     "لماذا تعمل العضلات في أزواج؟",
     "One muscle pulls one way and the other pulls back", "So they can rest forever", "So they grow bigger", "So they turn into bone", "muscle_reasoning",
     "A muscle can only pull, so it needs a partner to pull back.",
     "العضلة تستطيع الشد فقط، لذا تحتاج إلى شريك يشد في الاتجاه المعاكس.",
     "One muscle pulls one way and the other pulls back.",
     "عضلة تشد في اتجاه والأخرى تشد في الاتجاه المعاكس."),
    ("Why do we stretch before we play?",
     "لماذا نتمدد قبل أن نلعب؟",
     "Stretching helps muscles get ready to move", "To make muscles sleepy", "To make bones longer", "To stop the heart", "muscle_reasoning",
     "Stretching wakes your muscles up gently.",
     "التمدد يوقظ عضلاتك بلطف.",
     "Stretching helps muscles get ready to move.",
     "التمدد يساعد العضلات على الاستعداد للحركة."),
    ("Why does your heart never get tired like your arm?",
     "لماذا لا يتعب قلبك مثل ذراعك أبداً؟",
     "It rests a tiny bit between beats", "It is made of stone", "It never works", "It sleeps at night", "muscle_reasoning",
     "Between one beat and the next, the heart rests for a tiny moment.",
     "بين نبضة وأخرى، يستريح القلب لحظة صغيرة جداً.",
     "The heart rests a tiny bit between beats, so it never gets tired like your arm.",
     "القلب يستريح قليلاً بين النبضات، لذا لا يتعب مثل ذراعك."),
    ("Why do we need strong muscles?",
     "لماذا نحتاج إلى عضلات قوية؟",
     "Strong muscles help us move, play and carry things", "To make us taller", "To change our bones", "To help us sleep longer", "muscle_reasoning",
     "Think of everything your muscles help you do.",
     "فكّر في كل ما تساعدك عضلاتك على فعله.",
     "Strong muscles help us move, play and carry things.",
     "العضلات القوية تساعدنا على الحركة واللعب وحمل الأشياء."),
]


def region3():
    r = 3
    s01 = quiz_stage(r, 1, _qs(R3_Q, [0, 1, 2, 3], 100), ["muscles"])
    s02 = puzzle_stage(r, 2, [("1/2", 1, 2), ("2/4", 2, 4), ("1/3", 1, 3), ("2/3", 2, 3)],
                       ["muscles", "fraction_recognition"],
                       instruction_override=(
                           "Muscles work in pairs. 1 of 2 muscles in a pair pulls one way. "
                           "You have 4 limbs: 2 are arms. 2 of 4 limbs are arms. "
                           "Muscles have 3 jobs: help you move, hold you up, and keep you warm. "
                           "1 of 3 jobs is keeping you warm. 2 of 3 jobs are moving and holding you up. "
                           "Match each fraction to the pie that shows it.",
                           "العضلات تعمل في أزواج. و1 من عضلتين في الزوج تشد في اتجاه واحد. "
                           "لديك 4 أطراف: 2 منها ذراعان. و2 من 4 أطراف هي الذراعان. "
                           "للعضلات 3 وظائف: تساعدك على الحركة، وتمسكك منتصباً، وتحافظ على دفئك. "
                           "و1 من 3 وظائف هي الحفاظ على دفئك. و2 من 3 وظائف هي الحركة والإمساك بك منتصباً. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R3_Q, [4, 5, 6, 7], 200), ["muscles"])
    s04 = run_stage(r, 4, "even", [4, 7, 10, 3, 16, 9, 22, 5, 18, 11],
                    5, 300.0,
                    "Catch the even numbers! You have 2 arms, and 2 is even.",
                    "اجمع الأعداد الزوجية! لديك ذراعان، والعدد 2 زوجي.",
                    ["number_sense", "muscles"])
    s05 = quiz_stage(r, 5, _qs(R3_Q, [0, 1, 2, 5, 8], 300), ["muscles", "muscle_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R3_Q, [8, 9, 10, 11], 400), ["muscle_reasoning"])
    s07 = puzzle_stage(r, 7, [("1/3", 1, 3), ("2/3", 2, 3), ("1/6", 1, 6)],
                       ["muscles", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 3 muscle kinds work without you thinking?",
                                 "كم عدد أنواع العضلات الثلاثة التي تعمل دون أن تفكر؟",
                                 ["1", "2", "3", "0"], 1),
                       instruction_override=(
                           "There are 3 kinds of muscle: the kind that moves your bones, "
                           "the kind inside your body, and the heart muscle. "
                           "1 of 3 kinds is the heart muscle. "
                           "2 of 3 kinds work without you thinking. "
                           "Your body has 6 big parts that move: 2 arms, 2 legs, your head and your trunk. "
                           "1 of 6 is your head. "
                           "Match the fractions, then answer the question.",
                           "هناك 3 أنواع من العضلات: النوع الذي يحرك عظامك، والنوع الموجود داخل جسمك، وعضلة القلب. "
                           "و1 من 3 أنواع هو عضلة القلب. "
                           "و2 من 3 أنواع تعمل دون أن تفكر. "
                           "جسمك فيه 6 أجزاء كبيرة تتحرك: ذراعان وساقان ورأس وجذع. "
                           "و1 من 6 هو رأسك. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    6, 340.0,
                    "Catch the multiples of 5! You have 5 fingers on a hand, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! لديك 5 أصابع في اليد، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "muscles"])
    s09 = quiz_stage(r, 9, _qs(R3_Q, [0, 3, 4, 6, 9, 11], 500), ["muscles", "muscle_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R3_Q, [1, 2, 5, 7, 8, 10], 600), ["muscles", "muscle_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
R4_Q = [
    ("What is the heart?",
     "ما هو القلب؟",
     "A strong muscle that pumps blood", "A bone", "A bag of air", "A nerve", "heart_blood",
     "The heart squeezes again and again to move blood.",
     "القلب ينقبض مرة بعد مرة ليحرك الدم.",
     "The heart is a strong muscle that pumps blood.",
     "القلب عضلة قوية تضخ الدم."),
    ("About how many times does your heart beat in one day?",
     "كم مرة ينبض قلبك في اليوم الواحد تقريباً؟",
     "About 100,000", "About 1,000", "About 10,000", "About 1,000,000", "heart_blood",
     "It beats about 100 times every minute, all day long.",
     "إنه ينبض نحو 100 مرة كل دقيقة، طوال اليوم.",
     "Your heart beats about 100,000 times in one day.",
     "قلبك ينبض نحو 100,000 مرة في اليوم الواحد."),
    ("What does blood carry to your muscles?",
     "ماذا يحمل الدم إلى عضلاتك؟",
     "Oxygen and food", "Only water", "Only air", "Nothing at all", "heart_blood",
     "Muscles need oxygen and food to work.",
     "العضلات تحتاج إلى الأكسجين والطعام لتعمل.",
     "Blood carries oxygen and food to your muscles.",
     "الدم يحمل الأكسجين والطعام إلى عضلاتك."),
    ("How big is your heart, about?",
     "كم حجم قلبك تقريباً؟",
     "About as big as your fist", "As big as your head", "As small as a coin", "As big as a football", "heart_blood",
     "Make a fist and look at it — your heart is about that size.",
     "اقبض يدك وانظر إليها — قلبك بهذا الحجم تقريباً.",
     "Your heart is about as big as your fist.",
     "قلبك بحجم قبضة يدك تقريباً."),
    ("Which blood vessels carry blood away from the heart?",
     "أي الأوعية الدموية تحمل الدم بعيداً عن القلب؟",
     "Arteries", "Veins", "Capillaries", "Nerves", "heart_blood",
     "Arteries carry blood out from the heart to the body.",
     "الشرايين تحمل الدم من القلب إلى الجسم.",
     "Arteries carry blood away from the heart.",
     "الشرايين تحمل الدم بعيداً عن القلب."),
    ("Which blood vessels carry blood back to the heart?",
     "أي الأوعية الدموية تحمل الدم عائداً إلى القلب؟",
     "Veins", "Arteries", "Nerves", "Bones", "heart_blood",
     "Veins bring blood back to the heart.",
     "الأوردة تعيد الدم إلى القلب.",
     "Veins carry blood back to the heart.",
     "الأوردة تحمل الدم عائداً إلى القلب."),
    ("Where can you feel your heartbeat?",
     "أين يمكنك أن تشعر بنبض قلبك؟",
     "On your wrist or neck", "On your elbow", "On your knee", "On your toe", "heart_blood",
     "Put two fingers on your wrist and wait.",
     "ضع إصبعين على معصمك وانتظر.",
     "You can feel your heartbeat on your wrist or neck.",
     "يمكنك أن تشعر بنبض قلبك على معصمك أو رقبتك."),
    ("What happens to your heartbeat when you rest quietly?",
     "ماذا يحدث لنبض قلبك عندما تستريح بهدوء؟",
     "It slows down", "It stops", "It gets faster", "It jumps around", "heart_blood",
     "When you rest, your body needs less blood moving fast.",
     "عندما تستريح، يحتاج جسمك إلى دم أقل يتحرك بسرعة.",
     "When you rest quietly, your heartbeat slows down.",
     "عندما تستريح بهدوء، يبطؤ نبض قلبك."),
    ("Why is the heart a muscle and not a bone?",
     "لماذا القلب عضلة وليس عظمة؟",
     "Muscles can squeeze and pump; bones cannot", "Bones are too soft", "Muscles are red", "Bones do not grow", "heart_reasoning",
     "To pump blood, the heart must squeeze again and again.",
     "لضخ الدم، يجب أن ينقبض القلب مرة بعد مرة.",
     "Muscles can squeeze and pump, but bones cannot.",
     "العضلات تستطيع الانقباض والضخ، أما العظام فلا."),
    ("Why does blood need to keep moving?",
     "لماذا يحتاج الدم إلى الاستمرار في الحركة؟",
     "So every part of your body gets oxygen and food", "So blood stays warm", "So the heart gets tired", "So you can sleep", "heart_reasoning",
     "Blood is like a delivery service for your whole body.",
     "الدم مثل خدمة توصيل لجسمك كله.",
     "Blood keeps moving so every part of your body gets oxygen and food.",
     "يستمر الدم في الحركة حتى يحصل كل جزء من جسمك على الأكسجين والطعام."),
    ("Why do doctors listen to your heartbeat?",
     "لماذا يستمع الأطباء إلى نبض قلبك؟",
     "The beat tells them how your heart is working", "To hear your thoughts", "To count your bones", "To check your teeth", "heart_reasoning",
     "The sound of the beat tells a lot about the heart.",
     "صوت النبض يخبر الكثير عن القلب.",
     "The beat tells doctors how your heart is working.",
     "النبض يخبر الأطباء كيف يعمل قلبك."),
    ("Why do we have blood vessels all over the body?",
     "لماذا لدينا أوعية دموية في كل أنحاء الجسم؟",
     "So blood can reach every part", "So blood can hide", "So bones stay warm", "So skin looks red", "heart_reasoning",
     "Every part of your body needs blood.",
     "كل جزء من جسمك يحتاج إلى الدم.",
     "Blood vessels go everywhere so blood can reach every part.",
     "الأوعية الدموية تصل إلى كل مكان حتى يصل الدم إلى كل جزء."),
]


def region4():
    r = 4
    s01 = quiz_stage(r, 1, _qs(R4_Q, [0, 1, 2, 3], 100), ["heart_blood"])
    s02 = puzzle_stage(r, 2, [("2/4", 2, 4), ("1/4", 1, 4), ("1/3", 1, 3), ("2/3", 2, 3)],
                       ["heart_blood", "fraction_recognition"],
                       instruction_override=(
                           "The heart has 4 rooms called chambers. "
                           "2 of 4 chambers are on the left side. "
                           "1 of 4 chambers pumps blood to the lungs. "
                           "There are 3 kinds of blood vessels: arteries, veins and tiny capillaries. "
                           "1 of 3 kinds carries blood away from the heart. "
                           "2 of 3 kinds are veins and capillaries. "
                           "Match each fraction to the pie that shows it.",
                           "القلب فيه 4 غرف تسمى الحجرات. "
                           "2 من 4 حجرات في الجانب الأيسر. "
                           "و1 من 4 حجرات تضخ الدم إلى الرئتين. "
                           "وهناك 3 أنواع من الأوعية الدموية: الشرايين والأوردة والشعيرات الدقيقة. "
                           "و1 من 3 أنواع يحمل الدم بعيداً عن القلب. "
                           "و2 من 3 أنواع هي الأوردة والشعيرات. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R4_Q, [4, 5, 6, 7], 200), ["heart_blood"])
    s04 = run_stage(r, 4, "even", [6, 11, 8, 5, 14, 3, 20, 9, 12, 7],
                    5, 310.0,
                    "Catch the even numbers! The heart has 4 chambers, and 4 is even.",
                    "اجمع الأعداد الزوجية! القلب فيه 4 حجرات، والعدد 4 زوجي.",
                    ["number_sense", "heart_blood"])
    s05 = quiz_stage(r, 5, _qs(R4_Q, [0, 1, 4, 6, 8], 300), ["heart_blood", "heart_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R4_Q, [8, 9, 10, 11], 400), ["heart_reasoning"])
    s07 = puzzle_stage(r, 7, [("4/4", 4, 4), ("1/2", 1, 2), ("1/3", 1, 3)],
                       ["heart_blood", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 4 chambers are on the left side?",
                                 "كم عدد حجرات القلب الأربع الموجودة في الجانب الأيسر؟",
                                 ["1", "2", "3", "4"], 1),
                       instruction_override=(
                           "All 4 chambers work together. 4 of 4 chambers work together. "
                           "The heart has 2 sides. 1 of 2 sides pumps blood to the whole body. "
                           "Blood has 3 parts: red cells, white cells and tiny platelets. "
                           "1 of 3 parts fights germs. "
                           "Match the fractions, then answer the question.",
                           "كل الحجرات الأربع تعمل معاً. و4 من 4 حجرات تعمل معاً. "
                           "القلب له جانبان. و1 من جانبين يضخ الدم إلى الجسم كله. "
                           "الدم فيه 3 أجزاء: خلايا حمراء وخلايا بيضاء وصفائح صغيرة. "
                           "و1 من 3 أجزاء يحارب الجراثيم. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    6, 350.0,
                    "Catch the multiples of 5! Your heart beats about 100,000 times a day, and 100,000 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! قلبك ينبض نحو 100,000 مرة في اليوم، والعدد 100,000 من مضاعفات 5.",
                    ["number_sense", "heart_blood"])
    s09 = quiz_stage(r, 9, _qs(R4_Q, [0, 2, 3, 5, 9, 10], 500), ["heart_blood", "heart_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R4_Q, [1, 4, 5, 7, 8, 11], 600), ["heart_blood", "heart_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
R5_Q = [
    ("What do your lungs do?",
     "ماذا تفعل رئتاك؟",
     "They take air in and send oxygen to your blood", "They pump blood", "They digest food", "They make bones", "breathing",
     "Lungs are for breathing, not pumping or digesting.",
     "الرئتان للتنفس، وليستا للضخ أو الهضم.",
     "Your lungs take air in and send oxygen to your blood.",
     "رئتاك تأخذان الهواء وترسلان الأكسجين إلى دمك."),
    ("Which muscle helps you breathe?",
     "أي عضلة تساعدك على التنفس؟",
     "Diaphragm", "Heart", "Jaw", "Toe muscle", "breathing",
     "It is a flat muscle under your lungs that moves down when you breathe in.",
     "إنها عضلة مسطحة تحت رئتيك تتحرك إلى أسفل عندما تستنشق.",
     "The diaphragm is the muscle that helps you breathe.",
     "الحجاب الحاجز هو العضلة التي تساعدك على التنفس."),
    ("What is the tube that carries air to your lungs?",
     "ما الأنبوب الذي يحمل الهواء إلى رئتيك؟",
     "Windpipe", "Food pipe", "Blood vessel", "Nerve", "breathing",
     "Air travels down a tube in your throat to your lungs.",
     "الهواء يسافر في أنبوب في حلقك إلى رئتيك.",
     "The windpipe carries air to your lungs.",
     "القصبة الهوائية تحمل الهواء إلى رئتيك."),
    ("What happens to your chest when you breathe in?",
     "ماذا يحدث لصدرك عندما تستنشق؟",
     "It gets bigger", "It gets smaller", "It stays the same", "It disappears", "breathing",
     "Put your hand on your chest and breathe in.",
     "ضع يدك على صدرك واستنشق.",
     "When you breathe in, your chest gets bigger.",
     "عندما تستنشق، يكبر صدرك."),
    ("Why is it good to breathe in through your nose?",
     "لماذا من الجيد أن تستنشق من أنفك؟",
     "Your nose warms and cleans the air", "Your nose makes air cold", "Your nose stops air", "Your nose makes sounds", "breathing",
     "Your nose is like a filter for the air.",
     "أنفك مثل مرشح للهواء.",
     "Your nose warms and cleans the air before it reaches your lungs.",
     "أنفك يدفئ الهواء وينظفه قبل أن يصل إلى رئتيك."),
    ("Where does the oxygen go after your lungs take it in?",
     "إلى أين يذهب الأكسجين بعد أن تأخذه رئتاك؟",
     "Into your blood", "Into your stomach", "Into your bones", "Into your hair", "breathing",
     "Blood picks up the oxygen and carries it around.",
     "الدم يلتقط الأكسجين ويحمله في أنحاء الجسم.",
     "Oxygen goes from your lungs into your blood.",
     "الأكسجين ينتقل من رئتيك إلى دمك."),
    ("How does air get to your lungs?",
     "كيف يصل الهواء إلى رئتيك؟",
     "Through your nose or mouth, then down the windpipe", "Through your ears", "Through your skin", "Through your stomach", "breathing",
     "Follow the path of a breath.",
     "تتبع مسار النفس.",
     "Air comes in through your nose or mouth, then down the windpipe to your lungs.",
     "الهواء يدخل من أنفك أو فمك، ثم ينزل عبر القصبة الهوائية إلى رئتيك."),
    ("What do you do when you yawn?",
     "ماذا تفعل عندما تتثاءب؟",
     "You take a big deep breath", "You stop breathing", "You hold your breath", "You breathe out only", "breathing",
     "A yawn is a very big breath in.",
     "التثاؤب هو شهيق كبير جداً.",
     "When you yawn, you take a big deep breath.",
     "عندما تتثاءب، تأخذ نفساً عميقاً كبيراً."),
    ("Why do we breathe faster when we run?",
     "لماذا نتنفس أسرع عندما نجري؟",
     "Your body needs more oxygen", "Your lungs get tired", "Your heart stops", "Air gets heavier", "breathing_reasoning",
     "Running makes your body work harder.",
     "الجري يجعل جسمك يعمل بجهد أكبر.",
     "When you run, your body needs more oxygen, so you breathe faster.",
     "عندما تجري، يحتاج جسمك إلى أكسجين أكثر، فتتنفس أسرع."),
    ("Why do we cough?",
     "لماذا نسعل؟",
     "To clear dust or germs out of the airways", "To make a loud sound", "To help us sleep", "To taste food", "breathing_reasoning",
     "A cough pushes things out of your airways.",
     "السعال يدفع الأشياء خارج مجاري الهواء.",
     "We cough to clear dust or germs out of the airways.",
     "نسعل لتنظيف الغبار أو الجراثيم من مجاري الهواء."),
    ("Why do we need oxygen?",
     "لماذا نحتاج إلى الأكسجين؟",
     "Oxygen helps your body turn food into energy", "Oxygen makes you taller", "Oxygen keeps you warm only", "Oxygen makes your hair grow", "breathing_reasoning",
     "Your body uses oxygen and food to make energy.",
     "جسمك يستخدم الأكسجين والطعام لصنع الطاقة.",
     "Oxygen helps your body turn food into energy.",
     "الأكسجين يساعد جسمك على تحويل الطعام إلى طاقة."),
    ("Why is fresh air good for you?",
     "لماذا الهواء النقي جيد لك؟",
     "It helps you feel awake and breathe easily", "It makes you sleepy", "It makes you hungry", "It makes your bones soft", "breathing_reasoning",
     "Fresh air feels clean and easy to breathe.",
     "الهواء النقي يشعرك بالنظافة وسهولة التنفس.",
     "Fresh air helps you feel awake and breathe easily.",
     "الهواء النقي يساعدك على الشعور باليقظة والتنفس بسهولة."),
]


def region5():
    r = 5
    s01 = quiz_stage(r, 1, _qs(R5_Q, [0, 1, 2, 3], 100), ["breathing"])
    s02 = puzzle_stage(r, 2, [("1/2", 1, 2), ("1/3", 1, 3), ("2/3", 2, 3), ("3/4", 3, 4)],
                       ["breathing", "fraction_recognition"],
                       instruction_override=(
                           "You have 2 lungs. 1 of 2 lungs is on the left. "
                           "Breathing has 3 jobs: take in oxygen, send out carbon dioxide, and help you speak. "
                           "1 of 3 jobs is helping you speak. 2 of 3 jobs are about gases. "
                           "4 helpers move air: your nose, your mouth, your windpipe and your lungs. "
                           "3 of 4 helpers move air in and out. "
                           "Match each fraction to the pie that shows it.",
                           "لديك رئتان. و1 من رئتين في الجانب الأيسر. "
                           "للتنفس 3 وظائف: أخذ الأكسجين، وإخراج ثاني أكسيد الكربون، والمساعدة على الكلام. "
                           "و1 من 3 وظائف هي المساعدة على الكلام. و2 من 3 وظائف تتعلق بالغازات. "
                           "وهناك 4 مساعدين يحركان الهواء: أنفك وفمك وقصبتك الهوائية ورئتاك. "
                           "و3 من 4 مساعدين يحركان الهواء للداخل والخارج. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R5_Q, [4, 5, 6, 7], 200), ["breathing"])
    s04 = run_stage(r, 4, "even", [10, 3, 16, 7, 22, 5, 28, 9, 34, 11],
                    5, 320.0,
                    "Catch the even numbers! You have 2 lungs, and 2 is even.",
                    "اجمع الأعداد الزوجية! لديك رئتان، والعدد 2 زوجي.",
                    ["number_sense", "breathing"])
    s05 = quiz_stage(r, 5, _qs(R5_Q, [0, 1, 3, 4, 8], 300), ["breathing", "breathing_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R5_Q, [8, 9, 10, 11], 400), ["breathing_reasoning"])
    s07 = puzzle_stage(r, 7, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4)],
                       ["breathing", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 4 breath helpers move air?",
                                 "كم عدد مساعدي التنفس الأربعة الذين يحركان الهواء؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "4 helpers move air: your nose, your mouth, your windpipe and your lungs. "
                           "1 of 4 helpers is the windpipe. "
                           "2 of 4 helpers are your nose and mouth. "
                           "3 of 4 helpers move air in and out. "
                           "Match the fractions, then answer the question.",
                           "هناك 4 مساعدين يحركان الهواء: أنفك وفمك وقصبتك الهوائية ورئتاك. "
                           "و1 من 4 مساعدين هو القصبة الهوائية. "
                           "و2 من 4 مساعدين هما أنفك وفمك. "
                           "و3 من 4 مساعدين يحركان الهواء للداخل والخارج. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 360.0,
                    "Catch the multiples of 3! Breathing has 3 jobs, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! للتنفس 3 وظائف، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "breathing"])
    s09 = quiz_stage(r, 9, _qs(R5_Q, [0, 2, 5, 6, 9, 10], 500), ["breathing", "breathing_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R5_Q, [1, 3, 4, 7, 8, 11], 600), ["breathing", "breathing_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
R6_Q = [
    ("What is the order of digestion?",
     "ما هو ترتيب الهضم؟",
     "Mouth, stomach, intestines", "Stomach, mouth, intestines", "Mouth, intestines, stomach", "Intestines, stomach, mouth", "digestion",
     "Food starts in your mouth.",
     "الطعام يبدأ في فمك.",
     "Digestion goes mouth, then stomach, then intestines.",
     "الهضم يسير من الفم، ثم المعدة، ثم الأمعاء."),
    ("What comes after the stomach in digestion?",
     "ماذا يأتي بعد المعدة في الهضم؟",
     "Intestines", "Mouth", "Lungs", "Heart", "digestion",
     "Food leaves the stomach and goes into long tubes.",
     "الطعام يغادر المعدة ويدخل في أنابيب طويلة.",
     "After the stomach, food goes to the intestines.",
     "بعد المعدة، يذهب الطعام إلى الأمعاء."),
    ("About how many teeth do adults have?",
     "كم سناً لدى البالغين تقريباً؟",
     "32", "20", "28", "206", "digestion",
     "Adults have more teeth than children.",
     "البالغون لديهم أسنان أكثر من الأطفال.",
     "Adults have about 32 teeth.",
     "لدى البالغين نحو 32 سناً."),
    ("What does the stomach do?",
     "ماذا تفعل المعدة؟",
     "It mixes food with juices to break it down", "It pumps blood", "It helps you breathe", "It makes bones", "digestion",
     "The stomach is like a mixer for your food.",
     "المعدة مثل خلاط لطعامك.",
     "The stomach mixes food with juices to break it down.",
     "المعدة تخلط الطعام بالعصارات لتفتيته."),
    ("Which food group helps your muscles grow strong?",
     "أي مجموعة غذائية تساعد عضلاتك على النمو بقوة؟",
     "Protein foods like beans and eggs", "Sweets", "Fizzy drinks", "Chips", "digestion",
     "Protein is the food group that builds muscles.",
     "البروتين هو المجموعة الغذائية التي تبني العضلات.",
     "Protein foods like beans and eggs help your muscles grow strong.",
     "أطعمة البروتين مثل الفول والبيض تساعد عضلاتك على النمو بقوة."),
    ("What is a healthy plate?",
     "ما هو الطبق الصحي؟",
     "Half vegetables and fruits, with grains and protein", "All sweets", "Only meat", "Only bread", "digestion",
     "Half of the plate should be vegetables and fruits.",
     "نصف الطبق يجب أن يكون خضروات وفواكه.",
     "A healthy plate is half vegetables and fruits, with grains and protein.",
     "الطبق الصحي نصفه خضروات وفواكه، مع الحبوب والبروتين."),
    ("Why is water good for your body?",
     "لماذا الماء جيد لجسمك؟",
     "Water helps every part of your body work well", "Water makes you taller", "Water turns into bone", "Water makes you sleepy", "nutrition_reasoning",
     "Your body is mostly water, and it needs water to work.",
     "جسمك معظمه ماء، ويحتاج إلى الماء ليعمل.",
     "Water helps every part of your body work well.",
     "الماء يساعد كل جزء من جسمك على العمل بشكل جيد."),
    ("Which of these is a vegetable?",
     "أي مما يلي خضار؟",
     "Carrot", "Apple", "Bread", "Cheese", "digestion",
     "It grows in the ground and is orange.",
     "إنه ينمو في الأرض ولونه برتقالي.",
     "A carrot is a vegetable.",
     "الجزر خضار."),
    ("Why do we need to eat different foods?",
     "لماذا نحتاج إلى تناول أطعمة مختلفة؟",
     "Different foods give your body different things it needs", "So food looks pretty", "So you eat more", "So food tastes the same", "nutrition_reasoning",
     "No single food has everything your body needs.",
     "لا يوجد طعام واحد فيه كل ما يحتاجه جسمك.",
     "Different foods give your body different things it needs.",
     "الأطعمة المختلفة تعطي جسمك أشياء مختلفة يحتاجها."),
    ("Why should you eat vegetables every day?",
     "لماذا يجب أن تأكل الخضروات كل يوم؟",
     "Vegetables give you vitamins that keep you healthy", "Vegetables make you taller at once", "Vegetables turn into bones", "Vegetables make you run faster", "nutrition_reasoning",
     "Vegetables are full of vitamins.",
     "الخضروات مليئة بالفيتامينات.",
     "Vegetables give you vitamins that keep you healthy.",
     "الخضروات تعطيك فيتامينات تحافظ على صحتك."),
    ("Why is it good to drink water when you play?",
     "لماذا من الجيد أن تشرب الماء عندما تلعب؟",
     "Playing makes you lose water, and drinking puts it back", "Water makes you run faster", "Water cools your bones", "Water makes you hungry", "nutrition_reasoning",
     "When you play, you sweat and lose water.",
     "عندما تلعب، تعرق وتفقد الماء.",
     "Playing makes you lose water, and drinking puts it back.",
     "اللعب يجعلك تفقد الماء، والشرب يعيده."),
    ("Why does food need to be broken into tiny pieces?",
     "لماذا يحتاج الطعام إلى أن يُفتت إلى قطع صغيرة جداً؟",
     "So your body can take the good parts out of it", "So it tastes sweeter", "So it gets colder", "So it turns into water", "nutrition_reasoning",
     "Tiny pieces let your body take out what it needs.",
     "القطع الصغيرة تسمح لجسمك بأخذ ما يحتاجه.",
     "Food must be broken into tiny pieces so your body can take the good parts out of it.",
     "يجب تفتيت الطعام إلى قطع صغيرة حتى يستطيع جسمك أخذ الأجزاء الجيدة منه."),
]


def region6():
    r = 6
    s01 = quiz_stage(r, 1, _qs(R6_Q, [0, 1, 2, 3], 100), ["digestion"])
    s02 = puzzle_stage(r, 2, [("1/5", 1, 5), ("1/3", 1, 3), ("2/3", 2, 3), ("1/2", 1, 2)],
                       ["digestion", "fraction_recognition"],
                       instruction_override=(
                           "There are 5 food groups: fruits, vegetables, grains, protein and dairy. "
                           "1 of 5 food groups is fruit. "
                           "Digestion has 3 main parts: mouth, stomach and intestines. "
                           "1 of 3 parts is the mouth. 2 of 3 parts are inside your belly. "
                           "A healthy plate is half vegetables and fruits. "
                           "1 of 2 halves of the plate is vegetables and fruits. "
                           "Match each fraction to the pie that shows it.",
                           "هناك 5 مجموعات غذائية: الفواكه والخضروات والحبوب والبروتين والألبان. "
                           "و1 من 5 مجموعات غذائية هي الفاكهة. "
                           "للهضم 3 أجزاء رئيسية: الفم والمعدة والأمعاء. "
                           "و1 من 3 أجزاء هو الفم. و2 من 3 أجزاء داخل بطنك. "
                           "الطبق الصحي نصفه خضروات وفواكه. "
                           "و1 من نصفي الطبق هو الخضروات والفواكه. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R6_Q, [4, 5, 6, 7], 200), ["digestion", "nutrition_reasoning"])
    s04 = run_stage(r, 4, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10],
                    5, 335.0,
                    "Catch the multiples of 3! Digestion has 3 main parts, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! للهضم 3 أجزاء رئيسية، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "digestion"])
    s05 = quiz_stage(r, 5, _qs(R6_Q, [0, 1, 2, 4, 8], 300), ["digestion", "nutrition_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R6_Q, [8, 9, 10, 11], 400), ["nutrition_reasoning"])
    s07 = puzzle_stage(r, 7, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4)],
                       ["digestion", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 4 plate groups are fruits and vegetables?",
                                 "كم عدد مجموعات الطبق الأربع التي هي فواكه وخضروات؟",
                                 ["1", "2", "3", "4"], 1),
                       instruction_override=(
                           "A healthy plate has 4 groups: vegetables, fruits, grains and protein. "
                           "1 of 4 groups is grains. "
                           "2 of 4 groups are fruits and vegetables. "
                           "3 of 4 groups are not grains. "
                           "Match the fractions, then answer the question.",
                           "الطبق الصحي فيه 4 مجموعات: الخضروات والفواكه والحبوب والبروتين. "
                           "و1 من 4 مجموعات هي الحبوب. "
                           "و2 من 4 مجموعات هي الفواكه والخضروات. "
                           "و3 من 4 مجموعات ليست حبوباً. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 18, 11],
                    6, 375.0,
                    "Catch the even numbers! A healthy plate has 4 groups, and 4 is even.",
                    "اجمع الأعداد الزوجية! الطبق الصحي فيه 4 مجموعات، والعدد 4 زوجي.",
                    ["number_sense", "digestion"])
    s09 = quiz_stage(r, 9, _qs(R6_Q, [0, 3, 5, 6, 9, 10], 500), ["digestion", "nutrition_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R6_Q, [1, 2, 4, 7, 8, 11], 600), ["digestion", "nutrition_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
R7_Q = [
    ("What does your brain do?",
     "ماذا يفعل دماغك؟",
     "It controls your body and helps you think", "It pumps blood", "It digests food", "It helps you breathe", "brain_nerves",
     "The brain is the boss of your body.",
     "الدماغ هو رئيس جسمك.",
     "Your brain controls your body and helps you think.",
     "دماغك يتحكم في جسمك ويساعدك على التفكير."),
    ("What carries messages between your brain and your body?",
     "ما الذي يحمل الرسائل بين دماغك وجسمك؟",
     "Nerves", "Bones", "Blood vessels", "Muscles", "brain_nerves",
     "Messages travel along tiny paths all over your body.",
     "الرسائل تسافر على مسارات صغيرة في كل أنحاء جسمك.",
     "Nerves carry messages between your brain and your body.",
     "الأعصاب تحمل الرسائل بين دماغك وجسمك."),
    ("Which part of the brain helps you keep your balance?",
     "أي جزء من الدماغ يساعدك على الحفاظ على توازنك؟",
     "Cerebellum", "Cerebrum", "Brain stem", "Skull", "brain_nerves",
     "It sits at the back of your brain and helps you move smoothly.",
     "إنه يجلس في مؤخرة دماغك ويساعدك على الحركة بسلاسة.",
     "The cerebellum helps you keep your balance.",
     "المخيخ يساعدك على الحفاظ على توازنك."),
    ("What does the biggest part of your brain help you do?",
     "ماذا يساعدك أكبر جزء في دماغك على فعله؟",
     "Think and remember", "Pump blood", "Breathe", "Digest food", "brain_nerves",
     "The biggest part is for thinking and remembering.",
     "أكبر جزء مخصص للتفكير والتذكر.",
     "The biggest part of your brain helps you think and remember.",
     "أكبر جزء في دماغك يساعدك على التفكير والتذكر."),
    ("How does your brain know you touched something hot?",
     "كيف يعرف دماغك أنك لمست شيئاً ساخناً؟",
     "Nerves send a fast message to your brain", "Your bones tell it", "Your blood tells it", "Your skin thinks", "brain_nerves",
     "The message travels very fast.",
     "الرسالة تسافر بسرعة كبيرة جداً.",
     "Nerves send a fast message to your brain.",
     "الأعصاب ترسل رسالة سريعة إلى دماغك."),
    ("What does your brain do while you sleep?",
     "ماذا يفعل دماغك أثناء نومك؟",
     "It sorts out what you learned", "It stops working", "It pumps blood faster", "It grows new bones", "brain_nerves",
     "Sleep is when your brain tidies up the day.",
     "النوم هو الوقت الذي يرتب فيه دماغك يومك.",
     "While you sleep, your brain sorts out what you learned.",
     "أثناء نومك، يرتب دماغك ما تعلمته."),
    ("Which part of the brain keeps your heart beating and helps you breathe?",
     "أي جزء من الدماغ يحافظ على نبض قلبك ويساعدك على التنفس؟",
     "Brain stem", "Cerebellum", "Cerebrum", "Skull", "brain_nerves",
     "It works all the time, even while you sleep.",
     "إنه يعمل طوال الوقت، حتى أثناء نومك.",
     "The brain stem keeps your heart beating and helps you breathe.",
     "جذع الدماغ يحافظ على نبض قلبك ويساعدك على التنفس."),
    ("What helps your brain learn new things?",
     "ما الذي يساعد دماغك على تعلم أشياء جديدة؟",
     "Practising and trying again", "Only sleeping", "Only eating sweets", "Never trying", "brain_nerves",
     "The more you try, the better your brain gets at it.",
     "كلما حاولت أكثر، أصبح دماغك أفضل في ذلك.",
     "Practising and trying again helps your brain learn new things.",
     "التدريب والمحاولة مرة أخرى يساعدان دماغك على تعلم أشياء جديدة."),
    ("Why is sleep good for your brain?",
     "لماذا النوم جيد لدماغك؟",
     "Sleep helps your brain rest and remember", "Sleep makes your brain smaller", "Sleep stops your brain", "Sleep makes you forget", "brain_reasoning",
     "Your brain needs rest to remember well.",
     "دماغك يحتاج إلى الراحة ليتذكر جيداً.",
     "Sleep helps your brain rest and remember.",
     "النوم يساعد دماغك على الراحة والتذكر."),
    ("Why do we practise things many times?",
     "لماذا نتدرب على الأشياء مرات كثيرة؟",
     "Practising makes the brain's messages faster and stronger", "Practising makes bones longer", "Practising stops the brain", "Practising makes you taller", "brain_reasoning",
     "Every try makes the message path stronger.",
     "كل محاولة تجعل مسار الرسالة أقوى.",
     "Practising makes the brain's messages faster and stronger.",
     "التدريب يجعل رسائل الدماغ أسرع وأقوى."),
    ("Why do you pull your hand away fast from something hot?",
     "لماذا تسحب يدك بسرعة من شيء ساخن؟",
     "Your nerves send a quick warning to your brain", "Your bones pull it away", "Your blood pushes it", "Your muscles think first", "brain_reasoning",
     "The warning has to be fast to protect you.",
     "يجب أن يكون التحذير سريعاً لحمايتك.",
     "Your nerves send a quick warning to your brain.",
     "أعصابك ترسل تحذيراً سريعاً إلى دماغك."),
    ("Why is it good to learn new things?",
     "لماذا من الجيد أن تتعلم أشياء جديدة؟",
     "Learning keeps your brain active and growing", "Learning makes your head bigger", "Learning stops your brain resting", "Learning makes you sleepy", "brain_reasoning",
     "A busy brain is a healthy brain.",
     "الدماغ المشغول دماغ صحي.",
     "Learning keeps your brain active and growing.",
     "التعلم يحافظ على نشاط دماغك ونموه."),
]


def region7():
    r = 7
    s01 = quiz_stage(r, 1, _qs(R7_Q, [0, 1, 2, 3], 100), ["brain_nerves"])
    s02 = puzzle_stage(r, 2, [("1/2", 1, 2), ("1/3", 1, 3), ("2/3", 2, 3), ("2/4", 2, 4)],
                       ["brain_nerves", "fraction_recognition"],
                       instruction_override=(
                           "Your brain has 2 halves. 1 of 2 halves is the left half. "
                           "Your brain has 3 main parts: the big cerebrum, the cerebellum, and the brain stem. "
                           "1 of 3 parts helps you balance. 2 of 3 parts are the cerebrum and the cerebellum. "
                           "Your brain has 4 jobs: think, remember, feel and move. "
                           "2 of 4 jobs are thinking and remembering. "
                           "Match each fraction to the pie that shows it.",
                           "دماغك له نصفان. و1 من نصفين هو النصف الأيسر. "
                           "ودماغك له 3 أجزاء رئيسية: المخ الكبير والمخيخ وجذع الدماغ. "
                           "و1 من 3 أجزاء يساعدك على التوازن. و2 من 3 أجزاء هما المخ والمخيخ. "
                           "ودماغك له 4 وظائف: التفكير والتذكر والشعور والحركة. "
                           "و2 من 4 وظائف هما التفكير والتذكر. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R7_Q, [4, 5, 6, 7], 200), ["brain_nerves"])
    s04 = run_stage(r, 4, "multiple_of_3", [6, 4, 9, 7, 15, 8, 18, 5, 21, 10],
                    5, 350.0,
                    "Catch the multiples of 3! Your brain has 3 main parts, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! دماغك له 3 أجزاء رئيسية، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "brain_nerves"])
    s05 = quiz_stage(r, 5, _qs(R7_Q, [0, 1, 2, 4, 8], 300), ["brain_nerves", "brain_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R7_Q, [8, 9, 10, 11], 400), ["brain_reasoning"])
    s07 = puzzle_stage(r, 7, [("3/4", 3, 4), ("1/4", 1, 4), ("1/5", 1, 5)],
                       ["brain_nerves", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 4 brain jobs are thinking, feeling and moving?",
                                 "كم عدد وظائف الدماغ الأربع التي هي التفكير والشعور والحركة؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "Your brain has 4 jobs: think, remember, feel and move. "
                           "3 of 4 jobs are thinking, feeling and moving. "
                           "1 of 4 jobs is remembering. "
                           "You have 5 senses, and their messages travel to the brain. "
                           "1 of 5 senses is touch. "
                           "Match the fractions, then answer the question.",
                           "دماغك له 4 وظائف: التفكير والتذكر والشعور والحركة. "
                           "و3 من 4 وظائف هي التفكير والشعور والحركة. "
                           "و1 من 4 وظائف هو التذكر. "
                           "ولديك 5 حواس، ورسائلها تسافر إلى الدماغ. "
                           "و1 من 5 حواس هي اللمس. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    6, 390.0,
                    "Catch the multiples of 5! You have 5 senses, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! لديك 5 حواس، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "brain_nerves"])
    s09 = quiz_stage(r, 9, _qs(R7_Q, [0, 3, 5, 6, 9, 10], 500), ["brain_nerves", "brain_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R7_Q, [1, 2, 4, 7, 8, 11], 600), ["brain_nerves", "brain_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
R8_Q = [
    ("What are germs?",
     "ما هي الجراثيم؟",
     "Tiny living things too small to see", "Tiny stones", "Small toys", "Little hairs", "microbes",
     "You cannot see them, but they are alive.",
     "لا تستطيع رؤيتها، لكنها حية.",
     "Germs are tiny living things too small to see.",
     "الجراثيم كائنات حية صغيرة جداً لا يمكن رؤيتها."),
    ("What is the best way to wash germs off your hands?",
     "ما أفضل طريقة لغسل الجراثيم من يديك؟",
     "Soap and water", "Only water", "Only air", "A dry cloth", "microbes",
     "Soap and water together wash germs away.",
     "الصابون والماء معاً يغسلان الجراثيم.",
     "Soap and water is the best way to wash germs off your hands.",
     "الصابون والماء هما أفضل طريقة لغسل الجراثيم من يديك."),
    ("When should you wash your hands?",
     "متى يجب أن تغسل يديك؟",
     "Before eating and after the toilet", "Only in the morning", "Only when they look dirty", "Never", "hygiene",
     "Wash before food touches your hands, and after the toilet.",
     "اغسل قبل أن يلمس الطعام يديك، وبعد الحمام.",
     "Wash your hands before eating and after the toilet.",
     "اغسل يديك قبل الأكل وبعد الحمام."),
    ("How long should you scrub your hands with soap?",
     "كم من الوقت يجب أن تفرك يديك بالصابون؟",
     "About 20 seconds", "About 2 seconds", "About 2 minutes", "About 1 hour", "hygiene",
     "Sing a short song twice while you scrub.",
     "غنِّ أغنية قصيرة مرتين أثناء الفرك.",
     "Scrub your hands with soap for about 20 seconds.",
     "افرك يديك بالصابون لمدة 20 ثانية تقريباً."),
    ("What should you do when you cough or sneeze?",
     "ماذا يجب أن تفعل عندما تسعل أو تعطس؟",
     "Cover your mouth with your elbow", "Cough into the air", "Cover your eyes", "Shout loudly", "hygiene",
     "Your elbow stops germs from flying to others.",
     "مرفقك يمنع الجراثيم من الطيران إلى الآخرين.",
     "Cover your mouth with your elbow when you cough or sneeze.",
     "غطِّ فمك بمرفقك عندما تسعل أو تعطس."),
    ("Why do we brush our teeth?",
     "لماذا ننظف أسناننا بالفرشاة؟",
     "To clean away food and germs", "To make teeth longer", "To change tooth colour", "To make teeth softer", "hygiene",
     "Food and germs stay on teeth after eating.",
     "الطعام والجراثيم تبقى على الأسنان بعد الأكل.",
     "We brush our teeth to clean away food and germs.",
     "ننظف أسناننا لإزالة الطعام والجراثيم."),
    ("Which of these spreads germs?",
     "أي مما يلي ينشر الجراثيم؟",
     "Sharing a toothbrush", "Washing your hands", "Drinking clean water", "Sleeping well", "microbes",
     "Sharing things that touch your mouth can share germs.",
     "مشاركة الأشياء التي تلمس فمك قد تشارك الجراثيم.",
     "Sharing a toothbrush spreads germs.",
     "مشاركة فرشاة الأسنان تنشر الجراثيم."),
    ("What do white blood cells do?",
     "ماذا تفعل خلايا الدم البيضاء؟",
     "They fight germs inside your body", "They carry oxygen", "They pump blood", "They help you breathe", "microbes",
     "White cells are your body's germ fighters.",
     "الخلايا البيضاء هي مقاتلات الجراثيم في جسمك.",
     "White blood cells fight germs inside your body.",
     "خلايا الدم البيضاء تحارب الجراثيم داخل جسمك."),
    ("Why do we use soap and not only water?",
     "لماذا نستخدم الصابون وليس الماء فقط؟",
     "Soap helps lift germs off your skin", "Soap makes water colder", "Soap makes hands smell nice only", "Soap turns germs into water", "germs_reasoning",
     "Water alone cannot lift all the germs off.",
     "الماء وحده لا يستطيع إزالة كل الجراثيم.",
     "Soap helps lift germs off your skin.",
     "الصابون يساعد على إزالة الجراثيم من جلدك."),
    ("Why should you wash your hands after playing outside?",
     "لماذا يجب أن تغسل يديك بعد اللعب في الخارج؟",
     "Playing outside can put germs on your hands", "Hands get bigger outside", "Hands get cold outside", "Hands change colour outside", "germs_reasoning",
     "Outside things you touch can carry germs.",
     "الأشياء التي تلمسها في الخارج قد تحمل الجراثيم.",
     "Playing outside can put germs on your hands.",
     "اللعب في الخارج قد يضع الجراثيم على يديك."),
    ("Why do we cover our mouth when we cough?",
     "لماذا نغطي فمنا عندما نسعل؟",
     "To stop germs flying to other people", "To make coughs quieter", "To warm the air", "To hide your teeth", "germs_reasoning",
     "A cough can send germs flying through the air.",
     "السعال قد يرسل الجراثيم طائرة في الهواء.",
     "We cover our mouth to stop germs flying to other people.",
     "نغطي فمنا لمنع الجراثيم من الطيران إلى الآخرين."),
    ("Why is it good to sleep well and eat well?",
     "لماذا من الجيد أن تنام جيداً وتأكل جيداً؟",
     "Sleep and good food help your body fight germs", "They make you taller at once", "They turn germs into food", "They make your hair grow faster", "germs_reasoning",
     "A rested, well-fed body fights germs better.",
     "الجسم المرتاح والمتغذي جيداً يحارب الجراثيم بشكل أفضل.",
     "Sleep and good food help your body fight germs.",
     "النوم الجيد والطعام الجيد يساعدان جسمك على محاربة الجراثيم."),
]


def region8():
    r = 8
    s01 = quiz_stage(r, 1, _qs(R8_Q, [0, 1, 2, 3], 100), ["microbes", "hygiene"])
    s02 = puzzle_stage(r, 2, [("1/5", 1, 5), ("1/2", 1, 2), ("1/4", 1, 4), ("2/4", 2, 4)],
                       ["microbes", "fraction_recognition"],
                       instruction_override=(
                           "Washing hands has 5 steps: wet, soap, scrub, rinse, dry. "
                           "1 of 5 steps is using soap. "
                           "You have 2 hands. 1 of 2 hands is your left hand. "
                           "There are 4 times to wash your hands: before eating, after the toilet, "
                           "after playing outside, and after coughing. "
                           "1 of 4 times is before eating. "
                           "2 of 4 times are after playing outside and after coughing. "
                           "Match each fraction to the pie that shows it.",
                           "غسل اليدين له 5 خطوات: البلل والصابون والفرك والشطف والتجفيف. "
                           "و1 من 5 خطوات هي استخدام الصابون. "
                           "لديك يدان. و1 من يدين هي يدك اليسرى. "
                           "وهناك 4 أوقات لغسل اليدين: قبل الأكل، وبعد الحمام، وبعد اللعب في الخارج، وبعد السعال. "
                           "و1 من 4 أوقات هو قبل الأكل. "
                           "و2 من 4 أوقات هما بعد اللعب في الخارج وبعد السعال. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R8_Q, [4, 5, 6, 7], 200), ["hygiene", "microbes"])
    s04 = run_stage(r, 4, "multiple_of_5", [5, 8, 10, 3, 15, 7, 20, 4, 25, 6],
                    5, 365.0,
                    "Catch the multiples of 5! Washing hands has 5 steps, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! غسل اليدين له 5 خطوات، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "hygiene"])
    s05 = quiz_stage(r, 5, _qs(R8_Q, [0, 1, 2, 4, 8], 300), ["microbes", "hygiene", "germs_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R8_Q, [8, 9, 10, 11], 400), ["germs_reasoning"])
    s07 = puzzle_stage(r, 7, [("3/4", 3, 4), ("1/3", 1, 3), ("2/3", 2, 3)],
                       ["microbes", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 4 handwashing times are after something?",
                                 "كم عدد أوقات غسل اليدين الأربعة التي تأتي بعد شيء ما؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "There are 4 times to wash your hands: before eating, after the toilet, "
                           "after playing outside, and after coughing. "
                           "3 of 4 times are after something. "
                           "3 things fight germs when you wash: soap, water and scrubbing. "
                           "1 of 3 is soap. 2 of 3 are soap and water. "
                           "Match the fractions, then answer the question.",
                           "هناك 4 أوقات لغسل اليدين: قبل الأكل، وبعد الحمام، وبعد اللعب في الخارج، وبعد السعال. "
                           "و3 من 4 أوقات تأتي بعد شيء ما. "
                           "وهناك 3 أشياء تحارب الجراثيم عند الغسل: الصابون والماء والفرك. "
                           "و1 من 3 هو الصابون. و2 من 3 هما الصابون والماء. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", [4, 7, 10, 3, 16, 9, 22, 5, 18, 11, 26, 13],
                    6, 405.0,
                    "Catch the even numbers! You have 2 hands to wash, and 2 is even.",
                    "اجمع الأعداد الزوجية! لديك يدان لتغسلهما، والعدد 2 زوجي.",
                    ["number_sense", "hygiene"])
    s09 = quiz_stage(r, 9, _qs(R8_Q, [0, 3, 5, 6, 9, 10], 500), ["microbes", "hygiene", "germs_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R8_Q, [1, 2, 4, 7, 8, 11], 600), ["microbes", "hygiene", "germs_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
R9_Q = [
    ("Which two systems help you run?",
     "أي نظامين يساعدانك على الجري؟",
     "Bones and muscles", "Heart and teeth", "Lungs and hair", "Skin and nails", "body_systems",
     "Running needs bones to hold you up and muscles to move.",
     "الجري يحتاج إلى العظام لتحملك والعضلات لتتحرك.",
     "Bones and muscles help you run.",
     "العظام والعضلات تساعدانك على الجري."),
    ("What do your lungs give to your blood?",
     "ماذا تعطي رئتاك لدمك؟",
     "Oxygen", "Food", "Water", "Carbon dioxide", "body_systems",
     "Lungs take oxygen from the air into the blood.",
     "الرئتان تأخذان الأكسجين من الهواء إلى الدم.",
     "Your lungs give oxygen to your blood.",
     "رئتاك تعطيان الأكسجين لدمك."),
    ("What does blood carry from your lungs to your muscles?",
     "ماذا يحمل الدم من رئتيك إلى عضلاتك؟",
     "Oxygen", "Food from the stomach", "Sound", "Light", "body_systems",
     "Blood picks up oxygen in the lungs and drops it at the muscles.",
     "الدم يلتقط الأكسجين في الرئتين ويوصله إلى العضلات.",
     "Blood carries oxygen from your lungs to your muscles.",
     "الدم يحمل الأكسجين من رئتيك إلى عضلاتك."),
    ("Which system tells your muscles to move?",
     "أي نظام يخبر عضلاتك أن تتحرك؟",
     "Brain and nerves", "Bones", "Skin", "Stomach", "body_systems",
     "Messages from the brain travel along nerves to the muscles.",
     "الرسائل من الدماغ تسافر عبر الأعصاب إلى العضلات.",
     "The brain and nerves tell your muscles to move.",
     "الدماغ والأعصاب يخبران عضلاتك أن تتحرك."),
    ("Which systems work together when you eat?",
     "أي الأنظمة تعمل معاً عندما تأكل؟",
     "Teeth, stomach, intestines and blood", "Lungs and ears", "Bones and hair", "Eyes and skin", "body_systems",
     "Eating uses teeth, stomach, intestines and blood together.",
     "الأكل يستخدم الأسنان والمعدة والأمعاء والدم معاً.",
     "Teeth, stomach, intestines and blood work together when you eat.",
     "الأسنان والمعدة والأمعاء والدم تعمل معاً عندما تأكل."),
    ("What happens to food after your stomach breaks it down?",
     "ماذا يحدث للطعام بعد أن تفتته معدتك؟",
     "Your intestines take the good parts into your blood", "It goes to your lungs", "It goes to your brain", "It disappears", "body_systems",
     "The good parts of food move from the intestines into the blood.",
     "الأجزاء الجيدة من الطعام تنتقل من الأمعاء إلى الدم.",
     "Your intestines take the good parts of food into your blood.",
     "أمعاؤك تأخذ الأجزاء الجيدة من الطعام إلى دمك."),
    ("Which systems work harder when you run?",
     "أي الأنظمة تعمل بجهد أكبر عندما تجري؟",
     "Heart and lungs", "Teeth and hair", "Skin and nails", "Bones and ears", "body_systems",
     "Running needs more blood pumping and more air.",
     "الجري يحتاج إلى ضخ دم أكثر وهواء أكثر.",
     "Your heart and lungs work harder when you run.",
     "قلبك ورئتاك يعملان بجهد أكبر عندما تجري."),
    ("What does your skin do for your body?",
     "ماذا يفعل جلدك لجسمك؟",
     "It protects what is inside", "It pumps blood", "It digests food", "It helps you think", "body_systems",
     "Skin is like a cover that keeps germs and dirt out.",
     "الجلد مثل غطاء يمنع الجراثيم والأوساخ.",
     "Your skin protects what is inside your body.",
     "جلدك يحمي ما بداخل جسمك."),
    ("Why do bones and muscles need the heart and lungs?",
     "لماذا تحتاج العظام والعضلات إلى القلب والرئتين؟",
     "Muscles need oxygen from blood to move", "Bones need air to grow", "Muscles need food from lungs", "The heart needs bones to beat", "systems_reasoning",
     "Muscles cannot move without oxygen from the blood.",
     "العضلات لا تستطيع الحركة دون الأكسجين من الدم.",
     "Bones and muscles need the heart and lungs because muscles need oxygen from blood to move.",
     "العظام والعضلات تحتاج إلى القلب والرئتين لأن العضلات تحتاج إلى الأكسجين من الدم لتتحرك."),
    ("Why does your body need all its systems to work together?",
     "لماذا يحتاج جسمك إلى أن تعمل كل أنظمته معاً؟",
     "Each system does a job the others cannot do alone", "One system can do everything", "Systems work alone", "The body has only one system", "systems_reasoning",
     "No single system can do everything.",
     "لا يوجد نظام واحد يستطيع فعل كل شيء.",
     "Each system does a job the others cannot do alone.",
     "كل نظام يقوم بعمل لا تستطيع الأنظمة الأخرى فعله وحدها."),
    ("Why do you feel hungry after playing a lot?",
     "لماذا تشعر بالجوع بعد اللعب كثيراً؟",
     "Playing uses energy, and food gives energy back", "Playing makes your stomach bigger", "Playing stops your blood", "Playing makes you thirsty only", "systems_reasoning",
     "Playing uses up energy from your food.",
     "اللعب يستهلك الطاقة من طعامك.",
     "Playing uses energy, and food gives energy back.",
     "اللعب يستهلك الطاقة، والطعام يعيد الطاقة."),
    ("Why is the body like a machine with many parts?",
     "لماذا يشبه الجسم آلة لها أجزاء كثيرة؟",
     "Every part has a job, and all the jobs work together", "Machines and bodies are the same", "The body is made of metal", "Machines can think", "systems_reasoning",
     "Like a machine, the body has parts that work together.",
     "مثل الآلة، الجسم له أجزاء تعمل معاً.",
     "Every part of the body has a job, and all the jobs work together.",
     "كل جزء في الجسم له وظيفة، وكل الوظائف تعمل معاً."),
]


def region9():
    r = 9
    s01 = quiz_stage(r, 1, _qs(R9_Q, [0, 1, 2, 3], 100), ["body_systems"])
    s02 = puzzle_stage(r, 2, [("1/6", 1, 6), ("2/6", 2, 6), ("3/6", 3, 6), ("4/6", 4, 6)],
                       ["body_systems", "fraction_recognition"],
                       instruction_override=(
                           "Your body has 6 systems: bones, muscles, blood, breathing, digestion and brain. "
                           "1 of 6 systems is the skeleton. "
                           "2 of 6 systems help you move: bones and muscles. "
                           "3 of 6 systems carry things around your body: blood, air and food. "
                           "4 of 6 systems work even when you sleep: heart, lungs, digestion and brain. "
                           "Match each fraction to the pie that shows it.",
                           "جسمك فيه 6 أنظمة: العظام والعضلات والدم والتنفس والهضم والدماغ. "
                           "و1 من 6 أنظمة هو الهيكل العظمي. "
                           "و2 من 6 أنظمة تساعدك على الحركة: العظام والعضلات. "
                           "و3 من 6 أنظمة تحمل الأشياء في أنحاء جسمك: الدم والهواء والطعام. "
                           "و4 من 6 أنظمة تعمل حتى أثناء نومك: القلب والرئتان والهضم والدماغ. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _qs(R9_Q, [4, 5, 6, 7], 200), ["body_systems"])
    s04 = run_stage(r, 4, "multiple_of_3", [3, 8, 6, 5, 12, 7, 18, 4, 21, 9],
                    5, 380.0,
                    "Catch the multiples of 3! Your body has 6 systems, and 6 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! جسمك فيه 6 أنظمة، والعدد 6 من مضاعفات 3.",
                    ["number_sense", "body_systems"])
    s05 = quiz_stage(r, 5, _qs(R9_Q, [0, 1, 3, 4, 8], 300), ["body_systems", "systems_reasoning"])
    s06 = quiz_stage(r, 6, _qs(R9_Q, [8, 9, 10, 11], 400), ["systems_reasoning"])
    s07 = puzzle_stage(r, 7, [("5/6", 5, 6), ("1/6", 1, 6), ("2/6", 2, 6)],
                       ["body_systems", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 systems help you move?",
                                 "كم عدد أنظمة الجسم الستة التي تساعدك على الحركة؟",
                                 ["1", "2", "3", "4"], 1),
                       instruction_override=(
                           "When you run, 5 of 6 systems work hard; digestion rests a little. "
                           "1 of 6 systems rests a little when you run. "
                           "2 of 6 systems help you move: bones and muscles. "
                           "Match the fractions, then answer the question.",
                           "عندما تجري، تعمل 5 من 6 أنظمة بجهد؛ والهضم يستريح قليلاً. "
                           "و1 من 6 أنظمة يستريح قليلاً عندما تجري. "
                           "و2 من 6 أنظمة تساعدك على الحركة: العظام والعضلات. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    6, 420.0,
                    "Catch the multiples of 5! 5 of the 6 systems work hard when you run, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! 5 من 6 أنظمة تعمل بجهد عندما تجري، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "body_systems"])
    s09 = quiz_stage(r, 9, _qs(R9_Q, [0, 2, 5, 6, 9, 10], 500), ["body_systems", "systems_reasoning"])
    s10 = quiz_stage(r, 10, _qs(R9_Q, [1, 3, 4, 7, 8, 11], 600), ["body_systems", "systems_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
R10_Q = [
    ("Why do we wash our hands before eating?",
     "لماذا نغسل أيدينا قبل الأكل؟",
     "To wash germs off before they reach your food", "To make hands warm", "To make food taste better", "To dry your hands", "germs_reasoning",
     "Germs on your hands can move onto your food.",
     "الجراثيم على يديك يمكن أن تنتقل إلى طعامك.",
     "We wash our hands before eating to wash germs off before they reach our food.",
     "نغسل أيدينا قبل الأكل لإزالة الجراثيم قبل أن تصل إلى طعامنا."),
]


def _mix(rows, seed_base):
    """Build QSpecs from (table, index) rows, seeds vary placement."""
    return [Q(*(table[i]), seed_base + 7 * k + 3)
            for k, (table, i) in enumerate(rows)]


def region10():
    r = 10
    s01 = quiz_stage(r, 1, _mix([(R2_Q, 0), (R1_Q, 2), (R4_Q, 2), (R7_Q, 1)], 100),
                     ["skeleton", "senses", "heart_blood", "brain_nerves"])
    s02 = puzzle_stage(r, 2, [("1/5", 1, 5), ("2/4", 2, 4), ("1/3", 1, 3), ("3/4", 3, 4)],
                       ["body_mastery", "fraction_recognition"],
                       instruction_override=(
                           "You have 5 senses. 1 of 5 senses is smell. "
                           "The heart has 4 chambers. 2 of 4 chambers are on the left side. "
                           "There are 3 kinds of muscle. 1 of 3 kinds is the heart muscle. "
                           "A healthy plate has 4 groups. 3 of 4 groups are not grains. "
                           "Match each fraction to the pie that shows it.",
                           "لديك 5 حواس. و1 من 5 حواس هي الشم. "
                           "القلب فيه 4 حجرات. و2 من 4 حجرات في الجانب الأيسر. "
                           "وهناك 3 أنواع من العضلات. و1 من 3 أنواع هو عضلة القلب. "
                           "والطبق الصحي فيه 4 مجموعات. و3 من 4 مجموعات ليست حبوباً. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, _mix([(R8_Q, 3), (R6_Q, 3), (R5_Q, 1), (R3_Q, 1)], 200),
                     ["hygiene", "digestion", "breathing", "muscles"])
    s04 = run_stage(r, 4, "even", [8, 5, 12, 7, 18, 3, 24, 9, 30, 11],
                    5, 395.0,
                    "Catch the even numbers! Adults have about 32 teeth, and 32 is even.",
                    "اجمع الأعداد الزوجية! لدى البالغين نحو 32 سناً، والعدد 32 زوجي.",
                    ["number_sense", "body_mastery"])
    s05 = quiz_stage(r, 5, _mix([(R2_Q, 0), (R1_Q, 2), (R8_Q, 3), (R5_Q, 1), (R10_Q, 0)], 300),
                     ["skeleton", "senses", "hygiene", "breathing", "germs_reasoning"])
    s06 = quiz_stage(r, 6, _mix([(R10_Q, 0), (R9_Q, 9), (R3_Q, 8), (R7_Q, 8)], 400),
                     ["germs_reasoning", "systems_reasoning", "muscle_reasoning", "brain_reasoning"])
    s07 = puzzle_stage(r, 7, [("4/6", 4, 6), ("1/6", 1, 6), ("2/6", 2, 6)],
                       ["body_mastery", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 systems work even when you sleep?",
                                 "كم عدد أنظمة الجسم الستة التي تعمل حتى أثناء نومك؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "Your body has 6 systems. "
                           "4 of 6 systems work even when you sleep: heart, lungs, digestion and brain. "
                           "1 of 6 systems is the skeleton. "
                           "2 of 6 systems help you move: bones and muscles. "
                           "Match the fractions, then answer the question.",
                           "جسمك فيه 6 أنظمة. "
                           "و4 من 6 أنظمة تعمل حتى أثناء نومك: القلب والرئتان والهضم والدماغ. "
                           "و1 من 6 أنظمة هو الهيكل العظمي. "
                           "و2 من 6 أنظمة تساعدك على الحركة: العظام والعضلات. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 435.0,
                    "Catch the multiples of 3! There are 3 kinds of muscle, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! هناك 3 أنواع من العضلات، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "body_mastery"])
    s09 = quiz_stage(r, 9, _mix([(R2_Q, 0), (R4_Q, 2), (R7_Q, 1), (R6_Q, 3), (R3_Q, 1), (R9_Q, 9)], 500),
                     ["skeleton", "heart_blood", "brain_nerves", "digestion", "muscles", "systems_reasoning"])
    s10 = quiz_stage(r, 10, _mix([(R1_Q, 2), (R8_Q, 3), (R6_Q, 3), (R5_Q, 1), (R10_Q, 0), (R7_Q, 8)], 600),
                     ["senses", "hygiene", "digestion", "breathing", "germs_reasoning", "brain_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ emitter
BUILDERS = {1: region1, 2: region2, 3: region3, 4: region4, 5: region5,
            6: region6, 7: region7, 8: region8, 9: region9, 10: region10}

BAD_TEXT = ("todo", "xxx", "lorem", "placeholder", "tbd", "fixme")


def _fmt_l10n_entry(key, val):
    return '%s: {"ar": %s, "en": %s}' % (
        json.dumps(key, ensure_ascii=False),
        json.dumps(val["ar"], ensure_ascii=False),
        json.dumps(val["en"], ensure_ascii=False))


def main():
    all_stages = []
    for r in range(1, 11):
        meta = REGIONS[r]
        L("REGION.BODY.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.BODY.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "body_r%d_s%02d" % (r, i)
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.BODY.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "body", "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # Write the flat locale fragment (all new keys, AR+EN). Does NOT
    # touch data/l10n.json or data/kingdoms.json.
    frag_dir = os.path.join(ROOT, "data", "l10n_fragments")
    os.makedirs(frag_dir, exist_ok=True)
    frag_path = os.path.join(frag_dir, "body.json")
    lines = ["{"]
    for i, k in enumerate(sorted(L10N.keys())):
        comma = "," if i < len(L10N) - 1 else ""
        lines.append(_fmt_l10n_entry(k, L10N[k]) + comma)
    lines.append("}")
    with open(frag_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("fragment: %s (%d keys)" % (frag_path, len(L10N)))

    # ---- self-check on the written files (no Godot) ----
    # No collision with the existing project locale file.
    with open(os.path.join(ROOT, "data", "l10n.json"), encoding="utf-8") as f:
        existing = json.load(f)
    clash = [k for k in L10N if k in existing]
    assert not clash, "locale collision with data/l10n.json: %s" % clash
    # No placeholder text anywhere in the new locales.
    for k, v in L10N.items():
        for lang in ("ar", "en"):
            assert v[lang], "empty locale string: %s %s" % (k, lang)
            low = v[lang].lower()
            assert not any(b in low for b in BAD_TEXT), \
                "placeholder text in %s: %s" % (k, v[lang])
    ids = []
    n_quiz_q = 0
    for r in range(1, 11):
        with open(os.path.join(ROOT, "data", "kingdoms", "body",
                               "region%02d.json" % r), encoding="utf-8") as f:
            doc = json.load(f)
        assert doc["kingdom_id"] == KINGDOM and doc["region_id"] == REGIONS[r]["id"]
        assert doc["name_key"] == "REGION.BODY.R%d.NAME" % r
        assert [st["sequence_number"] for st in doc["stages"]] == list(range(1, 11)), \
            "sequence chain broken in region %d" % r
        assert [st["stage_id"] for st in doc["stages"]] == \
            ["body_r%d_s%02d" % (r, i) for i in range(1, 11)]
        assert doc["stages"][0]["template_id"] == "quiz"
        templates = [st["template_id"] for st in doc["stages"]]
        assert templates == ["quiz", "puzzle_drag_drop", "quiz", "number_run",
                             "quiz", "quiz", "puzzle_drag_drop", "number_run",
                             "quiz", "quiz"], "ten-stage pattern broken r%d: %s" % (r, templates)
        for st in doc["stages"]:
            ids.append(st["stage_id"])
            assert 1 <= st["difficulty"] <= 5, "difficulty out of range: %s" % st["stage_id"]
            assert st["skills"] and st["content_version"] == 1
            assert st["mechanic"].get("allow_hint") is True
            for lk in st["locale_keys"].values():
                assert lk in L10N, "missing locale key %s" % lk
            content = st.get("content", {})
            if st["template_id"] == "quiz":
                assert len(content["questions"]) >= 4
                for q in content["questions"]:
                    n_quiz_q += 1
                    assert len(q["options"]) >= 2
                    assert len(set(q["options"])) == len(q["options"]), \
                        "dup options in %s %s" % (st["stage_id"], q["id"])
                    assert 0 <= q["correct_index"] < len(q["options"])
                    for kk in ("text_key", "hint_key", "explanation_key"):
                        assert q[kk] in L10N, "missing key %s" % q[kk]
            elif st["template_id"] == "puzzle_drag_drop":
                assert len(content["pairs"]) >= 2
                assert len(set(p["piece"] for p in content["pairs"])) == len(content["pairs"])
                for p in content["pairs"]:
                    assert (p["target"]["filled"], p["target"]["total"]) in ALLOWED_PIES, \
                        "bad pie %s in %s" % (p["piece"], st["stage_id"])
                    assert 0 <= p["target"]["filled"] <= p["target"]["total"]
                fu = content.get("followup", {})
                if fu:
                    assert fu["text_key"] in L10N
                    assert 0 <= fu["correct_index"] < len(fu["options"])
                    assert len(set(fu["options"])) == len(fu["options"])
            elif st["template_id"] == "number_run":
                assert content["rule"] in ("even", "multiple_of_3", "multiple_of_5")
                assert content["rule_key"] in L10N
                assert len(content["items"]) >= 6
                good = sum(1 for it in content["items"]
                           if (content["rule"] == "even" and it % 2 == 0)
                           or (content["rule"] == "multiple_of_3" and it % 3 == 0)
                           or (content["rule"] == "multiple_of_5" and it % 5 == 0))
                assert good >= content["need_correct"], \
                    "run %s: %d good < need %d" % (st["stage_id"], good, content["need_correct"])
                assert "fall_speed_base" in st["mechanic"]
    assert len(set(ids)) == len(ids) == 100, "stage id problem: %d unique of %d" % (len(set(ids)), len(ids))
    # Fall speeds rise 280 (R1) to ~400 (R10), +40 on s08.
    falls = []
    for r in range(1, 11):
        with open(os.path.join(ROOT, "data", "kingdoms", "body",
                               "region%02d.json" % r), encoding="utf-8") as f:
            doc = json.load(f)
        f4 = doc["stages"][3]["mechanic"]["fall_speed_base"]
        f8 = doc["stages"][7]["mechanic"]["fall_speed_base"]
        assert f8 == f4 + 40, "s08 fall != s04 + 40 in region %d" % r
        falls.append(f4)
    assert falls[0] == 280 and falls[-1] == 395, "fall range wrong: %s" % falls
    assert falls == sorted(falls), "fall speeds not rising: %s" % falls
    print("OK: 10 regions, 100 stages, %d quiz questions, %d locale keys, "
          "all keys resolve, fall speeds %s" % (n_quiz_q, len(L10N), falls))


if __name__ == "__main__":
    main()

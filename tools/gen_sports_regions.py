#!/usr/bin/env python3
"""Generate KNOWVERSE Sports Kingdom regions 1-10 (data + locale fragment).

Authoritative content source for Sports R1..R10. Run from the project root:
    python3 tools/gen_sports_regions.py
Writes data/kingdoms/sports/region01.json .. region10.json and
data/l10n_fragments/sports.json (flat {"KEY": {"ar": ..., "en": ...}}).
It does NOT touch data/l10n.json or data/kingdoms.json (the coordinator
merges the fragment and wires the regions in).

GDD GAP (documented): the GDD/TDD v1.0 defines the Sports Kingdom
learning outcomes (sports knowledge, rules, teamwork, movement literacy,
reaction, fair play, healthful activity), signature environment (a
multi-sport island with stadiums, tracks, pools, courts and training
grounds), the activity set (Football Quiz, Basketball Challenge, Sports
Runner, Stadium Manager, Sports Detective, Olympic Challenge, Reaction
Master, Fitness Quest, Team Tournament, Champion Arena) and the story
(prepare for the Champions Festival by demonstrating knowledge and fair
play), but it does NOT define per-region themes. The mapping below is
therefore the documented local choice, following the doc's outcome /
activity list in order with rising difficulty, the section 6.2 ten-stage
pattern, and section 6.4 (every stage varies >= 2 dimensions: objective,
content set, interaction, narrative context -- never just a number):

    R1  football_field    Football: rules, players, positions.
                          Guardian: Football Captain. Age 7-9.
    R2  basketball_court  Basketball: rules, scoring, the hoop.
                          Guardian: Basketball Star. Age 7-9.
    R3  olympics          Olympic Games: rings, torch, medals.
                          Guardian: Olympic Herald. Age 7-9.
    R4  swimming_pool     Swimming and water sports: strokes, pool, safety.
                          Guardian: Swim Coach. Age 10-12.
    R5  athletics_track   Running, jumping, throwing: track, marathon, records.
                          Guardian: Track Star. Age 10-12.
    R6  team_games        Teamwork: volleyball, handball, passing, roles.
                          Guardian: Team Captain. Age 10-12.
    R7  fair_play         Rules, referees, sportsmanship, honesty.
                          Guardian: Fair Play Guardian. Age 10-12.
    R8  fitness           Fitness, exercise, sleep, water, healthy food.
                          Guardian: Fitness Coach. Age 10-12.
    R9  champions         Great athletes and records (factual only).
                          Guardian: Champion Keeper. Age 13-14.
    R10 champion_arena    Champion Arena: mixed mastery of the whole kingdom,
                          the Champions Festival.
                          Guardian: Champion of Champions. Age 13-14.

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the
Language/Science generators: quiz options and puzzle pieces are literal
data strings, identical in both languages by design. Options are
language-neutral wherever possible (numbers, scores, athlete names --
proper names are identical in Arabic and English mode); English sport
terms (goalkeeper, referee, freestyle ...) appear as data strings, and
the question / hint / explanation locale keys (AR+EN) always make the
task clear in both language modes.

FACTS CHECKED (all used facts are real and well-known; approximations
are worded "about / نحو"):
  football: 11 players per team, match 90 minutes (2 x 45), a goal = 1
    point, win = 3 points, draw = 1 point, only the goalkeeper may use
    hands (inside the penalty area), Mohamed Salah plays for Liverpool
    and Egypt; basketball: 5 players per team, hoop about 3.05 m high,
    basket 2 points, free throw 1 point, three-pointer 3 points, 4
    quarters, Michael Jordan; Olympics: 5 rings (blue, yellow, black,
    green, red), medals gold/silver/bronze, held every 4 years, first
    modern Games Athens 1896, motto Faster Higher Stronger, 5 rings
    stand for the 5 inhabited continents; swimming: 4 Olympic strokes
    (freestyle, backstroke, breaststroke, butterfly), Olympic pool 50 m,
    freestyle fastest, Michael Phelps 23 Olympic gold medals; athletics:
    track lap 400 m, marathon about 42 km, Usain Bolt 100 m world record
    9.58 s, 8 Olympic gold medals, 4 x 100 m relay has 4 runners, shot
    put is a heavy metal ball; volleyball: 6 players per team, win by
    winning 3 sets (best of 5), max 3 touches per side, beach volleyball
    2 players; handball: 7 players per team; fair play: football has 1
    referee + 2 assistant referees, yellow card = warning, red card =
    sent off; fitness: children need 60 minutes of activity a day (WHO),
    about 10 hours of sleep a night; champions: Lionel Messi won the
    World Cup with Argentina in 2022, Muhammad Ali was a boxer, Nadia
    Comaneci was the first gymnast to score a perfect 10 at the Olympic
    Games (1976).
Puzzle fractions are framed by counts stated in the stage instruction
(scenarios such as "a team took 3 shots and scored 2 of them", or real
counts such as "3 of the 4 quarters are played"); every fraction used
is in the allowed pie set -- the generator asserts it.
Number Run rules are framed by a count the child just met in the
region (e.g. "a football match has 2 halves, and 2 is even"), and the
generator asserts the framing count matches the rule.

Modeled on tools/gen_language_regions.py (same L() helper, stage
builders, _place/_opts4-free direct authoring with a rot() helper for
review stages) and tools/gen_science_regions.py (same multi-region
REGIONS dict). Quiz stages: s01 4Q, s03 4Q, s05 5Q, s06 4Q (reason),
s09 6Q, s10 6Q -- matching the Science sample region02.json.
Completion mirrors the model generator: 4Q -> 3/4, 5Q -> 4/5, 6Q -> 4/6;
puzzle s02 (4 pairs) -> 3/4, s07 (3 pairs + followup) -> 3/4;
number_run s04 (need 5) -> 5/6, s08 (need 6) -> 6/7.
Difficulty = {1:1, 2:1, 3:1, 4:2, 5:2, 6:2, 7:2, 8:3, 9:2, 10:3}
plus (region_number - 1), capped at 5.
Fall speed: 280 for R1 rising to 400 for R10, +40 on s08.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "sports"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="football_field", name_en="Football Field",
            name_ar="ملعب كرة القدم", age="7_9", base=1, fall=280,
            topic_en="football: rules, players and positions",
            topic_ar="كرة القدم: القواعد واللاعبون والمراكز",
            desc_en="Football: rules, players and positions — 10 stages",
            desc_ar="كرة القدم: القواعد واللاعبون والمراكز — 10 مراحل",
            guardian_en="Football Captain", guardian_ar="قائد كرة القدم",
            skill="football_rules"),
    2: dict(id="basketball_court", name_en="Basketball Court",
            name_ar="ملعب كرة السلة", age="7_9", base=1, fall=293,
            topic_en="basketball: rules and scoring",
            topic_ar="كرة السلة: القواعد وتسجيل النقاط",
            desc_en="Basketball: rules and scoring — 10 stages",
            desc_ar="كرة السلة: القواعد وتسجيل النقاط — 10 مراحل",
            guardian_en="Basketball Star", guardian_ar="نجم كرة السلة",
            skill="basketball_rules"),
    3: dict(id="olympics", name_en="Olympic Games",
            name_ar="الألعاب الأولمبية", age="7_9", base=1, fall=307,
            topic_en="the Olympic Games: rings, torch and medals",
            topic_ar="الألعاب الأولمبية: الحلقات والشعلة والميداليات",
            desc_en="Olympic Games: rings, torch and medals — 10 stages",
            desc_ar="الألعاب الأولمبية: الحلقات والشعلة والميداليات — 10 مراحل",
            guardian_en="Olympic Herald", guardian_ar="منادي الأولمبياد",
            skill="olympic_knowledge"),
    4: dict(id="swimming_pool", name_en="Swimming Pool",
            name_ar="حمّام السباحة", age="10_12", base=2, fall=320,
            topic_en="swimming and water sports",
            topic_ar="السباحة والرياضات المائية",
            desc_en="Swimming and water sports: strokes, pool and safety — 10 stages",
            desc_ar="السباحة والرياضات المائية: طرق السباحة والمسبح والسلامة — 10 مراحل",
            guardian_en="Swim Coach", guardian_ar="مدرب السباحة",
            skill="swimming_rules"),
    5: dict(id="athletics_track", name_en="Athletics Track",
            name_ar="مضمار ألعاب القوى", age="10_12", base=2, fall=333,
            topic_en="athletics: running, jumping and throwing",
            topic_ar="ألعاب القوى: الجري والقفز والرمي",
            desc_en="Athletics: running, jumping and throwing — 10 stages",
            desc_ar="ألعاب القوى: الجري والقفز والرمي — 10 مراحل",
            guardian_en="Track Star", guardian_ar="نجم المضمار",
            skill="athletics"),
    6: dict(id="team_games", name_en="Team Games",
            name_ar="ألعاب الفرق", age="10_12", base=2, fall=347,
            topic_en="teamwork: volleyball and handball",
            topic_ar="العمل الجماعي: الكرة الطائرة وكرة اليد",
            desc_en="Teamwork: volleyball, handball and passing — 10 stages",
            desc_ar="العمل الجماعي: الكرة الطائرة وكرة اليد والتمرير — 10 مراحل",
            guardian_en="Team Captain", guardian_ar="قائد الفريق",
            skill="teamwork"),
    7: dict(id="fair_play", name_en="Fair Play",
            name_ar="اللعب النظيف", age="10_12", base=2, fall=360,
            topic_en="rules, referees and sportsmanship",
            topic_ar="القواعد والحكام والروح الرياضية",
            desc_en="Rules, referees and sportsmanship — 10 stages",
            desc_ar="القواعد والحكام والروح الرياضية — 10 مراحل",
            guardian_en="Fair Play Guardian", guardian_ar="حارس اللعب النظيف",
            skill="fair_play"),
    8: dict(id="fitness", name_en="Fitness",
            name_ar="اللياقة البدنية", age="10_12", base=2, fall=373,
            topic_en="fitness, exercise and a healthy body",
            topic_ar="اللياقة البدنية والتمارين والجسم السليم",
            desc_en="Fitness, exercise and a healthy body — 10 stages",
            desc_ar="اللياقة البدنية والتمارين والجسم السليم — 10 مراحل",
            guardian_en="Fitness Coach", guardian_ar="مدرب اللياقة",
            skill="fitness_health"),
    9: dict(id="champions", name_en="Champions",
            name_ar="الأبطال", age="13_14", base=3, fall=387,
            topic_en="great athletes and records",
            topic_ar="الرياضيون العظماء والأرقام القياسية",
            desc_en="Great athletes and records — 10 stages",
            desc_ar="الرياضيون العظماء والأرقام القياسية — 10 مراحل",
            guardian_en="Champion Keeper", guardian_ar="حارس الأبطال",
            skill="sports_history"),
    10: dict(id="champion_arena", name_en="Champion Arena",
             name_ar="ساحة الأبطال", age="13_14", base=3, fall=400,
             topic_en="the whole Sports Kingdom: the Champions Festival",
             topic_ar="مملكة الرياضة كلها: مهرجان الأبطال",
             desc_en="Champion Arena: mixed mastery of the whole kingdom — 10 stages",
             desc_ar="ساحة الأبطال: مراجعة شاملة لمملكة الرياضة كلها — 10 مراحل",
             guardian_en="Champion of Champions", guardian_ar="بطل الأبطال",
             skill="sports_mastery"),
}

# Number-run rule per region (s04 rule, s08 rule); the framing count in
# each rule_key locale string is asserted to match the rule (see
# check_rule_count in run_stage).
RUN_RULES = {
    1: ("even", "multiple_of_3"),
    2: ("multiple_of_5", "even"),
    3: ("multiple_of_5", "multiple_of_3"),
    4: ("even", "multiple_of_5"),
    5: ("multiple_of_3", "even"),
    6: ("even", "multiple_of_3"),
    7: ("multiple_of_3", "even"),
    8: ("even", "multiple_of_5"),
    9: ("even", "multiple_of_3"),
    10: ("multiple_of_5", "even"),
}

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 4), (4, 6), (5, 6)]

# Reserved region ids (all other kingdoms + existing) -- our ids must
# not collide with any of these.
RESERVED = set("""number_forest addition_valley multiplication_meadow
division_river fraction_cavern decimal_desert geometry_city
measure_mountain ratio_rapids equation_tower discovery_lab matter_lab
cell_gardens forces_field energy_valley star_observatory electricity_lab
body_systems experiment_station machine_observatory letter_garden
word_meadow rhyme_river story_forest grammar_garden translation_town
spelling_mountain reading_river word_workshop tower_of_stories
time_museum ancient_egypt ancient_greece ancient_rome middle_ages
explorers inventions world_cultures artifact_archive timeline_tower
map_islands continents oceans_seas landforms countries_flags capitals
climate_zones navigation rivers_lakes globe_observatory animal_groups
jungle_canopy savanna ocean_life wetlands polar_region adaptations
food_chains prehistoric_valley ecosystem robot_city sequences algorithms
binary_garden circuits debugging robots ai_explorer digital_safety
digital_observatory color_valley shape_studio patterns drawing_quest
music_garden rhythm_stage sculpture_garden design_studio art_history
festival clue_cottage mystery_museum pattern_lane memory_house
code_cottage logic_workshop mystery_observatory puzzle_mansion
evidence_lab final_case sense_garden skeleton muscles heart_mission
lungs digestion brain microbes wellness_machine health_guardian
memory_garden pattern_garden sequence_tower mirror_maze shape_rotation
logic_arena attention brain_maze genius_tournament ultimate_brain""".split())


# ---------------------------------------------------------------- helpers
def check_rule_count(rule, count):
    """The number-run framing count must match the rule."""
    if rule == "even":
        assert count % 2 == 0, "rule even but framing count %d is odd" % count
    elif rule == "multiple_of_3":
        assert count % 3 == 0, "rule multiple_of_3 but count %d" % count
    elif rule == "multiple_of_5":
        assert count % 5 == 0, "rule multiple_of_5 but count %d" % count
    else:
        raise AssertionError("unknown rule %s" % rule)


def frac_pairs(counts):
    """Puzzle pairs from (filled, total) counts; asserts the allowed set
    and that piece labels are unique."""
    pairs = []
    for filled, total in counts:
        assert (filled, total) in ALLOWED_PIES, \
            "no pie for %d/%d" % (filled, total)
        assert 0 <= filled <= total and total >= 1, "bad pie %d/%d" % (filled, total)
        pairs.append(("%d/%d" % (filled, total), filled, total))
    assert len(set(p for p, _, _ in pairs)) == len(pairs), \
        "duplicate pieces %s" % (counts,)
    return pairs


class QSpec:
    """One quiz question; text/hint/explanation authored here."""
    def __init__(self, text_en, text_ar, options, correct_index, skill,
                 hint_en, hint_ar, exp_en, exp_ar):
        assert 0 <= correct_index < len(options), "correct_index out of range"
        assert len(set(options)) == len(options), "dup options %s" % options
        assert len(options) >= 2, "need >= 2 options"
        self.text_en, self.text_ar = text_en, text_ar
        self.options = [str(o) for o in options]
        self.correct_index = correct_index
        self.skill = skill
        self.hint_en, self.hint_ar = hint_en, hint_ar
        self.exp_en, self.exp_ar = exp_en, exp_ar


def q(text_en, text_ar, options, correct_index, skill,
      hint_en, hint_ar, exp_en, exp_ar):
    return QSpec(text_en, text_ar, options, correct_index, skill,
                 hint_en, hint_ar, exp_en, exp_ar)


def rot(spec, k):
    """Return a copy of a QSpec with options rotated by k (used for the
    review stages so the same question appears with a different answer
    position)."""
    n = len(spec.options)
    k = k % n
    opts = spec.options[k:] + spec.options[:k]
    ci = (spec.correct_index - k) % n
    return QSpec(spec.text_en, spec.text_ar, opts, ci, spec.skill,
                 spec.hint_en, spec.hint_ar, spec.exp_en, spec.exp_ar)


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "NOVA introduces {t} with a guided example. Tap the correct answer."),
    2: ("Match the fractions", "Count what the instruction says, then match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use sports in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer sports puzzles", "Match the fractions, then answer the follow-up question."),
    8: ("A fast sports challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "نوفا تعرّفك على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("طابق الكسور", "عُدّ ما يقوله التوجيه، ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدم الرياضة في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغازاً رياضية أطول", "طابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ رياضي سريع", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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
    # Task spec: base {1:1,2:1,3:1,4:2,5:2,6:2,7:2,8:3,9:2,10:3}
    # plus (region_number - 1), capped at 5.
    return min(5, _DIFF[seq] + r - 1)


def _completion(n_questions):
    # Mirrors the model generator and the Science sample region02.json:
    # 4Q -> 3/4, 5Q -> 4/5, 6Q -> 4/6.
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def _lk(r, seq, suffix):
    return "STAGE.SPORTS.R%d.S%02d.%s" % (r, seq, suffix)


def quiz_stage(r, seq, questions, skills):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    qs = []
    for i, qq in enumerate(questions, start=1):
        L(_lk(r, seq, "Q%d.TEXT" % i), qq.text_en, qq.text_ar)
        L(_lk(r, seq, "Q%d.HINT" % i), qq.hint_en, qq.hint_ar)
        L(_lk(r, seq, "Q%d.EXPLANATION" % i), qq.exp_en, qq.exp_ar)
        qs.append({"id": "q%d" % i, "text_key": _lk(r, seq, "Q%d.TEXT" % i),
                   "hint_key": _lk(r, seq, "Q%d.HINT" % i),
                   "explanation_key": _lk(r, seq, "Q%d.EXPLANATION" % i),
                   "options": qq.options, "correct_index": qq.correct_index,
                   "skill": qq.skill})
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
          "You defeated the %s! The Champions Festival is one step closer!" % meta["guardian_en"],
          "هزمت %s! مهرجان الأبطال أصبح أقرب خطوة!" % meta["guardian_ar"])
    return {"stage_id": "sports_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    return {"stage_id": "sports_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content, "completion": _completion(n),
            "reward_policy": "standard_stage", "content_version": 1}


def run_stage(r, seq, rule, count, items, need_correct, fall_speed,
              rule_en, rule_ar, skills):
    check_rule_count(rule, count)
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
    return {"stage_id": "sports_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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


# Number-run item lists (10 items for s04 / need 5, 12 items for s08 / need 6).
EVEN10 = [2, 5, 8, 3, 12, 7, 20, 9, 14, 6]
EVEN12 = [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 16, 11]
M3_12 = [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6]
M3_12B = [6, 11, 12, 5, 18, 7, 24, 9, 27, 4, 30, 8]
M5_12 = [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3]
M5_10 = [5, 7, 10, 4, 15, 8, 20, 6, 25, 9]


# ================================================================ REGION 1
def region1():
    r = 1
    sk = REGIONS[r]["skill"]
    A = [
        q("How many players does a football team have on the field?",
          "كم لاعباً في فريق كرة القدم داخل الملعب؟",
          ["11", "10", "9", "12"], 0, sk,
          "Count the players in one team, including the goalkeeper.",
          "عُدّ لاعبي فريق واحد، بمن فيهم حارس المرمى.",
          "A football team has 11 players on the field, including 1 goalkeeper.",
          "فريق كرة القدم فيه 11 لاعباً داخل الملعب، منهم حارس مرمى واحد."),
        q("How long does a football match last?",
          "كم تستغرق مباراة كرة القدم؟",
          ["90 minutes", "60 minutes", "45 minutes", "120 minutes"], 0, sk,
          "Two halves of 45 minutes.",
          "شوطان، كل شوط 45 دقيقة.",
          "A football match lasts 90 minutes: two halves of 45 minutes.",
          "مباراة كرة القدم تستغرق 90 دقيقة: شوطان، كل شوط 45 دقيقة."),
        q("How many points is a goal worth in football?",
          "كم نقطة يساوي الهدف في كرة القدم؟",
          ["1", "2", "3", "0"], 0, sk,
          "A goal is worth just one point.",
          "الهدف يساوي نقطة واحدة فقط.",
          "A goal is worth 1 point.",
          "الهدف يساوي نقطة واحدة."),
        q("Who is the only player who can touch the ball with their hands?",
          "من اللاعب الوحيد الذي يستطيع لمس الكرة بيديه؟",
          ["The goalkeeper", "The striker", "The defender", "The midfielder"], 0, sk,
          "They stand in front of the goal.",
          "إنه يقف أمام المرمى.",
          "Only the goalkeeper may touch the ball with their hands, inside the penalty area.",
          "حارس المرمى فقط هو الذي يستطيع لمس الكرة بيديه، داخل منطقة الجزاء."),
    ]
    B = [
        q("How many points does a team get for winning a match?",
          "كم نقطة يحصل عليها الفريق عند الفوز بمباراة؟",
          ["3", "1", "2", "0"], 0, sk,
          "A win is worth more than a draw.",
          "الفوز يساوي نقاطاً أكثر من التعادل.",
          "A win gives 3 points; a draw gives 1 point.",
          "الفوز يعطي 3 نقاط، والتعادل يعطي نقطة واحدة."),
        q("What does the referee show a player who breaks the rules badly?",
          "ماذا يُظهر الحكم للاعب الذي يخالف القواعد بشدة؟",
          ["A red card", "A green card", "A blue card", "A white card"], 0, sk,
          "This card means the player must leave the game.",
          "هذه البطاقة تعني أن اللاعب يجب أن يغادر المباراة.",
          "A red card means the player must leave the game.",
          "البطاقة الحمراء تعني أن اللاعب يجب أن يغادر المباراة."),
        q("Which Egyptian football star plays for Liverpool?",
          "أي نجم كرة قدم مصري يلعب لنادي ليفربول؟",
          ["Mohamed Salah", "Lionel Messi", "Cristiano Ronaldo", "Neymar"], 0, sk,
          "He plays for Egypt and for Liverpool.",
          "إنه يلعب لمنتخب مصر ولنادي ليفربول.",
          "Mohamed Salah plays for Egypt and for Liverpool.",
          "محمد صلاح يلعب لمنتخب مصر ولنادي ليفربول."),
        q("What is it called when a player kicks the ball into the goal?",
          "ماذا يُسمى عندما يركل اللاعب الكرة داخل المرمى؟",
          ["A goal", "A foul", "A corner", "A throw-in"], 0, sk,
          "It gives the team 1 point.",
          "إنه يمنح الفريق نقطة واحدة.",
          "Kicking the ball into the goal is a goal, worth 1 point.",
          "ركل الكرة داخل المرمى يُسمى هدفاً، ويساوي نقطة واحدة."),
    ]
    C = [
        q("Why does a football team need a goalkeeper?",
          "لماذا يحتاج فريق كرة القدم إلى حارس مرمى؟",
          ["To stop the ball going into the goal", "To score every goal",
           "To be the captain", "To throw the ball in"], 0, "sports_reasoning",
          "Someone must guard the goal.",
          "لا بد أن يحرس أحدٌ المرمى.",
          "The goalkeeper guards the goal and stops the ball going in.",
          "حارس المرمى يحرس المرمى ويمنع الكرة من الدخول."),
        q("Why do teams change ends at half-time?",
          "لماذا يتبادل الفريقان جهتي الملعب بين الشوطين؟",
          ["So both teams play in each direction", "To rest the ball",
           "To change the score", "To swap shirts"], 0, "sports_reasoning",
          "It makes the game fair for both teams.",
          "هذا يجعل المباراة عادلة للفريقين.",
          "Changing ends makes the game fair: both teams play in each direction.",
          "تبادل الجهتين يجعل المباراة عادلة: يلعب كل فريق في كلا الاتجاهين."),
        q("Why does the referee show a yellow card?",
          "لماذا يُظهر الحكم البطاقة الصفراء؟",
          ["To warn a player", "To give a goal", "To start the match",
           "To end the match"], 0, "sports_reasoning",
          "It is a warning before a red card.",
          "إنها تحذير قبل البطاقة الحمراء.",
          "A yellow card warns a player: break the rules again and you may be sent off.",
          "البطاقة الصفراء تحذير للاعب: إن خالف القواعد مجدداً فقد يُطرد."),
        q("Why do footballers pass the ball to each other?",
          "لماذا يمرر لاعبو كرة القدم الكرة لبعضهم؟",
          ["To move the ball towards the goal together", "To make the ball heavier",
           "To stop the game", "To change the goalkeeper"], 0, "sports_reasoning",
          "One player cannot beat the whole other team alone.",
          "لاعب واحد لا يستطيع التغلب على الفريق الآخر وحده.",
          "Passing moves the ball towards the goal as a team.",
          "التمرير يحرّك الكرة نحو المرمى كفريق واحد."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 2), (2, 3), (3, 4), (1, 4)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "A football match has 2 halves, and 1 half is played. "
                           "A team took 3 shots and scored 2 of them. "
                           "A player made 4 passes and 3 of them reached a team-mate. "
                           "A team took 4 corners and scored from 1 of them. "
                           "Match each fraction to the pie that shows it.",
                           "مباراة كرة القدم فيها شوطان، ولُعب شوط واحد. "
                           "وسدد فريق 3 تسديدات وسجل منها هدفين. "
                           "ومرر لاعب 4 تمريرات وصلت 3 منها إلى زميله. "
                           "ونفذ فريق 4 ركلات ركنية وسجل من واحدة منها. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "even", 2, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! A football match has 2 halves, and 2 is even.",
                    "اجمع الأعداد الزوجية! مباراة كرة القدم فيها شوطان، والعدد 2 زوجي.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 3), (2, 4), (5, 6)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("A team took 6 shots and scored 5 of them. "
                                 "How many sixths of the shots were goals?",
                                 "سدد فريق 6 تسديدات وسجل منها 5 أهداف. "
                                 "كم سُدساً من التسديدات كانت أهدافاً؟",
                                 ["5", "4", "3", "6"], 0),
                       instruction_override=(
                           "A draw gives 1 of the 3 points a win gives. "
                           "A team scored 2 of 4 goals in the second half. "
                           "A player completed 5 of 6 passes. "
                           "Match the fractions, then answer the question.",
                           "التعادل يعطي نقطة واحدة من 3 نقاط يعطيها الفوز. "
                           "وسجل فريق هدفين من 4 أهداف في الشوط الثاني. "
                           "وأكمل لاعب 5 تمريرات من 6. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3, M3_12, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the multiples of 3! A win gives a team 3 points, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! الفوز يعطي الفريق 3 نقاط، والعدد 3 من مضاعفات العدد 3.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
def region2():
    r = 2
    sk = REGIONS[r]["skill"]
    A = [
        q("How many players does a basketball team have on the court?",
          "كم لاعباً في فريق كرة السلة داخل الملعب؟",
          ["5", "6", "7", "11"], 0, sk,
          "Fewer players than a football team.",
          "عدد أقل من لاعبي فريق كرة القدم.",
          "A basketball team has 5 players on the court.",
          "فريق كرة السلة فيه 5 لاعبين داخل الملعب."),
        q("How many points is a basket from far away (a three-pointer) worth?",
          "كم نقطة تساوي السلة من بعيد (الثلاثية)؟",
          ["3", "2", "1", "4"], 0, sk,
          "It is called a three-pointer.",
          "إنها تُسمى رمية ثلاثية.",
          "A three-pointer is worth 3 points.",
          "الرمية الثلاثية تساوي 3 نقاط."),
        q("How many quarters are there in a basketball game?",
          "كم ربعاً في مباراة كرة السلة؟",
          ["4", "2", "3", "5"], 0, sk,
          "The game is split into 4 parts.",
          "المباراة مقسمة إلى 4 أجزاء.",
          "A basketball game has 4 quarters.",
          "مباراة كرة السلة فيها 4 أرباع."),
        q("What must a player do to move with the ball?",
          "ماذا يجب أن يفعل اللاعب ليتحرك بالكرة؟",
          ["Dribble (bounce) it", "Carry it", "Kick it", "Throw it up"], 0, sk,
          "Bounce the ball on the floor as you move.",
          "اقذف الكرة على الأرض أثناء تحركك.",
          "A player must dribble — bounce the ball — to move with it.",
          "يجب على اللاعب أن يراوغ بالكرة — أي يقذفها على الأرض — ليتحرك بها."),
    ]
    B = [
        q("How many points is a free throw worth?",
          "كم نقطة تساوي الرمية الحرة؟",
          ["1", "2", "3", "4"], 0, sk,
          "It is the smallest score in basketball.",
          "إنها أصغر نتيجة في كرة السلة.",
          "A free throw is worth 1 point.",
          "الرمية الحرة تساوي نقطة واحدة."),
        q("About how high is a basketball hoop?",
          "كم يبلغ ارتفاع سلة كرة السلة تقريباً؟",
          ["About 3 m", "About 2 m", "About 5 m", "About 1 m"], 0, sk,
          "It is about 3.05 m high.",
          "ارتفاعها نحو 3.05 متر.",
          "A basketball hoop is about 3.05 m high.",
          "ارتفاع سلة كرة السلة نحو 3.05 متر."),
        q("What is it called when a player puts the ball through the hoop?",
          "ماذا يُسمى عندما يُدخل اللاعب الكرة في السلة؟",
          ["A basket", "A goal", "A home run", "A touchdown"], 0, sk,
          "It scores points for the team.",
          "إنه يسجل نقاطاً للفريق.",
          "Putting the ball through the hoop is a basket.",
          "إدخال الكرة في السلة يُسمى سلة."),
        q("Which famous player is known as one of the greatest basketball players ever?",
          "أي لاعب مشهور يُعرف بأنه من أعظم لاعبي كرة السلة على الإطلاق؟",
          ["Michael Jordan", "Usain Bolt", "Mohamed Salah", "Michael Phelps"], 0, sk,
          "He played basketball in the United States.",
          "لقد لعب كرة السلة في الولايات المتحدة.",
          "Michael Jordan is known as one of the greatest basketball players ever.",
          "مايكل جوردان يُعرف بأنه من أعظم لاعبي كرة السلة على الإطلاق."),
    ]
    C = [
        q("Why do basketball players dribble the ball?",
          "لماذا يراوغ لاعبو كرة السلة بالكرة؟",
          ["So they can move with it without breaking the rules",
           "To make the ball heavier", "To score from far away",
           "To stop the clock"], 0, "sports_reasoning",
          "Carrying the ball is not allowed.",
          "حمل الكرة غير مسموح به.",
          "Dribbling lets a player move with the ball: carrying it breaks the rules.",
          "المراوغة تسمح للاعب بالتحرك بالكرة: أما حملها فيخالف القواعد."),
        q("Why is a three-pointer worth more than a normal basket?",
          "لماذا تساوي الرمية الثلاثية نقاطاً أكثر من السلة العادية؟",
          ["Because it is shot from farther away", "Because it is easier",
           "Because it is a free throw", "Because the hoop is higher"], 0, "sports_reasoning",
          "Farther shots are harder to make.",
          "التسديدات الأبعد أصعب.",
          "A three-pointer is shot from farther away, so it is worth 3 points.",
          "الرمية الثلاثية تُسدد من مسافة أبعد، لذلك تساوي 3 نقاط."),
        q("Why do players pass the ball?",
          "لماذا يمرر اللاعبون الكرة؟",
          ["To find a team-mate in a better place to shoot",
           "To make the game slower", "To hide the ball",
           "To change the hoop"], 0, "sports_reasoning",
          "A team-mate may be closer to the hoop.",
          "قد يكون الزميل أقرب إلى السلة.",
          "Passing finds a team-mate in a better place to shoot.",
          "التمرير يجد زميلاً في مكان أفضل للتسديد."),
        q("Why do basketball players jump to shoot?",
          "لماذا يقفز لاعبو كرة السلة عند التسديد؟",
          ["To get closer to the hoop and shoot over defenders",
           "To touch the ceiling", "To run faster", "To catch the ball"], 0, "sports_reasoning",
          "Jumping lifts the ball above the defenders.",
          "القفز يرفع الكرة فوق المدافعين.",
          "Jumping helps a player shoot over defenders, closer to the hoop.",
          "القفز يساعد اللاعب على التسديد فوق المدافعين، أقرب إلى السلة."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 2), (1, 4), (2, 4), (3, 4)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "1 of the 2 teams wins the game. "
                           "1 of the 4 quarters is played. "
                           "2 of the 4 quarters are played. "
                           "3 of the 4 quarters are played. "
                           "Match each fraction to the pie that shows it.",
                           "فريق واحد من الفريقين يفوز بالمباراة. "
                           "ولُعب ربع واحد من 4 أرباع. "
                           "ولُعب ربعان من 4 أرباع. "
                           "ولُعبت 3 أرباع من 4 أرباع. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "multiple_of_5", 5, M5_10, 5, REGIONS[r]["fall"],
                    "Catch the multiples of 5! A basketball team has 5 players on the court, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! فريق كرة السلة فيه 5 لاعبين داخل الملعب، والعدد 5 من مضاعفات العدد 5.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 3), (2, 3), (5, 6)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("A player took 6 free throws and scored 5 of them. "
                                 "How many sixths did she score?",
                                 "سددت لاعبة 6 رميات حرة وسجلت منها 5. "
                                 "كم سُدساً سجلت؟",
                                 ["5", "4", "3", "6"], 0),
                       instruction_override=(
                           "A player scored 1 of 3 free throws. "
                           "Another player scored 2 of 3 free throws. "
                           "A third player scored 5 of 6 free throws. "
                           "Match the fractions, then answer the question.",
                           "سجلت لاعبة رمية حرة واحدة من 3. "
                           "وسجلت لاعبة أخرى رميتين من 3. "
                           "وسجلت لاعبة ثالثة 5 رميات من 6. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 4, EVEN12, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the even numbers! A basketball game has 4 quarters, and 4 is even.",
                    "اجمع الأعداد الزوجية! مباراة كرة السلة فيها 4 أرباع، والعدد 4 زوجي.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    sk = REGIONS[r]["skill"]
    A = [
        q("How many rings are on the Olympic flag?",
          "كم حلقة على علم الأولمبياد؟",
          ["5", "4", "6", "3"], 0, sk,
          "Count the coloured rings.",
          "عُدّ الحلقات الملونة.",
          "There are 5 rings on the Olympic flag.",
          "على علم الأولمبياد 5 حلقات."),
        q("Which medal does the winner of an Olympic race get?",
          "أي ميدالية يحصل عليها الفائز في سباق أولمبي؟",
          ["Gold", "Silver", "Bronze", "Copper"], 0, sk,
          "The best medal is made of gold.",
          "أفضل ميدالية مصنوعة من الذهب.",
          "The winner gets the gold medal; second gets silver, third gets bronze.",
          "الفائز يحصل على الميدالية الذهبية، والثاني على الفضية، والثالث على البرونزية."),
        q("How often are the Olympic Games held?",
          "كم مرة تُقام الألعاب الأولمبية؟",
          ["Every 4 years", "Every year", "Every 2 years", "Every 10 years"], 0, sk,
          "Athletes wait 4 years between Games.",
          "ينتظر الرياضيون 4 سنوات بين كل دورة وأخرى.",
          "The Olympic Games are held every 4 years.",
          "تُقام الألعاب الأولمبية كل 4 سنوات."),
        q("What is lit at the start of the Olympic Games?",
          "ما الذي يُضاء في بداية الألعاب الأولمبية؟",
          ["The Olympic torch", "A candle", "A firework", "A lamp"], 0, sk,
          "A flame is carried to the stadium.",
          "تُحمل شعلة إلى الملعب.",
          "The Olympic torch is lit at the start of the Games.",
          "تُضاء الشعلة الأولمبية في بداية الألعاب."),
    ]
    B = [
        q("Which of these is one of the colours of the Olympic rings?",
          "أي لون من هذه الألوان من ألوان حلقات الأولمبياد؟",
          ["Blue", "Pink", "Orange", "Purple"], 0, sk,
          "The rings are blue, yellow, black, green and red.",
          "الحلقات زرقاء وصفراء وسوداء وخضراء وحمراء.",
          "Blue is one of the Olympic ring colours: blue, yellow, black, green, red.",
          "الأزرق من ألوان حلقات الأولمبياد: الأزرق والأصفر والأسود والأخضر والأحمر."),
        q("What do athletes win at the Olympic Games?",
          "ماذا يفوز الرياضيون في الألعاب الأولمبية؟",
          ["Medals", "Money only", "Books", "Tickets"], 0, sk,
          "Gold, silver and bronze.",
          "ذهبية وفضية وبرونزية.",
          "Athletes win medals: gold, silver and bronze.",
          "يفوز الرياضيون بميداليات: ذهبية وفضية وبرونزية."),
        q("Where were the first modern Olympic Games held?",
          "أين أُقيمت أول ألعاب أولمبية حديثة؟",
          ["Athens", "Paris", "Rome", "London"], 0, sk,
          "They were held in Greece in 1896.",
          "أُقيمت في اليونان عام 1896.",
          "The first modern Olympic Games were held in Athens in 1896.",
          "أُقيمت أول ألعاب أولمبية حديثة في أثينا عام 1896."),
        q("What does the Olympic motto mean?",
          "ماذا يعني شعار الأولمبياد؟",
          ["Faster, Higher, Stronger", "Slower, Lower, Weaker",
           "Bigger, Better, Faster", "Higher, Louder, Longer"], 0, sk,
          "It asks athletes to do their best.",
          "إنه يطلب من الرياضيين أن يبذلوا قصارى جهدهم.",
          "The Olympic motto means Faster, Higher, Stronger.",
          "شعار الأولمبياد يعني: أسرع، أعلى، أقوى."),
    ]
    C = [
        q("Why do athletes from many countries come to the Olympic Games?",
          "لماذا يأتي رياضيون من دول كثيرة إلى الألعاب الأولمبية؟",
          ["To compete together in peace and friendship", "To build stadiums",
           "To watch films", "To sell tickets"], 0, "sports_reasoning",
          "The Games bring the world together.",
          "الألعاب تجمع العالم معاً.",
          "Athletes come to compete together in peace and friendship.",
          "يأتي الرياضيون ليتنافسوا معاً في سلام وصداقة."),
        q("Why are there 5 rings on the Olympic flag?",
          "لماذا توجد 5 حلقات على علم الأولمبياد؟",
          ["They stand for the 5 inhabited continents", "They stand for 5 sports",
           "They stand for 5 medals", "They stand for 5 days"], 0, "sports_reasoning",
          "Each ring stands for one part of the world.",
          "كل حلقة ترمز إلى جزء من العالم.",
          "The 5 rings stand for the 5 inhabited continents.",
          "الحلقات الخمس ترمز إلى القارات الخمس المأهولة."),
        q("Why is the Olympic torch carried to the stadium?",
          "لماذا تُحمل الشعلة الأولمبية إلى الملعب؟",
          ["To show the Games have begun and carry the Olympic flame",
           "To light the stadium at night", "To cook food",
           "To warm the athletes"], 0, "sports_reasoning",
          "The flame is the symbol of the Games.",
          "الشعلة رمز الألعاب.",
          "The torch carries the Olympic flame to open the Games.",
          "الشعلة تحمل اللهب الأولمبي لافتتاح الألعاب."),
        q("Why do Olympic winners stand on a podium?",
          "لماذا يقف الفائزون في الأولمبياد على منصة؟",
          ["So everyone can see and celebrate them", "To rest their legs",
           "To hide from the crowd", "To change their clothes"], 0, "sports_reasoning",
          "Everyone should see the winners receive their medals.",
          "يجب أن يرى الجميع الفائزين وهم يتسلمون ميدالياتهم.",
          "Winners stand on a podium so everyone can see them receive their medals.",
          "يقف الفائزون على منصة ليراهم الجميع وهم يتسلمون ميدالياتهم."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 5), (1, 3), (2, 3), (3, 4)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "1 of the 5 Olympic rings is blue. "
                           "1 of the 3 Olympic medals is gold. "
                           "2 of the 3 Olympic medals are not gold. "
                           "3 of the 4 years of the Olympic cycle have passed. "
                           "Match each fraction to the pie that shows it.",
                           "حلقة واحدة من 5 حلقات أولمبية زرقاء. "
                           "وميدالية واحدة من 3 ميداليات أولمبية ذهبية. "
                           "وميداليتان من 3 ميداليات ليستا ذهبيتين. "
                           "ومرت 3 سنوات من 4 سنوات في الدورة الأولمبية. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "multiple_of_5", 5, M5_10, 5, REGIONS[r]["fall"],
                    "Catch the multiples of 5! The Olympic flag has 5 rings, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! علم الأولمبياد فيه 5 حلقات، والعدد 5 من مضاعفات العدد 5.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(4, 4), (1, 6), (3, 6)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("An athlete trained 3 of 6 days in a week. "
                                 "How many sixths of the week did she train?",
                                 "تدربت رياضية 3 أيام من 6 أيام في الأسبوع. "
                                 "كم سُدساً من الأسبوع تدربت؟",
                                 ["3", "2", "4", "6"], 0),
                       instruction_override=(
                           "4 of the 4 years of the Olympic cycle are complete. "
                           "A team won 1 of 6 medals in a competition. "
                           "An athlete trained 3 of 6 days in a week. "
                           "Match the fractions, then answer the question.",
                           "اكتملت 4 سنوات من 4 سنوات في الدورة الأولمبية. "
                           "وفاز فريق بميدالية واحدة من 6 ميداليات في مسابقة. "
                           "وتدربت رياضية 3 أيام من 6 أيام في الأسبوع. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3, M3_12B, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the multiples of 3! There are 3 Olympic medals — gold, silver and bronze — and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! توجد 3 ميداليات أولمبية — ذهبية وفضية وبرونزية — والعدد 3 من مضاعفات العدد 3.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    sk = REGIONS[r]["skill"]
    A = [
        q("How many swimming strokes are there in Olympic swimming?",
          "كم طريقة سباحة في السباحة الأولمبية؟",
          ["4", "3", "5", "2"], 0, sk,
          "Freestyle, backstroke, breaststroke and butterfly.",
          "حرة وظهر وصدر وفراشة.",
          "There are 4 Olympic swimming strokes: freestyle, backstroke, breaststroke and butterfly.",
          "توجد 4 طرق للسباحة الأولمبية: الحرة والظهر والصدر والفراشة."),
        q("How long is an Olympic swimming pool?",
          "كم يبلغ طول حمّام السباحة الأولمبي؟",
          ["50 m", "25 m", "100 m", "10 m"], 0, sk,
          "It is twice as long as a 25 m pool.",
          "طوله ضعف طول حمّام 25 متراً.",
          "An Olympic swimming pool is 50 m long.",
          "طول حمّام السباحة الأولمبي 50 متراً."),
        q("Which swimming stroke is the fastest?",
          "أي طريقة سباحة هي الأسرع؟",
          ["Freestyle", "Breaststroke", "Backstroke", "Butterfly"], 0, sk,
          "Swimmers race it on their front with fast arms.",
          "يسبحها السباحون على صدورهم بأذرع سريعة.",
          "Freestyle is the fastest swimming stroke.",
          "السباحة الحرة هي أسرع طريقة سباحة."),
        q("What do swimmers wear to see clearly under water?",
          "ماذا يرتدي السباحون ليروا بوضوح تحت الماء؟",
          ["Goggles", "Gloves", "A hat", "Socks"], 0, sk,
          "They cover the eyes.",
          "إنها تغطي العينين.",
          "Swimmers wear goggles to see clearly under water.",
          "يرتدي السباحون نظارات السباحة ليروا بوضوح تحت الماء."),
    ]
    B = [
        q("Which stroke do swimmers swim on their back?",
          "أي طريقة يسبح فيها السباحون على ظهورهم؟",
          ["Backstroke", "Freestyle", "Breaststroke", "Butterfly"], 0, sk,
          "Its name tells you: back.",
          "اسمها يخبرك: الظهر.",
          "Backstroke is swum on the back.",
          "سباحة الظهر تُسبح على الظهر."),
        q("What should you never do when you swim?",
          "ماذا يجب ألا تفعله أبداً عند السباحة؟",
          ["Swim alone", "Wear goggles", "Warm up", "Drink water"], 0, sk,
          "Always swim with someone who can help.",
          "اسبَح دائماً مع شخص يستطيع مساعدتك.",
          "Never swim alone: always swim where someone can help you.",
          "لا تسبح وحدك أبداً: اسبح دائماً حيث يوجد من يساعدك."),
        q("Who is the swimmer who won 23 Olympic gold medals?",
          "من السباح الذي فاز بـ 23 ميدالية ذهبية أولمبية؟",
          ["Michael Phelps", "Usain Bolt", "Mohamed Salah", "Lionel Messi"], 0, sk,
          "He is a famous American swimmer.",
          "إنه سباح أمريكي مشهور.",
          "Michael Phelps won 23 Olympic gold medals in swimming.",
          "فاز مايكل فيلبس بـ 23 ميدالية ذهبية أولمبية في السباحة."),
        q("What happens at the start of a swimming race?",
          "ماذا يحدث في بداية سباق السباحة؟",
          ["A dive from the starting block", "A kick-off", "A throw-in",
           "A whistle to run"], 0, sk,
          "Swimmers jump into the water.",
          "يقفز السباحون في الماء.",
          "Swimmers dive from the starting block at the start of a race.",
          "يقفز السباحون من منصة البداية في بداية السباق."),
    ]
    C = [
        q("Why do swimmers warm up before a race?",
          "لماذا يُحمّي السباحون أجسامهم قبل السباق؟",
          ["To get their muscles ready and avoid injury", "To make the water warmer",
           "To dry their hair", "To fill the pool"], 0, "sports_reasoning",
          "Cold muscles can get hurt.",
          "العضلات الباردة قد تتأذى.",
          "Warming up gets the muscles ready and helps avoid injury.",
          "الإحماء يجهّز العضلات ويساعد على تجنب الإصابة."),
        q("Why should you never swim alone?",
          "لماذا يجب ألا تسبح وحدك أبداً؟",
          ["So someone can help if you are in trouble", "So the pool is full",
           "So the water is clean", "So you swim faster"], 0, "sports_reasoning",
          "Water can be dangerous.",
          "الماء قد يكون خطيراً.",
          "Never swim alone, so someone can help if you are in trouble.",
          "لا تسبح وحدك أبداً، حتى يساعدك أحد إذا وقعت في مشكلة."),
        q("Why do swimmers wear goggles?",
          "لماذا يرتدي السباحون نظارات السباحة؟",
          ["To see clearly and protect their eyes", "To swim faster by magic",
           "To hear better", "To breathe under water"], 0, "sports_reasoning",
          "Water can sting the eyes.",
          "الماء قد يؤذي العينين.",
          "Goggles protect the eyes and let swimmers see clearly under water.",
          "نظارات السباحة تحمي العينين وتسمح للسباحين بالرؤية بوضوح تحت الماء."),
        q("Why is freestyle the fastest stroke?",
          "لماذا تعد السباحة الحرة أسرع طريقة؟",
          ["Because the arms move smoothly and the body stays flat",
           "Because swimmers hold their breath the whole time",
           "Because it uses only the legs",
           "Because it is swum on the back"], 0, "sports_reasoning",
          "A flat body moves through water easily.",
          "الجسم المستقيم يتحرك في الماء بسهولة.",
          "In freestyle the arms move smoothly and the body stays flat, so it is fastest.",
          "في السباحة الحرة تتحرك الذراعان بسلاسة ويبقى الجسم مستقيماً، لذلك فهي الأسرع."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 2), (1, 4), (3, 4), (2, 3)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "A swimmer swam 1 of 2 lengths of the pool. "
                           "1 of the 4 strokes is swum on the back. "
                           "3 of the 4 strokes are swum on the front. "
                           "A swimmer finished 2 of 3 training laps. "
                           "Match each fraction to the pie that shows it.",
                           "سبحت سبّاحة طولاً واحداً من طولي المسبح. "
                           "وطريقة واحدة من 4 طرق تُسبح على الظهر. "
                           "و3 طرق من 4 طرق تُسبح على الصدر. "
                           "وأنهت سبّاحة لفتين من 3 لفات تدريبية. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "even", 4, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! There are 4 swimming strokes, and 4 is even.",
                    "اجمع الأعداد الزوجية! توجد 4 طرق للسباحة، والعدد 4 زوجي.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 6), (3, 6), (5, 6)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("A swimmer must swim 6 laps and has swum 5. "
                                 "How many sixths has she swum?",
                                 "يجب أن تسبح سبّاحة 6 لفات وقد سبحت 5. "
                                 "كم سُدساً سبحت؟",
                                 ["5", "4", "3", "6"], 0),
                       instruction_override=(
                           "A swimmer swam 1 of 6 laps. "
                           "Another swimmer swam 3 of 6 laps. "
                           "A third swimmer swam 5 of 6 laps. "
                           "Match the fractions, then answer the question.",
                           "سبحت سبّاحة لفة واحدة من 6 لفات. "
                           "وسبحت سبّاحة أخرى 3 لفات من 6. "
                           "وسبحت سبّاحة ثالثة 5 لفات من 6. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", 50, M5_12, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the multiples of 5! An Olympic pool is 50 m long, and 50 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! طول حمّام السباحة الأولمبي 50 متراً، والعدد 50 من مضاعفات العدد 5.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    sk = REGIONS[r]["skill"]
    A = [
        q("How long is one lap of a running track?",
          "كم يبلغ طول لفة واحدة حول مضمار الجري؟",
          ["400 m", "100 m", "1000 m", "42 km"], 0, sk,
          "Four laps make about 1600 m.",
          "4 لفات تساوي نحو 1600 متر.",
          "One lap of a running track is 400 m.",
          "لفة واحدة حول مضمار الجري طولها 400 متر."),
        q("About how long is a marathon?",
          "كم يبلغ طول سباق الماراثون تقريباً؟",
          ["42 km", "10 km", "5 km", "100 km"], 0, sk,
          "It is a very long race, about 42 km.",
          "إنه سباق طويل جداً، نحو 42 كيلومتراً.",
          "A marathon is about 42 km long.",
          "سباق الماراثون طوله نحو 42 كيلومتراً."),
        q("Who holds the men's 100 m world record?",
          "من صاحب الرقم القياسي العالمي لسباق 100 متر للرجال؟",
          ["Usain Bolt", "Michael Phelps", "Mohamed Salah", "Lionel Messi"], 0, sk,
          "He is a Jamaican sprinter.",
          "إنه عدّاء جامايكي.",
          "Usain Bolt holds the men's 100 m world record.",
          "يوسين بولت صاحب الرقم القياسي العالمي لسباق 100 متر للرجال."),
        q("What is Usain Bolt's 100 m world record time?",
          "ما زمن الرقم القياسي العالمي ليوسين بولت في سباق 100 متر؟",
          ["9.58 seconds", "10.58 seconds", "8.58 seconds", "12.58 seconds"], 0, sk,
          "It is under 10 seconds.",
          "إنه أقل من 10 ثوانٍ.",
          "Usain Bolt ran 100 m in 9.58 seconds, a world record.",
          "ركض يوسين بولت 100 متر في 9.58 ثانية، وهو رقم قياسي عالمي."),
    ]
    B = [
        q("How many runners are in a 4 x 100 m relay team?",
          "كم عدّاء في فريق التتابع 4 × 100 متر؟",
          ["4", "3", "5", "6"], 0, sk,
          "The number 4 in the name tells you.",
          "العدد 4 في الاسم يخبرك.",
          "A 4 x 100 m relay team has 4 runners.",
          "فريق التتابع 4 × 100 متر فيه 4 عدائين."),
        q("In which event do athletes jump over bars on the track?",
          "في أي منافسة يقفز الرياضيون فوق حواجز على المضمار؟",
          ["Hurdles", "Shot put", "Javelin", "Discus"], 0, sk,
          "They run and jump over low bars.",
          "إنهم يركضون ويقفزون فوق حواجز منخفضة.",
          "In the hurdles, athletes run and jump over bars on the track.",
          "في سباق الحواجز، يركض الرياضيون ويقفزون فوق حواجز على المضمار."),
        q("In which event do athletes throw a heavy metal ball?",
          "في أي منافسة يرمي الرياضيون كرة معدنية ثقيلة؟",
          ["Shot put", "Long jump", "High jump", "Sprint"], 0, sk,
          "The ball is pushed from the shoulder.",
          "تُدفع الكرة من الكتف.",
          "In the shot put, athletes throw a heavy metal ball.",
          "في رمي الجلة، يرمي الرياضيون كرة معدنية ثقيلة."),
        q("What do runners do before a race to get ready?",
          "ماذا يفعل العداؤون قبل السباق للاستعداد؟",
          ["Warm up", "Sleep", "Eat sweets", "Sit down"], 0, sk,
          "They move and stretch their muscles.",
          "إنهم يحركون أجسامهم ويمددون عضلاتهم.",
          "Runners warm up before a race to get their muscles ready.",
          "يُحمّي العداؤون أجسامهم قبل السباق لتجهيز عضلاتهم."),
    ]
    C = [
        q("Why do sprinters start from starting blocks?",
          "لماذا يبدأ العداؤون السريعون من قوالب البداية؟",
          ["To push off powerfully at the start", "To rest their feet",
           "To see the finish line", "To tie their shoes"], 0, "sports_reasoning",
          "A strong push gives a fast start.",
          "دفعة قوية تعطي بداية سريعة.",
          "Starting blocks let sprinters push off powerfully at the start.",
          "قوالب البداية تسمح للعدائين بالدفع بقوة في البداية."),
        q("Why do marathon runners drink water during the race?",
          "لماذا يشرب عداؤو الماراثون الماء أثناء السباق؟",
          ["To stay hydrated over a long race", "To run faster by magic",
           "To cool the track", "To stop the clock"], 0, "sports_reasoning",
          "The body loses water when you sweat.",
          "الجسم يفقد الماء عند التعرق.",
          "Marathon runners drink water to stay hydrated over a long race.",
          "يشرب عداؤو الماراثون الماء ليبقوا رطبين خلال السباق الطويل."),
        q("Why do relay runners pass a baton?",
          "لماذا يمرر عداؤو التتابع عصا التتابع؟",
          ["So each runner runs one part of the race", "To carry water",
           "To measure the track", "To wave at the crowd"], 0, "sports_reasoning",
          "Each runner runs one leg of the race.",
          "كل عدّاء يركض جزءاً واحداً من السباق.",
          "The baton is passed so each runner runs one part of the race.",
          "تُمرر العصا حتى يركض كل عدّاء جزءاً واحداً من السباق."),
        q("Why is warming up important before running?",
          "لماذا يُعد الإحماء مهماً قبل الجري؟",
          ["It gets the muscles ready and helps avoid injury",
           "It makes the track shorter", "It makes the shoes bigger",
           "It changes the weather"], 0, "sports_reasoning",
          "Cold muscles can get hurt.",
          "العضلات الباردة قد تتأذى.",
          "Warming up gets the muscles ready and helps avoid injury.",
          "الإحماء يجهّز العضلات ويساعد على تجنب الإصابة."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (2, 4), (3, 4), (1, 2)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "A runner ran 1 of 4 laps. "
                           "Another runner ran 2 of 4 laps. "
                           "A third runner ran 3 of 4 laps. "
                           "1 of the 2 relay teams wins the race. "
                           "Match each fraction to the pie that shows it.",
                           "ركض عدّاء لفة واحدة من 4 لفات. "
                           "وركض عدّاء آخر لفتين من 4 لفات. "
                           "وركض عدّاء ثالث 3 لفات من 4 لفات. "
                           "وفريق واحد من فريقي التتابع يفوز بالسباق. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "multiple_of_3", 42, M3_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 3! A marathon is about 42 km long, and 42 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! سباق الماراثون طوله نحو 42 كيلومتراً، والعدد 42 من مضاعفات العدد 3.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 3), (2, 3), (4, 4)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("A long jumper had 3 jumps and 2 were good. "
                                 "How many thirds of the jumps were good?",
                                 "قفز لاعب الوثب الطويل 3 قفزات، وكانت قفزتان منها جيدتين. "
                                 "كم ثلثاً من القفزات كان جيداً؟",
                                 ["2", "1", "3", "4"], 0),
                       instruction_override=(
                           "A long jumper had 3 jumps and 1 was good. "
                           "Another jumper had 3 jumps and 2 were good. "
                           "All 4 runners of a relay team ran their leg. "
                           "Match the fractions, then answer the question.",
                           "قفز لاعب وثب طويل 3 قفزات، وكانت واحدة منها جيدة. "
                           "وقفز لاعب آخر 3 قفزات، وكانت قفزتان منها جيدتين. "
                           "وركض جميع العدائين الأربعة في فريق التتابع أجزاءهم. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 400, EVEN12, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the even numbers! One lap of a running track is 400 m, and 400 is even.",
                    "اجمع الأعداد الزوجية! لفة واحدة حول مضمار الجري طولها 400 متر، والعدد 400 زوجي.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    sk = REGIONS[r]["skill"]
    A = [
        q("How many players does a volleyball team have on the court?",
          "كم لاعباً في فريق الكرة الطائرة داخل الملعب؟",
          ["6", "5", "7", "11"], 0, sk,
          "One more than a basketball team.",
          "لاعب واحد أكثر من فريق كرة السلة.",
          "A volleyball team has 6 players on the court.",
          "فريق الكرة الطائرة فيه 6 لاعبين داخل الملعب."),
        q("How many sets must a volleyball team win to win the match?",
          "كم مجموعة يجب أن يفوز بها فريق الكرة الطائرة ليفوز بالمباراة؟",
          ["3", "2", "1", "5"], 0, sk,
          "The match is best of 5 sets.",
          "المباراة من 5 مجموعات، والفائز من يفوز بمعظمها.",
          "A volleyball team wins the match by winning 3 sets.",
          "يفوز فريق الكرة الطائرة بالمباراة عند الفوز بـ 3 مجموعات."),
        q("What do volleyball players hit the ball over?",
          "فوق ماذا يضرب لاعبو الكرة الطائرة الكرة؟",
          ["A net", "A hoop", "A goal", "A wall"], 0, sk,
          "It stands in the middle of the court.",
          "إنها تقف في منتصف الملعب.",
          "Volleyball players hit the ball over a net.",
          "يضرب لاعبو الكرة الطائرة الكرة فوق شبكة."),
        q("How many players are on a beach volleyball team?",
          "كم لاعباً في فريق كرة الطائرة الشاطئية؟",
          ["2", "6", "4", "5"], 0, sk,
          "Just a pair on the sand.",
          "لاعبان فقط على الرمل.",
          "A beach volleyball team has 2 players.",
          "فريق كرة الطائرة الشاطئية فيه لاعبان."),
    ]
    B = [
        q("How many players does a handball team have on the court?",
          "كم لاعباً في فريق كرة اليد داخل الملعب؟",
          ["7", "6", "5", "11"], 0, sk,
          "One more than a volleyball team.",
          "لاعب واحد أكثر من فريق الكرة الطائرة.",
          "A handball team has 7 players on the court.",
          "فريق كرة اليد فيه 7 لاعبين داخل الملعب."),
        q("How many times can a volleyball team touch the ball before sending it over the net?",
          "كم مرة يستطيع فريق الكرة الطائرة لمس الكرة قبل إرسالها فوق الشبكة؟",
          ["3", "1", "5", "4"], 0, sk,
          "At most three touches.",
          "3 لمسات على الأكثر.",
          "A volleyball team may touch the ball at most 3 times before sending it over.",
          "يستطيع فريق الكرة الطائرة لمس الكرة 3 مرات على الأكثر قبل إرسالها فوق الشبكة."),
        q("What starts a volleyball rally?",
          "ما الذي يبدأ تبادل الكرة في الكرة الطائرة؟",
          ["A serve", "A kick-off", "A throw-in", "A free throw"], 0, sk,
          "One player hits the ball over the net to start.",
          "يضرب لاعب الكرة فوق الشبكة للبدء.",
          "A serve starts a volleyball rally.",
          "الإرسال يبدأ تبادل الكرة في الكرة الطائرة."),
        q("What is the most important thing in a team game?",
          "ما أهم شيء في لعبة جماعية؟",
          ["Teamwork", "Running alone", "Shouting", "Winning at any cost"], 0, sk,
          "Working together beats playing alone.",
          "العمل معاً أفضل من اللعب وحيداً.",
          "Teamwork is the most important thing in a team game.",
          "العمل الجماعي هو أهم شيء في اللعبة الجماعية."),
    ]
    C = [
        q("Why do volleyball teams get only 3 touches?",
          "لماذا تحصل فرق الكرة الطائرة على 3 لمسات فقط؟",
          ["So the ball keeps moving and the game stays fast",
           "To make the net higher", "To count the score",
           "To rest the players"], 0, "sports_reasoning",
          "The ball must keep moving over the net.",
          "يجب أن تستمر الكرة في التحرك فوق الشبكة.",
          "Only 3 touches keep the ball moving and the game fast.",
          "3 لمسات فقط تجعل الكرة تتحرك واللعبة سريعة."),
        q("Why do team players pass to each other?",
          "لماذا يمرر لاعبو الفريق الكرة لبعضهم؟",
          ["Because no one can win alone", "Because the ball is heavy",
           "Because the court is small", "Because the coach says so"], 0, "sports_reasoning",
          "A team wins together.",
          "الفريق يفوز معاً.",
          "Team players pass because no one can win alone.",
          "يمرر لاعبو الفريق لأن أحداً لا يستطيع الفوز وحده."),
        q("Why do teams shake hands after a match?",
          "لماذا تتصافح الفرق بعد المباراة؟",
          ["To show respect and good sportsmanship", "To count the points",
           "To swap shirts", "To start the next game"], 0, "sports_reasoning",
          "It shows respect, win or lose.",
          "هذا يُظهر الاحترام، في الفوز أو الخسارة.",
          "Teams shake hands to show respect and good sportsmanship.",
          "تتصافح الفرق لتُظهر الاحترام والروح الرياضية."),
        q("Why does a volleyball team have a setter?",
          "لماذا يوجد في فريق الكرة الطائرة معدّ؟",
          ["To set the ball up for a team-mate to hit", "To serve every ball",
           "To count the score", "To hold the net"], 0, "sports_reasoning",
          "The setter lifts the ball for the hitter.",
          "المعدّ يرفع الكرة للضارب.",
          "The setter sets the ball up so a team-mate can hit it over the net.",
          "المعدّ يجهّز الكرة حتى يضربها زميله فوق الشبكة."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 6), (3, 6), (2, 3), (1, 2)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "1 of the 6 players is the setter. "
                           "3 of the 6 players stand in the front row. "
                           "A team used 2 of its 3 touches. "
                           "1 of the 2 teams wins the match. "
                           "Match each fraction to the pie that shows it.",
                           "لاعب واحد من 6 لاعبين هو المعدّ. "
                           "و3 لاعبين من 6 يقفون في الصف الأمامي. "
                           "واستخدم فريق لمستين من 3 لمسات. "
                           "وفريق واحد من الفريقين يفوز بالمباراة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "even", 6, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! A volleyball team has 6 players on the court, and 6 is even.",
                    "اجمع الأعداد الزوجية! فريق الكرة الطائرة فيه 6 لاعبين داخل الملعب، والعدد 6 زوجي.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 5), (2, 4), (3, 4)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("A volleyball team won 3 of 4 sets. "
                                 "How many quarters of the sets did it win?",
                                 "فاز فريق كرة طائرة بـ 3 مجموعات من 4. "
                                 "كم ربعاً من المجموعات فاز بها؟",
                                 ["3", "2", "1", "4"], 0),
                       instruction_override=(
                           "A volleyball team played 1 of 5 sets. "
                           "A team won 2 of 4 sets so far. "
                           "Another team won 3 of 4 sets. "
                           "Match the fractions, then answer the question.",
                           "لعب فريق كرة طائرة مجموعة واحدة من 5 مجموعات. "
                           "وفاز فريق بمجموعتين من 4 حتى الآن. "
                           "وفاز فريق آخر بـ 3 مجموعات من 4. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3, M3_12, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the multiples of 3! A volleyball team wins the match by winning 3 sets, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! يفوز فريق الكرة الطائرة بالمباراة عند الفوز بـ 3 مجموعات، والعدد 3 من مضاعفات العدد 3.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    sk = REGIONS[r]["skill"]
    A = [
        q("Who makes sure players follow the rules in a match?",
          "من يتأكد من التزام اللاعبين بالقواعد في المباراة؟",
          ["The referee", "The captain only", "The crowd", "The coach only"], 0, sk,
          "They carry a whistle.",
          "إنه يحمل صفارة.",
          "The referee makes sure players follow the rules.",
          "الحكم يتأكد من التزام اللاعبين بالقواعد."),
        q("What does a yellow card mean?",
          "ماذا تعني البطاقة الصفراء؟",
          ["A warning", "A goal", "The end of the match", "A free goal"], 0, sk,
          "It is a warning, not a sending-off.",
          "إنها تحذير، وليست طرداً.",
          "A yellow card is a warning to a player.",
          "البطاقة الصفراء تحذير للاعب."),
        q("What does a red card mean?",
          "ماذا تعني البطاقة الحمراء؟",
          ["The player must leave the game", "The player scores",
           "The game restarts", "The player gets a prize"], 0, sk,
          "It is the strongest punishment.",
          "إنها أشد عقوبة.",
          "A red card means the player must leave the game.",
          "البطاقة الحمراء تعني أن اللاعب يجب أن يغادر المباراة."),
        q("What should you do after a match, win or lose?",
          "ماذا يجب أن تفعل بعد المباراة، سواء فزت أو خسرت؟",
          ["Shake hands with the other team", "Walk away without a word",
           "Shout at the referee", "Blame your team-mates"], 0, sk,
          "Good sportsmanship means respect after the game.",
          "الروح الرياضية تعني الاحترام بعد المباراة.",
          "After a match, win or lose, shake hands with the other team.",
          "بعد المباراة، سواء فزت أو خسرت، صافح الفريق الآخر."),
    ]
    B = [
        q("How many assistant referees help the referee in football?",
          "كم حكماً مساعداً يساعد حكم كرة القدم؟",
          ["2", "1", "3", "0"], 0, sk,
          "One on each side of the field.",
          "واحد على كل جانب من الملعب.",
          "Two assistant referees help the referee in football.",
          "يساعد حكم كرة القدم حكمان مساعدان."),
        q("What is it called when you play honestly and respect everyone?",
          "ماذا يُسمى اللعب بأمانة واحترام الجميع؟",
          ["Fair play", "Cheating", "Fouling", "Diving"], 0, sk,
          "Fair means honest.",
          "النظيف يعني الصادق.",
          "Playing honestly and respecting everyone is fair play.",
          "اللعب بأمانة واحترام الجميع يُسمى اللعب النظيف."),
        q("What should you do if the referee makes a decision you do not like?",
          "ماذا يجب أن تفعل إذا اتخذ الحكم قراراً لا يعجبك؟",
          ["Accept it and keep playing", "Shout at the referee",
           "Leave the field", "Stop the game"], 0, sk,
          "The referee's decision is final.",
          "قرار الحكم نهائي.",
          "Accept the referee's decision and keep playing.",
          "اقبل قرار الحكم واستمر في اللعب."),
        q("Is it fair play to pretend you were fouled when you were not?",
          "هل من اللعب النظيف أن تتظاهر بأنك تعرضت لخطأ وأنت لم تتعرض؟",
          ["No, that is cheating", "Yes, it is clever", "Yes, if no one sees",
           "No, but it wins games"], 0, sk,
          "Pretending is not honest.",
          "التظاهر ليس صادقاً.",
          "No: pretending you were fouled is cheating, not fair play.",
          "لا: التظاهر بأنك تعرضت لخطأ غش، وليس لعباً نظيفاً."),
    ]
    C = [
        q("Why do we have referees?",
          "لماذا يوجد حكام؟",
          ["So the game is fair for everyone", "So the game is slower",
           "So one team wins", "So the crowd is quiet"], 0, "sports_reasoning",
          "Someone must watch the rules.",
          "لا بد أن يراقب أحدٌ القواعد.",
          "Referees make sure the game is fair for everyone.",
          "الحكام يتأكدون من أن المباراة عادلة للجميع."),
        q("Why is cheating wrong in sport?",
          "لماذا يُعد الغش خطأ في الرياضة؟",
          ["Because it is unfair and breaks trust", "Because it is hard to do",
           "Because it makes the game longer", "Because the referee likes it"], 0, "sports_reasoning",
          "A win by cheating is not a real win.",
          "الفوز بالغش ليس فوزاً حقيقياً.",
          "Cheating is unfair and breaks trust between players.",
          "الغش ظلم ويكسر الثقة بين اللاعبين."),
        q("Why should you respect your opponents?",
          "لماذا يجب أن تحترم خصومك؟",
          ["Because sport is better when everyone is respected",
           "Because they are stronger", "Because the referee says so",
           "Because you might lose"], 0, "sports_reasoning",
          "Without opponents there is no game.",
          "بدون خصوم لا توجد مباراة.",
          "Sport is better when everyone is respected.",
          "الرياضة أفضل عندما يُحترم الجميع."),
        q("Why do we shake hands after a match?",
          "لماذا نتصافح بعد المباراة؟",
          ["To show respect, win or lose", "To count the goals",
           "To swap teams", "To start the next match"], 0, "sports_reasoning",
          "It shows the game was played in friendship.",
          "هذا يُظهر أن المباراة لُعبت بروح الصداقة.",
          "Shaking hands shows respect, win or lose.",
          "المصافحة تُظهر الاحترام، في الفوز أو الخسارة."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 3), (2, 3), (1, 2), (3, 4)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "1 of the 3 officials is the referee. "
                           "2 of the 3 officials are assistant referees. "
                           "1 of the 2 teams wins the match fairly. "
                           "3 of the 4 quarters were played fairly. "
                           "Match each fraction to the pie that shows it.",
                           "حكم واحد من 3 حكام هو الحكم الرئيسي. "
                           "وحكمان من 3 حكام هما حكمان مساعدان. "
                           "وفريق واحد من الفريقين يفوز بالمباراة بنزاهة. "
                           "ولُعبت 3 أرباع من 4 أرباع بنزاهة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "multiple_of_3", 3, M3_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 3! A football match has 3 officials — 1 referee and 2 assistants — and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! مباراة كرة القدم فيها 3 حكام — حكم رئيسي وحكمان مساعدان — والعدد 3 من مضاعفات العدد 3.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 4), (2, 4), (3, 4)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("In a match, 3 of 4 goals were scored fairly. "
                                 "How many quarters of the goals were fair?",
                                 "في مباراة، سُجلت 3 أهداف من 4 أهداف بنزاهة. "
                                 "كم ربعاً من الأهداف كان نزيهاً؟",
                                 ["3", "2", "1", "4"], 0),
                       instruction_override=(
                           "1 of 4 fouls in a game was a handball. "
                           "2 of 4 fouls were small pushes. "
                           "3 of 4 goals were scored fairly. "
                           "Match the fractions, then answer the question.",
                           "خطأ واحد من 4 أخطاء في المباراة كان لمسة يد. "
                           "وخطآن من 4 أخطاء كانا دفعاً بسيطاً. "
                           "و3 أهداف من 4 أهداف سُجلت بنزاهة. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 2, EVEN12, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the even numbers! A match has 2 teams, and 2 is even.",
                    "اجمع الأعداد الزوجية! المباراة فيها فريقان، والعدد 2 زوجي.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    sk = REGIONS[r]["skill"]
    A = [
        q("How many minutes of activity should children get every day?",
          "كم دقيقة من النشاط يجب أن يحصل عليها الأطفال كل يوم؟",
          ["60 minutes", "10 minutes", "5 minutes", "120 minutes"], 0, sk,
          "One hour of play and movement.",
          "ساعة من اللعب والحركة.",
          "Children should get 60 minutes of activity every day.",
          "يجب أن يحصل الأطفال على 60 دقيقة من النشاط كل يوم."),
        q("What should you do before exercise?",
          "ماذا يجب أن تفعل قبل التمارين؟",
          ["Warm up", "Sleep", "Eat a big meal", "Sit still"], 0, sk,
          "Get your muscles ready first.",
          "جهّز عضلاتك أولاً.",
          "Warm up before exercise to get your muscles ready.",
          "قم بالإحماء قبل التمارين لتجهيز عضلاتك."),
        q("What should you drink when you exercise?",
          "ماذا يجب أن تشرب عند ممارسة الرياضة؟",
          ["Water", "Fizzy drinks", "Juice only", "Milk only"], 0, sk,
          "The best drink is plain water.",
          "أفضل مشروب هو الماء العادي.",
          "Drink water when you exercise.",
          "اشرب الماء عند ممارسة الرياضة."),
        q("Which of these is good exercise?",
          "أي مما يلي تمرين جيد؟",
          ["Running", "Watching TV", "Sitting", "Sleeping"], 0, sk,
          "It moves your whole body.",
          "إنه يحرّك جسمك كله.",
          "Running is good exercise: it moves your whole body.",
          "الجري تمرين جيد: إنه يحرّك جسمك كله."),
    ]
    B = [
        q("What does exercise make stronger?",
          "ماذا تجعل التمارين أقوى؟",
          ["Your heart and muscles", "Your hair", "Your shoes", "Your clothes"], 0, sk,
          "It works the heart and the muscles.",
          "إنها تعمل على القلب والعضلات.",
          "Exercise makes your heart and muscles stronger.",
          "التمارين تجعل قلبك وعضلاتك أقوى."),
        q("What should you do after exercise?",
          "ماذا يجب أن تفعل بعد التمارين؟",
          ["Stretch and rest", "Run more", "Eat sweets", "Stop drinking water"], 0, sk,
          "Cool down and let your body rest.",
          "اهدأ ودع جسمك يرتاح.",
          "After exercise, stretch and rest.",
          "بعد التمارين، قم بالتمدد واسترح."),
        q("About how many hours of sleep does a child need each night?",
          "كم ساعة من النوم يحتاج الطفل كل ليلة تقريباً؟",
          ["About 10 hours", "About 4 hours", "About 2 hours", "About 20 hours"], 0, sk,
          "Children need about 9 to 12 hours.",
          "يحتاج الأطفال إلى نحو 9 إلى 12 ساعة.",
          "A child needs about 10 hours of sleep each night.",
          "يحتاج الطفل إلى نحو 10 ساعات من النوم كل ليلة."),
        q("Which food helps your body grow strong?",
          "أي طعام يساعد جسمك على النمو بقوة؟",
          ["Fruits and vegetables", "Sweets only", "Crisps only", "Fizzy drinks"], 0, sk,
          "They give your body vitamins.",
          "إنها تمنح جسمك الفيتامينات.",
          "Fruits and vegetables help your body grow strong.",
          "الفواكه والخضروات تساعد جسمك على النمو بقوة."),
    ]
    C = [
        q("Why is warming up important?",
          "لماذا يُعد الإحماء مهماً؟",
          ["It gets your muscles ready and helps avoid injury",
           "It makes you tired", "It makes the day longer",
           "It makes your shoes bigger"], 0, "sports_reasoning",
          "Cold muscles can get hurt.",
          "العضلات الباردة قد تتأذى.",
          "Warming up gets your muscles ready and helps avoid injury.",
          "الإحماء يجهّز عضلاتك ويساعد على تجنب الإصابة."),
        q("Why should you drink water when you exercise?",
          "لماذا يجب أن تشرب الماء عند ممارسة الرياضة؟",
          ["Because your body loses water when you sweat",
           "Because water makes you run slower", "Because water is sweet",
           "Because the coach is thirsty"], 0, "sports_reasoning",
          "Sweat is water leaving your body.",
          "العرق ماء يخرج من جسمك.",
          "Your body loses water when you sweat, so drink water.",
          "جسمك يفقد الماء عند التعرق، لذلك اشرب الماء."),
        q("Why is sleep important for a sporty child?",
          "لماذا يُعد النوم مهماً للطفل الرياضي؟",
          ["Because the body grows and recovers while you sleep",
           "Because dreams make you faster", "Because the bed is soft",
           "Because the night is long"], 0, "sports_reasoning",
          "Rest helps muscles grow strong.",
          "الراحة تساعد العضلات على النمو بقوة.",
          "The body grows and recovers while you sleep.",
          "الجسم ينمو ويتعافى أثناء النوم."),
        q("Why is 60 minutes of activity a day good for children?",
          "لماذا تُعد 60 دقيقة من النشاط يومياً جيدة للأطفال؟",
          ["Because it keeps the heart, muscles and mind healthy",
           "Because it uses up the whole day", "Because it makes homework disappear",
           "Because it makes you taller in one day"], 0, "sports_reasoning",
          "Moving every day keeps the whole body healthy.",
          "الحركة كل يوم تحافظ على صحة الجسم كله.",
          "60 minutes of activity a day keeps the heart, muscles and mind healthy.",
          "60 دقيقة من النشاط يومياً تحافظ على صحة القلب والعضلات والعقل."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 2), (3, 4), (1, 4), (2, 3)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "A child stretched 1 of 2 arms. "
                           "A child finished 3 of 4 exercises. "
                           "1 of 4 exercises is running. "
                           "A child did 2 of 3 sets of jumps. "
                           "Match each fraction to the pie that shows it.",
                           "مدّ طفل ذراعاً واحدة من ذراعيه. "
                           "وأنهى طفل 3 تمارين من 4 تمارين. "
                           "وتمرين واحد من 4 تمارين هو الجري. "
                           "وأدى طفل مجموعتين من 3 مجموعات قفز. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "even", 10, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! Children need about 10 hours of sleep, and 10 is even.",
                    "اجمع الأعداد الزوجية! يحتاج الأطفال إلى نحو 10 ساعات من النوم، والعدد 10 زوجي.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 6), (4, 6), (5, 6)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("You did 5 of 6 stretches. "
                                 "How many sixths did you do?",
                                 "أديت 5 تمارين تمدد من 6. "
                                 "كم سُدساً أديت؟",
                                 ["5", "4", "3", "6"], 0),
                       instruction_override=(
                           "A child did 1 of 6 stretches. "
                           "Another child did 4 of 6 stretches. "
                           "A third child did 5 of 6 stretches. "
                           "Match the fractions, then answer the question.",
                           "أدى طفل تمرين تمدد واحداً من 6. "
                           "وأدى طفل آخر 4 تمارين من 6. "
                           "وأدى طفل ثالث 5 تمارين من 6. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", 5, M5_12, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the multiples of 5! A fitness week has 5 training days, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! أسبوع اللياقة فيه 5 أيام تدريب، والعدد 5 من مضاعفات العدد 5.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    sk = REGIONS[r]["skill"]
    A = [
        q("Which Egyptian footballer plays for Liverpool?",
          "أي لاعب كرة قدم مصري يلعب لنادي ليفربول؟",
          ["Mohamed Salah", "Lionel Messi", "Cristiano Ronaldo", "Neymar"], 0, sk,
          "He plays for Egypt and for Liverpool.",
          "إنه يلعب لمنتخب مصر ولنادي ليفربول.",
          "Mohamed Salah plays for Egypt and for Liverpool.",
          "محمد صلاح يلعب لمنتخب مصر ولنادي ليفربول."),
        q("Who is the fastest man in the world over 100 m?",
          "من أسرع رجل في العالم في سباق 100 متر؟",
          ["Usain Bolt", "Michael Phelps", "Mohamed Salah", "Lionel Messi"], 0, sk,
          "He holds the 100 m world record.",
          "إنه صاحب الرقم القياسي العالمي لسباق 100 متر.",
          "Usain Bolt is the fastest man in the world over 100 m.",
          "يوسين بولت هو أسرع رجل في العالم في سباق 100 متر."),
        q("How many Olympic gold medals did swimmer Michael Phelps win?",
          "كم ميدالية ذهبية أولمبية فاز بها السباح مايكل فيلبس؟",
          ["23", "10", "15", "8"], 0, sk,
          "More than 20 gold medals.",
          "أكثر من 20 ميدالية ذهبية.",
          "Michael Phelps won 23 Olympic gold medals in swimming.",
          "فاز مايكل فيلبس بـ 23 ميدالية ذهبية أولمبية في السباحة."),
        q("Which footballer won the World Cup with Argentina in 2022?",
          "أي لاعب كرة قدم فاز بكأس العالم مع الأرجنتين عام 2022؟",
          ["Lionel Messi", "Cristiano Ronaldo", "Neymar", "Mohamed Salah"], 0, sk,
          "He is the captain of Argentina.",
          "إنه قائد منتخب الأرجنتين.",
          "Lionel Messi won the World Cup with Argentina in 2022.",
          "فاز ليونيل ميسي بكأس العالم مع الأرجنتين عام 2022."),
    ]
    B = [
        q("What is Usain Bolt's 100 m world record?",
          "ما الرقم القياسي العالمي ليوسين بولت في سباق 100 متر؟",
          ["9.58 seconds", "10.58 seconds", "8.58 seconds", "11.58 seconds"], 0, sk,
          "It is under 10 seconds.",
          "إنه أقل من 10 ثوانٍ.",
          "Usain Bolt ran 100 m in 9.58 seconds, a world record.",
          "ركض يوسين بولت 100 متر في 9.58 ثانية، وهو رقم قياسي عالمي."),
        q("Which sport did Muhammad Ali become famous for?",
          "في أي رياضة اشتهر محمد علي؟",
          ["Boxing", "Football", "Swimming", "Tennis"], 0, sk,
          "He was a great boxer called The Greatest.",
          "كان ملاكماً عظيماً يُلقب بالأعظم.",
          "Muhammad Ali became famous for boxing.",
          "اشتهر محمد علي بالملاكمة."),
        q("How many Olympic gold medals did Usain Bolt win?",
          "كم ميدالية ذهبية أولمبية فاز بها يوسين بولت؟",
          ["8", "5", "10", "3"], 0, sk,
          "He won 8 gold medals.",
          "فاز بـ 8 ميداليات ذهبية.",
          "Usain Bolt won 8 Olympic gold medals.",
          "فاز يوسين بولت بـ 8 ميداليات ذهبية أولمبية."),
        q("Which gymnast was the first to score a perfect 10 at the Olympic Games?",
          "أي لاعبة جمباز كانت أول من حصل على العلامة الكاملة 10 في الألعاب الأولمبية؟",
          ["Nadia Comaneci", "Simone Biles", "Michael Phelps", "Usain Bolt"], 0, sk,
          "She did it in 1976.",
          "فعلت ذلك عام 1976.",
          "Nadia Comaneci was the first gymnast to score a perfect 10 at the Olympic Games.",
          "كانت ناديا كومانتشي أول لاعبة جمباز تحصل على العلامة الكاملة 10 في الألعاب الأولمبية."),
    ]
    C = [
        q("Why is Mohamed Salah a hero for many Egyptian children?",
          "لماذا يُعد محمد صلاح بطلاً لكثير من الأطفال المصريين؟",
          ["Because he worked hard and reached the top of world football",
           "Because he was born famous", "Because he never trains",
           "Because he plays alone"], 0, "sports_reasoning",
          "He worked hard from a small town in Egypt to the top.",
          "عمل بجد من بلدة صغيرة في مصر حتى وصل إلى القمة.",
          "Mohamed Salah worked hard and reached the top of world football.",
          "عمل محمد صلاح بجد ووصل إلى قمة كرة القدم العالمية."),
        q("Why do champions train every day?",
          "لماذا يتدرب الأبطال كل يوم؟",
          ["Because great skill comes from daily practice",
           "Because training is easy", "Because medals are given for free",
           "Because the coach forces them"], 0, "sports_reasoning",
          "Skill grows a little every day.",
          "المهارة تنمو قليلاً كل يوم.",
          "Great skill comes from daily practice.",
          "المهارة العظيمة تأتي من التدريب اليومي."),
        q("Why is Usain Bolt called the fastest man in the world?",
          "لماذا يُلقب يوسين بولت بأسرع رجل في العالم؟",
          ["Because he holds the 100 m world record of 9.58 seconds",
           "Because he is the tallest", "Because he runs marathons",
           "Because he swims fast"], 0, "sports_reasoning",
          "No one has run 100 m faster than 9.58 seconds.",
          "لم يركض أحد 100 متر أسرع من 9.58 ثانية.",
          "Usain Bolt holds the 100 m world record of 9.58 seconds.",
          "يحمل يوسين بولت الرقم القياسي العالمي لسباق 100 متر وهو 9.58 ثانية."),
        q("Why do we remember champions like Muhammad Ali?",
          "لماذا نتذكر أبطالاً مثل محمد علي؟",
          ["Because of their skill, courage and fair play",
           "Because they never lost", "Because they were the richest",
           "Because they played every sport"], 0, "sports_reasoning",
          "Champions are remembered for how they played and lived.",
          "يُتذكر الأبطال بطريقة لعبهم وحياتهم.",
          "We remember champions for their skill, courage and fair play.",
          "نتذكر الأبطال لمهارتهم وشجاعتهم ولعبهم النظيف."),
    ]
    s01 = quiz_stage(r, 1, A, [sk])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 3), (2, 3), (1, 5), (3, 4)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "1 of the 3 Olympic medals is gold. "
                           "2 of the 3 Olympic medals are silver and bronze. "
                           "1 of 5 medals in a champion's collection is gold. "
                           "A tennis champion won 3 of the 4 Grand Slam tournaments in a year. "
                           "Match each fraction to the pie that shows it.",
                           "ميدالية واحدة من 3 ميداليات أولمبية ذهبية. "
                           "وميداليتان من 3 ميداليات فضية وبرونزية. "
                           "وميدالية واحدة من 5 ميداليات في مجموعة بطل ذهبية. "
                           "وفاز بطل تنس بـ 3 بطولات من 4 بطولات كبرى في عام واحد. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, [sk])
    s04 = run_stage(r, 4, "even", 8, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! Usain Bolt won 8 Olympic gold medals, and 8 is even.",
                    "اجمع الأعداد الزوجية! فاز يوسين بولت بـ 8 ميداليات ذهبية أولمبية، والعدد 8 زوجي.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)], [sk])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 2), (2, 4), (4, 4)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("A champion won 2 of 4 finals. "
                                 "How many quarters of the finals did she win?",
                                 "فازت بطلة بنهائيين من 4 نهائيات. "
                                 "كم ربعاً من النهائيات فازت بها؟",
                                 ["2", "1", "3", "4"], 0),
                       instruction_override=(
                           "1 of the 2 teams in a final wins the trophy. "
                           "A champion won 2 of 4 finals. "
                           "4 of the 4 years until the next Olympic Games have passed. "
                           "Match the fractions, then answer the question.",
                           "فريق واحد من الفريقين في النهائي يفوز بالكأس. "
                           "وفازت بطلة بنهائيين من 4 نهائيات. "
                           "ومرت 4 سنوات من 4 سنوات حتى الألعاب الأولمبية التالية. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3, M3_12B, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the multiples of 3! There are 3 Olympic medals — gold, silver and bronze — and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! توجد 3 ميداليات أولمبية — ذهبية وفضية وبرونزية — والعدد 3 من مضاعفات العدد 3.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    sk = REGIONS[r]["skill"]
    A = [
        q("How many players does a football team have on the field?",
          "كم لاعباً في فريق كرة القدم داخل الملعب؟",
          ["11", "10", "9", "5"], 0, "football_rules",
          "Count the players in one team, including the goalkeeper.",
          "عُدّ لاعبي فريق واحد، بمن فيهم حارس المرمى.",
          "A football team has 11 players on the field, including 1 goalkeeper.",
          "فريق كرة القدم فيه 11 لاعباً داخل الملعب، منهم حارس مرمى واحد."),
        q("How many points is a three-pointer worth in basketball?",
          "كم نقطة تساوي الرمية الثلاثية في كرة السلة؟",
          ["3", "2", "1", "4"], 0, "basketball_rules",
          "It is called a three-pointer.",
          "إنها تُسمى رمية ثلاثية.",
          "A three-pointer is worth 3 points.",
          "الرمية الثلاثية تساوي 3 نقاط."),
        q("How many rings are on the Olympic flag?",
          "كم حلقة على علم الأولمبياد؟",
          ["5", "4", "6", "3"], 0, "olympic_knowledge",
          "Count the coloured rings.",
          "عُدّ الحلقات الملونة.",
          "There are 5 rings on the Olympic flag.",
          "على علم الأولمبياد 5 حلقات."),
        q("How long is an Olympic swimming pool?",
          "كم يبلغ طول حمّام السباحة الأولمبي؟",
          ["50 m", "25 m", "100 m", "10 m"], 0, "swimming_rules",
          "It is twice as long as a 25 m pool.",
          "طوله ضعف طول حمّام 25 متراً.",
          "An Olympic swimming pool is 50 m long.",
          "طول حمّام السباحة الأولمبي 50 متراً."),
    ]
    B = [
        q("How long is one lap of a running track?",
          "كم يبلغ طول لفة واحدة حول مضمار الجري؟",
          ["400 m", "100 m", "1000 m", "42 km"], 0, "athletics",
          "Four laps make about 1600 m.",
          "4 لفات تساوي نحو 1600 متر.",
          "One lap of a running track is 400 m.",
          "لفة واحدة حول مضمار الجري طولها 400 متر."),
        q("How many players does a volleyball team have on the court?",
          "كم لاعباً في فريق الكرة الطائرة داخل الملعب؟",
          ["6", "5", "7", "11"], 0, "teamwork",
          "One more than a basketball team.",
          "لاعب واحد أكثر من فريق كرة السلة.",
          "A volleyball team has 6 players on the court.",
          "فريق الكرة الطائرة فيه 6 لاعبين داخل الملعب."),
        q("What does a red card mean?",
          "ماذا تعني البطاقة الحمراء؟",
          ["The player must leave the game", "The player scores",
           "The game restarts", "The player gets a prize"], 0, "fair_play",
          "It is the strongest punishment.",
          "إنها أشد عقوبة.",
          "A red card means the player must leave the game.",
          "البطاقة الحمراء تعني أن اللاعب يجب أن يغادر المباراة."),
        q("How many minutes of activity should children get every day?",
          "كم دقيقة من النشاط يجب أن يحصل عليها الأطفال كل يوم؟",
          ["60 minutes", "10 minutes", "5 minutes", "120 minutes"], 0, "fitness_health",
          "One hour of play and movement.",
          "ساعة من اللعب والحركة.",
          "Children should get 60 minutes of activity every day.",
          "يجب أن يحصل الأطفال على 60 دقيقة من النشاط كل يوم."),
    ]
    C = [
        q("Why do champions train every day?",
          "لماذا يتدرب الأبطال كل يوم؟",
          ["Because great skill comes from daily practice",
           "Because training is easy", "Because medals are given for free",
           "Because the coach forces them"], 0, "sports_reasoning",
          "Skill grows a little every day.",
          "المهارة تنمو قليلاً كل يوم.",
          "Great skill comes from daily practice.",
          "المهارة العظيمة تأتي من التدريب اليومي."),
        q("Why is fair play as important as winning?",
          "لماذا يُعد اللعب النظيف مهماً مثل الفوز؟",
          ["Because sport is only good when it is honest and fair",
           "Because the referee likes it", "Because it makes games longer",
           "Because it gives more medals"], 0, "sports_reasoning",
          "A win by cheating is not a real win.",
          "الفوز بالغش ليس فوزاً حقيقياً.",
          "Sport is only good when it is honest and fair.",
          "الرياضة جيدة فقط عندما تكون صادقة وعادلة."),
        q("Why do teams need both skill and teamwork?",
          "لماذا تحتاج الفرق إلى المهارة والعمل الجماعي معاً؟",
          ["Because no player can win a team game alone",
           "Because the ball is heavy", "Because the court is big",
           "Because the coach watches"], 0, "sports_reasoning",
          "A team wins together.",
          "الفريق يفوز معاً.",
          "No player can win a team game alone: skill and teamwork go together.",
          "لا يستطيع لاعب واحد الفوز بلعبة جماعية وحده: المهارة والعمل الجماعي معاً."),
        q("Why is the Champions Festival a celebration of the whole kingdom?",
          "لماذا يُعد مهرجان الأبطال احتفالاً بالمملكة كلها؟",
          ["Because it brings every sport together", "Because only one sport is played",
           "Because there are no rules", "Because only champions may watch"], 0, "sports_reasoning",
          "Every sport of the island is there.",
          "كل رياضة في الجزيرة موجودة هناك.",
          "The Champions Festival brings every sport of the island together.",
          "مهرجان الأبطال يجمع كل رياضات الجزيرة معاً."),
    ]
    s01 = quiz_stage(r, 1, A, ["football_rules", "basketball_rules",
                               "olympic_knowledge", "swimming_rules"])
    s02 = puzzle_stage(r, 2, frac_pairs([(1, 2), (3, 4), (2, 3), (1, 5)]),
                       [sk, "fraction_recognition"],
                       instruction_override=(
                           "1 of the 2 halves of a football match is played. "
                           "3 of the 4 quarters of a basketball game are played. "
                           "A volleyball team used 2 of its 3 touches. "
                           "1 of the 5 Olympic rings is blue. "
                           "Match each fraction to the pie that shows it.",
                           "لُعب شوط واحد من شوطي مباراة كرة القدم. "
                           "ولُعبت 3 أرباع من 4 أرباع مباراة كرة السلة. "
                           "واستخدم فريق كرة طائرة لمستين من 3 لمسات. "
                           "وحلقة واحدة من 5 حلقات أولمبية زرقاء. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, B, ["athletics", "teamwork", "fair_play", "fitness_health"])
    s04 = run_stage(r, 4, "multiple_of_5", 5, M5_10, 5, REGIONS[r]["fall"],
                    "Catch the multiples of 5! A basketball team has 5 players on the court, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! فريق كرة السلة فيه 5 لاعبين داخل الملعب، والعدد 5 من مضاعفات العدد 5.",
                    ["number_sense", sk])
    s05 = quiz_stage(r, 5, [rot(A[0], 1), rot(A[1], 2), rot(B[0], 3),
                            rot(B[1], 1), rot(A[2], 2)],
                     ["football_rules", "basketball_rules", "olympic_knowledge",
                      "athletics", "teamwork"])
    s06 = quiz_stage(r, 6, C, ["sports_reasoning"])
    s07 = puzzle_stage(r, 7, frac_pairs([(1, 6), (3, 6), (5, 6)]),
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup=("A champion swam 5 of 6 laps. "
                                 "How many sixths did she swim?",
                                 "سبحت بطلة 5 لفات من 6 لفات. "
                                 "كم سُدساً سبحت؟",
                                 ["5", "4", "3", "6"], 0),
                       instruction_override=(
                           "A champion ran 1 of 6 laps. "
                           "Another champion swam 3 of 6 laps. "
                           "A third champion swam 5 of 6 laps. "
                           "Match the fractions, then answer the question.",
                           "ركض بطل لفة واحدة من 6 لفات. "
                           "وسبحت بطلة أخرى 3 لفات من 6. "
                           "وسبحت بطلة ثالثة 5 لفات من 6. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 6, EVEN12, 6,
                    REGIONS[r]["fall"] + 40,
                    "Catch the even numbers! A volleyball team has 6 players on the court, and 6 is even.",
                    "اجمع الأعداد الزوجية! فريق الكرة الطائرة فيه 6 لاعبين داخل الملعب، والعدد 6 زوجي.",
                    ["number_sense", sk])
    s09 = quiz_stage(r, 9, [rot(A[0], 2), rot(B[0], 1), rot(C[0], 3),
                            rot(A[3], 1), rot(B[2], 2), rot(C[1], 1)],
                     [sk, "sports_reasoning"])
    s10 = quiz_stage(r, 10, [rot(B[3], 2), rot(A[1], 3), rot(C[2], 1),
                             rot(B[1], 2), rot(C[3], 3), rot(A[2], 1)],
                     [sk, "sports_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ emitter
BUILDERS = {1: region1, 2: region2, 3: region3, 4: region4, 5: region5,
            6: region6, 7: region7, 8: region8, 9: region9, 10: region10}


def _fmt_l10n_entry(key, val):
    return '%s: {"ar": %s, "en": %s}' % (
        json.dumps(key, ensure_ascii=False),
        json.dumps(val["ar"], ensure_ascii=False),
        json.dumps(val["en"], ensure_ascii=False))


def main():
    # Reserved-id check: none of our region ids may collide.
    ids = [REGIONS[r]["id"] for r in range(1, 11)]
    assert len(set(ids)) == 10, "duplicate sports region id"
    assert not (set(ids) & RESERVED), \
        "region id collision with reserved list: %s" % (set(ids) & RESERVED,)

    all_stages = []
    for r in range(1, 11):
        meta = REGIONS[r]
        L("REGION.SPORTS.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.SPORTS.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "sports_r%d_s%02d" % (r, i)
            # Ten-stage pattern (§6.2).
            expect = {1: "quiz", 2: "puzzle_drag_drop", 3: "quiz",
                      4: "number_run", 5: "quiz", 6: "quiz",
                      7: "puzzle_drag_drop", 8: "number_run",
                      9: "quiz", 10: "quiz"}[i]
            assert st["template_id"] == expect, \
                "%s: expected %s, got %s" % (st["stage_id"], expect, st["template_id"])
            # Difficulty formula: base + (region - 1), capped at 5.
            assert st["difficulty"] == min(5, _DIFF[i] + r - 1), \
                "%s difficulty %s" % (st["stage_id"], st["difficulty"])
            assert st["age_band"] == meta["age"]
            assert st["kingdom_id"] == KINGDOM and st["region_id"] == meta["id"]
            assert st["content_version"] == 1
            assert st["skills"], "%s: no skills" % st["stage_id"]
            assert st["completion"]["required_actions"] >= 1
            if st["template_id"] == "quiz":
                assert len(st["content"]["questions"]) >= 4
            if st["template_id"] == "number_run":
                assert "fall_speed_base" in st["mechanic"]
                want = meta["fall"] + (40 if i == 8 else 0)
                assert st["mechanic"]["fall_speed_base"] == float(want), \
                    "%s fall speed %s != %s" % (st["stage_id"],
                                                st["mechanic"]["fall_speed_base"], want)
            if i == 10:
                assert st["reward_policy"] == "guardian_stage"
                assert st["mechanic"].get("guardian") is True
                assert "guardian" in st["locale_keys"]
                assert "guardian_defeated" in st["locale_keys"]
            else:
                assert st["reward_policy"] == "standard_stage"
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.SPORTS.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "sports",
                           "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))

    # Write the locale fragment (flat format, same as data/l10n.json).
    frag_dir = os.path.join(ROOT, "data", "l10n_fragments")
    os.makedirs(frag_dir, exist_ok=True)
    frag_path = os.path.join(frag_dir, "sports.json")
    lines = ["{"]
    for i, k in enumerate(sorted(L10N.keys())):
        comma = "," if i < len(L10N) - 1 else ""
        lines.append(_fmt_l10n_entry(k, L10N[k]) + comma)
    lines.append("}")
    with open(frag_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote %s (%d keys)" % (frag_path, len(L10N)))

    # ---- self-check: everything referenced must exist in the fragment,
    # no placeholders, no empty strings, puzzles/runs valid, ids unique.
    frag = dict(L10N)
    bad = [k for k, v in frag.items()
           if not v["ar"].strip() or not v["en"].strip()
           or "TODO" in v["ar"] or "TODO" in v["en"]
           or "??" in v["ar"] or "??" in v["en"]
           or "placeholder" in v["en"].lower()]
    assert not bad, "bad locale entries: %s" % bad
    stage_ids = [st["stage_id"] for st in all_stages]
    assert len(set(stage_ids)) == len(stage_ids) == 100, "stage id problem"
    for st in all_stages:
        for lk in st["locale_keys"].values():
            assert lk in frag, "missing locale key %s" % lk
        content = st.get("content", {})
        for qq in content.get("questions", []):
            for kk in ("text_key", "hint_key", "explanation_key"):
                assert qq[kk] in frag, "missing key %s" % qq[kk]
            assert len(qq["options"]) >= 2
            assert len(set(qq["options"])) == len(qq["options"]), \
                "dup options in %s %s" % (st["stage_id"], qq["id"])
            assert 0 <= qq["correct_index"] < len(qq["options"])
            for opt in qq["options"]:
                assert opt and "TODO" not in opt and "??" not in opt
        if "rule_key" in content:
            assert content["rule_key"] in frag
            assert content["rule"] in ("even", "multiple_of_3", "multiple_of_5")
            good = sum(1 for it in content["items"]
                       if (content["rule"] == "even" and it % 2 == 0)
                       or (content["rule"] == "multiple_of_3" and it % 3 == 0)
                       or (content["rule"] == "multiple_of_5" and it % 5 == 0))
            assert len(content["items"]) >= 6 and good >= content["need_correct"], \
                "%s: only %d good items" % (st["stage_id"], good)
        for pair in content.get("pairs", []):
            t = pair["target"]
            assert (t["filled"], t["total"]) in ALLOWED_PIES, \
                "%s: pie %d/%d not allowed" % (st["stage_id"], t["filled"], t["total"])
            assert pair["piece"] == "%d/%d" % (t["filled"], t["total"])
        fu = content.get("followup", {})
        if fu:
            assert fu["text_key"] in frag
            assert len(set(fu["options"])) == len(fu["options"])
            assert 0 <= fu["correct_index"] < len(fu["options"])
        # Every stage varies >= 2 dimensions is structural (distinct
        # template/content/narrative per sequence); sequences are 1..10.
    print("OK: 100 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

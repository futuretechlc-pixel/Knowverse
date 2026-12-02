#!/usr/bin/env python3
"""Generate KNOWVERSE Detective Kingdom regions 1-10 (data + locale fragment).

Authoritative content source for Detective R1..R10. Run from the project root:
    python3 tools/gen_detective_regions.py
Writes data/kingdoms/detective/region01.json .. region10.json and
data/l10n_fragments/detective.json (new keys only, both languages). It does
NOT touch data/l10n.json or data/kingdoms.json -- the coordinator wires the
regions and merges the fragment in.

GDD GAP (documented): the GDD/TDD v1.0 defines the Detective Kingdom
learning outcomes (observation, inference, evidence, patterns, logic,
memory, critical thinking, safe fictional mysteries), signature
environments (a cozy mystery town with a museum, observatory, workshop
and puzzle mansion), the activity set (Hidden Objects, Mystery House,
Clue Finder, Pattern Detective, Logic Escape, Code Breaker, Memory
Investigation, Crime Scene Puzzle, The Final Case, Master Detective)
and the story (solve a fictional mystery using evidence rather than
guessing or stereotypes), but it does NOT define per-region themes.
The mapping below is therefore the documented local choice, following
the doc's outcome/activity list in order with rising difficulty, the
section 6.2 ten-stage pattern, and section 6.4 (every stage varies >= 2
dimensions: objective, content set, interaction, narrative context --
never just a number):

    R1  clue_cottage      Observation: spot what is missing or different
                          (Clue Finder). Guardian: Clue Finder. Ages 7-9.
    R2  mystery_museum    Museum mystery: match artifacts to clues
                          (Museum Detective). Guardian: Museum Detective.
                          Ages 7-9.
    R3  pattern_lane      Patterns and sequences as clues
                          (Pattern Detective). Guardian: Pattern
                          Detective. Ages 10-12.
    R4  memory_house      Memory: remember the scene (Memory Keeper).
                          Guardian: Memory Keeper. Ages 10-12.
    R5  code_cottage      Simple letter/number codes (Code Breaker).
                          Guardian: Code Breaker. Ages 10-12.
    R6  logic_workshop    Logic puzzles, elimination (Logic Master).
                          Guardian: Logic Master. Ages 10-12.
    R7  mystery_observatory Stars, shadows and time clues (Observatory
                          Keeper). Guardian: Observatory Keeper.
                          Ages 10-12.
    R8  puzzle_mansion    Rooms, keys, hidden passages (Mansion Master).
                          Guardian: Mansion Master. Ages 13-14.
    R9  evidence_lab      Evidence: footprints, fingerprints (fictional,
                          safe), alibis (Evidence Expert). Guardian:
                          Evidence Expert. Ages 13-14.
    R10 final_case        The Final Case: mixed mastery of the whole
                          kingdom (Master Detective). Guardian: Master
                          Detective. Ages 13-14.

SAFETY (the core rule of this kingdom): every mystery is FICTIONAL and
SAFE -- a missing cake, a lost key, mixed-up paintings, a hidden
birthday gift. Never crime, violence, harm, theft with victims, or
anything frightening. The GDD activity name "Crime Scene Puzzle" is
reframed here as a friendly "clue scene" (a messy room, a picnic that
vanished). Reasoning is always EVIDENCE-based, never guessing and
never stereotypes -- never "the suspect is X because of how they
look/speak/where they are from". Codes are simple and verifiable in
Python (A=1 letter codes, reversed words, Caesar shift of 1). Logic
puzzles have exactly one solution, asserted in Python by brute force
(see _solve_assignment).

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the
Language/Science/Art generators: quiz options and puzzle pieces are
literal data strings. Short English phrases, proper names and numbers
are the learning content, so they appear as options; the question,
hint and explanation (locale keys, AR+EN) make the task clear in both
language modes. Puzzle pieces are fractions (the puzzle template only
shows fraction pies): the stages count things inside a clue scene --
jam jars, paintings, stones, books, code cards, footprints -- computed
in Python and asserted (see frac_pairs). Number Run items are numbers
(the template only knows even / multiple_of_3 / multiple_of_5): the
rule is tied to a count the child just met -- "the secret word CLUE
has 4 letters, and 4 is even", "the word STONE has 5 letters, so
multiples of 5" -- checked by check_rule_count.

NORMALIZED AT MERGE (coordinator, 2026-11-30): s10 now uses
"guardian_stage" + mechanic.guardian, matching the Language/Art model
generators and all other kingdoms. Number Run: 10 items / need_correct 5 on s04 and
12 items / need_correct 6 on s08 (the Art model's sets), with the
s08 fall speed +40 over s04.

Modeled on tools/gen_art_regions.py (same L() helper, stage builders,
frac_pairs, check_rule_count, 4-question quizzes, fragment emitter)
and tools/gen_language_regions.py (same multi-region REGIONS dict,
_PURPOSE templates, reuse-by-rotation for checkpoint/review stages).
Quiz options are literal data strings, not locale keys (pre-existing
slice pattern, same as Math/Science/Language/Art).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "detective"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="clue_cottage", name_en="Clue Cottage",
            name_ar="كوخ الأدلة", age="7_9", base=1, fall=280,
            topic_en="observation: spot what is missing or different",
            topic_ar="الملاحظة: لاحظ ما هو مفقود أو مختلف",
            desc_en="Observation: spot what is missing or different — 10 stages",
            desc_ar="الملاحظة: لاحظ ما هو مفقود أو مختلف — 10 مراحل",
            guardian_en="Clue Finder", guardian_ar="مكتشف الأدلة",
            skill="observation"),
    2: dict(id="mystery_museum", name_en="Mystery Museum",
            name_ar="متحف الغموض", age="7_9", base=2, fall=293,
            topic_en="museum mystery: match artifacts to clues",
            topic_ar="لغز المتحف: طابق القطع الأثرية مع الأدلة",
            desc_en="Museum mystery: match artifacts to clues — 10 stages",
            desc_ar="لغز المتحف: طابق القطع الأثرية مع الأدلة — 10 مراحل",
            guardian_en="Museum Detective", guardian_ar="محقق المتحف",
            skill="artifact_matching"),
    3: dict(id="pattern_lane", name_en="Pattern Lane",
            name_ar="زقاق الأنماط", age="10_12", base=3, fall=306,
            topic_en="patterns and sequences as clues",
            topic_ar="الأنماط والمتتابعات كأدلة",
            desc_en="Patterns and sequences as clues — 10 stages",
            desc_ar="الأنماط والمتتابعات كأدلة — 10 مراحل",
            guardian_en="Pattern Detective", guardian_ar="محقق الأنماط",
            skill="pattern_recognition"),
    4: dict(id="memory_house", name_en="Memory House",
            name_ar="بيت الذاكرة", age="10_12", base=4, fall=319,
            topic_en="memory: remember the scene",
            topic_ar="الذاكرة: تذكّر المشهد",
            desc_en="Memory: remember the scene — 10 stages",
            desc_ar="الذاكرة: تذكّر المشهد — 10 مراحل",
            guardian_en="Memory Keeper", guardian_ar="حارس الذاكرة",
            skill="memory"),
    5: dict(id="code_cottage", name_en="Code Cottage",
            name_ar="كوخ الشيفرات", age="10_12", base=5, fall=332,
            topic_en="simple letter and number codes",
            topic_ar="شيفرات بسيطة بالحروف والأعداد",
            desc_en="Simple letter and number codes — 10 stages",
            desc_ar="شيفرات بسيطة بالحروف والأعداد — 10 مراحل",
            guardian_en="Code Breaker", guardian_ar="كاسر الشيفرات",
            skill="code_breaking"),
    6: dict(id="logic_workshop", name_en="Logic Workshop",
            name_ar="ورشة المنطق", age="10_12", base=6, fall=345,
            topic_en="logic puzzles and elimination",
            topic_ar="ألغاز المنطق والاستبعاد",
            desc_en="Logic puzzles and elimination — 10 stages",
            desc_ar="ألغاز المنطق والاستبعاد — 10 مراحل",
            guardian_en="Logic Master", guardian_ar="سيد المنطق",
            skill="logic_reasoning"),
    7: dict(id="mystery_observatory", name_en="Mystery Observatory",
            name_ar="مرصد الغموض", age="10_12", base=7, fall=358,
            topic_en="stars, shadows and time clues",
            topic_ar="النجوم والظلال وأدلة الوقت",
            desc_en="Stars, shadows and time clues — 10 stages",
            desc_ar="النجوم والظلال وأدلة الوقت — 10 مراحل",
            guardian_en="Observatory Keeper", guardian_ar="حارس المرصد",
            skill="sky_clues"),
    8: dict(id="puzzle_mansion", name_en="Puzzle Mansion",
            name_ar="قصر الألغاز", age="13_14", base=8, fall=371,
            topic_en="rooms, keys and hidden passages",
            topic_ar="الغرف والمفاتيح والممرات المخفية",
            desc_en="Rooms, keys and hidden passages — 10 stages",
            desc_ar="الغرف والمفاتيح والممرات المخفية — 10 مراحل",
            guardian_en="Mansion Master", guardian_ar="سيد القصر",
            skill="spatial_reasoning"),
    9: dict(id="evidence_lab", name_en="Evidence Lab",
            name_ar="مختبر الأدلة", age="13_14", base=9, fall=384,
            topic_en="evidence: footprints, fingerprints and alibis",
            topic_ar="الأدلة: آثار الأقدام وبصمات الأصابع والأعذار",
            desc_en="Evidence: footprints, fingerprints and alibis — 10 stages",
            desc_ar="الأدلة: آثار الأقدام وبصمات الأصابع والأعذار — 10 مراحل",
            guardian_en="Evidence Expert", guardian_ar="خبير الأدلة",
            skill="evidence_analysis"),
    10: dict(id="final_case", name_en="The Final Case",
             name_ar="القضية الأخيرة", age="13_14", base=10, fall=397,
             topic_en="the whole Detective Kingdom",
             topic_ar="مملكة المحققين كلها",
             desc_en="The Final Case: mixed mastery of the whole kingdom — 10 stages",
             desc_ar="القضية الأخيرة: مراجعة شاملة لمملكة المحققين كلها — 10 مراحل",
             guardian_en="Master Detective", guardian_ar="المحقق الكبير",
             skill="detective_mastery"),
}

# Reserved region ids from the other kingdoms -- our ids must not collide.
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
art_history festival football_field basketball_court olympics
swimming_pool athletics_track team_games fair_play fitness champions
champion_arena sense_garden skeleton muscles heart_mission lungs digestion
brain microbes wellness_machine health_guardian memory_garden pattern_garden
sequence_tower mirror_maze shape_rotation logic_arena attention brain_maze
genius_tournament ultimate_brain""".split())
for _r, _m in REGIONS.items():
    assert _m["id"] not in RESERVED, "region id collides: %s" % _m["id"]
assert len(set(_m["id"] for _m in REGIONS.values())) == 10, "dup region id"

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 4), (4, 6), (5, 6)]

# Number-run item sets (10 items s04 / 12 items s08).
EVEN10 = [2, 5, 8, 3, 12, 7, 20, 9, 14, 6]
EVEN12 = [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 16, 11]
MULT3_10 = [3, 7, 9, 4, 12, 8, 15, 5, 21, 10]
MULT3_12 = [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6]
MULT5_10 = [5, 7, 10, 4, 15, 8, 20, 6, 25, 9]
MULT5_12 = [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3]


# ---------------------------------------------------------------- helpers
def frac_pairs(counts):
    """Puzzle pairs from (filled, total) counts; asserts the allowed pie set."""
    pairs = []
    for filled, total in counts:
        assert (filled, total) in ALLOWED_PIES, \
            "no pie for %d/%d" % (filled, total)
        pairs.append(("%d/%d" % (filled, total), filled, total))
    assert len(set(p for p, _, _ in pairs)) == len(pairs), \
        "duplicate pieces %s" % (counts,)
    return pairs


def check_rule_count(rule, count):
    """The number-run rule must match the framing count from the topic."""
    if rule == "even":
        assert count % 2 == 0, "rule even but count is %d" % count
    elif rule == "multiple_of_3":
        assert count % 3 == 0, "rule multiple_of_3 but count is %d" % count
    elif rule == "multiple_of_5":
        assert count % 5 == 0, "rule multiple_of_5 but count is %d" % count
    else:
        raise AssertionError("unknown rule %s" % rule)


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


def reuse_q(q, shift):
    """Reuse a question in a checkpoint/review stage with options rotated,
    so the correct answer sits at a different index (same pattern as the
    Language generator, which re-asks earlier questions shuffled)."""
    n = len(q.options)
    k = shift % n
    opts = q.options[k:] + q.options[:k]
    ci = (q.correct_index - k) % n
    return QSpec(q.text_en, q.text_ar, opts, ci, q.skill,
                 q.hint_en, q.hint_ar, q.exp_en, q.exp_ar)


# --- code helpers: every code in R5 is verified in Python ---------------
def a1z26_decode(nums):
    """A=1 ... Z=26; returns the decoded word (asserts the mapping)."""
    assert all(1 <= n <= 26 for n in nums), "bad code numbers %s" % (nums,)
    return "".join(chr(64 + n) for n in nums)


def a1z26_encode(word):
    return [ord(c.upper()) - 64 for c in word]


def reverse_word(word):
    return word[::-1]


def caesar1(word):
    """Each letter moves one step forward (A->B, ..., Z->A)."""
    out = []
    for c in word:
        assert c.isalpha() and c.isupper(), "caesar1 needs A-Z: %r" % word
        out.append(chr(65 + (ord(c) - 65 + 1) % 26))
    return "".join(out)


# --- logic helper: every R6 elimination puzzle has exactly one solution -
def _solve_assignment(people, places, forbidden):
    """All bijections people->places avoiding `forbidden` (person, place)
    pairs. Returns the list of solutions; callers assert len == 1."""
    sols = []

    def bt(i, used, cur):
        if len(sols) > 1:
            return
        if i == len(people):
            sols.append(dict(cur))
            return
        for p in places:
            if p in used or (people[i], p) in forbidden:
                continue
            used.add(p)
            cur[people[i]] = p
            bt(i + 1, used, cur)
            used.remove(p)
            del cur[people[i]]

    bt(0, set(), {})
    return sols


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Tap the correct answer."),
    2: ("Count the clues", "Count what you see in the scene, then match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use clues in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer clue puzzles", "Count carefully in each scene. Match the fractions, then answer the follow-up question."),
    8: ("A fast clue challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("عُدّ الأدلة", "عُدّ ما تراه في المشهد، ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدم الأدلة في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز الأدلة الأطول", "عُدّ بعناية في كل مشهد. طابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع في الأدلة", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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
    # Base pattern + (region_number - 1), capped at 5 (mirrors the models).
    return min(5, _DIFF[seq] + r - 1)


def _lk(r, seq, suffix):
    return "STAGE.DETECTIVE.R%d.S%02d.%s" % (r, seq, suffix)


def quiz_stage(r, seq, questions, skills):
    assert len(questions) == 4, "quiz needs exactly 4 questions (r%d s%d)" % (r, seq)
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
          "You defeated the %s! The mystery is solved!" % meta["guardian_en"],
          "هزمت %s! تم حل اللغز!" % meta["guardian_ar"])
    return {"stage_id": "detective_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    return {"stage_id": "detective_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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


def run_stage(r, seq, rule, count, items, need_correct, rule_en, rule_ar, skills):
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
    fall = float(REGIONS[r]["fall"] + (40 if seq == 8 else 0))
    return {"stage_id": "detective_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "number_run", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "fall_speed_base": fall},
            "content": {"rule": rule, "rule_key": _lk(r, seq, "RULE"),
                        "items": items, "need_correct": need_correct},
            "completion": {"minimum_correct": need_correct,
                           "required_actions": need_correct + 1},
            "reward_policy": "standard_stage", "content_version": 1}


# ================================================================ REGION 1
def region1():
    r = 1
    q1 = concept_q("Lina baked a cake and left it on the table. When she came back, one slice was missing and there were small paw prints on the floor. What is the best clue?",
                   "خبزت لينا كعكة وتركتها على الطاولة. وعندما عادت، وجدت قطعة واحدة مفقودة وآثار أقدام صغيرة على الأرض. ما أفضل دليل؟",
                   ["Paw prints on the floor", "The blue sky", "The colour of the table", "The name of the cake"],
                   0, "observation",
                   "A clue is something you can see that tells you what happened.",
                   "الدليل شيء يمكنك رؤيته ويخبرك بما حدث.",
                   "The paw prints show that a small animal walked there — that is real evidence.",
                   "آثار الأقدام تُظهر أن حيواناً صغيراً مشى هناك — وهذا دليل حقيقي.")
    q2 = concept_q("Which of these is a clue you can SEE?",
                   "أي مما يلي دليل يمكنك رؤيته؟",
                   ["A muddy footprint", "A quiet sound", "A sweet smell", "A warm feeling"],
                   0, "observation",
                   "Seeing is one way to find clues.",
                   "الرؤية طريقة من طرق العثور على الأدلة.",
                   "A muddy footprint is something you can see. Sounds, smells and feelings are clues too, but you cannot see them.",
                   "أثر القدم الموحل شيء يمكنك رؤيته. الأصوات والروائح والمشاعر أدلة أيضاً، لكن لا يمكنك رؤيتها.")
    q3 = concept_q("Omar's red ball is missing. He sees a red ball behind the sofa. What should he do first?",
                   "كرة عمر الحمراء مفقودة. رأى كرة حمراء خلف الأريكة. ماذا يجب أن يفعل أولاً؟",
                   ["Look behind the sofa", "Buy a new ball", "Ask the sky", "Hide his other toys"],
                   0, "observation",
                   "Follow what you see before doing anything else.",
                   "اتبع ما تراه قبل فعل أي شيء آخر.",
                   "Looking behind the sofa checks the clue he already found.",
                   "النظر خلف الأريكة يتحقق من الدليل الذي وجده بالفعل.")
    q4 = concept_q("Two pictures of the same room look almost the same. In one picture, the clock is missing from the wall. What is different?",
                   "صورتان لنفس الغرفة تبدوان متشابهتين تقريباً. في إحدى الصورتين، الساعة مفقودة من الحائط. ما المختلف؟",
                   ["The clock is missing", "The room is bigger", "The wall is taller", "The window is a door"],
                   0, "observation",
                   "Look at each thing in the room, one by one.",
                   "انظر إلى كل شيء في الغرفة، واحداً تلو الآخر.",
                   "Only the clock changed — it is missing from the wall in one picture.",
                   "الساعة فقط هي التي تغيرت — إنها مفقودة من الحائط في إحدى الصورتين.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["observation"])

    s02 = puzzle_stage(r, 2, frac_pairs([(2, 3), (1, 4), (5, 6), (1, 2)]),
                       ["observation", "fraction_recognition"],
                       instruction_override=(
                           "In the cottage kitchen there are 3 jam jars, and 2 of them are open. "
                           "There are 4 cups on the table, and 1 of them is full. "
                           "There are 6 cookies on the plate, and 5 of them are gone. "
                           "There are 2 doors, and 1 of them is open. "
                           "Match each fraction to the pie that shows it.",
                           "في مطبخ الكوخ هناك 3 برطمانات مربى، و2 منها مفتوحة. "
                           "وهناك 4 أكواب على الطاولة، و1 منها ممتلئ. "
                           "وهناك 6 قطع بسكويت على الطبق، و5 منها اختفت. "
                           "وهناك بابان، و1 منهما مفتوح. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("The jam jar is open and there is jam on the table. What happened most likely?",
                   "برطمان المربى مفتوح وهناك مربى على الطاولة. ما الذي حدث على الأرجح؟",
                   ["Someone used jam from the jar", "The table ate the jam", "The jar is empty forever", "The jam turned into honey"],
                   0, "inference",
                   "What do the open jar and the jam on the table tell you?",
                   "ماذا يخبرك البرطمان المفتوح والمربى على الطاولة؟",
                   "An open jar with jam on the table means someone opened it and used some jam.",
                   "البرطمان المفتوح مع المربى على الطاولة يعني أن شخصاً ما فتحه واستخدم بعض المربى.")
    q6 = concept_q("Sara sees wet footprints leading from the door to the kitchen. What do the footprints tell her?",
                   "رأت سارة آثار أقدام مبللة تؤدي من الباب إلى المطبخ. ماذا تخبرها آثار الأقدام؟",
                   ["Someone walked in with wet shoes", "It rained inside the kitchen", "The floor is broken", "The door is lost"],
                   0, "inference",
                   "Footprints show the path someone walked.",
                   "آثار الأقدام تُظهر الطريق الذي مشى فيه شخص ما.",
                   "Wet footprints from the door to the kitchen show someone walked in with wet shoes.",
                   "آثار الأقدام المبللة من الباب إلى المطبخ تُظهر أن شخصاً ما دخل بحذاء مبلل.")
    q7 = concept_q("Which is the best first step when something is missing?",
                   "ما أفضل خطوة أولى عندما يفقد شيء ما؟",
                   ["Look around carefully", "Shout at everyone", "Give up at once", "Hide the other things"],
                   0, "observation",
                   "A detective starts by looking, not by shouting.",
                   "المحقق يبدأ بالنظر، لا بالصراخ.",
                   "Looking around carefully finds clues. Shouting and giving up find nothing.",
                   "النظر حولك بعناية يجد الأدلة. أما الصراخ والاستسلام فلا يجدان شيئاً.")
    q8 = concept_q("A chair is moved away from the table and a book is on the floor. What can a detective learn?",
                   "كرسي مُبعد عن الطاولة وكتاب على الأرض. ماذا يمكن أن يتعلم المحقق؟",
                   ["Someone sat here and the book fell", "The chair is angry", "Books like the floor", "The table moved the chair"],
                   0, "inference",
                   "Things do not move by themselves.",
                   "الأشياء لا تتحرك وحدها.",
                   "A moved chair and a fallen book show someone sat here and the book fell down.",
                   "الكرسي المُبعد والكتاب الساقط يُظهران أن شخصاً ما جلس هنا وسقط الكتاب.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["inference", "observation"])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5,
                    "Catch the even numbers! The secret word CLUE has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! الكلمة السرية CLUE فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "observation"])

    s05 = quiz_stage(r, 5, [reuse_q(q1, 1), reuse_q(q6, 2), reuse_q(q3, 3), reuse_q(q8, 1)],
                     ["observation", "inference"])

    q9 = concept_q("Why are paw prints a good clue?",
                   "لماذا تُعد آثار الأقدام دليلاً جيداً؟",
                   ["They show where someone went", "They are pretty", "They are small", "They are on the floor"],
                   0, "evidence",
                   "A good clue tells you something about what happened.",
                   "الدليل الجيد يخبرك بشيء عن ما حدث.",
                   "Paw prints show the path someone took — that is useful evidence.",
                   "آثار الأقدام تُظهر الطريق الذي سلكه شخص ما — وهذا دليل مفيد.")
    q10 = concept_q("Why should a detective look before guessing?",
                    "لماذا يجب على المحقق أن ينظر قبل أن يخمّن؟",
                    ["Looking gives real evidence", "Guessing is always right", "Looking wastes time", "Evidence is boring"],
                    0, "critical_thinking",
                   "Guessing comes from nothing. Looking comes from evidence.",
                   "التخمين يأتي من لا شيء. أما النظر فيأتي من الأدلة.",
                   "Looking first gives you real evidence, so your answer is based on facts.",
                   "النظر أولاً يعطيك أدلة حقيقية، فتكون إجابتك مبنية على الحقائق.")
    q11 = concept_q("Why is it better to ask 'what do I see?' than 'who did it?' first?",
                    "لماذا من الأفضل أن تسأل «ماذا أرى؟» بدلاً من «من فعلها؟» أولاً؟",
                    ["Evidence comes first; guessing a person is not fair", "People always know the answer", "Seeing is slower", "Questions are not useful"],
                    0, "critical_thinking",
                   "Start with what you can see, not with a person.",
                   "ابدأ بما يمكنك رؤيته، لا بشخص ما.",
                   "What you see is evidence. Guessing a person without evidence is not fair.",
                   "ما تراه هو دليل. أما تخمين شخص دون دليل فليس عادلاً.")
    q12 = concept_q("Lina finds crumbs near the cat's basket. Why does this help her solve the missing cake?",
                    "وجدت لينا فتاتاً قرب سلة القطة. لماذا يساعدها هذا في حل لغز الكعكة المفقودة؟",
                    ["The crumbs link the cake to the cat", "Crumbs are tasty", "Baskets eat cake", "Cats bake cakes"],
                    0, "evidence",
                   "The crumbs connect two things: the cake and the basket.",
                   "الفتات يربط بين شيئين: الكعكة والسلة.",
                   "Crumbs from the cake near the cat's basket link the missing cake to the cat.",
                   "فتات الكعكة قرب سلة القطة يربط الكعكة المفقودة بالقطة.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["evidence", "critical_thinking"])

    s07 = puzzle_stage(r, 7, frac_pairs([(3, 4), (1, 2), (2, 3)]),
                       ["observation", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 4 windows in the cottage are open?",
                                 "كم نافذة من النوافذ الـ 4 في الكوخ مفتوحة؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "In the cottage there are 4 windows, and 3 of them are open. "
                           "There are 2 doors, and 1 of them is open. "
                           "There are 3 drawers, and 2 of them are open. "
                           "Match the fractions, then answer the question.",
                           "في الكوخ هناك 4 نوافذ، و3 منها مفتوحة. "
                           "وهناك بابان، و1 منهما مفتوح. "
                           "وهناك 3 أدراج، و2 منها مفتوحة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 3, MULT3_10, 5,
                    "Catch the multiples of 3! The secret word CAT has 3 letters.",
                    "اجمع مضاعفات العدد 3! الكلمة السرية CAT فيها 3 حروف.",
                    ["number_sense", "observation"])

    s09 = quiz_stage(r, 9, [reuse_q(q2, 2), reuse_q(q5, 1), reuse_q(q10, 3), reuse_q(q7, 2)],
                     ["observation", "inference", "critical_thinking"])

    s10 = quiz_stage(r, 10, [reuse_q(q1, 3), reuse_q(q12, 2), reuse_q(q4, 1), reuse_q(q11, 2)],
                     ["observation", "evidence", "critical_thinking"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
def region2():
    r = 2
    q1 = concept_q("A blue painting is hanging in the wrong room. The label says it belongs in the Sea Room. Where does it belong?",
                   "لوحة زرقاء معلقة في الغرفة الخطأ. اللافتة تقول إنها تنتمي إلى غرفة البحر. أين تنتمي؟",
                   ["The Sea Room", "The Kitchen", "The Garden", "The Toy Room"],
                   0, "artifact_matching",
                   "The label tells you where the painting belongs.",
                   "اللافتة تخبرك أين تنتمي اللوحة.",
                   "The label says the Sea Room, so the blue painting belongs in the Sea Room.",
                   "اللافتة تقول غرفة البحر، إذن اللوحة الزرقاء تنتمي إلى غرفة البحر.")
    q2 = concept_q("The museum has a red vase, a blue vase and a green vase. The clue says the vase with the gold star is red. Which vase is it?",
                   "في المتحف مزهرية حمراء ومزهرية زرقاء ومزهرية خضراء. الدليل يقول إن المزهرية ذات النجمة الذهبية حمراء. أي مزهرية هي؟",
                   ["The red vase", "The blue vase", "The green vase", "The gold vase"],
                   0, "artifact_matching",
                   "Match the colour in the clue to the vase.",
                   "طابق اللون في الدليل مع المزهرية.",
                   "The clue says the vase with the gold star is red, so it is the red vase.",
                   "الدليل يقول إن المزهرية ذات النجمة الذهبية حمراء، إذن هي المزهرية الحمراء.")
    q3 = concept_q("Which of these is the best clue to match an object to its place?",
                   "أي مما يلي أفضل دليل لمطابقة شيء مع مكانه؟",
                   ["The label that tells where it belongs", "How heavy it is", "How old the wall is", "The visitor's name"],
                   0, "evidence",
                   "The best clue tells you about the object itself.",
                   "أفضل دليل يخبرك عن الشيء نفسه.",
                   "The label tells you what the object is and where it belongs.",
                   "اللافتة تخبرك ما هو الشيء وأين ينتمي.")
    q4 = concept_q("A golden key is found near the Treasure Room door. What is the best next step?",
                   "تم العثور على مفتاح ذهبي قرب باب غرفة الكنز. ما أفضل خطوة تالية؟",
                   ["Try the key in the Treasure Room door", "Throw the key away", "Paint the key blue", "Hide the key"],
                   0, "inference",
                   "A key found near a door might open that door.",
                   "المفتاح الموجود قرب باب قد يفتح ذلك الباب.",
                   "Trying the key in the Treasure Room door tests the clue.",
                   "تجربة المفتاح في باب غرفة الكنز تختبر الدليل.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["artifact_matching", "evidence"])

    s02 = puzzle_stage(r, 2, frac_pairs([(3, 4), (2, 6), (1, 3), (1, 2)]),
                       ["artifact_matching", "fraction_recognition"],
                       instruction_override=(
                           "In the museum there are 4 paintings, and 3 of them show the sea. "
                           "There are 6 coins on display, and 2 of them are gold. "
                           "There are 3 statues, and 1 of them is a bird. "
                           "There are 2 doors, and 1 of them is open. "
                           "Match each fraction to the pie that shows it.",
                           "في المتحف هناك 4 لوحات، و3 منها تُظهر البحر. "
                           "وهناك 6 عملات معروضة، و2 منها ذهبية. "
                           "وهناك 3 تماثيل، و1 منها طائر. "
                           "وهناك بابان، و1 منهما مفتوح. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("Three statues: a lion, a bird, a fish. The clue says 'the one that can fly'. Which statue?",
                   "ثلاثة تماثيل: أسد وطائر وسمكة. الدليل يقول «الذي يستطيع الطيران». أي تمثال؟",
                   ["The bird", "The lion", "The fish", "The stone"],
                   0, "artifact_matching",
                   "Which of these animals can fly?",
                   "أي من هذه الحيوانات يستطيع الطيران؟",
                   "The bird is the one that can fly.",
                   "الطائر هو الذي يستطيع الطيران.")
    q6 = concept_q("The museum map shows 4 rooms. The dinosaur bone is in Room 2. Where do you go?",
                   "خريطة المتحف تُظهر 4 غرف. عظمة الديناصور في الغرفة 2. إلى أين تذهب؟",
                   ["Room 2", "Room 1", "Room 3", "Room 4"],
                   0, "observation",
                   "The map tells you the room number.",
                   "الخريطة تخبرك برقم الغرفة.",
                   "The bone is in Room 2, so go to Room 2.",
                   "العظمة في الغرفة 2، إذن اذهب إلى الغرفة 2.")
    q7 = concept_q("A painting shows a boat, a mountain and a sun. The clue says 'find the picture with water'. Which picture is it?",
                   "لوحة تُظهر قارباً وجبلاً وشمساً. الدليل يقول «ابحث عن الصورة التي فيها ماء». أي صورة هي؟",
                   ["The boat picture", "The mountain picture", "The sun picture", "The frame"],
                   0, "artifact_matching",
                   "Which of these things is found on water?",
                   "أي من هذه الأشياء يوجد على الماء؟",
                   "The boat is on the water, so the boat picture is the one with water.",
                   "القارب على الماء، إذن صورة القارب هي التي فيها ماء.")
    q8 = concept_q("Two vases look the same, but one has a small crack. How can you tell them apart?",
                   "مزهرتان تبدوان متشابهتين، لكن إحداهما بها شق صغير. كيف يمكنك التمييز بينهما؟",
                   ["Look for the crack", "Smell them", "Count the rooms", "Ask the wall"],
                   0, "observation",
                   "Look closely for the small difference.",
                   "انظر عن قرب للفرق الصغير.",
                   "The crack is the small difference that tells the vases apart.",
                   "الشق هو الفرق الصغير الذي يميز بين المزهريتين.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["artifact_matching", "observation"])

    s04 = run_stage(r, 4, "multiple_of_5", 5, MULT5_10, 5,
                    "Catch the multiples of 5! The word PAINT has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة PAINT فيها 5 حروف.",
                    ["number_sense", "artifact_matching"])

    s05 = quiz_stage(r, 5, [reuse_q(q1, 2), reuse_q(q5, 1), reuse_q(q2, 3), reuse_q(q8, 2)],
                     ["artifact_matching", "observation"])

    q9 = concept_q("Why do museums put labels next to objects?",
                   "لماذا تضع المتاحف لافتات بجانب القطع؟",
                   ["Labels tell what the object is and where it comes from", "Labels make objects heavy", "Labels keep objects warm", "Labels make rooms bigger"],
                   0, "evidence",
                   "A label is information about the object.",
                   "اللافتة هي معلومات عن الشيء.",
                   "Labels tell visitors what each object is and where it comes from.",
                   "اللافتات تخبر الزوار ما هو كل شيء ومن أين جاء.")
    q10 = concept_q("Why is it important to match a clue to the right object?",
                    "لماذا من المهم مطابقة الدليل مع الشيء الصحيح؟",
                    ["The wrong object gives the wrong answer", "Matching is slow", "Objects like to be matched", "Clues are heavy"],
                    0, "critical_thinking",
                   "A clue only helps when it points to the right thing.",
                   "الدليل يساعد فقط عندما يشير إلى الشيء الصحيح.",
                   "If you match a clue to the wrong object, you will reach the wrong answer.",
                   "إذا طابقت الدليل مع الشيء الخطأ، ستصل إلى الإجابة الخطأ.")
    q11 = concept_q("Why should you check the label before moving an object?",
                    "لماذا يجب أن تتحقق من اللافتة قبل نقل شيء ما؟",
                    ["The label tells you where it belongs", "Moving is fun", "Labels are colourful", "Objects are heavy"],
                    0, "evidence",
                   "Moving an object without knowing where it belongs can mix things up.",
                   "نقل شيء دون معرفة مكانه قد يخلط الأمور.",
                   "The label tells you where the object belongs, so you put it in the right place.",
                   "اللافتة تخبرك أين ينتمي الشيء، فتضعه في المكان الصحيح.")
    q12 = concept_q("A visitor says the blue painting belongs in the Sea Room because the sea is blue. Is that good evidence?",
                    "قال زائر إن اللوحة الزرقاء تنتمي إلى غرفة البحر لأن البحر أزرق. هل هذا دليل جيد؟",
                    ["No, the label is stronger evidence", "Yes, blue always means sea", "Yes, visitors are always right", "No, paintings have no rooms"],
                    0, "critical_thinking",
                   "A colour match is a guess. What does the label say?",
                   "مطابقة اللون تخمين. ماذا تقول اللافتة؟",
                   "Blue matching the sea is only a guess. The label is stronger evidence.",
                   "مطابقة الأزرق مع البحر مجرد تخمين. أما اللافتة فهي دليل أقوى.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["evidence", "critical_thinking"])

    s07 = puzzle_stage(r, 7, frac_pairs([(1, 5), (2, 4), (3, 6)]),
                       ["artifact_matching", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 5 display cases in the museum are open?",
                                 "كم صندوق عرض من صناديق العرض الـ 5 في المتحف مفتوحة؟",
                                 ["2", "1", "3", "4"], 1),
                       instruction_override=(
                           "In the museum there are 5 display cases, and 1 of them is open. "
                           "There are 4 windows, and 2 of them are open. "
                           "There are 6 tickets on the desk, and 3 of them are red. "
                           "Match the fractions, then answer the question.",
                           "في المتحف هناك 5 صناديق عرض، و1 منها مفتوح. "
                           "وهناك 4 نوافذ، و2 منها مفتوحة. "
                           "وهناك 6 تذاكر على المكتب، و3 منها حمراء. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 4, EVEN12, 6,
                    "Catch the even numbers! The word VASE has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة VASE فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "artifact_matching"])

    s09 = quiz_stage(r, 9, [reuse_q(q3, 1), reuse_q(q6, 2), reuse_q(q10, 3), reuse_q(q7, 1)],
                     ["evidence", "observation", "critical_thinking"])

    s10 = quiz_stage(r, 10, [reuse_q(q1, 3), reuse_q(q12, 1), reuse_q(q4, 2), reuse_q(q5, 3)],
                     ["artifact_matching", "evidence", "critical_thinking"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    q1 = concept_q("Footprints on the path go: left, right, left, right. What comes next?",
                   "آثار الأقدام على الطريق تسير: يسار، يمين، يسار، يمين. ماذا يأتي بعد ذلك؟",
                   ["Left", "Right", "Up", "Down"],
                   0, "pattern_recognition",
                   "The pattern repeats: left, right, left, right...",
                   "النمط يتكرر: يسار، يمين، يسار، يمين...",
                   "After right comes left again — the pattern repeats.",
                   "بعد اليمين يأتي اليسار مرة أخرى — النمط يتكرر.")
    q2 = concept_q("Coloured stones are in a row: red, blue, red, blue. What is the next stone?",
                   "أحجار ملونة في صف: أحمر، أزرق، أحمر، أزرق. ما الحجر التالي؟",
                   ["Red", "Blue", "Green", "Yellow"],
                   0, "pattern_recognition",
                   "Red and blue take turns.",
                   "الأحمر والأزرق يتناوبان.",
                   "After blue comes red again — red and blue take turns.",
                   "بعد الأزرق يأتي الأحمر مرة أخرى — الأحمر والأزرق يتناوبان.")
    q3 = concept_q("Bells ring: ding, dong, ding, dong. What rings next?",
                   "الأجراس ترن: دينغ، دونغ، دينغ، دونغ. ماذا يرن بعد ذلك؟",
                   ["Ding", "Dong", "Bang", "Ring"],
                   0, "pattern_recognition",
                   "Ding and dong take turns.",
                   "دينغ ودونغ يتناوبان.",
                   "After dong comes ding again — the bells take turns.",
                   "بعد دونغ يأتي دينغ مرة أخرى — الأجراس تتناوب.")
    q4 = concept_q("The clue flags are: star, moon, star, moon. What comes next?",
                   "أعلام الأدلة هي: نجمة، قمر، نجمة، قمر. ماذا يأتي بعد ذلك؟",
                   ["Star", "Moon", "Sun", "Cloud"],
                   0, "pattern_recognition",
                   "Star and moon take turns.",
                   "النجمة والقمر يتناوبان.",
                   "After moon comes star again — the flags repeat.",
                   "بعد القمر تأتي النجمة مرة أخرى — الأعلام تتكرر.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["pattern_recognition"])

    s02 = puzzle_stage(r, 2, frac_pairs([(3, 4), (1, 2), (2, 3), (1, 6)]),
                       ["pattern_recognition", "fraction_recognition"],
                       instruction_override=(
                           "On Pattern Lane there are 4 flags, and 3 of them are red. "
                           "There are 2 lanterns, and 1 of them is blue. "
                           "There are 3 stones, and 2 of them are round. "
                           "There are 6 bells, and 1 of them is gold. "
                           "Match each fraction to the pie that shows it.",
                           "في زقاق الأنماط هناك 4 أعلام، و3 منها حمراء. "
                           "وهناك فانوسان، و1 منهما أزرق. "
                           "وهناك 3 أحجار، و2 منها مستديرة. "
                           "وهناك 6 أجراس، و1 منها ذهبي. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("Numbers on the doors are: 2, 4, 6, 8. What is the next number?",
                   "الأعداد على الأبواب هي: 2، 4، 6، 8. ما العدد التالي؟",
                   ["10", "9", "12", "7"],
                   0, "pattern_recognition",
                   "Each number is 2 more than the one before it.",
                   "كل عدد أكبر بمقدار 2 من الذي قبله.",
                   "2, 4, 6, 8 — each step adds 2, so the next number is 10.",
                   "2، 4، 6، 8 — كل خطوة تضيف 2، إذن العدد التالي هو 10.")
    q6 = concept_q("Shapes in a row: circle, square, circle, square, circle. What comes next?",
                   "أشكال في صف: دائرة، مربع، دائرة، مربع، دائرة. ماذا يأتي بعد ذلك؟",
                   ["Square", "Circle", "Triangle", "Star"],
                   0, "pattern_recognition",
                   "Circle and square take turns.",
                   "الدائرة والمربع يتناوبان.",
                   "After circle comes square again — the shapes take turns.",
                   "بعد الدائرة يأتي المربع مرة أخرى — الأشكال تتناوب.")
    q7 = concept_q("The path stones are: big, small, big, small. What comes next?",
                   "أحجار الطريق هي: كبير، صغير، كبير، صغير. ماذا يأتي بعد ذلك؟",
                   ["Big", "Small", "Huge", "Tiny"],
                   0, "pattern_recognition",
                   "Big and small take turns.",
                   "الكبير والصغير يتناوبان.",
                   "After small comes big again — big and small take turns.",
                   "بعد الصغير يأتي الكبير مرة أخرى — الكبير والصغير يتناوبان.")
    q8 = concept_q("Lanterns flash: red, red, blue, red, red, blue. What flashes next?",
                   "الفوانيس تومض: أحمر، أحمر، أزرق، أحمر، أحمر، أزرق. ماذا يومض بعد ذلك؟",
                   ["Red", "Blue", "Green", "Yellow"],
                   0, "pattern_recognition",
                   "The group red, red, blue repeats.",
                   "المجموعة أحمر، أحمر، أزرق تتكرر.",
                   "After blue the group starts again with red.",
                   "بعد الأزرق تبدأ المجموعة مرة أخرى بالأحمر.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["pattern_recognition"])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5,
                    "Catch the even numbers! The word LANE has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة LANE فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "pattern_recognition"])

    s05 = quiz_stage(r, 5, [reuse_q(q2, 1), reuse_q(q5, 2), reuse_q(q1, 3), reuse_q(q8, 1)],
                     ["pattern_recognition"])

    q9 = concept_q("Why do patterns help a detective?",
                   "لماذا تساعد الأنماط المحقق؟",
                   ["A pattern shows what should happen next", "Patterns are pretty", "Patterns are loud", "Patterns hide clues"],
                   0, "inference",
                   "A pattern lets you guess what comes next — and check it.",
                   "النمط يتيح لك تخمين ما يأتي بعد ذلك — والتحقق منه.",
                   "When you know the pattern, you can tell what should happen next.",
                   "عندما تعرف النمط، يمكنك معرفة ما يجب أن يحدث بعد ذلك.")
    q10 = concept_q("The stones are red, blue, red, blue, GREEN. Why is the green stone important?",
                    "الأحجار هي: أحمر، أزرق، أحمر، أزرق، أخضر. لماذا الحجر الأخضر مهم؟",
                    ["It breaks the pattern, so it is a clue", "Green is the best colour", "Green stones are heavy", "Green means go"],
                    0, "inference",
                   "The pattern was red, blue, red, blue. What is different?",
                   "كان النمط أحمر، أزرق، أحمر، أزرق. ما المختلف؟",
                   "The green stone breaks the pattern — something different is a clue worth checking.",
                   "الحجر الأخضر يكسر النمط — والشيء المختلف دليل يستحق التحقق.")
    q11 = concept_q("Why should you check a pattern more than once before trusting it?",
                    "لماذا يجب أن تتحقق من النمط أكثر من مرة قبل الوثوق به؟",
                    ["One example is not enough to be sure", "Patterns never repeat", "Checking is boring", "Patterns change colour"],
                    0, "critical_thinking",
                   "One repeat could be a coincidence.",
                   "تكرار واحد قد يكون صدفة.",
                   "Seeing a pattern repeat several times makes you sure it is real.",
                   "رؤية النمط يتكرر عدة مرات تجعلك متأكداً أنه حقيقي.")
    q12 = concept_q("A pattern is 2, 4, 6, 8. Why is 10 the best next number?",
                    "النمط هو 2، 4، 6، 8. لماذا العدد 10 هو أفضل عدد تالٍ؟",
                    ["Each number is 2 more than the last", "10 is a big number", "10 is round", "10 comes after 9"],
                    0, "pattern_recognition",
                   "Look at the step between the numbers.",
                   "انظر إلى الخطوة بين الأعداد.",
                   "Each number is 2 more than the last, so 8 + 2 = 10.",
                   "كل عدد أكبر بمقدار 2 من الذي قبله، إذن 8 + 2 = 10.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["inference", "critical_thinking", "pattern_recognition"])

    s07 = puzzle_stage(r, 7, frac_pairs([(4, 6), (1, 3), (5, 6)]),
                       ["pattern_recognition", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 lanterns on the lane are lit?",
                                 "كم فانوساً من الفوانيس الـ 6 في الزقاق مضاءة؟",
                                 ["4", "5", "3", "6"], 1),
                       instruction_override=(
                           "On Pattern Lane there are 6 stones, and 4 of them are red. "
                           "There are 3 doors, and 1 of them is open. "
                           "There are 6 lanterns, and 5 of them are lit. "
                           "Match the fractions, then answer the question.",
                           "في زقاق الأنماط هناك 6 أحجار، و4 منها حمراء. "
                           "وهناك 3 أبواب، و1 منها مفتوح. "
                           "وهناك 6 فوانيس، و5 منها مضاءة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, MULT5_12, 6,
                    "Catch the multiples of 5! The word STONE has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة STONE فيها 5 حروف.",
                    ["number_sense", "pattern_recognition"])

    s09 = quiz_stage(r, 9, [reuse_q(q1, 2), reuse_q(q6, 1), reuse_q(q10, 2), reuse_q(q5, 3)],
                     ["pattern_recognition", "inference"])

    s10 = quiz_stage(r, 10, [reuse_q(q2, 3), reuse_q(q8, 2), reuse_q(q11, 1), reuse_q(q12, 3)],
                     ["pattern_recognition", "inference", "critical_thinking"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    q1 = concept_q("Lina looked at the room for one minute. The teapot was blue. What colour was the teapot?",
                   "نظرت لينا إلى الغرفة لمدة دقيقة واحدة. كان إبريق الشاي أزرق. ما لون إبريق الشاي؟",
                   ["Blue", "Red", "Green", "Yellow"],
                   0, "memory",
                   "Remember what you saw in the room.",
                   "تذكّر ما رأيته في الغرفة.",
                   "The teapot was blue.",
                   "كان إبريق الشاي أزرق.")
    q2 = concept_q("There were 3 cups on the table. How many cups were there?",
                   "كان هناك 3 أكواب على الطاولة. كم عدد الأكواب؟",
                   ["3", "2", "4", "5"],
                   0, "memory",
                   "Count the cups in your memory.",
                   "عُدّ الأكواب في ذاكرتك.",
                   "There were 3 cups on the table.",
                   "كان هناك 3 أكواب على الطاولة.")
    q3 = concept_q("The cat was sleeping under the table. Where was the cat?",
                   "كانت القطة نائمة تحت الطاولة. أين كانت القطة؟",
                   ["Under the table", "On the roof", "In the garden", "Behind the door"],
                   0, "memory",
                   "Where did you see the cat?",
                   "أين رأيت القطة؟",
                   "The cat was sleeping under the table.",
                   "كانت القطة نائمة تحت الطاولة.")
    q4 = concept_q("The book was on the chair. Where was the book?",
                   "كان الكتاب على الكرسي. أين كان الكتاب؟",
                   ["On the chair", "On the table", "Under the bed", "In the box"],
                   0, "memory",
                   "Remember where each thing was.",
                   "تذكّر أين كان كل شيء.",
                   "The book was on the chair.",
                   "كان الكتاب على الكرسي.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["memory"])

    s02 = puzzle_stage(r, 2, frac_pairs([(2, 4), (1, 3), (3, 4), (1, 2)]),
                       ["memory", "fraction_recognition"],
                       instruction_override=(
                           "In the memory room there are 4 chairs, and 2 of them are red. "
                           "There are 3 lamps, and 1 of them is on. "
                           "There are 4 windows, and 3 of them are open. "
                           "There are 2 doors, and 1 of them is locked. "
                           "Match each fraction to the pie that shows it.",
                           "في غرفة الذاكرة هناك 4 كراسٍ، و2 منها حمراء. "
                           "وهناك 3 مصابيح، و1 منها مضاء. "
                           "وهناك 4 نوافذ، و3 منها مفتوحة. "
                           "وهناك بابان، و1 منهما مقفل. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("The picture on the wall showed a boat. What did the picture show?",
                   "الصورة على الحائط كانت تُظهر قارباً. ماذا كانت تُظهر الصورة؟",
                   ["A boat", "A mountain", "A cat", "A car"],
                   0, "memory",
                   "Picture the wall in your mind.",
                   "تخيّل الحائط في ذهنك.",
                   "The picture showed a boat.",
                   "كانت الصورة تُظهر قارباً.")
    q6 = concept_q("The clock showed 3 o'clock. What time did the clock show?",
                   "كانت الساعة تُشير إلى الثالثة. ما الوقت الذي أظهرته الساعة؟",
                   ["3 o'clock", "5 o'clock", "12 o'clock", "7 o'clock"],
                   0, "memory",
                   "Remember the time on the clock.",
                   "تذكّر الوقت على الساعة.",
                   "The clock showed 3 o'clock.",
                   "كانت الساعة تُشير إلى الثالثة.")
    q7 = concept_q("There were 2 red cushions and 1 blue cushion. How many cushions were there in total?",
                   "كان هناك وسادتان حمراوان ووسادة زرقاء واحدة. كم عدد الوسائد في المجموع؟",
                   ["3", "2", "4", "5"],
                   0, "memory",
                   "Add the red cushions and the blue cushion.",
                   "اجمع الوسائد الحمراء والوسادة الزرقاء.",
                   "2 red cushions + 1 blue cushion = 3 cushions in total.",
                   "وسادتان حمراوان + وسادة زرقاء واحدة = 3 وسائد في المجموع.")
    q8 = concept_q("The key was hidden under the red book. Where was the key?",
                   "كان المفتاح مخبأً تحت الكتاب الأحمر. أين كان المفتاح؟",
                   ["Under the red book", "Under the blue book", "In the drawer", "On the shelf"],
                   0, "memory",
                   "Which book was the key under?",
                   "تحت أي كتاب كان المفتاح؟",
                   "The key was hidden under the red book.",
                   "كان المفتاح مخبأً تحت الكتاب الأحمر.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["memory"])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5,
                    "Catch the even numbers! The word ROOM has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة ROOM فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "memory"])

    s05 = quiz_stage(r, 5, [reuse_q(q1, 1), reuse_q(q6, 2), reuse_q(q3, 3), reuse_q(q8, 1)],
                     ["memory"])

    q9 = concept_q("Why does a detective try to remember a scene exactly?",
                   "لماذا يحاول المحقق أن يتذكر المشهد بدقة؟",
                   ["Small details can be important clues", "Memory is fun", "Rooms are big", "Details are heavy"],
                   0, "critical_thinking",
                   "A tiny detail can change the whole answer.",
                   "تفصيل صغير يمكن أن يغير الإجابة كلها.",
                   "Small details — a colour, a place, a number — can be the clue that solves the mystery.",
                   "التفاصيل الصغيرة — لون أو مكان أو عدد — يمكن أن تكون الدليل الذي يحل اللغز.")
    q10 = concept_q("Why is it good to write down what you saw?",
                    "لماذا من الجيد أن تكتب ما رأيته؟",
                    ["Writing helps you remember and check later", "Writing makes the room bigger", "Writing is fast", "Paper is colourful"],
                    0, "critical_thinking",
                   "Memory can fade. Writing stays.",
                   "الذاكرة قد تتلاشى. أما الكتابة فتبقى.",
                   "Notes help you remember exactly what you saw and check it later.",
                   "الملاحظات تساعدك على تذكر ما رأيته بالضبط والتحقق منه لاحقاً.")
    q11 = concept_q("Lina remembers the teapot was blue, but her friend says it was red. What should Lina do?",
                    "تتذكر لينا أن إبريق الشاي كان أزرق، لكن صديقتها تقول إنه كان أحمر. ماذا يجب أن تفعل لينا؟",
                    ["Check the teapot again", "Argue loudly", "Forget about it", "Ask the teapot"],
                    0, "evidence",
                   "When memories disagree, check the real thing.",
                   "عندما تختلف الذكريات، تحقق من الشيء الحقيقي.",
                   "Checking the teapot again gives real evidence instead of an argument.",
                   "التحقق من إبريق الشاي مرة أخرى يعطي دليلاً حقيقياً بدلاً من الجدال.")
    q12 = concept_q("Why should you look at the whole room before looking at one thing?",
                    "لماذا يجب أن تنظر إلى الغرفة كلها قبل النظر إلى شيء واحد؟",
                    ["You might miss a clue somewhere else", "Rooms are big", "Looking is slow", "Things move fast"],
                    0, "observation",
                   "A clue can be anywhere in the room.",
                   "قد يكون الدليل في أي مكان في الغرفة.",
                   "Looking at the whole room first means you do not miss a clue somewhere else.",
                   "النظر إلى الغرفة كلها أولاً يعني أنك لن تفوت دليلاً في مكان آخر.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["critical_thinking", "evidence", "observation"])

    s07 = puzzle_stage(r, 7, frac_pairs([(5, 6), (2, 6), (1, 5)]),
                       ["memory", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 books are on the shelf?",
                                 "كم كتاباً من الكتب الـ 6 موجود على الرف؟",
                                 ["4", "5", "3", "6"], 1),
                       instruction_override=(
                           "In the memory room there are 6 books, and 5 of them are on the shelf. "
                           "There are 6 cups, and 2 of them are blue. "
                           "There are 5 pictures, and 1 of them shows a boat. "
                           "Match the fractions, then answer the question.",
                           "في غرفة الذاكرة هناك 6 كتب، و5 منها على الرف. "
                           "وهناك 6 أكواب، و2 منها زرقاء. "
                           "وهناك 5 صور، و1 منها تُظهر قارباً. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 6, MULT3_12, 6,
                    "Catch the multiples of 3! The word MEMORY has 6 letters.",
                    "اجمع مضاعفات العدد 3! كلمة MEMORY فيها 6 حروف.",
                    ["number_sense", "memory"])

    s09 = quiz_stage(r, 9, [reuse_q(q2, 2), reuse_q(q5, 1), reuse_q(q10, 3), reuse_q(q7, 2)],
                     ["memory", "critical_thinking"])

    s10 = quiz_stage(r, 10, [reuse_q(q1, 3), reuse_q(q8, 2), reuse_q(q11, 1), reuse_q(q4, 2)],
                     ["memory", "evidence"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    # Codes verified in Python below (A=1, reverse, Caesar +1).
    assert a1z26_decode([3]) == "C"
    assert a1z26_decode([1]) == "A"
    assert a1z26_decode([3, 1, 20]) == "CAT"
    assert a1z26_decode([4, 15, 7]) == "DOG"
    assert a1z26_decode([2, 5, 5]) == "BEE"
    assert a1z26_decode([19, 21, 14]) == "SUN"
    assert reverse_word("DOG") == "GOD"
    assert reverse_word("MAP") == "PAM"
    assert reverse_word("KEY") == "YEK"
    assert caesar1("CAT") == "DBU"
    assert caesar1("C") == "D"
    q1 = concept_q("In the code A=1, B=2, C=3, what number is C?",
                   "في الشيفرة A=1 و B=2 و C=3، ما عدد الحرف C؟",
                   ["3", "1", "2", "4"],
                   0, "code_breaking",
                   "Count the letters: A is 1, B is 2, C is...",
                   "عُدّ الحروف: A هو 1، و B هو 2، و C هو...",
                   "A=1, B=2, C=3, so C is 3.",
                   "A=1 و B=2 و C=3، إذن C هو 3.")
    q2 = concept_q("In the code A=1, B=2, C=3, what letter is 1?",
                   "في الشيفرة A=1 و B=2 و C=3، ما الحرف الذي عدده 1؟",
                   ["A", "B", "C", "D"],
                   0, "code_breaking",
                   "Which letter has the number 1?",
                   "أي حرف عدده 1؟",
                   "A is 1 in this code.",
                   "الحرف A هو 1 في هذه الشيفرة.")
    q3 = concept_q("The word 'CAT' written backwards is 'TAC'. What is 'DOG' written backwards?",
                   "كلمة «CAT» مكتوبة بالعكس هي «TAC». ما كلمة «DOG» مكتوبة بالعكس؟",
                   ["GOD", "DGO", "OGD", "DOG"],
                   0, "code_breaking",
                   "Write the letters in the opposite order.",
                   "اكتب الحروف بالترتيب المعاكس.",
                   "DOG backwards is G-O-D.",
                   "كلمة DOG بالعكس هي G-O-D.")
    q4 = concept_q("Each letter moves one step forward: A becomes B, B becomes C. What does C become?",
                   "كل حرف يتحرك خطوة واحدة للأمام: A يصبح B، و B يصبح C. ماذا يصبح C؟",
                   ["D", "B", "E", "A"],
                   0, "code_breaking",
                   "C is one step after B.",
                   "الحرف C يأتي بعد B بخطوة واحدة.",
                   "A becomes B, B becomes C, C becomes D.",
                   "A يصبح B، و B يصبح C، و C يصبح D.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["code_breaking"])

    s02 = puzzle_stage(r, 2, frac_pairs([(2, 3), (1, 2), (1, 4), (3, 6)]),
                       ["code_breaking", "fraction_recognition"],
                       instruction_override=(
                           "In the code cottage there are 3 code books, and 2 of them are open. "
                           "There are 2 keys, and 1 of them fits the lock. "
                           "The word CODE has 4 letters, and 1 of them is a vowel. "
                           "There are 6 code cards, and 3 of them are red. "
                           "Match each fraction to the pie that shows it.",
                           "في كوخ الشيفرات هناك 3 كتب شيفرة، و2 منها مفتوحة. "
                           "وهناك مفتاحان، و1 منهما يناسب القفل. "
                           "كلمة CODE فيها 4 حروف، و1 منها حرف علّة. "
                           "وهناك 6 بطاقات شيفرة، و3 منها حمراء. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("Code: 3-1-20 spells CAT (C=3, A=1, T=20). What does 4-15-7 spell?",
                   "الشيفرة: 3-1-20 تُشكّل CAT (حيث C=3 و A=1 و T=20). ماذا تُشكّل 4-15-7؟",
                   ["DOG", "CAT", "GOD", "PIG"],
                   0, "code_breaking",
                   "4 is D, 15 is O, 7 is G.",
                   "العدد 4 هو D، و 15 هو O، و 7 هو G.",
                   "4=D, 15=O, 7=G, so 4-15-7 spells DOG.",
                   "4=D و 15=O و 7=G، إذن 4-15-7 تُشكّل DOG.")
    q6 = concept_q("The secret word 'KEY' backwards is 'YEK'. What is 'MAP' backwards?",
                   "الكلمة السرية «KEY» بالعكس هي «YEK». ما كلمة «MAP» بالعكس؟",
                   ["PAM", "AMP", "MPA", "MAP"],
                   0, "code_breaking",
                   "Write the letters in the opposite order.",
                   "اكتب الحروف بالترتيب المعاكس.",
                   "MAP backwards is P-A-M.",
                   "كلمة MAP بالعكس هي P-A-M.")
    q7 = concept_q("A becomes B, B becomes C. What does the word 'CAT' become?",
                   "الحرف A يصبح B، و B يصبح C. ماذا تصبح كلمة «CAT»؟",
                   ["DBU", "CAT", "DBT", "CBU"],
                   0, "code_breaking",
                   "Move each letter one step forward: C, A, T.",
                   "حرّك كل حرف خطوة واحدة للأمام: C و A و T.",
                   "C becomes D, A becomes B, T becomes U, so CAT becomes DBU.",
                   "C يصبح D، و A يصبح B، و T يصبح U، إذن CAT تصبح DBU.")
    q8 = concept_q("Code: 2-5-5 spells BEE. What does 19-21-14 spell?",
                   "الشيفرة: 2-5-5 تُشكّل BEE. ماذا تُشكّل 19-21-14؟",
                   ["SUN", "BEE", "RUN", "FUN"],
                   0, "code_breaking",
                   "19 is S, 21 is U, 14 is N.",
                   "العدد 19 هو S، و 21 هو U، و 14 هو N.",
                   "19=S, 21=U, 14=N, so 19-21-14 spells SUN.",
                   "19=S و 21=U و 14=N، إذن 19-21-14 تُشكّل SUN.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["code_breaking"])

    s04 = run_stage(r, 4, "multiple_of_3", 6, MULT3_10, 5,
                    "Catch the multiples of 3! The word LETTER has 6 letters.",
                    "اجمع مضاعفات العدد 3! كلمة LETTER فيها 6 حروف.",
                    ["number_sense", "code_breaking"])

    s05 = quiz_stage(r, 5, [reuse_q(q3, 1), reuse_q(q5, 2), reuse_q(q1, 3), reuse_q(q8, 1)],
                     ["code_breaking"])

    q9 = concept_q("Why must a code have a clear rule?",
                   "لماذا يجب أن تكون للشيفرة قاعدة واضحة؟",
                   ["So anyone with the rule can read it", "So it looks hard", "So it is secret forever", "So letters get tired"],
                   0, "critical_thinking",
                   "A code is a message — someone must be able to read it.",
                   "الشيفرة رسالة — يجب أن يستطيع شخص ما قراءتها.",
                   "With a clear rule, anyone who knows the rule can read the message.",
                   "بقاعدة واضحة، يستطيع أي شخص يعرف القاعدة قراءة الرسالة.")
    q10 = concept_q("Why do we check a decoded word by coding it back?",
                    "لماذا نتحقق من الكلمة المفكوكة بتشفيرها مرة أخرى؟",
                    ["To make sure the answer is right", "To make it longer", "To hide it again", "To change the word"],
                    0, "critical_thinking",
                   "Coding it back tests your answer.",
                   "تشفيرها مرة أخرى يختبر إجابتك.",
                   "If coding the word back gives the same numbers, your decoding was right.",
                   "إذا أعاد تشفير الكلمة نفس الأعداد، فإن فكّك للشيفرة كان صحيحاً.")
    q11 = concept_q("Lina decodes 3-1-20 as CAT. Why is it a good idea to check C=3, A=1, T=20 one by one?",
                    "فكّت لينا الشيفرة 3-1-20 إلى CAT. لماذا من الجيد التحقق من C=3 و A=1 و T=20 واحداً تلو الآخر؟",
                    ["Checking each letter catches mistakes", "Letters like being checked", "Checking makes words longer", "Numbers are fun"],
                    0, "critical_thinking",
                   "One wrong letter changes the whole word.",
                   "حرف واحد خاطئ يغير الكلمة كلها.",
                   "Checking each letter one by one catches a mistake before it changes the word.",
                   "التحقق من كل حرف على حدة يكشف الخطأ قبل أن يغير الكلمة.")
    q12 = concept_q("A code says A=1. Why can the same code not also say A=2?",
                    "شيفرة تقول إن A=1. لماذا لا يمكن لنفس الشيفرة أن تقول أيضاً إن A=2؟",
                    ["One letter must mean one number, or the code is unclear", "Numbers are confusing", "A is a special letter", "Codes do not like the number 2"],
                    0, "critical_thinking",
                   "If A means two different numbers, which one do you use?",
                   "إذا كان A يعني عددين مختلفين، فأيهما تستخدم؟",
                   "Each letter must mean exactly one number, or the code cannot be read.",
                   "يجب أن يعني كل حرف عدداً واحداً بالضبط، وإلا لا يمكن قراءة الشيفرة.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["critical_thinking", "code_breaking"])

    s07 = puzzle_stage(r, 7, frac_pairs([(2, 6), (1, 3), (4, 6)]),
                       ["code_breaking", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 letters in the word PUZZLE are the letter Z?",
                                 "كم حرفاً من الحروف الـ 6 في كلمة PUZZLE هو الحرف Z؟",
                                 ["2", "1", "3", "4"], 0),
                       instruction_override=(
                           "The word PUZZLE has 6 letters, and 2 of them are the letter Z. "
                           "There are 3 code books, and 1 of them is open. "
                           "There are 6 code cards, and 4 of them are red. "
                           "Match the fractions, then answer the question.",
                           "كلمة PUZZLE فيها 6 حروف، و2 منها هو الحرف Z. "
                           "وهناك 3 كتب شيفرة، و1 منها مفتوح. "
                           "وهناك 6 بطاقات شيفرة، و4 منها حمراء. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 6, EVEN12, 6,
                    "Catch the even numbers! The word SECRET has 6 letters, and 6 is even.",
                    "اجمع الأعداد الزوجية! كلمة SECRET فيها 6 حروف، والعدد 6 زوجي.",
                    ["number_sense", "code_breaking"])

    s09 = quiz_stage(r, 9, [reuse_q(q2, 2), reuse_q(q6, 1), reuse_q(q10, 3), reuse_q(q7, 2)],
                     ["code_breaking", "critical_thinking"])

    s10 = quiz_stage(r, 10, [reuse_q(q5, 3), reuse_q(q3, 2), reuse_q(q12, 1), reuse_q(q4, 2)],
                     ["code_breaking", "critical_thinking"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    # The gift-hiding scenario has exactly one solution (asserted).
    _places = ["the garden", "the kitchen", "the bedroom"]
    _people = ["Sara", "Tom", "Lily"]
    # Tom is in the kitchen (given in the question text); Sara is not in
    # the garden; that leaves Sara in the bedroom and Lily in the garden.
    _sols = _solve_assignment(_people, _places,
                              {("Sara", "the garden"), ("Tom", "the garden"),
                               ("Tom", "the bedroom")})
    assert len(_sols) == 1 and _sols[0] == {
        "Sara": "the bedroom", "Tom": "the kitchen", "Lily": "the garden"}, \
        "gift scenario must have exactly one solution: %s" % (_sols,)
    # The pet scenario has exactly one solution (asserted).
    _pets = ["a cat", "a dog", "a bird"]
    _pet_sols = _solve_assignment(["Sara", "Tom", "Lily"], _pets,
                                  {("Sara", "a dog"), ("Sara", "a bird"),
                                   ("Tom", "a bird")})
    assert len(_pet_sols) == 1 and _pet_sols[0] == {
        "Sara": "a cat", "Tom": "a dog", "Lily": "a bird"}, \
        "pet scenario must have exactly one solution: %s" % (_pet_sols,)
    q1 = concept_q("Sara, Tom and Lily hid gifts in the garden, the kitchen and the bedroom. Tom hid his in the kitchen. Sara did not hide hers in the garden. Where did Sara hide her gift?",
                   "خبأت سارة وتوم وليلي هدايا في الحديقة والمطبخ وغرفة النوم. خبأ توم هديته في المطبخ. ولم تخبئ سارة هديتها في الحديقة. أين خبأت سارة هديتها؟",
                   ["The bedroom", "The garden", "The kitchen", "The attic"],
                   0, "logic_reasoning",
                   "Tom is in the kitchen, and Sara is not in the garden.",
                   "توم في المطبخ، وسارة ليست في الحديقة.",
                   "The kitchen is taken by Tom and the garden is ruled out for Sara, so Sara's gift is in the bedroom.",
                   "المطبخ أخذه توم والحديقة مستبعدة لسارة، إذن هدية سارة في غرفة النوم.")
    q2 = concept_q("Three boxes: red, blue, green. The red box is not the biggest. The blue box is the smallest. Which box is the biggest?",
                   "ثلاثة صناديق: أحمر وأزرق وأخضر. الصندوق الأحمر ليس الأكبر. والصندوق الأزرق هو الأصغر. أي صندوق هو الأكبر؟",
                   ["The green box", "The red box", "The blue box", "All the same"],
                   0, "logic_reasoning",
                   "Blue is the smallest, and red is not the biggest.",
                   "الأزرق هو الأصغر، والأحمر ليس الأكبر.",
                   "Blue is smallest and red is not biggest, so green must be the biggest.",
                   "الأزرق هو الأصغر والأحمر ليس الأكبر، إذن الأخضر يجب أن يكون الأكبر.")
    q3 = concept_q("A key opens only one of 3 doors: red, blue, green. The key does not open the red door or the blue door. Which door does it open?",
                   "مفتاح يفتح باباً واحداً فقط من 3 أبواب: أحمر وأزرق وأخضر. المفتاح لا يفتح الباب الأحمر ولا الباب الأزرق. أي باب يفتحه؟",
                   ["The green door", "The red door", "The blue door", "No door"],
                   0, "logic_reasoning",
                   "Two doors are ruled out. How many are left?",
                   "بابان مستبعدان. كم باباً بقي؟",
                   "Red and blue are ruled out, so the key opens the green door.",
                   "الأحمر والأزرق مستبعدان، إذن المفتاح يفتح الباب الأخضر.")
    q4 = concept_q("Omar, Lina and Sami each like a different drink: juice, milk, water. Omar likes juice. Lina does not like water. What does Lina like?",
                   "يحب كل من عمر ولينا وسامي مشروباً مختلفاً: عصيراً وحليباً وماءً. عمر يحب العصير. ولينا لا تحب الماء. ماذا تحب لينا؟",
                   ["Milk", "Juice", "Water", "Tea"],
                   0, "logic_reasoning",
                   "Juice is taken by Omar, and water is ruled out for Lina.",
                   "العصير أخذه عمر، والماء مستبعد للينا.",
                   "Juice is Omar's and water is ruled out, so Lina likes milk.",
                   "العصير لعمر والماء مستبعد، إذن لينا تحب الحليب.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["logic_reasoning"])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (2, 3), (3, 6), (1, 2)]),
                       ["logic_reasoning", "fraction_recognition"],
                       instruction_override=(
                           "In the workshop there are 4 puzzle pieces, and 1 of them is a circle. "
                           "There are 3 keys, and 2 of them are silver. "
                           "There are 6 tools, and 3 of them are hammers. "
                           "There are 2 boxes, and 1 of them is open. "
                           "Match each fraction to the pie that shows it.",
                           "في الورشة هناك 4 قطع ألغاز، و1 منها دائرة. "
                           "وهناك 3 مفاتيح، و2 منها فضية. "
                           "وهناك 6 أدوات، و3 منها مطارق. "
                           "وهناك صندوقان، و1 منهما مفتوح. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("Three cats: black, white, orange. The black cat is not the oldest. The white cat is the youngest. Which cat is the oldest?",
                   "ثلاث قطط: سوداء وبيضاء وبرتقالية. القطة السوداء ليست الأكبر سناً. والقطة البيضاء هي الأصغر سناً. أي قطة هي الأكبر سناً؟",
                   ["The orange cat", "The black cat", "The white cat", "All the same"],
                   0, "logic_reasoning",
                   "White is the youngest, and black is not the oldest.",
                   "البيضاء هي الأصغر سناً، والسوداء ليست الأكبر سناً.",
                   "White is youngest and black is not oldest, so orange must be the oldest.",
                   "البيضاء هي الأصغر سناً والسوداء ليست الأكبر سناً، إذن البرتقالية يجب أن تكون الأكبر سناً.")
    q6 = concept_q("Sara, Tom and Lily hid gifts in the garden, the kitchen and the bedroom. Tom hid his in the kitchen. Sara hid hers in the bedroom. Where did Lily hide her gift?",
                   "خبأت سارة وتوم وليلي هدايا في الحديقة والمطبخ وغرفة النوم. خبأ توم هديته في المطبخ. وخبأت سارة هديتها في غرفة النوم. أين خبأت ليلي هديتها؟",
                   ["The garden", "The kitchen", "The bedroom", "The attic"],
                   0, "logic_reasoning",
                   "The kitchen and the bedroom are taken. What is left?",
                   "المطبخ وغرفة النوم مأخوذان. ماذا بقي؟",
                   "The kitchen and the bedroom are taken, so Lily's gift is in the garden.",
                   "المطبخ وغرفة النوم مأخوذان، إذن هدية ليلي في الحديقة.")
    q7 = concept_q("A puzzle has 3 pieces: circle, square, triangle. The circle goes first. The triangle does not go last. Which piece goes last?",
                   "لغز فيه 3 قطع: دائرة ومربع ومثلث. الدائرة تأتي أولاً. والمثلث لا يأتي أخيراً. أي قطعة تأتي أخيراً؟",
                   ["The square", "The circle", "The triangle", "The star"],
                   0, "logic_reasoning",
                   "Circle is first, and triangle is not last.",
                   "الدائرة أولاً، والمثلث ليس أخيراً.",
                   "Circle is first and triangle cannot be last, so triangle is second and square is last.",
                   "الدائرة أولاً والمثلث لا يمكن أن يكون أخيراً، إذن المثلث ثانٍ والمربع أخير.")
    q8 = concept_q("Sara, Tom and Lily each have a different pet: a cat, a dog, a bird. Sara has a cat. Tom does not have a bird. What pet does Tom have?",
                   "لكل من سارة وتوم وليلي حيوان أليف مختلف: قطة وكلب وطائر. سارة لديها قطة. وتوم ليس لديه طائر. ما الحيوان الأليف لدى توم؟",
                   ["A dog", "A cat", "A bird", "A fish"],
                   0, "logic_reasoning",
                   "Sara has the cat, and Tom does not have the bird.",
                   "سارة لديها القطة، وتوم ليس لديه الطائر.",
                   "The cat is Sara's and the bird is ruled out for Tom, so Tom has a dog.",
                   "القطة لسارة والطائر مستبعد لتوم، إذن توم لديه كلب.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["logic_reasoning"])

    s04 = run_stage(r, 4, "even", 6, EVEN10, 5,
                    "Catch the even numbers! The word PUZZLE has 6 letters, and 6 is even.",
                    "اجمع الأعداد الزوجية! كلمة PUZZLE فيها 6 حروف، والعدد 6 زوجي.",
                    ["number_sense", "logic_reasoning"])

    s05 = quiz_stage(r, 5, [reuse_q(q1, 1), reuse_q(q6, 2), reuse_q(q3, 3), reuse_q(q8, 1)],
                     ["logic_reasoning"])

    q9 = concept_q("Why is elimination a good way to solve a puzzle?",
                   "لماذا يُعد الاستبعاد طريقة جيدة لحل اللغز؟",
                   ["Each clue removes wrong answers until one is left", "Elimination is fast", "Elimination is loud", "Wrong answers are heavy"],
                   0, "critical_thinking",
                   "Each clue crosses out answers that cannot be right.",
                   "كل دليل يشطب الإجابات التي لا يمكن أن تكون صحيحة.",
                   "Elimination removes wrong answers one by one until only the right one is left.",
                   "الاستبعاد يزيل الإجابات الخاطئة واحدة تلو الأخرى حتى يبقى الصحيح فقط.")
    q10 = concept_q("Why should you use ALL the clues before answering?",
                    "لماذا يجب أن تستخدم كل الأدلة قبل الإجابة؟",
                    ["One clue alone can leave two answers", "Clues are heavy", "Using clues is slow", "Clues hide answers"],
                    0, "critical_thinking",
                   "One clue may not be enough to decide.",
                   "دليل واحد قد لا يكفي للحسم.",
                   "One clue alone can leave two possible answers. All the clues together point to one.",
                   "دليل واحد وحده قد يترك إجابتين محتملتين. أما كل الأدلة معاً فتشير إلى إجابة واحدة.")
    q11 = concept_q("Sara's gift is not in the garden and not in the kitchen. Why must it be in the bedroom?",
                    "هدية سارة ليست في الحديقة وليست في المطبخ. لماذا يجب أن تكون في غرفة النوم؟",
                    ["Those are the only three places", "Bedrooms are nice", "Gifts like bedrooms", "The garden is far"],
                    0, "logic_reasoning",
                   "There are only three places in total.",
                   "هناك ثلاثة أماكن فقط في المجموع.",
                   "The gifts are hidden in the garden, the kitchen or the bedroom. Two are ruled out, so it must be the bedroom.",
                   "الهدايا مخبأة في الحديقة أو المطبخ أو غرفة النوم. اثنان مستبعدان، إذن يجب أن تكون في غرفة النوم.")
    q12 = concept_q("Why is guessing a bad first step in a logic puzzle?",
                    "لماذا يُعد التخمين خطوة أولى سيئة في لغز منطقي؟",
                    ["A guess ignores the clues", "Guessing is fun", "Guesses are heavy", "Puzzles like guesses"],
                    0, "critical_thinking",
                   "A guess does not use the clues at all.",
                   "التخمين لا يستخدم الأدلة إطلاقاً.",
                   "A guess ignores the clues, so it is usually wrong. The clues lead to the answer.",
                   "التخمين يتجاهل الأدلة، لذا يكون خاطئاً غالباً. أما الأدلة فتقود إلى الإجابة.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["critical_thinking", "logic_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(4, 4), (2, 4), (1, 6)]),
                       ["logic_reasoning", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 4 wheels on the toy cart are round?",
                                 "كم عجلة من العجلات الـ 4 في العربة اللعبة مستديرة؟",
                                 ["3", "4", "2", "1"], 1),
                       instruction_override=(
                           "In the workshop there are 4 wheels on the toy cart, and all 4 of them are round. "
                           "There are 4 doors, and 2 of them are open. "
                           "There are 6 screws, and 1 of them is loose. "
                           "Match the fractions, then answer the question.",
                           "في الورشة هناك 4 عجلات في العربة اللعبة، وكل الـ 4 مستديرة. "
                           "وهناك 4 أبواب، و2 منها مفتوحة. "
                           "وهناك 6 براغٍ، و1 منها مرتخٍ. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, MULT5_12, 6,
                    "Catch the multiples of 5! The word SOLVE has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة SOLVE فيها 5 حروف.",
                    ["number_sense", "logic_reasoning"])

    s09 = quiz_stage(r, 9, [reuse_q(q2, 2), reuse_q(q7, 1), reuse_q(q10, 3), reuse_q(q5, 2)],
                     ["logic_reasoning", "critical_thinking"])

    s10 = quiz_stage(r, 10, [reuse_q(q1, 3), reuse_q(q8, 2), reuse_q(q11, 1), reuse_q(q4, 2)],
                     ["logic_reasoning", "critical_thinking"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    q1 = concept_q("At night, the Moon is in the sky and the Sun is not. What do you see at night?",
                   "في الليل، القمر في السماء والشمس ليست كذلك. ماذا ترى في الليل؟",
                   ["Stars and the Moon", "The Sun", "A rainbow", "Clouds only"],
                   0, "sky_clues",
                   "What shines in the dark night sky?",
                   "ما الذي يلمع في سماء الليل المظلمة؟",
                   "At night you see the stars and the Moon. The Sun is gone until morning.",
                   "في الليل ترى النجوم والقمر. أما الشمس فتغيب حتى الصباح.")
    q2 = concept_q("A shadow is long in the morning and short at noon. When is the shadow longest?",
                   "الظل طويل في الصباح وقصير عند الظهر. متى يكون الظل أطول؟",
                   ["In the morning", "At noon", "At 1 o'clock", "At 2 o'clock"],
                   0, "sky_clues",
                   "Shadows are long when the Sun is low.",
                   "الظلال تكون طويلة عندما تكون الشمس منخفضة.",
                   "In the morning the Sun is low, so shadows are long. At noon the Sun is high, so shadows are short.",
                   "في الصباح تكون الشمس منخفضة، لذا تكون الظلال طويلة. أما عند الظهر فالشمس عالية، لذا تكون الظلال قصيرة.")
    q3 = concept_q("The stars come out when the sky is dark. When do we see the most stars?",
                   "تظهر النجوم عندما تكون السماء مظلمة. متى نرى أكبر عدد من النجوم؟",
                   ["On a clear dark night", "On a cloudy day", "At noon", "In the morning"],
                   0, "sky_clues",
                   "Stars need a dark, clear sky.",
                   "النجوم تحتاج سماء مظلمة صافية.",
                   "On a clear dark night there is no sunlight or cloud to hide the stars.",
                   "في ليلة صافية مظلمة لا يوجد ضوء شمس أو سحاب يخفي النجوم.")
    q4 = concept_q("The telescope points at the Moon. What does the telescope help you do?",
                   "التلسكوب يشير إلى القمر. ما الذي يساعدك التلسكوب على فعله؟",
                   ["See far things up close", "Make things smaller", "Paint the sky", "Count clouds"],
                   0, "sky_clues",
                   "A telescope makes far things look near.",
                   "التلسكوب يجعل الأشياء البعيدة تبدو قريبة.",
                   "A telescope helps you see far things, like the Moon, up close.",
                   "التلسكوب يساعدك على رؤية الأشياء البعيدة، مثل القمر، عن قرب.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["sky_clues"])

    s02 = puzzle_stage(r, 2, frac_pairs([(3, 4), (1, 3), (2, 6), (1, 2)]),
                       ["sky_clues", "fraction_recognition"],
                       instruction_override=(
                           "At the observatory there are 4 stars in the picture, and 3 of them are bright. "
                           "There are 3 planets, and 1 of them is red. "
                           "There are 6 stars, and 2 of them are blue. "
                           "There are 2 telescopes, and 1 of them is big. "
                           "Match each fraction to the pie that shows it.",
                           "في المرصد هناك 4 نجوم في الصورة، و3 منها ساطعة. "
                           "وهناك 3 كواكب، و1 منها أحمر. "
                           "وهناك 6 نجوم، و2 منها زرقاء. "
                           "وهناك تلسكوبان، و1 منهما كبير. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("The Moon looks round tonight. In a week it will look like a half circle. What changes?",
                   "يبدو القمر مستديراً الليلة. وبعد أسبوع سيبدو مثل نصف دائرة. ما الذي يتغير؟",
                   ["The shape of the Moon we see", "The colour of the stars", "The size of the Earth", "The time of day"],
                   0, "sky_clues",
                   "The Moon itself does not change shape — what we see changes.",
                   "القمر نفسه لا يتغير شكله — ما نراه هو الذي يتغير.",
                   "The shape of the Moon we see changes during the month, from round to half to a thin crescent.",
                   "شكل القمر الذي نراه يتغير خلال الشهر، من مستدير إلى نصف إلى هلال رفيع.")
    q6 = concept_q("A sundial uses a shadow to tell the time. What makes the shadow?",
                   "الساعة الشمسية تستخدم الظل لمعرفة الوقت. ما الذي يصنع الظل؟",
                   ["The Sun", "The Moon", "The stars", "The wind"],
                   0, "sky_clues",
                   "A sundial needs sunlight.",
                   "الساعة الشمسية تحتاج ضوء الشمس.",
                   "The Sun makes the shadow that moves around the sundial as the day goes by.",
                   "الشمس تصنع الظل الذي يتحرك حول الساعة الشمسية مع مرور اليوم.")
    q7 = concept_q("It is 3 o'clock and the shadow points east. Later the shadow moves. What makes it move?",
                   "الساعة الثالثة والظل يشير إلى الشرق. وبعد ذلك يتحرك الظل. ما الذي يجعله يتحرك؟",
                   ["The Sun moves across the sky", "The clock moves", "The ground moves", "The shadow walks"],
                   0, "sky_clues",
                   "Shadows move when the light moves.",
                   "الظلال تتحرك عندما يتحرك الضوء.",
                   "The Sun moves across the sky during the day, so shadows move too.",
                   "الشمس تتحرك عبر السماء خلال اليوم، لذا تتحرك الظلال أيضاً.")
    q8 = concept_q("Which of these is a good time clue?",
                   "أي مما يلي دليل جيد على الوقت؟",
                   ["A shadow pointing the same way every morning", "A cloud that looks like a cat", "A star that is bright", "A telescope that is big"],
                   0, "evidence",
                   "A good time clue is the same at the same time every day.",
                   "دليل الوقت الجيد يكون نفسه في نفس الوقت كل يوم.",
                   "A shadow that points the same way every morning tells you it is morning.",
                   "الظل الذي يشير إلى نفس الاتجاه كل صباح يخبرك أنه الصباح.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["sky_clues", "evidence"])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5,
                    "Catch the even numbers! The word MOON has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة MOON فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "sky_clues"])

    s05 = quiz_stage(r, 5, [reuse_q(q1, 1), reuse_q(q6, 2), reuse_q(q2, 3), reuse_q(q8, 1)],
                     ["sky_clues", "evidence"])

    q9 = concept_q("Why do detectives look at shadows?",
                   "لماذا ينظر المحققون إلى الظلال؟",
                   ["Shadows can show the time and where things were", "Shadows are dark", "Shadows are scary", "Shadows move fast"],
                   0, "evidence",
                   "A shadow tells you about the light and the thing that made it.",
                   "الظل يخبرك عن الضوء والشيء الذي صنعه.",
                   "Shadows can show the time of day and where things were standing.",
                   "الظلال يمكن أن تُظهر وقت اليوم وأين كانت الأشياء واقفة.")
    q10 = concept_q("Why is the Moon a good clue for the time of night?",
                    "لماذا يُعد القمر دليلاً جيداً على وقت الليل؟",
                    ["The Moon moves across the sky during the night", "The Moon is round", "The Moon is far away", "The Moon is white"],
                    0, "sky_clues",
                   "The Moon is not in the same place all night.",
                   "القمر ليس في نفس المكان طوال الليل.",
                   "The Moon moves across the sky during the night, so where it is tells you the time.",
                   "القمر يتحرك عبر السماء خلال الليل، لذا فإن مكانه يخبرك بالوقت.")
    q11 = concept_q("Two friends both saw a long shadow. One says it was morning, the other says it was noon. Who is more likely right?",
                    "رأى صديقان ظلاً طويلاً. أحدهما يقول إنه كان صباحاً، والآخر يقول إنه كان ظهراً. من الأرجح أن يكون على صواب؟",
                    ["The morning friend, because shadows are long in the morning", "The noon friend, because noon is bright", "Both are right", "Neither is right"],
                    0, "critical_thinking",
                   "When are shadows long — morning or noon?",
                   "متى تكون الظلال طويلة — في الصباح أم عند الظهر؟",
                   "Shadows are long in the morning and short at noon, so the morning friend is more likely right.",
                   "الظلال طويلة في الصباح وقصيرة عند الظهر، إذن الصديق الذي قال صباحاً هو الأرجح صواباً.")
    q12 = concept_q("Why should you check the sky more than once?",
                    "لماذا يجب أن تتحقق من السماء أكثر من مرة؟",
                    ["One look does not show how things change", "The sky is far away", "Stars are small", "Clouds are white"],
                    0, "critical_thinking",
                   "Things in the sky move and change.",
                   "الأشياء في السماء تتحرك وتتغير.",
                   "One look shows only one moment. Looking again shows how the Moon, stars and shadows move.",
                   "نظرة واحدة تُظهر لحظة واحدة فقط. أما النظر مرة أخرى فيُظهر كيف يتحرك القمر والنجوم والظلال.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["evidence", "sky_clues", "critical_thinking"])

    s07 = puzzle_stage(r, 7, frac_pairs([(5, 6), (1, 5), (2, 4)]),
                       ["sky_clues", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 stars in the picture are visible?",
                                 "كم نجمة من النجوم الـ 6 في الصورة مرئية؟",
                                 ["4", "5", "3", "6"], 1),
                       instruction_override=(
                           "At the observatory there are 6 stars in the picture, and 5 of them are visible. "
                           "There are 5 constellations, and 1 of them is a bear. "
                           "There are 4 windows, and 2 of them show the sky. "
                           "Match the fractions, then answer the question.",
                           "في المرصد هناك 6 نجوم في الصورة، و5 منها مرئية. "
                           "وهناك 5 مجموعات نجمية، و1 منها دب. "
                           "وهناك 4 نوافذ، و2 منها تُظهر السماء. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, MULT5_12, 6,
                    "Catch the multiples of 5! The word SPACE has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة SPACE فيها 5 حروف.",
                    ["number_sense", "sky_clues"])

    s09 = quiz_stage(r, 9, [reuse_q(q3, 2), reuse_q(q5, 1), reuse_q(q10, 3), reuse_q(q7, 2)],
                     ["sky_clues", "critical_thinking"])

    s10 = quiz_stage(r, 10, [reuse_q(q2, 3), reuse_q(q11, 1), reuse_q(q4, 2), reuse_q(q6, 3)],
                     ["sky_clues", "evidence", "critical_thinking"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    q1 = concept_q("The mansion has 4 rooms in a row. The library is next to the kitchen. The kitchen is first. Which room is second?",
                   "في القصر 4 غرف في صف. المكتبة بجانب المطبخ. والمطبخ هو الأول. أي غرفة هي الثانية؟",
                   ["The library", "The bedroom", "The garden", "The attic"],
                   0, "spatial_reasoning",
                   "Next to the first room is the second room.",
                   "بجانب الغرفة الأولى توجد الغرفة الثانية.",
                   "The kitchen is first and the library is next to it, so the library is second.",
                   "المطبخ أولاً والمكتبة بجانبه، إذن المكتبة هي الثانية.")
    q2 = concept_q("A red key opens the red door. A blue key opens the blue door. Which key opens the blue door?",
                   "المفتاح الأحمر يفتح الباب الأحمر. والمفتاح الأزرق يفتح الباب الأزرق. أي مفتاح يفتح الباب الأزرق؟",
                   ["The blue key", "The red key", "The green key", "No key"],
                   0, "spatial_reasoning",
                   "Match the key to the door of the same colour.",
                   "طابق المفتاح مع الباب من نفس اللون.",
                   "The blue key opens the blue door.",
                   "المفتاح الأزرق يفتح الباب الأزرق.")
    q3 = concept_q("Behind the painting there is a small door. What is the best next step?",
                   "خلف اللوحة يوجد باب صغير. ما أفضل خطوة تالية؟",
                   ["Look behind the painting carefully", "Paint over it", "Run away", "Shout"],
                   0, "observation",
                   "A hidden door is a clue worth a careful look.",
                   "الباب المخفي دليل يستحق نظرة متأنية.",
                   "Looking carefully behind the painting tells you where the small door leads.",
                   "النظر بعناية خلف اللوحة يخبرك إلى أين يؤدي الباب الصغير.")
    q4 = concept_q("The map shows a secret passage from the library to the garden. Where does the passage lead?",
                   "الخريطة تُظهر ممراً سرياً من المكتبة إلى الحديقة. إلى أين يؤدي الممر؟",
                   ["To the garden", "To the roof", "To the kitchen", "To the attic"],
                   0, "spatial_reasoning",
                   "Follow the passage on the map.",
                   "اتبع الممر على الخريطة.",
                   "The map shows the passage goes from the library to the garden.",
                   "الخريطة تُظهر أن الممر يذهب من المكتبة إلى الحديقة.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["spatial_reasoning", "observation"])

    s02 = puzzle_stage(r, 2, frac_pairs([(2, 4), (1, 3), (3, 6), (1, 2)]),
                       ["spatial_reasoning", "fraction_recognition"],
                       instruction_override=(
                           "In the mansion there are 4 rooms, and 2 of them have a fireplace. "
                           "There are 3 staircases, and 1 of them is spiral. "
                           "There are 6 portraits, and 3 of them show cats. "
                           "There are 2 keys, and 1 of them opens the library. "
                           "Match each fraction to the pie that shows it.",
                           "في القصر هناك 4 غرف، و2 منها فيها مدفأة. "
                           "وهناك 3 سلالم، و1 منها حلزوني. "
                           "وهناك 6 صور شخصية، و3 منها تُظهر قططاً. "
                           "وهناك مفتاحان، و1 منهما يفتح المكتبة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("There are 3 doors: one leads to the garden, one to the kitchen, one to a closet. The sign on the middle door says 'kitchen'. Which door leads to the kitchen?",
                   "هناك 3 أبواب: واحد يؤدي إلى الحديقة، وواحد إلى المطبخ، وواحد إلى خزانة. اللافتة على الباب الأوسط تقول «مطبخ». أي باب يؤدي إلى المطبخ؟",
                   ["The middle door", "The first door", "The third door", "No door"],
                   0, "spatial_reasoning",
                   "Read the sign on the door.",
                   "اقرأ اللافتة على الباب.",
                   "The sign on the middle door says 'kitchen', so the middle door leads to the kitchen.",
                   "اللافتة على الباب الأوسط تقول «مطبخ»، إذن الباب الأوسط يؤدي إلى المطبخ.")
    q6 = concept_q("The stairs go up to 2 floors. The attic is on the top floor. How many floors do you climb to reach the attic?",
                   "السلالم تصعد إلى طابقين. العلية في الطابق العلوي. كم طابقاً تصعد للوصول إلى العلية؟",
                   ["2", "1", "3", "4"],
                   0, "spatial_reasoning",
                   "The attic is on the top floor, and there are 2 floors.",
                   "العلية في الطابق العلوي، وهناك طابقان.",
                   "The attic is on the top floor, so you climb 2 floors.",
                   "العلية في الطابق العلوي، إذن تصعد طابقين.")
    q7 = concept_q("The mansion map shows the piano is in the music room. A note says: 'The gift is in the room with the piano.' Where is the gift?",
                   "خريطة القصر تُظهر أن البيانو في غرفة الموسيقى. ملاحظة تقول: «الهدية في الغرفة التي فيها البيانو». أين الهدية؟",
                   ["The music room", "The kitchen", "The garden", "The bathroom"],
                   0, "inference",
                   "Put the two clues together: the map and the note.",
                   "اجمع الدليلين معاً: الخريطة والملاحظة.",
                   "The piano is in the music room, and the gift is with the piano, so the gift is in the music room.",
                   "البيانو في غرفة الموسيقى، والهدية مع البيانو، إذن الهدية في غرفة الموسيقى.")
    q8 = concept_q("The key ring has 4 keys. Only 1 opens the attic. How many keys do NOT open the attic?",
                   "حلقة المفاتيح فيها 4 مفاتيح. واحد فقط يفتح العلية. كم مفتاحاً لا يفتح العلية؟",
                   ["3", "1", "4", "2"],
                   0, "logic_reasoning",
                   "4 keys in total, and 1 opens the attic.",
                   "4 مفاتيح في المجموع، و1 يفتح العلية.",
                   "4 - 1 = 3 keys do not open the attic.",
                   "4 - 1 = 3 مفاتيح لا تفتح العلية.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["spatial_reasoning", "inference", "logic_reasoning"])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5,
                    "Catch the even numbers! The word KEYS has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة KEYS فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "spatial_reasoning"])

    s05 = quiz_stage(r, 5, [reuse_q(q2, 1), reuse_q(q7, 2), reuse_q(q4, 3), reuse_q(q8, 1)],
                     ["spatial_reasoning", "inference", "logic_reasoning"])

    q9 = concept_q("Why is a map useful in a big house?",
                   "لماذا تُعد الخريطة مفيدة في بيت كبير؟",
                   ["It shows where rooms and passages are", "Maps are colourful", "Maps are old", "Houses are big"],
                   0, "spatial_reasoning",
                   "A map shows you the whole house at once.",
                   "الخريطة تُظهر لك البيت كله مرة واحدة.",
                   "A map shows where every room and passage is, so you do not get lost.",
                   "الخريطة تُظهر أين توجد كل غرفة وممر، فلا تضيع.")
    q10 = concept_q("Why should you try keys one at a time and remember which ones you tried?",
                    "لماذا يجب أن تجرب المفاتيح واحداً تلو الآخر وتتذكر أيها جربت؟",
                    ["So you do not try the same wrong key twice", "Keys are heavy", "Trying keys is fun", "Locks like keys"],
                    0, "critical_thinking",
                   "Trying the same wrong key twice wastes time.",
                   "تجربة نفس المفتاح الخاطئ مرتين تضيع الوقت.",
                   "Remembering which keys you tried means you test each key once and find the right one faster.",
                   "تذكر المفاتيح التي جربتها يعني أنك تختبر كل مفتاح مرة واحدة وتجد الصحيح أسرع.")
    q11 = concept_q("Why is a hidden door a clue, not a trick?",
                    "لماذا يُعد الباب المخفي دليلاً وليس خدعة؟",
                    ["It shows someone wanted a secret way in or out", "Doors are scary", "Paintings hide doors", "Hidden things are fun"],
                    0, "inference",
                   "A hidden door was built for a reason.",
                   "الباب المخفي بُني لسبب ما.",
                   "A hidden door shows someone wanted a secret way in or out — that tells you about the house.",
                   "الباب المخفي يُظهر أن شخصاً ما أراد طريقاً سرياً للدخول أو الخروج — وهذا يخبرك عن البيت.")
    q12 = concept_q("Lina finds a passage behind a bookcase. Why should she tell a grown-up before exploring it?",
                    "وجدت لينا ممراً خلف خزانة كتب. لماذا يجب أن تخبر شخصاً بالغاً قبل استكشافه؟",
                    ["Hidden places can be unsafe to explore alone", "Bookcases are heavy", "Grown-ups like passages", "Passages are dark"],
                    0, "critical_thinking",
                   "Hidden places can be dark, dusty or unsafe.",
                   "الأماكن المخفية قد تكون مظلمة أو مغبرة أو غير آمنة.",
                   "A grown-up can help you explore a hidden place safely.",
                   "يمكن لشخص بالغ أن يساعدك على استكشاف مكان مخفي بأمان.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["spatial_reasoning", "critical_thinking", "inference"])

    s07 = puzzle_stage(r, 7, frac_pairs([(4, 6), (1, 4), (5, 6)]),
                       ["spatial_reasoning", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 windows in the mansion are lit?",
                                 "كم نافذة من النوافذ الـ 6 في القصر مضاءة؟",
                                 ["4", "5", "3", "6"], 1),
                       instruction_override=(
                           "In the mansion there are 6 doors, and 4 of them are open. "
                           "There are 4 towers, and 1 of them is round. "
                           "There are 6 windows, and 5 of them are lit. "
                           "Match the fractions, then answer the question.",
                           "في القصر هناك 6 أبواب، و4 منها مفتوحة. "
                           "وهناك 4 أبراج، و1 منها مستدير. "
                           "وهناك 6 نوافذ، و5 منها مضاءة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 6, MULT3_12, 6,
                    "Catch the multiples of 3! The word SECRET has 6 letters.",
                    "اجمع مضاعفات العدد 3! كلمة SECRET فيها 6 حروف.",
                    ["number_sense", "spatial_reasoning"])

    s09 = quiz_stage(r, 9, [reuse_q(q1, 2), reuse_q(q5, 1), reuse_q(q10, 3), reuse_q(q7, 2)],
                     ["spatial_reasoning", "critical_thinking", "inference"])

    s10 = quiz_stage(r, 10, [reuse_q(q4, 3), reuse_q(q12, 1), reuse_q(q8, 2), reuse_q(q3, 2)],
                     ["spatial_reasoning", "critical_thinking", "observation"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    q1 = concept_q("Two footprints are found near the garden gate: one big, one small. The big one matches Dad's shoe. Whose could the small one be?",
                   "تم العثور على أثري قدمين قرب بوابة الحديقة: واحد كبير وواحد صغير. الكبير يطابق حذاء الأب. لمن يمكن أن يكون الصغير؟",
                   ["A child's shoe", "A bird's wing", "A car tyre", "A fish"],
                   0, "evidence_analysis",
                   "The footprint is small, like a child's foot.",
                   "أثر القدم صغير، مثل قدم طفل.",
                   "A small footprint could be a child's shoe. It is a clue to check, not a guess about a person.",
                   "أثر القدم الصغير يمكن أن يكون حذاء طفل. إنه دليل يجب التحقق منه، وليس تخميناً عن شخص.")
    q2 = concept_q("A fingerprint is a pattern on a finger. No two people have the same fingerprints. Why is a fingerprint good evidence?",
                   "بصمة الإصبع هي نمط على الإصبع. ولا يوجد شخصان لهما نفس البصمات. لماذا تُعد بصمة الإصبع دليلاً جيداً؟",
                   ["It can show who touched something", "It is pretty", "It is small", "It is on a finger"],
                   0, "evidence_analysis",
                   "Fingerprints are different for every person.",
                   "بصمات الأصابع مختلفة لكل شخص.",
                   "Because no two people share the same fingerprints, a fingerprint can show who touched something.",
                   "لأنه لا يوجد شخصان لهما نفس البصمات، فإن بصمة الإصبع يمكن أن تُظهر من لمس شيئاً ما.")
    q3 = concept_q("Sara says she was reading in the library all afternoon. The library book has her bookmark in it. What does the bookmark show?",
                   "تقول سارة إنها كانت تقرأ في المكتبة طوال فترة ما بعد الظهر. وكتاب المكتبة فيه علامتها. ماذا تُظهر العلامة؟",
                   ["Sara was in the library", "Sara owns the library", "The book is lost", "Sara wrote the book"],
                   0, "evidence_analysis",
                   "The bookmark is in the book Sara was reading.",
                   "العلامة موجودة في الكتاب الذي كانت سارة تقرأه.",
                   "Her bookmark in the library book supports that Sara was reading in the library.",
                   "علامتها في كتاب المكتبة تدعم أن سارة كانت تقرأ في المكتبة.")
    q4 = concept_q("Three friends each left a different clue: a red thread, a blue button, a green leaf. The red thread matches Sara's scarf. What does that show?",
                   "ترك كل من ثلاثة أصدقاء دليلاً مختلفاً: خيطاً أحمر وزراً أزرق وورقة خضراء. الخيط الأحمر يطابق وشاح سارة. ماذا يُظهر ذلك؟",
                   ["Sara's scarf was near where the thread was found", "Sara made the scarf", "The thread is red", "Scarves are warm"],
                   0, "evidence_analysis",
                   "The thread matches the scarf — that links the scarf to the place.",
                   "الخيط يطابق الوشاح — وهذا يربط الوشاح بالمكان.",
                   "It shows Sara's scarf was near where the thread was found. It does not say what happened — only where the scarf was.",
                   "يُظهر أن وشاح سارة كان قرب المكان الذي وُجد فيه الخيط. ولا يقول ما حدث — فقط أين كان الوشاح.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["evidence_analysis"])

    s02 = puzzle_stage(r, 2, frac_pairs([(3, 4), (1, 2), (2, 3), (1, 6)]),
                       ["evidence_analysis", "fraction_recognition"],
                       instruction_override=(
                           "In the clue scene there are 4 footprints, and 3 of them point to the garden. "
                           "There are 2 fingerprints, and 1 of them is clear. "
                           "There are 3 buttons, and 2 of them are blue. "
                           "There are 6 leaves, and 1 of them is red. "
                           "Match each fraction to the pie that shows it.",
                           "في مشهد الأدلة هناك 4 آثار أقدام، و3 منها تشير إلى الحديقة. "
                           "وهناك بصمتا إصبع، و1 منهما واضحة. "
                           "وهناك 3 أزرار، و2 منها زرقاء. "
                           "وهناك 6 أوراق شجر، و1 منها حمراء. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("An alibi is proof of where someone was. Omar's alibi is that he was at football practice. His coach saw him there. What does this show?",
                   "العذر هو إثبات لمكان وجود شخص ما. عذر عمر هو أنه كان في تدريب كرة القدم. وقد رآه مدربه هناك. ماذا يُظهر هذا؟",
                   ["Omar was at practice", "Omar likes football", "The coach is kind", "Practice is fun"],
                   0, "evidence_analysis",
                   "The coach saw Omar at practice — that is a second person confirming it.",
                   "رأى المدرب عمر في التدريب — وهذا شخص ثانٍ يؤكد ذلك.",
                   "The coach's words support Omar's alibi: Omar was at practice.",
                   "كلمات المدرب تدعم عذر عمر: كان عمر في التدريب.")
    q6 = concept_q("Footprints in the mud go from the gate to the garden. What do they show?",
                   "آثار الأقدام في الطين تسير من البوابة إلى الحديقة. ماذا تُظهر؟",
                   ["Someone walked from the gate to the garden", "It rained", "The gate is open", "Mud is wet"],
                   0, "evidence_analysis",
                   "Footprints show the path someone walked.",
                   "آثار الأقدام تُظهر الطريق الذي مشى فيه شخص ما.",
                   "The footprints show someone walked from the gate to the garden.",
                   "آثار الأقدام تُظهر أن شخصاً ما مشى من البوابة إلى الحديقة.")
    q7 = concept_q("Two fingerprints look the same. What should a detective do?",
                   "بصمتا إصبع تبدوان متشابهتين. ماذا يجب أن يفعل المحقق؟",
                   ["Look again very carefully, because no two fingerprints are the same", "Say they are the same", "Throw them away", "Ask the fingers"],
                   0, "evidence_analysis",
                   "No two fingerprints are the same — so look closer.",
                   "لا توجد بصمتا إصبع متشابهتان — لذا انظر عن قرب أكثر.",
                   "No two fingerprints are the same, so the detective should look again very carefully for the small difference.",
                   "لا توجد بصمتا إصبع متشابهتان، لذا يجب على المحقق أن ينظر مرة أخرى بعناية شديدة للفرق الصغير.")
    q8 = concept_q("Lina finds a blue button near the garden. Tom's coat is missing a blue button. What is the best next step?",
                   "وجدت لينا زراً أزرق قرب الحديقة. ومعطف توم ينقصه زر أزرق. ما أفضل خطوة تالية؟",
                   ["Ask Tom if he was in the garden", "Say Tom did it", "Hide the button", "Throw the button away"],
                   0, "evidence_analysis",
                   "A matching button is a clue to ask about — not a verdict.",
                   "الزر المطابق دليل يجب السؤال عنه — وليس حكماً.",
                   "Asking Tom if he was in the garden checks the clue fairly, without blaming anyone.",
                   "سؤال توم عما إذا كان في الحديقة يتحقق من الدليل بعدل، دون لوم أحد.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["evidence_analysis"])

    s04 = run_stage(r, 4, "multiple_of_5", 5, MULT5_10, 5,
                    "Catch the multiples of 5! The word CLUES has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة CLUES فيها 5 حروف.",
                    ["number_sense", "evidence_analysis"])

    s05 = quiz_stage(r, 5, [reuse_q(q2, 1), reuse_q(q6, 2), reuse_q(q1, 3), reuse_q(q8, 1)],
                     ["evidence_analysis"])

    q9 = concept_q("Why is one clue almost never enough?",
                   "لماذا لا يكفي دليل واحد تقريباً أبداً؟",
                   ["One clue can have more than one explanation", "Clues are small", "Clues are heavy", "One clue is boring"],
                   0, "critical_thinking",
                   "A footprint could be made by many different shoes.",
                   "أثر القدم قد يكون من أحذية مختلفة كثيرة.",
                   "One clue can have more than one explanation, so a detective gathers several clues.",
                   "الدليل الواحد قد يكون له أكثر من تفسير، لذا يجمع المحقق عدة أدلة.")
    q10 = concept_q("Why is an alibi checked with another person?",
                    "لماذا يتم التحقق من العذر مع شخص آخر؟",
                    ["Another person can confirm where someone was", "Coaches are kind", "People forget things", "Alibis are heavy"],
                    0, "critical_thinking",
                   "One person's word alone is not strong evidence.",
                   "كلام شخص واحد وحده ليس دليلاً قوياً.",
                   "Another person who saw the same thing makes the alibi much stronger.",
                   "شخص آخر رأى نفس الشيء يجعل العذر أقوى بكثير.")
    q11 = concept_q("Why should a detective keep evidence safe and not touch it too much?",
                    "لماذا يجب على المحقق أن يحافظ على الأدلة آمنة وألا يلمسها كثيراً؟",
                    ["Touching can change or spoil the evidence", "Evidence is heavy", "Evidence is shy", "Touching is slow"],
                    0, "critical_thinking",
                   "A footprint can be smudged. A fingerprint can be wiped away.",
                   "أثر القدم قد يتلطخ. وبصمة الإصبع قد تُمسح.",
                   "Touching evidence can change it, and then it cannot tell the truth any more.",
                   "لمس الأدلة قد يغيرها، وحينها لا يمكنها أن تخبر بالحقيقة بعد ذلك.")
    q12 = concept_q("A footprint matches Omar's shoe. Does that prove Omar walked there?",
                    "أثر قدم يطابق حذاء عمر. هل يثبت ذلك أن عمر مشى هناك؟",
                    ["No, it only shows a shoe like his was there", "Yes, it proves it was Omar", "Yes, shoes never lie", "No, footprints are not evidence"],
                    0, "critical_thinking",
                   "Many people can own the same kind of shoe.",
                   "قد يملك كثير من الناس نفس نوع الحذاء.",
                   "A matching footprint shows a shoe like Omar's was there — it does not prove it was Omar himself.",
                   "أثر القدم المطابق يُظهر أن حذاءً مثل حذاء عمر كان هناك — ولا يثبت أنه كان عمر نفسه.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["critical_thinking", "evidence_analysis"])

    s07 = puzzle_stage(r, 7, frac_pairs([(4, 6), (2, 6), (1, 5)]),
                       ["evidence_analysis", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 footprints in the mud are small?",
                                 "كم أثر قدم من آثار الأقدام الـ 6 في الطين صغير؟",
                                 ["3", "4", "2", "5"], 1),
                       instruction_override=(
                           "In the clue scene there are 6 footprints in the mud, and 4 of them are small. "
                           "There are 6 threads, and 2 of them are red. "
                           "There are 5 clues, and 1 of them is a button. "
                           "Match the fractions, then answer the question.",
                           "في مشهد الأدلة هناك 6 آثار أقدام في الطين، و4 منها صغيرة. "
                           "وهناك 6 خيوط، و2 منها حمراء. "
                           "وهناك 5 أدلة، و1 منها زر. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 8, EVEN12, 6,
                    "Catch the even numbers! The word EVIDENCE has 8 letters, and 8 is even.",
                    "اجمع الأعداد الزوجية! كلمة EVIDENCE فيها 8 حروف، والعدد 8 زوجي.",
                    ["number_sense", "evidence_analysis"])

    s09 = quiz_stage(r, 9, [reuse_q(q3, 2), reuse_q(q5, 1), reuse_q(q10, 3), reuse_q(q6, 2)],
                     ["evidence_analysis", "critical_thinking"])

    s10 = quiz_stage(r, 10, [reuse_q(q8, 3), reuse_q(q12, 1), reuse_q(q4, 2), reuse_q(q9, 2)],
                     ["evidence_analysis", "critical_thinking"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    q1 = concept_q("A cake is missing and there are paw prints on the floor. What is the best first clue?",
                   "كعكة مفقودة وهناك آثار أقدام على الأرض. ما أفضل دليل أول؟",
                   ["The paw prints", "The colour of the cake", "The name of the baker", "The size of the table"],
                   0, "observation",
                   "What can you see that tells you what happened?",
                   "ما الذي يمكنك رؤيته ويخبرك بما حدث؟",
                   "The paw prints are real evidence — they show a small animal walked there.",
                   "آثار الأقدام دليل حقيقي — تُظهر أن حيواناً صغيراً مشى هناك.")
    q2 = concept_q("The stones are red, blue, red, blue. What comes next?",
                   "الأحجار هي: أحمر، أزرق، أحمر، أزرق. ماذا يأتي بعد ذلك؟",
                   ["Red", "Blue", "Green", "Yellow"],
                   0, "pattern_recognition",
                   "Red and blue take turns.",
                   "الأحمر والأزرق يتناوبان.",
                   "After blue comes red again — red and blue take turns.",
                   "بعد الأزرق يأتي الأحمر مرة أخرى — الأحمر والأزرق يتناوبان.")
    q3 = concept_q("In the code A=1, what number is the letter D?",
                   "في الشيفرة A=1، ما عدد الحرف D؟",
                   ["4", "1", "3", "5"],
                   0, "code_breaking",
                   "Count: A is 1, B is 2, C is 3, D is...",
                   "عُدّ: A هو 1، و B هو 2، و C هو 3، و D هو...",
                   "A=1, B=2, C=3, D=4.",
                   "A=1 و B=2 و C=3 و D=4.")
    q4 = concept_q("Lina saw a blue teapot, 3 cups and a cat under the table. What colour was the teapot?",
                   "رأت لينا إبريق شاي أزرق و3 أكواب وقطة تحت الطاولة. ما لون إبريق الشاي؟",
                   ["Blue", "Red", "Green", "Yellow"],
                   0, "memory",
                   "Remember what Lina saw.",
                   "تذكّر ما رأته لينا.",
                   "The teapot was blue.",
                   "كان إبريق الشاي أزرق.")
    s01 = quiz_stage(r, 1, [q1, q2, q3, q4], ["observation", "pattern_recognition", "code_breaking", "memory"])
    assert a1z26_decode([4]) == "D"

    s02 = puzzle_stage(r, 2, frac_pairs([(2, 3), (1, 4), (3, 4), (1, 2)]),
                       ["observation", "fraction_recognition"],
                       instruction_override=(
                           "In the final case there are 3 clues, and 2 of them point to the garden. "
                           "There are 4 keys, and 1 of them opens the door. "
                           "There are 4 windows, and 3 of them are open. "
                           "There are 2 doors, and 1 of them is locked. "
                           "Match each fraction to the pie that shows it.",
                           "في القضية الأخيرة هناك 3 أدلة، و2 منها تشير إلى الحديقة. "
                           "وهناك 4 مفاتيح، و1 منها يفتح الباب. "
                           "وهناك 4 نوافذ، و3 منها مفتوحة. "
                           "وهناك بابان، و1 منهما مقفل. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q5 = concept_q("Sara, Tom and Lily hid gifts in the garden, the kitchen and the bedroom. Tom hid his in the kitchen. Sara did not hide hers in the garden. Where is Sara's gift?",
                   "خبأت سارة وتوم وليلي هدايا في الحديقة والمطبخ وغرفة النوم. خبأ توم هديته في المطبخ. ولم تخبئ سارة هديتها في الحديقة. أين هدية سارة؟",
                   ["The bedroom", "The garden", "The kitchen", "The attic"],
                   0, "logic_reasoning",
                   "Tom is in the kitchen, and Sara is not in the garden.",
                   "توم في المطبخ، وسارة ليست في الحديقة.",
                   "The kitchen is taken by Tom and the garden is ruled out for Sara, so Sara's gift is in the bedroom.",
                   "المطبخ أخذه توم والحديقة مستبعدة لسارة، إذن هدية سارة في غرفة النوم.")
    q6 = concept_q("A fingerprint can show who touched something. Why?",
                   "بصمة الإصبع يمكن أن تُظهر من لمس شيئاً ما. لماذا؟",
                   ["No two people have the same fingerprints", "Fingerprints are pretty", "Fingerprints are small", "Fingers are strong"],
                   0, "evidence_analysis",
                   "Fingerprints are different for every person.",
                   "بصمات الأصابع مختلفة لكل شخص.",
                   "No two people share the same fingerprints, so a fingerprint can show who touched something.",
                   "لا يوجد شخصان لهما نفس البصمات، لذا يمكن لبصمة الإصبع أن تُظهر من لمس شيئاً ما.")
    q7 = concept_q("The Moon is out and the stars are bright. What time of day is it?",
                   "القمر ظاهر والنجوم ساطعة. ما وقت اليوم؟",
                   ["Night", "Noon", "Morning", "Afternoon"],
                   0, "sky_clues",
                   "When do you see the Moon and the stars?",
                   "متى ترى القمر والنجوم؟",
                   "The Moon and bright stars mean it is night.",
                   "القمر والنجوم الساطعة تعني أنه الليل.")
    q8 = concept_q("A blue painting belongs in the Sea Room. Where does it belong?",
                   "لوحة زرقاء تنتمي إلى غرفة البحر. أين تنتمي؟",
                   ["The Sea Room", "The Kitchen", "The Garden", "The Toy Room"],
                   0, "artifact_matching",
                   "The label says the Sea Room.",
                   "اللافتة تقول غرفة البحر.",
                   "The blue painting belongs in the Sea Room.",
                   "اللوحة الزرقاء تنتمي إلى غرفة البحر.")
    s03 = quiz_stage(r, 3, [q5, q6, q7, q8], ["logic_reasoning", "evidence_analysis", "sky_clues", "artifact_matching"])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5,
                    "Catch the even numbers! The word CASE has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة CASE فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "detective_mastery"])

    s05 = quiz_stage(r, 5, [reuse_q(q1, 1), reuse_q(q6, 2), reuse_q(q3, 3), reuse_q(q8, 1)],
                     ["observation", "evidence_analysis", "code_breaking", "artifact_matching"])

    q9 = concept_q("Why should a detective use evidence, not guessing?",
                   "لماذا يجب على المحقق أن يستخدم الأدلة لا التخمين؟",
                   ["Evidence can be checked; a guess cannot", "Guessing is faster", "Evidence is heavy", "Guesses are fun"],
                   0, "critical_thinking",
                   "Evidence can be checked by looking again. A guess cannot.",
                   "يمكن التحقق من الأدلة بالنظر مرة أخرى. أما التخمين فلا.",
                   "Evidence can be checked and shown to others. A guess is only a thought.",
                   "يمكن التحقق من الأدلة وعرضها على الآخرين. أما التخمين فهو مجرد فكرة.")
    q10 = concept_q("Why is it important to check a clue more than once?",
                    "لماذا من المهم التحقق من الدليل أكثر من مرة؟",
                    ["One look can miss something", "Clues change colour", "Checking is slow", "Clues hide from you"],
                    0, "critical_thinking",
                   "A first look can miss a small detail.",
                   "النظرة الأولى قد تفوت تفصيلاً صغيراً.",
                   "Checking again catches small details you missed the first time.",
                   "التحقق مرة أخرى يكشف التفاصيل الصغيرة التي فاتتك في المرة الأولى.")
    q11 = concept_q("The pattern breaks: red, blue, red, GREEN. Why is the green stone the most interesting clue?",
                    "النمط ينكسر: أحمر، أزرق، أحمر، أخضر. لماذا الحجر الأخضر هو الدليل الأكثر إثارة للاهتمام؟",
                    ["It breaks the pattern", "Green is pretty", "Green stones are heavy", "Green means go"],
                    0, "inference",
                   "The pattern was red, blue, red, blue. What is different?",
                   "كان النمط أحمر، أزرق، أحمر، أزرق. ما المختلف؟",
                   "The green stone breaks the pattern — something different is a clue worth checking.",
                   "الحجر الأخضر يكسر النمط — والشيء المختلف دليل يستحق التحقق.")
    q12 = concept_q("Why is it fair to ask for proof before saying who did something?",
                    "لماذا من العدل طلب إثبات قبل القول بمن فعل شيئاً ما؟",
                    ["Saying it without proof is not fair to that person", "Proof is heavy", "People like proof", "Saying things is slow"],
                    0, "critical_thinking",
                   "Blaming someone without proof is not fair.",
                   "لوم شخص دون إثبات ليس عادلاً.",
                   "Without proof, you might blame the wrong person. Proof keeps everyone safe and treated fairly.",
                   "دون إثبات، قد تلوم الشخص الخطأ. الإثبات يحافظ على سلامة الجميع ومعاملتهم بعدل.")
    s06 = quiz_stage(r, 6, [q9, q10, q11, q12], ["critical_thinking", "inference", "evidence_analysis"])

    s07 = puzzle_stage(r, 7, frac_pairs([(5, 6), (3, 6), (1, 3)]),
                       ["detective_mastery", "fraction_recognition", "fraction_multi_step"],
                       followup=("How many of the 6 clues in the final case are about the garden?",
                                 "كم دليلاً من الأدلة الـ 6 في القضية الأخيرة يتعلق بالحديقة؟",
                                 ["4", "5", "3", "6"], 1),
                       instruction_override=(
                           "In the final case there are 6 clues, and 5 of them are about the garden. "
                           "There are 6 friends, and 3 of them were in the library. "
                           "There are 3 notes, and 1 of them is about the cake. "
                           "Match the fractions, then answer the question.",
                           "في القضية الأخيرة هناك 6 أدلة، و5 منها تتعلق بالحديقة. "
                           "وهناك 6 أصدقاء، و3 منهم كانوا في المكتبة. "
                           "وهناك 3 ملاحظات، و1 منها عن الكعكة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 9, MULT3_12, 6,
                    "Catch the multiples of 3! The word DETECTIVE has 9 letters.",
                    "اجمع مضاعفات العدد 3! كلمة DETECTIVE فيها 9 حروف.",
                    ["number_sense", "detective_mastery"])

    s09 = quiz_stage(r, 9, [reuse_q(q2, 2), reuse_q(q5, 1), reuse_q(q10, 3), reuse_q(q7, 2)],
                     ["pattern_recognition", "logic_reasoning", "critical_thinking", "sky_clues"])

    s10 = quiz_stage(r, 10, [reuse_q(q1, 3), reuse_q(q12, 1), reuse_q(q4, 2), reuse_q(q9, 2)],
                     ["observation", "critical_thinking", "memory", "evidence_analysis"])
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
    all_stages = []
    for r in range(1, 11):
        meta = REGIONS[r]
        L("REGION.DETECTIVE.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.DETECTIVE.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "detective_r%d_s%02d" % (r, i)
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.DETECTIVE.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "detective", "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # Write the locale fragment (new keys only, both languages). Do NOT
    # touch data/l10n.json or data/kingdoms.json -- the coordinator wires
    # the regions and merges the fragment in.
    frag_path = os.path.join(ROOT, "data", "l10n_fragments", "detective.json")
    os.makedirs(os.path.dirname(frag_path), exist_ok=True)
    lines = ["{"]
    for i, k in enumerate(sorted(L10N.keys())):
        comma = "," if i < len(L10N) - 1 else ""
        lines.append(_fmt_l10n_entry(k, L10N[k]) + comma)
    lines.append("}")
    with open(frag_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("l10n fragment: %d keys -> %s" % (len(L10N), frag_path))
    # Global sanity: unique stage ids, every referenced locale key exists
    # in the fragment, no collisions with the project's main l10n file.
    ids = [st["stage_id"] for st in all_stages]
    assert len(set(ids)) == len(ids) == 100, "stage id problem"
    existing = json.load(open(os.path.join(ROOT, "data", "l10n.json"), encoding="utf-8"))
    for k in L10N:
        assert k not in existing, "locale key already exists in l10n.json: %s" % k
    for st in all_stages:
        for lk in st["locale_keys"].values():
            assert lk in L10N, "missing locale key %s" % lk
        content = st.get("content", {})
        for q in content.get("questions", []):
            for kk in ("text_key", "hint_key", "explanation_key"):
                assert q[kk] in L10N, "missing key %s" % q[kk]
            assert q["options"][q["correct_index"]] is not None
        if "rule_key" in content:
            assert content["rule_key"] in L10N
        fu = content.get("followup", {})
        if fu:
            assert fu["text_key"] in L10N
    print("OK: 100 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

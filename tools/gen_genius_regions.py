#!/usr/bin/env python3
"""Generate KNOWVERSE Genius Kingdom Regions 1-10 (data + locales).

Authoritative content source for Genius R1..R10. Run from the project root:
    python3 tools/gen_genius_regions.py
Writes data/kingdoms/genius/region01.json .. region10.json and the flat
locale fragment data/l10n_fragments/genius.json. It does NOT touch
data/l10n.json or data/kingdoms.json (the coordinator wires the regions in).

GDD GAP (documented): the GDD/TDD v1.0 defines the Genius Kingdom only at
kingdom level -- learning outcomes (memory, attention, patterns,
sequencing, spatial reasoning, flexible thinking, creativity, logic),
signature environments (a surreal brain observatory, pattern gardens,
mirror mazes, a logic arena), the activity set (Memory Master, Fast
Reaction, Pattern Puzzle, Sequence Challenge, Visual Memory, Logic Master,
Brain Maze, Shape Rotation, Genius Tournament, Ultimate Brain Challenge)
and the story (combine learned strategies from the other kingdoms to
complete the final trial) -- but it does NOT define per-region themes.
The mapping below is therefore the documented local choice, following the
doc's outcome/activity list in order with rising difficulty, the section
6.2 ten-stage pattern, and section 6.4 (every stage varies >= 2
dimensions: objective, content set, interaction, narrative context --
never just a number):

    R1  memory_garden     Memory: remember sequences of symbols and
                          numbers (Memory Master). Guardian: Memory Master.
    R2  pattern_garden    Patterns: what comes next (Pattern Master).
    R3  sequence_tower    Sequences: number and shape sequences
                          (Sequence Keeper).
    R4  mirror_maze       Reflection, left/right, symmetry (Mirror Master).
    R5  shape_rotation    Shape rotation and spatial reasoning
                          (Shape Spinner).
    R6  logic_arena       Logic puzzles (Logic Master).
    R7  attention         Attention and focus: spot the odd one out,
                          counting (Focus Keeper).
    R8  brain_maze        Paths and planning (Maze Master).
    R9  genius_tournament Tournament: mixed brain challenges
                          (Tournament Master).
    R10 ultimate_brain    Ultimate Brain Challenge: the final trial
                          (Genius Master).

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the other
kingdoms: quiz options and puzzle pieces are literal data strings. This
kingdom is ideal for that rule: every option is a symbol, a number, a
shape or a sequence (e.g. "▲", "●", "5", "8", "2 4 6"). The question,
hint and explanation (locale keys, AR+EN) make the task clear in both
language modes. No question depends on English words.

EVERY sequence / pattern / rotation / mirror / path answer is computed
in Python and asserted before writing (see the helpers below): arithmetic
progressions, repeating cycles, two-step patterns, interleaved sequences,
Fibonacci-style sums, direction rotations, mirror maps and grid paths.
Puzzle fractions are framed via counts inside a row the child can see
(e.g. "2 of 4 shapes in the row are stars") and asserted against the
allowed pie set. Number Run rules are framed via a count the child just
computed (e.g. a pattern with 4 shapes, and 4 is even) and asserted.

Difficulty: base {1:1, 2:1, 3:1, 4:2, 5:2, 6:2, 7:2, 8:3, 9:2, 10:3}
plus (region_number - 1), so later regions are harder throughout.
Number Run fall speed: 280 for R1 rising to ~400 for R10 (280 + 13 per
region), +40 on s08.

Modeled on tools/gen_language_regions.py (same L() helper, stage
builders, _place/_opts4 helpers) and tools/gen_science_regions.py.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "genius"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="memory_garden", name_en="Memory Garden",
            name_ar="حديقة الذاكرة", age="7_9", fall=280,
            topic_en="memory: remembering sequences of symbols and numbers",
            topic_ar="الذاكرة: تذكّر تسلسلات الرموز والأعداد",
            desc_en="Memory: remember sequences of symbols and numbers — 10 stages",
            desc_ar="الذاكرة: تذكّر تسلسلات الرموز والأعداد — 10 مراحل",
            guardian_en="Memory Master", guardian_ar="سيد الذاكرة",
            skill="memory_recall"),
    2: dict(id="pattern_garden", name_en="Pattern Garden",
            name_ar="حديقة الأنماط", age="7_9", fall=293,
            topic_en="patterns: what comes next",
            topic_ar="الأنماط: ما الذي يأتي بعد ذلك",
            desc_en="Patterns: what comes next — 10 stages",
            desc_ar="الأنماط: ما الذي يأتي بعد ذلك — 10 مراحل",
            guardian_en="Pattern Master", guardian_ar="سيد الأنماط",
            skill="pattern_recognition"),
    3: dict(id="sequence_tower", name_en="Sequence Tower",
            name_ar="برج التسلسل", age="10_12", fall=306,
            topic_en="sequences: number and shape sequences",
            topic_ar="التسلسلات: تسلسلات الأعداد والأشكال",
            desc_en="Sequences: number and shape sequences — 10 stages",
            desc_ar="التسلسلات: تسلسلات الأعداد والأشكال — 10 مراحل",
            guardian_en="Sequence Keeper", guardian_ar="حارس التسلسل",
            skill="sequence_completion"),
    4: dict(id="mirror_maze", name_en="Mirror Maze",
            name_ar="متاهة المرايا", age="10_12", fall=319,
            topic_en="reflection, left and right, symmetry",
            topic_ar="الانعكاس واليمين واليسار والتماثل",
            desc_en="Reflection, left and right, symmetry — 10 stages",
            desc_ar="الانعكاس واليمين واليسار والتماثل — 10 مراحل",
            guardian_en="Mirror Master", guardian_ar="سيد المرايا",
            skill="mirror_reasoning"),
    5: dict(id="shape_rotation", name_en="Shape Rotation",
            name_ar="دوران الأشكال", age="10_12", fall=332,
            topic_en="shape rotation and spatial reasoning",
            topic_ar="دوران الأشكال والتفكير المكاني",
            desc_en="Shape rotation and spatial reasoning — 10 stages",
            desc_ar="دوران الأشكال والتفكير المكاني — 10 مراحل",
            guardian_en="Shape Spinner", guardian_ar="دوّار الأشكال",
            skill="rotation"),
    6: dict(id="logic_arena", name_en="Logic Arena",
            name_ar="ساحة المنطق", age="10_12", fall=345,
            topic_en="logic puzzles",
            topic_ar="ألغاز المنطق",
            desc_en="Logic puzzles — 10 stages",
            desc_ar="ألغاز المنطق — 10 مراحل",
            guardian_en="Logic Master", guardian_ar="سيد المنطق",
            skill="logic_reasoning"),
    7: dict(id="attention", name_en="Attention Arena",
            name_ar="ساحة الانتباه", age="10_12", fall=358,
            topic_en="attention and focus: spot the odd one out, counting",
            topic_ar="الانتباه والتركيز: اكتشاف المختلف والعدّ",
            desc_en="Attention and focus: spot the odd one out, counting — 10 stages",
            desc_ar="الانتباه والتركيز: اكتشاف المختلف والعدّ — 10 مراحل",
            guardian_en="Focus Keeper", guardian_ar="حارس التركيز",
            skill="attention"),
    8: dict(id="brain_maze", name_en="Brain Maze",
            name_ar="متاهة العقل", age="13_14", fall=371,
            topic_en="paths and planning",
            topic_ar="المسارات والتخطيط",
            desc_en="Paths and planning — 10 stages",
            desc_ar="المسارات والتخطيط — 10 مراحل",
            guardian_en="Maze Master", guardian_ar="سيد المتاهة",
            skill="path_planning"),
    9: dict(id="genius_tournament", name_en="Genius Tournament",
            name_ar="بطولة العبقرية", age="13_14", fall=384,
            topic_en="tournament: mixed brain challenges",
            topic_ar="البطولة: تحديات عقلية متنوعة",
            desc_en="Tournament: mixed brain challenges — 10 stages",
            desc_ar="البطولة: تحديات عقلية متنوعة — 10 مراحل",
            guardian_en="Tournament Master", guardian_ar="سيد البطولة",
            skill="multi_step_reasoning"),
    10: dict(id="ultimate_brain", name_en="Ultimate Brain",
             name_ar="العقل الأعظم", age="13_14", fall=397,
             topic_en="the Ultimate Brain Challenge: the final trial",
             topic_ar="تحدي العقل الأعظم: المحاولة الأخيرة",
             desc_en="Ultimate Brain Challenge: the final trial — 10 stages",
             desc_ar="تحدي العقل الأعظم: المحاولة الأخيرة — 10 مراحل",
             guardian_en="Genius Master", guardian_ar="سيد العبقرية",
             skill="multi_step_reasoning"),
}

# Number-run rule per region (s04 rule, s08 rule). Each rule is framed by
# a count the child just computed in that region (see RUN_FRAME).
RUN_RULES = {
    1: ("even", "multiple_of_3"),
    2: ("multiple_of_3", "even"),
    3: ("multiple_of_5", "multiple_of_3"),
    4: ("even", "multiple_of_3"),
    5: ("even", "multiple_of_5"),
    6: ("multiple_of_3", "even"),
    7: ("multiple_of_5", "multiple_of_3"),
    8: ("multiple_of_3", "even"),
    9: ("multiple_of_5", "even"),
    10: ("multiple_of_5", "multiple_of_3"),
}

# (count, count_is) per (region, seq): the framing count and what it is.
RUN_FRAME = {
    (1, 4): (4, "shapes in the row ▲ ● ■ ▲"),
    (1, 8): (3, "symbols you remembered: ▲ ● ■"),
    (2, 4): (3, "shapes in one repeat of the pattern ▲ ● ■"),
    (2, 8): (4, "shapes in the pattern ▲ ● ■ ★"),
    (3, 4): (5, "numbers in the sequence 2 4 6 8 10"),
    (3, 8): (3, "steps up in the sequence 3 6 9"),
    (4, 4): (2, "shapes in the mirror pair ◀ ▶"),
    (4, 8): (3, "mirrors in the maze"),
    (5, 4): (4, "turns to spin all the way round"),
    (5, 8): (5, "shapes in the row ▲ ● ■ ★ ◆"),
    (6, 4): (3, "clues in the puzzle"),
    (6, 8): (4, "boxes in the arena"),
    (7, 4): (5, "stars to spot in the row"),
    (7, 8): (3, "rows to check"),
    (8, 4): (6, "steps on the path to the star"),
    (8, 8): (10, "steps on the long path"),
    (9, 4): (10, "challenges in the tournament"),
    (9, 8): (4, "rounds in the tournament"),
    (10, 4): (5, "trials in the final challenge"),
    (10, 8): (9, "steps in the final path"),
}

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 4), (4, 6), (5, 6)]

# Symbols used as option data (never as locale text except inside a
# question, where the row itself is the task).
TRI, CIR, SQR, STAR, DIA, DOT, SQ2 = "▲", "●", "■", "★", "◆", "○", "□"
LEFT, RIGHT, DOWN, UP = "◀", "▶", "▼", "▲"
HALF_L, HALF_R = "◐", "◑"
SYMBOLS = [TRI, CIR, SQR, STAR, DIA, DOT, SQ2]
DIRS = [UP, RIGHT, DOWN, LEFT]  # clockwise order, index 0..3
MIRROR = {LEFT: RIGHT, RIGHT: LEFT, UP: UP, DOWN: DOWN,
          HALF_L: HALF_R, HALF_R: HALF_L, CIR: CIR, SQR: SQR, TRI: TRI}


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


def _opts3(correct, d1, d2, seed):
    """3 options: correct + 2 distractors."""
    ds = []
    for d in (d1, d2):
        s = str(d)
        if s != str(correct) and s not in ds:
            ds.append(s)
    assert len(ds) == 2, "need 2 distinct distractors for %s, got %s" % (correct, ds)
    return _place(ds, str(correct), seed)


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


def concept_q(text_en, text_ar, options, correct_index, skill,
              hint_en, hint_ar, exp_en, exp_ar):
    return QSpec(text_en, text_ar, options, correct_index, skill,
                 hint_en, hint_ar, exp_en, exp_ar)


def _row_str(row):
    return " ".join(str(x) for x in row)


def _ap_terms(a, d, n=4):
    return [a + d * i for i in range(n)]


def _check_ap(a, d, shown=4):
    terms = _ap_terms(a, d, shown)
    nxt = a + d * shown
    assert nxt > 0, "AP next must be positive: %s +%s" % (a, d)
    return terms, nxt


def _cycle_next(pattern, shown_len):
    assert len(pattern) >= 2
    shown = [pattern[i % len(pattern)] for i in range(shown_len)]
    nxt = pattern[shown_len % len(pattern)]
    return shown, nxt


def _rotate(sym, steps_cw):
    assert sym in DIRS, "not a direction: %s" % sym
    return DIRS[(DIRS.index(sym) + steps_cw) % 4]


def _mirror(sym):
    assert sym in MIRROR, "no mirror map for %s" % sym
    return MIRROR[sym]


def check_rule_count(rule, count):
    if rule == "even":
        assert count % 2 == 0, "rule even but count is %d" % count
    elif rule == "multiple_of_3":
        assert count % 3 == 0, "rule multiple_of_3 but count is %d" % count
    elif rule == "multiple_of_5":
        assert count % 5 == 0, "rule multiple_of_5 but count is %d" % count
    else:
        raise AssertionError("unknown rule %s" % rule)


# Stage objective / instruction templates (section 6.2 purposes).
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Look carefully, then tap the correct answer."),
    2: ("Match the fractions", "Count the shapes in each row, then match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use it in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer puzzles", "Count the shapes in each row, match the fractions, then answer the follow-up question."),
    8: ("A fast brain challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. انظر جيداً، ثم اضغط على الإجابة الصحيحة."),
    2: ("طابق الكسور", "عُدّ الأشكال في كل صف، ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدمه في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ الألغاز الأطول", "عُدّ الأشكال في كل صف، وطابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع للعقل", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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
    # Base pattern + (region_number - 1), capped at 5 like the model
    # generators (gen_language_regions.py / gen_science_regions.py).
    return min(5, _DIFF[seq] + r - 1)


def _lk(r, seq, suffix):
    return "STAGE.GENIUS.R%d.S%02d.%s" % (r, seq, suffix)


def quiz_stage(r, seq, questions, skills):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    assert len(questions) == 4, "quiz needs exactly 4 questions, got %d" % len(questions)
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
          "You defeated the %s! The final trial is complete!" % meta["guardian_en"],
          "هزمت %s! اكتمل التحدي الأخير!" % meta["guardian_ar"])
    return {"stage_id": "genius_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "quiz", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": lk, "mechanic": mech,
            "content": {"questions": qs},
            "completion": {"minimum_correct": 3, "required_actions": 4},
            "reward_policy": reward, "content_version": 1}


def _puzzle_rows_text(rows, target, target_ar):
    """Instruction text listing the rows so the child can count them."""
    en = "Count the %s shapes in each row. " % target
    ar = "عُدّ أشكال %s في كل صف. " % target_ar
    for i, row in enumerate(rows, start=1):
        en += "Row %d: %s. " % (i, _row_str(row))
        ar += "الصف %d: %s. " % (i, _row_str(row))
    en += "Match each fraction to the pie that shows it."
    ar += "طابق كل كسر مع الفطيرة التي تمثله."
    return en, ar


def puzzle_stage(r, seq, rows, target, target_en, target_ar, skills,
                 followup_row=None):
    """rows: list of symbol rows; fraction = count(target)/len(row)."""
    pairs = []
    for row in rows:
        n = sum(1 for x in row if x == target)
        t = len(row)
        assert (n, t) in ALLOWED_PIES, \
            "no pie for %d/%d in row %s" % (n, t, _row_str(row))
        pairs.append(("%d/%d" % (n, t), n, t))
    assert len(pairs) >= 2, "puzzle needs >= 2 pairs"
    assert len(set(p for p, _, _ in pairs)) == len(pairs), \
        "duplicate pieces %s" % [p for p, _, _ in pairs]
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(
        r, seq, _puzzle_rows_text(rows, target_en, target_ar))
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    content = {"pairs": [{"piece": p, "target": {"filled": f, "total": t}}
                         for (p, f, t) in pairs]}
    n_actions = len(pairs)
    if followup_row is not None:
        idx, row = followup_row
        n = sum(1 for x in row if x == target)
        opts, ci = _opts4(n, n + 1, n + 2, max(0, n - 1), 7 + idx)
        text_en = "How many %s shapes are in row %d?" % (target_en, idx)
        text_ar = "كم عدد أشكال %s في الصف %d؟" % (target_ar, idx)
        L(_lk(r, seq, "FOLLOWUP.TEXT"), text_en, text_ar)
        content["followup"] = {"text_key": _lk(r, seq, "FOLLOWUP.TEXT"),
                               "options": opts, "correct_index": ci}
        n_actions += 1
    return {"stage_id": "genius_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content,
            "completion": {"minimum_correct": n_actions - 1,
                           "required_actions": n_actions},
            "reward_policy": "standard_stage", "content_version": 1}


RUN_ITEMS = {
    "even": {
        "A": [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],
        "B": [4, 9, 6, 11, 18, 3, 22, 13, 10, 7],
        "C": [16, 5, 24, 9, 2, 15, 30, 7, 8, 11],
    },
    "multiple_of_3": {
        "A": [3, 7, 9, 4, 12, 8, 15, 5, 21, 10],
        "B": [6, 11, 18, 5, 27, 8, 33, 14, 9, 4],
        "C": [12, 7, 24, 10, 36, 13, 42, 5, 3, 16],
    },
    "multiple_of_5": {
        "A": [5, 7, 10, 4, 15, 8, 20, 6, 25, 9],
        "B": [10, 3, 35, 7, 40, 11, 55, 8, 15, 6],
        "C": [25, 8, 30, 12, 45, 9, 50, 13, 5, 7],
    },
}

RULE_WORD = {"even": ("even numbers", "الأعداد الزوجية"),
             "multiple_of_3": ("multiples of 3", "مضاعفات العدد 3"),
             "multiple_of_5": ("multiples of 5", "مضاعفات العدد 5")}


def run_stage(r, seq, rule, variant, skills):
    count, what = RUN_FRAME[(r, seq)]
    check_rule_count(rule, count)
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L(_lk(r, seq, "OBJECTIVE"), obj_en, obj_ar)
    L(_lk(r, seq, "INSTRUCTION"), inst_en, inst_ar)
    rule_en, rule_ar = RULE_WORD[rule]
    L(_lk(r, seq, "RULE"),
      "Catch the %s! There are %d %s, and %d fits the rule."
      % (rule_en, count, what, count),
      "اجمع %s! يوجد %d %s، والعدد %d يناسب القاعدة."
      % (rule_ar, count, what, count))
    items = RUN_ITEMS[rule][variant]
    assert len(items) == 10, "run needs 10 items"
    good = sum(1 for it in items
               if (rule == "even" and it % 2 == 0)
               or (rule == "multiple_of_3" and it % 3 == 0)
               or (rule == "multiple_of_5" and it % 5 == 0))
    assert good >= 5, "run r%d s%d: only %d good items" % (r, seq, good)
    fall = REGIONS[r]["fall"] + (40 if seq == 8 else 0)
    return {"stage_id": "genius_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "number_run", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "fall_speed_base": float(fall)},
            "content": {"rule": rule, "rule_key": _lk(r, seq, "RULE"),
                        "items": items, "need_correct": 5},
            "completion": {"minimum_correct": 5, "required_actions": 6},
            "reward_policy": "standard_stage", "content_version": 1}


# ------------------------------------------------------- question factories
def recall_q(row, pos, skill, seed):
    """Which symbol/number is at position pos (1-based) in the row?"""
    assert 1 <= pos <= len(row)
    correct = str(row[pos - 1])
    pool = [str(x) for x in SYMBOLS + [1, 2, 3, 4, 5, 6, 7, 8, 9]
            if str(x) != correct]
    ds = []
    for x in row:
        if len(ds) == 3:
            break
        if str(x) != correct and str(x) not in ds:
            ds.append(str(x))
    for x in pool:
        if len(ds) == 3:
            break
        if x not in ds and x != correct:
            ds.append(x)
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "Look at this row: %s. Which shape is in position %d?" % (_row_str(row), pos),
        "انظر إلى هذا الصف: %s. أي شكل في الموضع %d؟" % (_row_str(row), pos),
        opts, ci, skill,
        "Count the shapes from the left, starting at 1.",
        "عُدّ الأشكال من اليسار، بدءاً من 1.",
        "Position %d is %s." % (pos, correct),
        "الموضع %d هو %s." % (pos, correct))


def recall_num_q(row, pos, skill, seed):
    assert 1 <= pos <= len(row)
    correct = str(row[pos - 1])
    ds = []
    for x in row:
        if len(ds) == 3:
            break
        if str(x) != correct and str(x) not in ds:
            ds.append(str(x))
    for x in (1, 2, 3, 4, 5, 6, 7, 8, 9, 0):
        if len(ds) == 3:
            break
        if str(x) != correct and str(x) not in ds:
            ds.append(str(x))
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "Look at these numbers: %s. Which number is in position %d?" % (_row_str(row), pos),
        "انظر إلى هذه الأعداد: %s. أي عدد في الموضع %d؟" % (_row_str(row), pos),
        opts, ci, skill,
        "Count the numbers from the left, starting at 1.",
        "عُدّ الأعداد من اليسار، بدءاً من 1.",
        "Position %d is %s." % (pos, correct),
        "الموضع %d هو %s." % (pos, correct))


def after_q(row, target, skill, seed):
    """Which shape comes just after `target` in the row?"""
    idx = row.index(target)
    assert idx + 1 < len(row), "nothing after %s in %s" % (target, row)
    correct = str(row[idx + 1])
    ds = [str(x) for x in SYMBOLS if str(x) != correct][:3]
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "Look at this row: %s. Which shape comes just after %s?" % (_row_str(row), target),
        "انظر إلى هذا الصف: %s. أي شكل يأتي بعد %s مباشرة؟" % (_row_str(row), target),
        opts, ci, skill,
        "Find %s in the row, then look at the very next shape." % target,
        "ابحث عن %s في الصف، ثم انظر إلى الشكل الذي بعده مباشرة." % target,
        "The shape just after %s is %s." % (target, correct),
        "الشكل الذي بعد %s مباشرة هو %s." % (target, correct))


def count_q(row, target, name_en, name_ar, skill, seed):
    n = sum(1 for x in row if x == target)
    opts, ci = _opts4(n, n + 1, n + 2, max(0, n - 1), seed)
    return concept_q(
        "Look at this row: %s. How many %s are there?" % (_row_str(row), name_en),
        "انظر إلى هذا الصف: %s. كم عدد %s؟" % (_row_str(row), name_ar),
        opts, ci, skill,
        "Count only the %s, one by one." % name_en,
        "عُدّ %s فقط، واحداً واحداً." % name_ar,
        "There are %d %s in the row." % (n, name_en),
        "يوجد %d من %s في الصف." % (n, name_ar))


def count_both_q(row, t1, t2, name_en, skill, seed):
    n = sum(1 for x in row if x in (t1, t2))
    opts, ci = _opts4(n, n + 1, n + 2, max(0, n - 1), seed)
    return concept_q(
        "Look at this row: %s. How many %s and %s are there altogether?"
        % (_row_str(row), t1, t2),
        "انظر إلى هذا الصف: %s. كم عدد %s و %s معاً؟"
        % (_row_str(row), t1, t2),
        opts, ci, skill,
        "Count the %s, then count the %s, then add them." % (t1, t2),
        "عُدّ %s، ثم عُدّ %s، ثم اجمعهما." % (t1, t2),
        "There are %d %s and %s altogether." % (n, t1, t2),
        "يوجد %d من %s و %s معاً." % (n, t1, t2))


def next_ap_q(a, d, skill, seed, shown=4):
    terms, nxt = _check_ap(a, d, shown)
    opts, ci = _opts4(nxt, nxt + d, nxt - d, nxt + 2 * d, seed)
    return concept_q(
        "What comes next? %s" % _row_str(terms),
        "ما العدد التالي؟ %s" % _row_str(terms),
        opts, ci, skill,
        "Look at how much each number grows — or shrinks — each step.",
        "انظر كم يزيد كل عدد — أو ينقص — في كل خطوة.",
        "Each step adds %d, so %d comes after %d." % (d, nxt, terms[-1])
        if d > 0 else
        "Each step takes away %d, so %d comes after %d." % (-d, nxt, terms[-1]),
        "كل خطوة تضيف %d، إذن %d يأتي بعد %d." % (d, nxt, terms[-1])
        if d > 0 else
        "كل خطوة تنقص %d، إذن %d يأتي بعد %d." % (-d, nxt, terms[-1]))


def next_cycle_q(pattern, shown_len, skill, seed):
    shown, nxt = _cycle_next(pattern, shown_len)
    ds = []
    for x in pattern:
        if str(x) != str(nxt) and str(x) not in ds:
            ds.append(str(x))
    for x in SYMBOLS:
        if len(ds) == 3:
            break
        if str(x) not in ds and str(x) != str(nxt):
            ds.append(str(x))
    opts, ci = _place(ds, str(nxt), seed)
    return concept_q(
        "What comes next in this pattern? %s" % _row_str(shown),
        "ما الذي يأتي بعد ذلك في هذا النمط؟ %s" % _row_str(shown),
        opts, ci, skill,
        "The pattern repeats the same shapes in the same order.",
        "النمط يكرر نفس الأشكال بنفس الترتيب.",
        "The pattern is %s repeating, so %s comes next." % (_row_str(pattern), nxt),
        "النمط هو %s يتكرر، إذن %s يأتي بعد ذلك." % (_row_str(pattern), nxt))


def missing_q(pattern, shown_len, gap_pos, skill, seed):
    """A pattern with one gap: which shape fills it?"""
    shown, _ = _cycle_next(pattern, shown_len)
    correct = str(shown[gap_pos])
    shown[gap_pos] = "__"
    ds = []
    for x in pattern:
        if str(x) != correct and str(x) not in ds:
            ds.append(str(x))
    for x in SYMBOLS:
        if len(ds) == 3:
            break
        if str(x) not in ds and str(x) != correct:
            ds.append(str(x))
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "Which shape is missing? %s" % _row_str(shown),
        "أي شكل مفقود؟ %s" % _row_str(shown),
        opts, ci, skill,
        "The pattern repeats the same shapes in the same order.",
        "النمط يكرر نفس الأشكال بنفس الترتيب.",
        "The missing shape is %s — it keeps the pattern going." % correct,
        "الشكل المفقود هو %s — إنه يكمل النمط." % correct)


def next_twostep_q(start, ops, skill, seed, shown=5):
    """Alternating operations, e.g. (+3, -1)."""
    terms = [start]
    for i in range(shown - 1):
        terms.append(terms[-1] + ops[i % len(ops)])
    nxt = terms[-1] + ops[(shown - 1) % len(ops)]
    assert nxt > 0, "two-step next must be positive"
    d = ops[(shown - 1) % len(ops)]
    opts, ci = _opts4(nxt, nxt + 2, nxt - 2, nxt + 3, seed)
    op_en = " then ".join(("+%d" % o) if o > 0 else ("%d" % o) for o in ops)
    return concept_q(
        "What comes next? %s" % _row_str(terms),
        "ما العدد التالي؟ %s" % _row_str(terms),
        opts, ci, skill,
        "The steps go up and down in a repeating way — find the two steps.",
        "الخطوات تصعد وتنزل بطريقة متكررة — ابحث عن الخطوتين.",
        "The steps repeat (%s), so %d comes next." % (op_en, nxt),
        "الخطوات تتكرر (%s)، إذن %d يأتي بعد ذلك." % (op_en, nxt))


def next_interleaved_q(odd_seq, even_seq, skill, seed, shown=6):
    """Odd positions follow odd_seq, even positions follow even_seq."""
    terms = []
    for i in range(shown):
        terms.append(odd_seq[i // 2] if i % 2 == 0 else even_seq[i // 2])
    if shown % 2 == 0:
        nxt = odd_seq[shown // 2]
    else:
        nxt = even_seq[shown // 2]
    opts, ci = _opts4(nxt, nxt + 1, nxt + 10, nxt - 1, seed)
    return concept_q(
        "What comes next? %s" % _row_str(terms),
        "ما العدد التالي؟ %s" % _row_str(terms),
        opts, ci, skill,
        "Look at the numbers in places 1, 3, 5... and then in places 2, 4, 6... — two sequences are mixed together.",
        "انظر إلى الأعداد في المواضع 1 و 3 و 5... ثم في المواضع 2 و 4 و 6... — تسلسلان مختلطان معاً.",
        "The odd places are %s and the even places are %s, so %d comes next."
        % (_row_str(odd_seq), _row_str(even_seq), nxt),
        "المواضع الفردية هي %s والمواضع الزوجية هي %s، إذن %d يأتي بعد ذلك."
        % (_row_str(odd_seq), _row_str(even_seq), nxt))


def next_fib_q(terms, skill, seed):
    """Each term (from the 3rd) is the sum of the two before it."""
    assert len(terms) >= 3
    for i in range(2, len(terms)):
        assert terms[i] == terms[i - 1] + terms[i - 2], "not Fibonacci-like"
    nxt = terms[-1] + terms[-2]
    opts, ci = _opts4(nxt, nxt + 1, nxt - 1, nxt + 2, seed)
    return concept_q(
        "What comes next? %s" % _row_str(terms),
        "ما العدد التالي؟ %s" % _row_str(terms),
        opts, ci, skill,
        "Each number is the sum of the two numbers before it.",
        "كل عدد هو مجموع العددين اللذين قبله.",
        "%d + %d = %d, so %d comes next." % (terms[-2], terms[-1], nxt, nxt),
        "%d + %d = %d، إذن %d يأتي بعد ذلك." % (terms[-2], terms[-1], nxt, nxt))


def odd_one_num_q(options_nums, correct, rule_en, rule_ar, skill, seed):
    """options_nums: 4 numbers, exactly one breaks the stated rule."""
    assert str(correct) in [str(x) for x in options_nums]
    others = [str(x) for x in options_nums if str(x) != str(correct)]
    opts, ci = _place(others, str(correct), seed)
    return concept_q(
        "Which number is different? %s" % rule_en,
        "أي عدد مختلف؟ %s" % rule_ar,
        opts, ci, skill,
        "Check each number against the rule, one by one.",
        "تحقق من كل عدد مع القاعدة، واحداً واحداً.",
        "%s is the different one." % correct,
        "%s هو المختلف." % correct)


def most_common_q(row, skill, seed):
    from collections import Counter
    c = Counter(row)
    correct, n = c.most_common(1)[0]
    assert list(c.values()).count(n) == 1, "most common not unique in %s" % row
    ds = [str(x) for x in SYMBOLS if str(x) != str(correct)][:3]
    opts, ci = _place(ds, str(correct), seed)
    return concept_q(
        "Look at this row: %s. Which shape appears the most?" % _row_str(row),
        "انظر إلى هذا الصف: %s. أي شكل يظهر أكثر؟" % _row_str(row),
        opts, ci, skill,
        "Count each shape, then compare the counts.",
        "عُدّ كل شكل، ثم قارن الأعداد.",
        "%s appears %d times — more than any other shape." % (correct, n),
        "%s يظهر %d مرات — أكثر من أي شكل آخر." % (correct, n))


def row_most_q(rows, target, name_en, name_ar, skill, seed):
    """Which row has the most `target`? Options are row numbers."""
    counts = [sum(1 for x in row if x == target) for row in rows]
    assert counts.count(max(counts)) == 1, "no unique max row: %s" % counts
    correct = counts.index(max(counts)) + 1
    others = [n for n in (1, 2, 3) if n != correct]
    opts, ci = _opts3(correct, others[0], others[1], seed)
    lines_en = "  ".join("Row %d: %s" % (i + 1, _row_str(row))
                         for i, row in enumerate(rows))
    lines_ar = "  ".join("الصف %d: %s" % (i + 1, _row_str(row))
                         for i, row in enumerate(rows))
    return concept_q(
        "Which row has the most %s? %s" % (name_en, lines_en),
        "أي صف فيه أكبر عدد من %s؟ %s" % (name_ar, lines_ar),
        opts, ci, skill,
        "Count the %s in each row, then compare." % name_en,
        "عُدّ %s في كل صف، ثم قارن." % name_ar,
        "Row %d has %d %s — the most." % (correct, max(counts), name_en),
        "الصف %d فيه %d من %s — وهو الأكبر." % (correct, max(counts), name_ar))


def rotate_q(start, steps, skill, seed):
    correct = _rotate(start, steps)
    ds = [d for d in DIRS if d != correct]
    opts, ci = _place(ds, correct, seed)
    turn_en = {1: "1 quarter-turn", 2: "2 quarter-turns (a half turn)",
               3: "3 quarter-turns"}[steps]
    turn_ar = {1: "ربع دورة واحدة", 2: "ربعا دورة (نصف دورة)",
               3: "ثلاثة أرباع دورة"}[steps]
    return concept_q(
        "The arrow %s turns %s clockwise. Which way does it point now?"
        % (start, turn_en),
        "السهم %s يدور %s مع عقارب الساعة. إلى أي اتجاه يشير الآن؟"
        % (start, turn_ar),
        opts, ci, skill,
        "A quarter-turn clockwise moves the arrow one step round: up, right, down, left.",
        "ربع الدورة مع عقارب الساعة يحرّك السهم خطوة واحدة: أعلى، يمين، أسفل، يسار.",
        "After %s clockwise, %s points %s." % (turn_en, start, correct),
        "بعد %s مع عقارب الساعة، يشير %s إلى %s." % (turn_ar, start, correct))


def rotate_twice_q(start, steps1, steps2, skill, seed):
    mid = _rotate(start, steps1)
    correct = _rotate(mid, steps2)
    ds = [d for d in DIRS if d != correct]
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "The arrow %s turns %d quarter-turn%s clockwise, then %d more. "
        "Which way does it point now?"
        % (start, steps1, "" if steps1 == 1 else "s", steps2),
        "السهم %s يدور %d ربع دورة مع عقارب الساعة، ثم %d أخرى. "
        "إلى أي اتجاه يشير الآن؟" % (start, steps1, steps2),
        opts, ci, skill,
        "Do the turns one at a time: first turn, then the second turn.",
        "نفّذ الدورات واحدة تلو الأخرى: الدورة الأولى، ثم الدورة الثانية.",
        "After the first turn it points %s, after the second it points %s."
        % (mid, correct),
        "بعد الدورة الأولى يشير إلى %s، وبعد الثانية يشير إلى %s."
        % (mid, correct))


def mirror_q(sym, skill, seed):
    correct = _mirror(sym)
    pool = [LEFT, RIGHT, UP, DOWN, HALF_L, HALF_R]
    ds = [str(x) for x in pool if str(x) != correct][:3]
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "The shape %s stands in front of a mirror. What does its mirror image look like?"
        % sym,
        "الشكل %s يقف أمام مرآة. كيف يبدو انعكاسه في المرآة؟" % sym,
        opts, ci, skill,
        "A mirror swaps left and right, but not up and down.",
        "المرآة تبدّل اليمين واليسار، لكنها لا تبدّل الأعلى والأسفل.",
        "In the mirror, %s looks like %s." % (sym, correct),
        "في المرآة، يبدو %s مثل %s." % (sym, correct))


def mirror_twice_q(sym, skill, seed):
    correct = _mirror(_mirror(sym))
    assert correct == sym, "double mirror must return the original"
    pool = [LEFT, RIGHT, UP, DOWN, HALF_L, HALF_R]
    ds = [str(x) for x in pool if str(x) != correct][:3]
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "The shape %s is mirrored, then the mirror image is mirrored again. "
        "What do you see at the end?" % sym,
        "الشكل %s انعكس في المرآة، ثم انعكس الانعكاس مرة أخرى. "
        "ماذا ترى في النهاية؟" % sym,
        opts, ci, skill,
        "A mirror swaps left and right — so mirroring twice swaps them back.",
        "المرآة تبدّل اليمين واليسار — إذن الانعكاس مرتين يعيدهما كما كانا.",
        "Mirroring twice brings the shape back to %s." % correct,
        "الانعكاس مرتين يعيد الشكل إلى %s." % correct)


def mirror_rotate_q(sym, steps, skill, seed):
    mirrored = _mirror(sym)
    assert mirrored in DIRS, "mirrored %s cannot rotate" % sym
    correct = _rotate(mirrored, steps)
    ds = [d for d in DIRS if d != correct]
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "The shape %s is mirrored, then turned %d quarter-turn%s clockwise. "
        "Which way does it point now?"
        % (sym, steps, "" if steps == 1 else "s"),
        "الشكل %s انعكس في المرآة، ثم دار %d ربع دورة مع عقارب الساعة. "
        "إلى أي اتجاه يشير الآن؟" % (sym, steps),
        opts, ci, skill,
        "First mirror it (left and right swap), then turn it.",
        "انعكسه أولاً (اليمين واليسار يتبدلان)، ثم أدره.",
        "Mirrored, %s becomes %s; turned %d quarter-turn%s it points %s."
        % (sym, _mirror(sym), steps, "" if steps == 1 else "s", correct),
        "بعد الانعكاس يصبح %s هو %s؛ وبعد الدوران %d ربع دورة يشير إلى %s."
        % (sym, _mirror(sym), steps, correct))


def symmetry_q(syms, correct, skill, seed, which="same"):
    """Exactly one of syms is (or is not) mirror-symmetric left-right."""
    ds = [str(x) for x in syms if str(x) != str(correct)]
    opts, ci = _place(ds, str(correct), seed)
    if which == "same":
        text_en = "Which shape looks the same in a mirror?"
        text_ar = "أي شكل يبدو كما هو في المرآة؟"
        hint_en = "A mirror swaps left and right — which shape has a left side just like its right side?"
        hint_ar = "المرآة تبدّل اليمين واليسار — أي شكل جانبه الأيسر مثل جانبه الأيمن؟"
        exp_en = "%s looks the same in a mirror — its left and right sides match." % correct
        exp_ar = "%s يبدو كما هو في المرآة — جانبه الأيسر يطابق جانبه الأيمن." % correct
    else:
        text_en = "Which shape does NOT look the same in a mirror?"
        text_ar = "أي شكل لا يبدو كما هو في المرآة؟"
        hint_en = "Look for a shape whose left side is different from its right side."
        hint_ar = "ابحث عن شكل جانبه الأيسر مختلف عن جانبه الأيمن."
        exp_en = "%s does not look the same in a mirror — its two sides are different." % correct
        exp_ar = "%s لا يبدو كما هو في المرآة — جانباه مختلفان." % correct
    return concept_q(text_en, text_ar, opts, ci, skill, hint_en, hint_ar,
                     exp_en, exp_ar)


def logic_tallest_q(names, skill, seed, ask="tallest"):
    """names ordered tallest -> shortest."""
    assert len(names) == 4
    taller = names[0]
    lines_en = ". ".join("%s is taller than %s" % (names[i], names[i + 1])
                         for i in range(3)) + "."
    lines_ar = ". ".join("%s أطول من %s" % (names[i], names[i + 1])
                         for i in range(3)) + "."
    if ask == "tallest":
        correct = names[0]
        q_en, q_ar = "Who is the tallest?", "من الأطول؟"
        exp_en = "%s is taller than %s, who is taller than %s, who is taller than %s — so %s is the tallest." % (names[0], names[1], names[2], names[3], names[0])
        exp_ar = "%s أطول من %s، وهو أطول من %s، وهو أطول من %s — إذن %s هو الأطول." % (names[0], names[1], names[2], names[3], names[0])
    elif ask == "shortest":
        correct = names[-1]
        q_en, q_ar = "Who is the shortest?", "من الأقصر؟"
        exp_en = "%s is shorter than %s, who is shorter than %s, who is shorter than %s — so %s is the shortest." % (names[-1], names[-2], names[-3], names[0], names[-1])
        exp_ar = "%s أقصر من %s، وهو أقصر من %s، وهو أقصر من %s — إذن %s هو الأقصر." % (names[-1], names[-2], names[-3], names[0], names[-1])
    else:  # second tallest
        correct = names[1]
        q_en, q_ar = "Who is the second tallest?", "من الثاني في الطول؟"
        exp_en = "%s is the tallest, so the next one down, %s, is the second tallest." % (names[0], names[1])
        exp_ar = "%s هو الأطول، إذن الذي يليه %s هو الثاني في الطول." % (names[0], names[1])
    opts, ci = _place([n for n in names if n != correct], correct, seed)
    return concept_q("%s %s" % (lines_en, q_en), "%s %s" % (lines_ar, q_ar),
                     opts, ci, skill,
                     "Line them up from tallest to shortest in your head.",
                     "رتّبهم في رأسك من الأطول إلى الأقصر.",
                     exp_en, exp_ar)


def logic_box_q(shape, box, other_box, skill, seed):
    # 3 options: the right box, the other box, and a third box letter.
    third = "C" if box != "C" and other_box != "C" else "D"
    opts, ci = _opts3(box, other_box, third, seed)
    return concept_q(
        "Every %s goes in box %s. This shape is a %s. Which box does it go in?"
        % (shape, box, shape),
        "كل %s يذهب إلى الصندوق %s. هذا الشكل هو %s. إلى أي صندوق يذهب؟"
        % (shape, box, shape),
        opts, ci, skill,
        "The rule says every %s goes in box %s — and this shape is a %s."
        % (shape, box, shape),
        "القاعدة تقول إن كل %s يذهب إلى الصندوق %s — وهذا الشكل هو %s."
        % (shape, box, shape),
        "This shape is a %s, so it goes in box %s." % (shape, box),
        "هذا الشكل هو %s، إذن يذهب إلى الصندوق %s." % (shape, box))


def logic_chain_q(chain, skill, seed):
    """chain: list of shapes; 'If X then Y' links; ask the Nth shape."""
    assert len(chain) >= 3
    links_en = ", ".join("if %s then %s" % (chain[i], chain[i + 1])
                         for i in range(len(chain) - 1))
    links_ar = "، ".join("إذا كان %s فالتالي %s" % (chain[i], chain[i + 1])
                         for i in range(len(chain) - 1))
    correct = chain[-1]
    ds = [str(x) for x in SYMBOLS if str(x) != correct][:3]
    opts, ci = _place(ds, correct, seed)
    nth = {3: "third", 4: "fourth", 5: "fifth"}[len(chain)]
    nth_ar = {3: "الثالث", 4: "الرابع", 5: "الخامس"}[len(chain)]
    return concept_q(
        "The rule is: %s. The first shape is %s. What is the %s shape?"
        % (links_en, chain[0], nth),
        "القاعدة هي: %s. الشكل الأول هو %s. ما الشكل %s؟"
        % (links_ar, chain[0], nth_ar),
        opts, ci, skill,
        "Follow the chain one link at a time.",
        "اتبع السلسلة حلقة حلقة.",
        "The chain goes %s, so the %s shape is %s."
        % (_row_str(chain), nth, correct),
        "السلسلة هي %s، إذن الشكل %s هو %s."
        % (_row_str(chain), nth_ar, correct))


def logic_rule_breaker_q(box, rule_en, rule_ar, good, bad, skill, seed):
    """Which number can never be in the box (it breaks the rule)?"""
    opts, ci = _opts4(bad, good[0], good[1], good[2], seed)
    return concept_q(
        "Box %s holds only %s. Which number can NEVER be in box %s?"
        % (box, rule_en, box),
        "الصندوق %s يحتوي فقط على %s. أي عدد لا يمكن أن يكون في الصندوق %s أبداً؟"
        % (box, rule_ar, box),
        opts, ci, skill,
        "Check each number: does it fit the rule?",
        "تحقق من كل عدد: هل يناسب القاعدة؟",
        "%s does not fit the rule, so it can never be in box %s." % (bad, box),
        "%s لا يناسب القاعدة، إذن لا يمكن أن يكون في الصندوق %s أبداً." % (bad, box))


def logic_boxes_q(box_a, box_b, moved, skill, seed):
    """box_a/box_b: shape lists; `moved` moves from A to B. Which shapes
    are in box B now? Options are shape rows."""
    assert moved in box_a
    new_b = box_b + [moved]
    correct = _row_str(new_b)
    distractors = [
        _row_str(box_a),
        _row_str(box_a + box_b),
        _row_str([s for s in box_a if s != moved] + box_b),
    ]
    assert correct not in distractors, "box distractors collide"
    opts, ci = _place(distractors, correct, seed)
    return concept_q(
        "Box A has %s. Box B has %s. The %s moves to box B. "
        "Which shapes are in box B now?"
        % (_row_str(box_a), _row_str(box_b), moved),
        "الصندوق A فيه %s. والصندوق B فيه %s. انتقل %s إلى الصندوق B. "
        "ما الأشكال الموجودة في الصندوق B الآن؟"
        % (_row_str(box_a), _row_str(box_b), moved),
        opts, ci, skill,
        "Box B keeps its own shapes and gains the one that moved.",
        "الصندوق B يحتفظ بأشكاله ويضيف الشكل الذي انتقل إليه.",
        "Box B now has %s." % correct,
        "الصندوق B فيه الآن %s." % correct)


def path_q(grid, start, moves, skill, seed):
    """grid: 3x3 symbols; start: (r, c); moves: [(dr, dc, name_en, name_ar)].
    Ask which shape is reached."""
    r, c = start
    names_en, names_ar = [], []
    for dr, dc, ne, na in moves:
        r += dr
        c += dc
        assert 0 <= r < 3 and 0 <= c < 3, "path leaves the grid"
        names_en.append(ne)
        names_ar.append(na)
    correct = str(grid[r][c])
    pool = [str(grid[i][j]) for i in range(3) for j in range(3)
            if str(grid[i][j]) != correct]
    ds = pool[:3]
    opts, ci = _place(ds, correct, seed)
    grid_en = " / ".join("Row %d: %s" % (i + 1, _row_str(grid[i]))
                         for i in range(3))
    grid_ar = " / ".join("الصف %d: %s" % (i + 1, _row_str(grid[i]))
                         for i in range(3))
    move_en = ", then ".join(names_en)
    move_ar = "، ثم ".join(names_ar)
    start_sym = grid[start[0]][start[1]]
    return concept_q(
        "Look at the maze. %s Start at %s. Go %s. Which shape do you reach?"
        % (grid_en, start_sym, move_en),
        "انظر إلى المتاهة. %s ابدأ من %s. اذهب %s. إلى أي شكل تصل؟"
        % (grid_ar, start_sym, move_ar),
        opts, ci, skill,
        "Move step by step on the grid — do not jump.",
        "تحرك خطوة خطوة على الشبكة — لا تقفز.",
        "Following the moves, you land on %s." % correct,
        "باتباع الحركات، تصل إلى %s." % correct)


def path_steps_q(moves_desc_en, moves_desc_ar, n_steps, skill, seed):
    opts, ci = _opts4(n_steps, n_steps + 1, n_steps + 2,
                      max(1, n_steps - 1), seed)
    return concept_q(
        "The path goes: %s. How many steps is it?" % moves_desc_en,
        "المسار يذهب: %s. كم عدد خطواته؟" % moves_desc_ar,
        opts, ci, skill,
        "Count every step in the path.",
        "عُدّ كل خطوة في المسار.",
        "The path has %d steps." % n_steps,
        "المسار فيه %d خطوات." % n_steps)


def shortest_q(a_steps, b_steps, skill, seed):
    correct = min(a_steps, b_steps)
    opts, ci = _opts4(correct, correct + 1, correct + 2,
                      max(1, correct - 1), seed)
    return concept_q(
        "Path A takes %d steps. Path B takes %d steps. "
        "How many steps does the shorter path take?" % (a_steps, b_steps),
        "المسار A يستغرق %d خطوات. والمسار B يستغرق %d خطوات. "
        "كم عدد خطوات المسار الأقصر؟" % (a_steps, b_steps),
        opts, ci, skill,
        "The shorter path is the one with fewer steps.",
        "المسار الأقصر هو الذي فيه خطوات أقل.",
        "The shorter path takes %d steps." % correct,
        "المسار الأقصر يستغرق %d خطوات." % correct)


def same_rule_q(rows, correct_idx, rule_en, rule_ar, skill, seed):
    """Which row follows the same rule? rows: list of number rows."""
    correct = _row_str(rows[correct_idx])
    ds = [_row_str(r) for i, r in enumerate(rows) if i != correct_idx]
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "Which row follows the same rule (%s)?" % rule_en,
        "أي صف يتبع نفس القاعدة (%s)؟" % rule_ar,
        opts, ci, skill,
        "Check the steps between the numbers in each row.",
        "تحقق من الخطوات بين الأعداد في كل صف.",
        "The row %s follows the rule." % correct,
        "الصف %s يتبع القاعدة." % correct)


def same_pattern_q(rows, correct_idx, skill, seed):
    correct = _row_str(rows[correct_idx])
    ds = [_row_str(r) for i, r in enumerate(rows) if i != correct_idx]
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "Which row has the same pattern as the first row?",
        "أي صف له نفس نمط الصف الأول؟",
        opts, ci, skill,
        "Compare how the shapes repeat in each row.",
        "قارن كيف تتكرر الأشكال في كل صف.",
        "The row %s has the same repeating pattern." % correct,
        "الصف %s له نفس النمط المتكرر." % correct)


def same_order_q(row, correct_row, distractors, skill, seed):
    correct = _row_str(correct_row)
    ds = [_row_str(d) for d in distractors]
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "Which row is in the same order as %s?" % _row_str(row),
        "أي صف بنفس ترتيب %s؟" % _row_str(row),
        opts, ci, skill,
        "Compare the shapes one by one, from the left.",
        "قارن الأشكال واحداً واحداً، من اليسار.",
        "The row %s is in the same order." % correct,
        "الصف %s بنفس الترتيب." % correct)


def reverse_q(row, skill, seed):
    correct = _row_str(list(reversed(row)))
    perms = [
        _row_str([row[1], row[0], row[2]]),
        _row_str([row[2], row[1], row[0]]) if False else _row_str(row),
        _row_str([row[0], row[2], row[1]]),
    ]
    ds = [p for p in perms if p != correct][:3]
    assert len(ds) == 3
    opts, ci = _place(ds, correct, seed)
    return concept_q(
        "Which row is the reverse of %s?" % _row_str(row),
        "أي صف هو عكس %s؟" % _row_str(row),
        opts, ci, skill,
        "The reverse row starts with the last shape and ends with the first.",
        "الصف المعكوس يبدأ بالشكل الأخير وينتهي بالشكل الأول.",
        "The reverse of %s is %s." % (_row_str(row), correct),
        "عكس %s هو %s." % (_row_str(row), correct))


def missing_num_q(terms, gap_pos, skill, seed):
    """Arithmetic progression with one term hidden."""
    assert len(terms) >= 3
    d = terms[1] - terms[0]
    for i in range(1, len(terms)):
        assert terms[i] - terms[i - 1] == d, "not an AP"
    correct = terms[gap_pos]
    shown = list(terms)
    shown[gap_pos] = "__"
    opts, ci = _opts4(correct, correct + 1, correct - 1, correct + d, seed)
    return concept_q(
        "What is the missing number? %s" % _row_str(shown),
        "ما العدد المفقود؟ %s" % _row_str(shown),
        opts, ci, skill,
        "The numbers grow by the same amount each step.",
        "الأعداد تزيد بنفس المقدار في كل خطوة.",
        "Each step adds %d, so the missing number is %d." % (d, correct),
        "كل خطوة تضيف %d، إذن العدد المفقود هو %d." % (d, correct))


def not_belong_q(options_nums, correct, skill, seed):
    """options_nums follow a rule except `correct`."""
    others = [str(x) for x in options_nums if str(x) != str(correct)]
    opts, ci = _place(others, str(correct), seed)
    return concept_q(
        "Which number does NOT belong in %s?" % _row_str(options_nums),
        "أي عدد لا ينتمي إلى %s؟" % _row_str(options_nums),
        opts, ci, skill,
        "Look for the rule the other numbers follow.",
        "ابحث عن القاعدة التي تتبعها الأعداد الأخرى.",
        "%s does not follow the rule the others follow." % correct,
        "%s لا يتبع القاعدة التي تتبعها الأعداد الأخرى." % correct)


# ================================================================ REGION 1
def region1():
    r = 1
    sk = "memory_recall"
    s01 = quiz_stage(r, 1, [
        recall_q([TRI, CIR, SQR, STAR], 2, sk, 1),
        recall_q([CIR, SQR, STAR, DIA], 4, sk, 2),
        recall_q([SQR, STAR, TRI, CIR], 1, sk, 3),
        recall_q([STAR, DIA, CIR, TRI], 3, sk, 4),
    ], [sk])
    s02 = puzzle_stage(r, 2,
                       [[TRI, CIR], [TRI, TRI, CIR], [TRI, CIR, TRI, SQR],
                        [TRI, CIR, SQR, STAR]],
                       TRI, "triangles", "المثلثات", [sk, "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        recall_num_q([4, 7, 2, 9], 3, sk, 5),
        recall_num_q([3, 8, 5, 1], 2, sk, 6),
        recall_num_q([9, 2, 6, 4], 4, sk, 7),
        recall_num_q([5, 1, 8, 3], 1, sk, 8),
    ], [sk])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "A", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        recall_q([TRI, CIR, SQR, STAR, DIA], 5, sk, 9),
        count_q([TRI, CIR, TRI, SQR, TRI], TRI, "triangles", "المثلثات", sk, 10),
        recall_q([CIR, SQR, STAR, TRI], 4, sk, 11),
        recall_num_q([7, 3, 9, 2, 6], 2, sk, 12),
    ], [sk, "visual_memory"])
    s06 = quiz_stage(r, 6, [
        same_order_q([2, 4, 6], [2, 4, 6],
                     [[6, 4, 2], [4, 2, 6], [2, 6, 4]], "visual_memory", 13),
        same_order_q([TRI, CIR, SQR], [TRI, CIR, SQR],
                     [[SQR, CIR, TRI], [CIR, TRI, SQR], [TRI, SQR, CIR]],
                     "visual_memory", 14),
        reverse_q([TRI, CIR, SQR], "visual_memory", 15),
        same_order_q([3, 1, 4], [3, 1, 4],
                     [[4, 1, 3], [1, 3, 4], [3, 4, 1]], "visual_memory", 16),
    ], ["visual_memory", "memory_reasoning"])
    s07 = puzzle_stage(r, 7,
                       [[CIR, TRI, CIR, SQR], [CIR, CIR, TRI],
                        [CIR, TRI, SQR, STAR, DIA, CIR]],
                       CIR, "circles", "الدوائر",
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup_row=(2, [CIR, CIR, TRI]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "A", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        recall_num_q([8, 3, 6, 1], 2, sk, 17),
        recall_q([DIA, STAR, CIR, SQR], 3, sk, 18),
        count_q([STAR, TRI, STAR, CIR, STAR], STAR, "stars", "النجوم", sk, 19),
        recall_num_q([2, 9, 4, 7], 4, sk, 20),
    ], [sk, "visual_memory"])
    s10 = quiz_stage(r, 10, [
        recall_q([TRI, CIR, SQR, STAR, DIA, DOT], 5, sk, 21),
        recall_num_q([3, 8, 1, 6, 4, 9], 3, sk, 22),
        count_q([CIR, TRI, CIR, SQR, CIR, STAR], CIR, "circles", "الدوائر", sk, 23),
        after_q([TRI, CIR, SQR, TRI], CIR, sk, 24),
    ], [sk, "visual_memory"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
def region2():
    r = 2
    sk = "pattern_recognition"
    s01 = quiz_stage(r, 1, [
        next_cycle_q([TRI, CIR, SQR], 5, sk, 1),
        next_cycle_q([STAR, DIA], 4, sk, 2),
        next_cycle_q([CIR, TRI], 5, sk, 3),
        next_cycle_q([2, 5], 4, sk, 4),
    ], [sk])
    s02 = puzzle_stage(r, 2,
                       [[CIR, TRI], [CIR, CIR, TRI], [CIR, TRI, CIR, SQR],
                        [CIR, TRI, SQR, STAR]],
                       CIR, "circles", "الدوائر", [sk, "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        next_ap_q(2, 2, sk, 5),
        next_ap_q(3, 3, sk, 6),
        next_ap_q(10, -2, sk, 7),
        next_ap_q(5, 5, sk, 8),
    ], [sk, "sequence_completion"])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "A", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        next_cycle_q([SQR, STAR, TRI], 5, sk, 9),
        next_ap_q(4, 3, sk, 10),
        next_cycle_q([CIR, CIR, TRI], 5, sk, 11),
        next_ap_q(20, -2, sk, 12),
    ], [sk, "sequence_completion"])
    s06 = quiz_stage(r, 6, [
        same_rule_q([[2, 4, 6, 8], [10, 12, 14], [10, 13, 16], [8, 10, 11]],
                    1, "add 2 each time", "أضف 2 في كل مرة", "pattern_reasoning", 13),
        same_pattern_q([[TRI, CIR, TRI, CIR], [SQR, STAR, SQR, STAR],
                        [SQR, SQR, STAR, STAR], [TRI, TRI, CIR, CIR]],
                       1, "pattern_reasoning", 14),
        missing_q([TRI, SQR, TRI, SQR], 4, 2, sk, 15),
        same_rule_q([[5, 10, 15, 20], [3, 6, 9, 12], [4, 8, 12, 16], [2, 5, 8, 11]],
                    0, "add 5 each time", "أضف 5 في كل مرة", "pattern_reasoning", 16),
    ], ["pattern_reasoning", sk])
    s07 = puzzle_stage(r, 7,
                       [[CIR, TRI, CIR, SQR], [CIR, CIR, TRI],
                        [CIR, TRI, SQR, STAR, DIA]],
                       CIR, "circles", "الدوائر",
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup_row=(2, [CIR, CIR, TRI]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "B", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        next_ap_q(1, 2, sk, 17),
        next_cycle_q([STAR, TRI, CIR], 5, sk, 18),
        next_ap_q(30, -5, sk, 19),
        next_cycle_q([SQR, SQR, CIR], 5, sk, 20),
    ], [sk, "sequence_completion"])
    s10 = quiz_stage(r, 10, [
        next_twostep_q(2, (3, -1), sk, 21),
        next_twostep_q(1, (2, 5), sk, 22),
        next_cycle_q([TRI, CIR, SQR, STAR], 7, sk, 23),
        next_ap_q(7, 7, sk, 24),
    ], [sk, "sequence_completion", "multi_step_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    sk = "sequence_completion"
    s01 = quiz_stage(r, 1, [
        next_ap_q(3, 2, sk, 1),
        next_ap_q(4, 4, sk, 2),
        next_ap_q(10, 10, sk, 3),
        next_ap_q(15, -3, sk, 4),
    ], [sk])
    s02 = puzzle_stage(r, 2,
                       [[STAR, TRI], [STAR, STAR, TRI], [STAR, TRI, STAR, CIR],
                        [STAR, TRI, CIR, SQR]],
                       STAR, "stars", "النجوم", [sk, "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        next_ap_q(2, 3, sk, 5),
        next_ap_q(6, 6, sk, 6),
        next_ap_q(25, -5, sk, 7),
        next_ap_q(7, 7, sk, 8),
    ], [sk])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "A", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        next_ap_q(9, 3, sk, 9),
        next_ap_q(3, 3, sk, 10),
        next_ap_q(20, -4, sk, 11),
        next_ap_q(11, 2, sk, 12),
    ], [sk])
    s06 = quiz_stage(r, 6, [
        same_rule_q([[2, 5, 8, 11], [2, 5, 9, 12], [4, 8, 11, 14], [1, 4, 8, 11]],
                    0, "add 3 each time", "أضف 3 في كل مرة", "sequence_reasoning", 13),
        not_belong_q([2, 4, 6, 9, 10], 9, "sequence_reasoning", 14),
        same_rule_q([[5, 10, 15, 20], [5, 10, 14, 19], [6, 11, 16, 20],
                     [10, 20, 25, 30]],
                    0, "count by 5s", "العدّ بالخمسات", "sequence_reasoning", 15),
        missing_num_q([3, 6, 9, 12], 2, sk, 16),
    ], ["sequence_reasoning", sk])
    s07 = puzzle_stage(r, 7,
                       [[STAR, TRI, STAR, CIR], [STAR, TRI, CIR],
                        [STAR, TRI, STAR, CIR, STAR, SQR]],
                       STAR, "stars", "النجوم",
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup_row=(3, [STAR, TRI, STAR, CIR, STAR, SQR]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "B", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        next_ap_q(14, 3, sk, 17),
        next_ap_q(6, 5, sk, 18),
        next_ap_q(30, -6, sk, 19),
        next_ap_q(8, 3, sk, 20),
    ], [sk])
    s10 = quiz_stage(r, 10, [
        next_interleaved_q([1, 2, 3, 4], [10, 11, 12, 13], sk, 21),
        next_interleaved_q([5, 6, 7, 8], [20, 21, 22, 23], sk, 22),
        next_twostep_q(3, (4, -2), sk, 23),
        next_fib_q([1, 1, 2, 3, 5], sk, 24),
    ], [sk, "multi_step_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    sk = "mirror_reasoning"
    s01 = quiz_stage(r, 1, [
        mirror_q(LEFT, sk, 1),
        mirror_q(RIGHT, sk, 2),
        mirror_q(UP, sk, 3),
        mirror_q(DOWN, sk, 4),
    ], [sk])
    s02 = puzzle_stage(r, 2,
                       [[SQR, TRI], [SQR, SQR, TRI], [SQR, TRI, SQR, CIR],
                        [SQR, TRI, CIR, STAR]],
                       SQR, "squares", "المربعات", [sk, "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        mirror_q(HALF_L, sk, 5),
        mirror_q(HALF_R, sk, 6),
        symmetry_q([TRI, HALF_L, HALF_R, LEFT], TRI, sk, 7, "same"),
        symmetry_q([TRI, CIR, SQR, HALF_L], HALF_L, sk, 8, "not"),
    ], [sk, "symmetry"])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "B", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        mirror_q(LEFT, sk, 9),
        mirror_q(UP, sk, 10),
        mirror_q(HALF_R, sk, 11),
        mirror_q(RIGHT, sk, 12),
    ], [sk])
    s06 = quiz_stage(r, 6, [
        symmetry_q([CIR, HALF_L, HALF_R, LEFT], CIR, "symmetry", 13, "same"),
        mirror_q(RIGHT, sk, 14),
        concept_q(
            "Which pair are mirror images of each other?",
            "أي زوجين هما انعكاسا بعضهما في المرآة؟",
            *_opts4("◀ ▶", "▲ ▼", "● ■", "★ ◆", 15),
            "mirror_reasoning",
            "A mirror swaps left and right — look for a pair that swaps sides.",
            "المرآة تبدّل اليمين واليسار — ابحث عن زوج يتبادل الجانبين.",
            "◀ and ▶ are mirror images: left becomes right and right becomes left.",
            "◀ و ▶ انعكاسان لبعضهما: اليسار يصبح يميناً واليمين يصبح يساراً."),
        mirror_q(DOWN, sk, 16),
    ], [sk, "symmetry"])
    s07 = puzzle_stage(r, 7,
                       [[SQR, TRI, SQR, CIR], [SQR, SQR, TRI],
                        [SQR, TRI, SQR, CIR, SQR, STAR]],
                       SQR, "squares", "المربعات",
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup_row=(1, [SQR, TRI, SQR, CIR]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "C", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        mirror_q(HALF_L, sk, 17),
        mirror_q(RIGHT, sk, 18),
        symmetry_q([TRI, HALF_L, HALF_R, LEFT], TRI, sk, 19, "same"),
        mirror_q(DOWN, sk, 20),
    ], [sk, "symmetry"])
    s10 = quiz_stage(r, 10, [
        mirror_rotate_q(LEFT, 1, sk, 21),
        mirror_twice_q(HALF_L, sk, 22),
        mirror_rotate_q(RIGHT, 2, sk, 23),
        mirror_q(HALF_L, sk, 24),
    ], [sk, "symmetry", "multi_step_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    sk = "rotation"
    s01 = quiz_stage(r, 1, [
        rotate_q(UP, 1, sk, 1),
        rotate_q(UP, 2, sk, 2),
        rotate_q(RIGHT, 1, sk, 3),
        rotate_q(LEFT, 1, sk, 4),
    ], [sk])
    s02 = puzzle_stage(r, 2,
                       [[DIA, TRI], [DIA, DIA, TRI], [DIA, TRI, DIA, CIR],
                        [DIA, TRI, CIR, SQR]],
                       DIA, "diamonds", "المعيّنات", [sk, "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        rotate_q(DOWN, 1, sk, 5),
        rotate_q(LEFT, 2, sk, 6),
        rotate_q(RIGHT, 3, sk, 7),
        rotate_q(UP, 3, sk, 8),
    ], [sk, "spatial_reasoning"])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "C", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        rotate_q(UP, 2, sk, 9),
        rotate_q(LEFT, 1, sk, 10),
        rotate_q(RIGHT, 2, sk, 11),
        rotate_q(DOWN, 3, sk, 12),
    ], [sk, "spatial_reasoning"])
    s06 = quiz_stage(r, 6, [
        concept_q(
            "How many quarter-turns clockwise bring ▲ back to ▲?",
            "كم ربع دورة مع عقارب الساعة تعيد ▲ إلى ▲؟",
            *_opts4(4, 1, 2, 3, 13),
            "rotation_reasoning",
            "One quarter-turn moves the arrow one step round; a full turn is 4 steps.",
            "ربع الدورة يحرّك السهم خطوة واحدة؛ والدورة الكاملة 4 خطوات.",
            "4 quarter-turns make a full turn, so ▲ points up again.",
            "4 أرباع دورة تكوّن دورة كاملة، إذن ▲ تشير إلى الأعلى مرة أخرى."),
        rotate_twice_q(UP, 1, 1, sk, 14),
        concept_q(
            "Which arrow points the opposite way to ▶?",
            "أي سهم يشير إلى الاتجاه المعاكس لـ ▶؟",
            *_opts4(LEFT, RIGHT, UP, DOWN, 15),
            "rotation_reasoning",
            "The opposite way to right is left.",
            "الاتجاه المعاكس لليمين هو اليسار.",
            "◀ points left, the opposite of ▶ pointing right.",
            "◀ يشير إلى اليسار، وهو عكس ▶ الذي يشير إلى اليمين."),
        concept_q(
            "▲ turns 90° clockwise, then 90° more. How many quarter-turns is that in total?",
            "▲ تدور 90 درجة مع عقارب الساعة، ثم 90 درجة أخرى. كم ربع دورة في المجموع؟",
            *_opts4(2, 1, 3, 4, 16),
            "rotation_reasoning",
            "Add the two turns together: 1 + 1.",
            "اجمع الدورتين معاً: 1 + 1.",
            "1 + 1 = 2 quarter-turns — a half turn, so ▲ points down.",
            "1 + 1 = 2 ربع دورة — نصف دورة، إذن ▲ تشير إلى الأسفل."),
    ], ["rotation_reasoning", sk])
    s07 = puzzle_stage(r, 7,
                       [[DIA, TRI, DIA, CIR], [DIA, DIA, TRI],
                        [DIA, TRI, DIA, CIR, DIA, SQR]],
                       DIA, "diamonds", "المعيّنات",
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup_row=(3, [DIA, TRI, DIA, CIR, DIA, SQR]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "B", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        rotate_q(RIGHT, 1, sk, 17),
        rotate_q(DOWN, 2, sk, 18),
        rotate_q(LEFT, 3, sk, 19),
        rotate_q(UP, 3, sk, 20),
    ], [sk, "spatial_reasoning"])
    s10 = quiz_stage(r, 10, [
        rotate_twice_q(UP, 1, 2, sk, 21),
        rotate_twice_q(RIGHT, 3, 1, sk, 22),
        rotate_twice_q(LEFT, 1, 1, sk, 23),
        concept_q(
            "Which single turn is the same as two 90° clockwise turns?",
            "أي دورة واحدة تساوي دورتين 90 درجة مع عقارب الساعة؟",
            *_opts4(2, 1, 3, 4, 24),
            "rotation_reasoning",
            "Count the quarter-turns: two 90° turns are 2 quarter-turns.",
            "عُدّ أرباع الدورة: دورتا 90 درجة هما ربعا دورة.",
            "Two 90° turns are 2 quarter-turns — a half turn.",
            "دورتا 90 درجة هما ربعا دورة — نصف دورة."),
    ], [sk, "spatial_reasoning", "multi_step_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    sk = "logic_reasoning"
    s01 = quiz_stage(r, 1, [
        logic_tallest_q(["A", "B", "C", "D"], sk, 1, "tallest"),
        logic_box_q(TRI, "A", "B", sk, 2),
        logic_chain_q([TRI, CIR, SQR], sk, 3),
        concept_q(
            "The star is not blue. The circle is blue. Which shape is blue?",
            "النجمة ليست زرقاء. والدائرة زرقاء. أي شكل أزرق؟",
            *_opts4(CIR, STAR, TRI, SQR, 4),
            sk,
            "The star is not blue, so the blue shape must be the other one.",
            "النجمة ليست زرقاء، إذن الشكل الأزرق هو الآخر.",
            "The circle is blue — the star is not.",
            "الدائرة زرقاء — والنجمة ليست كذلك."),
    ], [sk])
    s02 = puzzle_stage(r, 2,
                       [[TRI, CIR], [TRI, TRI, CIR], [TRI, CIR, TRI, SQR],
                        [TRI, CIR, SQR, STAR]],
                       TRI, "triangles", "المثلثات", [sk, "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        logic_tallest_q(["A", "B", "C", "D"], sk, 5, "shortest"),
        logic_box_q(STAR, "B", "A", sk, 6),
        logic_chain_q([CIR, TRI, STAR], sk, 7),
        logic_box_q(SQR, "A", "B", sk, 8),
    ], [sk])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "A", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        logic_tallest_q(["A", "B", "C", "D"], sk, 9, "tallest"),
        logic_chain_q([DIA, STAR, CIR], sk, 10),
        logic_box_q(CIR, "B", "A", sk, 11),
        concept_q(
            "The square is not in box A. The triangle is in box A. "
            "Which shape is in box A?",
            "المربع ليس في الصندوق A. والمثلث في الصندوق A. "
            "أي شكل في الصندوق A؟",
            *_opts4(TRI, SQR, CIR, STAR, 12),
            sk,
            "The square is not in box A — so look at the other shape.",
            "المربع ليس في الصندوق A — إذن انظر إلى الشكل الآخر.",
            "The triangle is in box A.",
            "المثلث في الصندوق A."),
    ], [sk])
    s06 = quiz_stage(r, 6, [
        logic_tallest_q(["A", "B", "C", "D"], sk, 13, "shortest"),
        logic_rule_breaker_q("A", "even numbers", "الأعداد الزوجية",
                             [2, 4, 8], 7, "logic_reasoning", 14),
        logic_rule_breaker_q("B", "multiples of 3", "مضاعفات العدد 3",
                             [3, 6, 9], 10, "logic_reasoning", 15),
        concept_q(
            "If it rains, the ground gets wet. The ground is wet. "
            "Did it rain for sure?",
            "إذا أمطرت السماء، يبتلّ الأرض. الأرض مبللة. "
            "هل أمطرت بالتأكيد؟",
            *_opts3("Maybe", "Yes", "No", 16),
            "logic_reasoning",
            "Something else could have made the ground wet — a hose, for example.",
            "شيء آخر كان يمكن أن يبلل الأرض — خرطوم ماء مثلاً.",
            "Maybe — the ground could be wet for another reason.",
            "ربما — قد تكون الأرض مبللة لسبب آخر."),
    ], ["logic_reasoning", sk])
    s07 = puzzle_stage(r, 7,
                       [[TRI, CIR, TRI, SQR], [TRI, TRI, CIR],
                        [TRI, CIR, TRI, SQR, TRI, STAR]],
                       TRI, "triangles", "المثلثات",
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup_row=(3, [TRI, CIR, TRI, SQR, TRI, STAR]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "B", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        logic_chain_q([STAR, DIA, TRI], sk, 17),
        logic_tallest_q(["A", "B", "C", "D"], sk, 18, "tallest"),
        logic_box_q(DIA, "A", "B", sk, 19),
        logic_rule_breaker_q("A", "even numbers", "الأعداد الزوجية",
                             [6, 8, 10], 9, "logic_reasoning", 20),
    ], [sk, "logic_reasoning"])
    s10 = quiz_stage(r, 10, [
        logic_chain_q([TRI, CIR, SQR, STAR], sk, 21),
        logic_tallest_q(["A", "B", "C", "D"], sk, 22, "second"),
        logic_boxes_q([TRI, CIR], [SQR, STAR], TRI, sk, 23),
        concept_q(
            "If a number is even it goes in box A. 6 goes in box A. "
            "7 goes in box B. Where does 10 go?",
            "إذا كان العدد زوجياً يذهب إلى الصندوق A. العدد 6 ذهب إلى الصندوق A. "
            "والعدد 7 ذهب إلى الصندوق B. أين يذهب العدد 10؟",
            *_opts3("A", "B", "C", 24),
            sk,
            "10 is even, just like 6.",
            "العدد 10 زوجي، مثل العدد 6 تماماً.",
            "10 is even, so it goes in box A.",
            "العدد 10 زوجي، إذن يذهب إلى الصندوق A."),
    ], [sk, "multi_step_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    sk = "attention"
    s01 = quiz_stage(r, 1, [
        count_q([TRI, CIR, TRI, SQR, TRI], TRI, "triangles", "المثلثات", sk, 1),
        count_q([STAR, STAR, CIR, STAR, SQR], STAR, "stars", "النجوم", sk, 2),
        count_q([CIR, TRI, CIR, CIR, SQR], CIR, "circles", "الدوائر", sk, 3),
        row_most_q([[TRI, TRI, CIR], [TRI, CIR, CIR], [CIR, CIR, CIR]],
                   TRI, "triangles", "المثلثات", sk, 4),
    ], [sk, "counting"])
    s02 = puzzle_stage(r, 2,
                       [[CIR, TRI], [CIR, CIR, TRI], [CIR, TRI, CIR, SQR],
                        [CIR, TRI, SQR, STAR]],
                       CIR, "circles", "الدوائر", [sk, "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        odd_one_num_q([4, 6, 9, 8], 9, "Three are even and one is odd.",
                      "ثلاثة أعداد زوجية وواحد فردي.", "odd_one_out", 5),
        odd_one_num_q([6, 9, 12, 10], 10, "Three are multiples of 3 and one is not.",
                      "ثلاثة أعداد من مضاعفات 3 وواحد ليس كذلك.", "odd_one_out", 6),
        concept_q(
            "Which shape is different? Three have straight sides and one is round.",
            "أي شكل مختلف؟ ثلاثة لها أضلاع مستقيمة وواحد مستدير.",
            *_opts4(CIR, TRI, SQR, DIA, 7),
            "odd_one_out",
            "Triangles, squares and diamonds all have straight sides.",
            "المثلثات والمربعات والمعينات كلها لها أضلاع مستقيمة.",
            "The circle is round — the others have straight sides.",
            "الدائرة مستديرة — أما الآخرون فلهم أضلاع مستقيمة."),
        odd_one_num_q([10, 15, 20, 12], 12, "Three are multiples of 5 and one is not.",
                      "ثلاثة أعداد من مضاعفات 5 وواحد ليس كذلك.", "odd_one_out", 8),
    ], [sk, "odd_one_out"])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "A", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        count_q([STAR, TRI, STAR, CIR, STAR, SQR], STAR, "stars", "النجوم", sk, 9),
        odd_one_num_q([3, 6, 9, 11], 11, "Three are multiples of 3 and one is not.",
                      "ثلاثة أعداد من مضاعفات 3 وواحد ليس كذلك.", "odd_one_out", 10),
        count_q([CIR, CIR, TRI, CIR, SQR], CIR, "circles", "الدوائر", sk, 11),
        row_most_q([[CIR, CIR, TRI], [CIR, TRI, TRI], [TRI, TRI, TRI]],
                   CIR, "circles", "الدوائر", sk, 12),
    ], [sk, "counting", "odd_one_out"])
    s06 = quiz_stage(r, 6, [
        not_belong_q([2, 4, 6, 9], 9, "odd_one_out", 13),
        concept_q(
            "Which row has a different number of ▲? "
            "Row 1: ▲ ▲ ●. Row 2: ▲ ● ●. Row 3: ▲ ▲ ■.",
            "أي صف فيه عدد مختلف من ▲؟ "
            "الصف 1: ▲ ▲ ●. الصف 2: ▲ ● ●. الصف 3: ▲ ▲ ■.",
            *_opts4(2, 1, 3, 4, 14),
            "attention",
            "Count the ▲ in each row and compare.",
            "عُدّ ▲ في كل صف وقارن.",
            "Row 2 has only 1 ▲, while rows 1 and 3 have 2.",
            "الصف 2 فيه ▲ واحدة فقط، بينما الصفان 1 و 3 فيهما 2."),
        count_q([TRI, CIR, SQR, CIR, STAR, CIR], CIR, "circles", "الدوائر", sk, 15),
        most_common_q([TRI, CIR, TRI, SQR, TRI, CIR], sk, 16),
    ], [sk, "counting", "odd_one_out"])
    s07 = puzzle_stage(r, 7,
                       [[CIR, TRI, CIR, SQR], [CIR, CIR, TRI],
                        [CIR, TRI, CIR, SQR, CIR, STAR]],
                       CIR, "circles", "الدوائر",
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup_row=(3, [CIR, TRI, CIR, SQR, CIR, STAR]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "B", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        count_q([DIA, TRI, DIA, CIR, DIA], DIA, "diamonds", "المعيّنات", sk, 17),
        odd_one_num_q([8, 12, 16, 15], 15, "Three are multiples of 4 and one is not.",
                      "ثلاثة أعداد من مضاعفات 4 وواحد ليس كذلك.", "odd_one_out", 18),
        most_common_q([STAR, CIR, STAR, TRI, CIR, STAR], sk, 19),
        count_q([SQR, TRI, SQR, CIR, SQR, STAR], SQR, "squares", "المربعات", sk, 20),
    ], [sk, "counting", "odd_one_out"])
    s10 = quiz_stage(r, 10, [
        count_both_q([TRI, CIR, TRI, SQR, CIR, TRI], TRI, CIR,
                     "triangles and circles", sk, 21),
        most_common_q([STAR, TRI, STAR, CIR, SQR, DIA], sk, 22),
        odd_one_num_q([5, 10, 15, 22], 22, "Three are multiples of 5 and one is not.",
                      "ثلاثة أعداد من مضاعفات 5 وواحد ليس كذلك.", "odd_one_out", 23),
        count_q([TRI, TRI, CIR, SQR, TRI, CIR, TRI], TRI, "triangles", "المثلثات", sk, 24),
    ], [sk, "counting", "odd_one_out", "multi_step_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
GRID1 = [[TRI, CIR, SQR], [STAR, DIA, DOT], [SQ2, HALF_L, HALF_R]]
GRID2 = [[CIR, STAR, TRI], [DIA, SQR, CIR], [DOT, TRI, STAR]]

R = (0, 1, "right 1", "يمين 1")
R2 = (0, 2, "right 2", "يمين 2")
D1 = (1, 0, "down 1", "أسفل 1")
D2 = (2, 0, "down 2", "أسفل 2")
L1 = (0, -1, "left 1", "يسار 1")
U1 = (-1, 0, "up 1", "أعلى 1")


def region8():
    r = 8
    sk = "path_planning"
    s01 = quiz_stage(r, 1, [
        path_q(GRID1, (0, 0), [R2], sk, 1),
        path_q(GRID1, (0, 0), [D2], sk, 2),
        path_q(GRID1, (0, 0), [R, D1], sk, 3),
        path_q(GRID1, (0, 0), [D1, R2], sk, 4),
    ], [sk])
    s02 = puzzle_stage(r, 2,
                       [[STAR, TRI], [STAR, STAR, TRI], [STAR, TRI, STAR, CIR],
                        [STAR, TRI, CIR, SQR]],
                       STAR, "stars", "النجوم", [sk, "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        path_q(GRID1, (0, 2), [D1, L1], sk, 5),
        path_q(GRID1, (2, 0), [R, U1], sk, 6),
        path_q(GRID2, (0, 0), [R2, D1], sk, 7),
        path_q(GRID1, (1, 1), [D1, R], sk, 8),
    ], [sk, "maze_reasoning"])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "A", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        path_steps_q("right, down, right", "يمين، أسفل، يمين", 3, sk, 9),
        path_q(GRID1, (0, 0), [R, D1, R], sk, 10),
        path_steps_q("down, down, right, right", "أسفل، أسفل، يمين، يمين", 4, sk, 11),
        path_q(GRID2, (2, 2), [U1, L1], sk, 12),
    ], [sk, "maze_reasoning"])
    s06 = quiz_stage(r, 6, [
        shortest_q(6, 4, sk, 13),
        path_steps_q("right 2, down 1", "يمين 2، أسفل 1", 3, sk, 14),
        shortest_q(5, 3, sk, 15),
        path_steps_q("down 1, right 2", "أسفل 1، يمين 2", 3, sk, 16),
    ], ["path_reasoning", sk])
    s07 = puzzle_stage(r, 7,
                       [[STAR, TRI, STAR, CIR], [STAR, TRI, CIR],
                        [STAR, TRI, STAR, CIR, STAR, SQR]],
                       STAR, "stars", "النجوم",
                       [sk, "fraction_recognition", "fraction_multi_step"],
                       followup_row=(3, [STAR, TRI, STAR, CIR, STAR, SQR]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "C", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        path_q(GRID1, (0, 2), [D2, L1], sk, 17),
        path_q(GRID2, (0, 0), [D1, R], sk, 18),
        path_steps_q("right, right, down, down", "يمين، يمين، أسفل، أسفل", 4, sk, 19),
        path_q(GRID1, (2, 2), [U1, U1, L1], sk, 20),
    ], [sk, "maze_reasoning"])
    s10 = quiz_stage(r, 10, [
        path_q(GRID1, (0, 0), [R, D1, R, D1], sk, 21),
        shortest_q(7, 5, sk, 22),
        path_q(GRID2, (0, 2), [D1, L1, D1], sk, 23),
        path_steps_q("right, down, left, down, right", "يمين، أسفل، يسار، أسفل، يمين",
                     5, sk, 24),
    ], [sk, "maze_reasoning", "multi_step_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    sk = "multi_step_reasoning"
    s01 = quiz_stage(r, 1, [
        recall_q([TRI, CIR, SQR, STAR, DIA], 4, "memory_recall", 1),
        next_ap_q(4, 4, "sequence_completion", 2),
        next_cycle_q([CIR, STAR, TRI], 5, "pattern_recognition", 3),
        rotate_q(UP, 2, "rotation", 4),
    ], ["memory_recall", "sequence_completion", "pattern_recognition", "rotation"])
    s02 = puzzle_stage(r, 2,
                       [[SQR, TRI], [SQR, SQR, TRI], [SQR, TRI, SQR, CIR],
                        [SQR, TRI, CIR, STAR]],
                       SQR, "squares", "المربعات",
                       ["pattern_recognition", "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        mirror_q(HALF_L, "mirror_reasoning", 5),
        logic_chain_q([TRI, CIR, SQR], "logic_reasoning", 6),
        count_q([STAR, TRI, STAR, CIR, STAR], STAR, "stars", "النجوم", "attention", 7),
        path_q(GRID1, (0, 0), [R2, D1], "path_planning", 8),
    ], ["mirror_reasoning", "logic_reasoning", "attention", "path_planning"])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "A", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        next_twostep_q(5, (3, -1), "sequence_completion", 9),
        recall_num_q([6, 2, 9, 4, 7], 3, "memory_recall", 10),
        odd_one_num_q([6, 9, 12, 14], 14, "Three are multiples of 3 and one is not.",
                      "ثلاثة أعداد من مضاعفات 3 وواحد ليس كذلك.", "odd_one_out", 11),
        rotate_q(LEFT, 3, "rotation", 12),
    ], ["sequence_completion", "memory_recall", "odd_one_out", "rotation"])
    s06 = quiz_stage(r, 6, [
        same_rule_q([[3, 6, 9, 12], [3, 6, 10, 13], [4, 7, 11, 14], [2, 5, 9, 12]],
                    0, "add 3 each time", "أضف 3 في كل مرة", "sequence_reasoning", 13),
        logic_rule_breaker_q("A", "multiples of 5", "مضاعفات العدد 5",
                             [5, 10, 20], 12, "logic_reasoning", 14),
        shortest_q(8, 6, "path_reasoning", 15),
        symmetry_q([TRI, HALF_L, HALF_R, LEFT], TRI, "symmetry", 16, "same"),
    ], ["sequence_reasoning", "logic_reasoning", "path_reasoning", "symmetry"])
    s07 = puzzle_stage(r, 7,
                       [[SQR, TRI, SQR, CIR], [SQR, SQR, TRI],
                        [SQR, TRI, SQR, CIR, SQR, STAR]],
                       SQR, "squares", "المربعات",
                       ["pattern_recognition", "fraction_recognition",
                        "fraction_multi_step"],
                       followup_row=(1, [SQR, TRI, SQR, CIR]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "B", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        next_ap_q(9, 6, "sequence_completion", 17),
        mirror_q(RIGHT, "mirror_reasoning", 18),
        count_both_q([TRI, CIR, TRI, SQR, CIR, TRI], TRI, CIR,
                     "triangles and circles", "attention", 19),
        logic_tallest_q(["A", "B", "C", "D"], "logic_reasoning", 20, "second"),
    ], ["sequence_completion", "mirror_reasoning", "attention", "logic_reasoning"])
    s10 = quiz_stage(r, 10, [
        next_interleaved_q([2, 4, 6, 8], [15, 16, 17, 18], "sequence_completion", 21),
        mirror_rotate_q(LEFT, 1, "mirror_reasoning", 22),
        path_q(GRID1, (0, 0), [R, D1, R, D1], "path_planning", 23),
        logic_chain_q([CIR, TRI, STAR, DIA], "logic_reasoning", 24),
    ], ["sequence_completion", "mirror_reasoning", "path_planning",
        "logic_reasoning", sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    sk = "multi_step_reasoning"
    s01 = quiz_stage(r, 1, [
        next_twostep_q(4, (5, -2), "sequence_completion", 1),
        rotate_twice_q(UP, 1, 2, "rotation", 2),
        mirror_q(HALF_R, "mirror_reasoning", 3),
        logic_tallest_q(["A", "B", "C", "D"], "logic_reasoning", 4, "second"),
    ], ["sequence_completion", "rotation", "mirror_reasoning", "logic_reasoning"])
    s02 = puzzle_stage(r, 2,
                       [[DIA, TRI], [DIA, DIA, TRI], [DIA, TRI, DIA, CIR],
                        [DIA, TRI, CIR, SQR]],
                       DIA, "diamonds", "المعيّنات",
                       ["pattern_recognition", "fraction_recognition"])
    s03 = quiz_stage(r, 3, [
        next_fib_q([2, 2, 4, 6, 10], "sequence_completion", 5),
        path_q(GRID2, (0, 0), [R, D1, R], "path_planning", 6),
        count_both_q([STAR, TRI, STAR, CIR, STAR, TRI], STAR, TRI,
                     "stars and triangles", "attention", 7),
        logic_chain_q([TRI, CIR, SQR, STAR], "logic_reasoning", 8),
    ], ["sequence_completion", "path_planning", "attention", "logic_reasoning"])
    s04 = run_stage(r, 4, RUN_RULES[r][0], "A", ["number_sense", sk])
    s05 = quiz_stage(r, 5, [
        next_interleaved_q([3, 6, 9, 12], [20, 19, 18, 17], "sequence_completion", 9),
        mirror_rotate_q(RIGHT, 1, "mirror_reasoning", 10),
        recall_q([STAR, DIA, CIR, SQR, TRI, DOT], 6, "memory_recall", 11),
        odd_one_num_q([9, 12, 15, 17], 17, "Three are multiples of 3 and one is not.",
                      "ثلاثة أعداد من مضاعفات 3 وواحد ليس كذلك.", "odd_one_out", 12),
    ], ["sequence_completion", "mirror_reasoning", "memory_recall", "odd_one_out"])
    s06 = quiz_stage(r, 6, [
        same_rule_q([[6, 12, 18, 24], [6, 12, 19, 25], [5, 10, 16, 22],
                     [4, 9, 14, 19]],
                    0, "add 6 each time", "أضف 6 في كل مرة", "sequence_reasoning", 13),
        logic_boxes_q([TRI, CIR], [SQR, STAR], CIR, "logic_reasoning", 14),
        rotate_twice_q(LEFT, 3, 1, "rotation", 15),
        shortest_q(9, 7, "path_reasoning", 16),
    ], ["sequence_reasoning", "logic_reasoning", "rotation", "path_reasoning"])
    s07 = puzzle_stage(r, 7,
                       [[DIA, TRI, DIA, CIR], [DIA, DIA, TRI],
                        [DIA, TRI, DIA, CIR, DIA, SQR]],
                       DIA, "diamonds", "المعيّنات",
                       ["pattern_recognition", "fraction_recognition",
                        "fraction_multi_step"],
                       followup_row=(3, [DIA, TRI, DIA, CIR, DIA, SQR]))
    s08 = run_stage(r, 8, RUN_RULES[r][1], "C", ["number_sense", sk])
    s09 = quiz_stage(r, 9, [
        next_twostep_q(10, (2, 7), "sequence_completion", 17),
        mirror_twice_q(HALF_R, "mirror_reasoning", 18),
        path_q(GRID1, (2, 0), [R, U1, R], "path_planning", 19),
        most_common_q([CIR, STAR, CIR, TRI, STAR, CIR], "attention", 20),
    ], ["sequence_completion", "mirror_reasoning", "path_planning", "attention"])
    s10 = quiz_stage(r, 10, [
        next_fib_q([3, 3, 6, 9, 15], "sequence_completion", 21),
        next_interleaved_q([1, 3, 5, 7], [30, 28, 26, 24], "sequence_completion", 22),
        mirror_rotate_q(LEFT, 3, "mirror_reasoning", 23),
        logic_chain_q([DIA, STAR, CIR, TRI, SQR], "logic_reasoning", 24),
    ], ["sequence_completion", "mirror_reasoning", "logic_reasoning", sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


BUILDERS = {1: region1, 2: region2, 3: region3, 4: region4, 5: region5,
            6: region6, 7: region7, 8: region8, 9: region9, 10: region10}


def main():
    os.makedirs(os.path.join(ROOT, "data", "kingdoms", "genius"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "data", "l10n_fragments"), exist_ok=True)
    # Reserved region ids from the other kingdoms / task brief: none of
    # ours may collide with them.
    reserved = set("""number_forest addition_valley multiplication_meadow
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
    food_chains prehistoric_valley ecosystem robot_city sequences
    algorithms binary_garden circuits debugging robots ai_explorer
    digital_safety digital_observatory color_valley shape_studio patterns
    drawing_quest music_garden rhythm_stage sculpture_garden design_studio
    art_history festival football_field basketball_court olympics
    swimming_pool athletics_track team_games fair_play fitness champions
    champion_arena clue_cottage mystery_museum pattern_lane memory_house
    code_cottage logic_workshop mystery_observatory puzzle_mansion
    evidence_lab final_case sense_garden skeleton muscles heart_mission
    lungs digestion brain microbes wellness_machine health_guardian""".split())
    for r in range(1, 11):
        meta = REGIONS[r]
        assert meta["id"] not in reserved, "region id collides: %s" % meta["id"]
        L("REGION.GENIUS.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.GENIUS.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "genius_r%d_s%02d" % (r, i)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.GENIUS.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "genius",
                           "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    frag = os.path.join(ROOT, "data", "l10n_fragments", "genius.json")
    with open(frag, "w", encoding="utf-8") as f:
        json.dump(L10N, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    print("l10n fragment: %d keys -> %s" % (len(L10N), frag))


if __name__ == "__main__":
    main()

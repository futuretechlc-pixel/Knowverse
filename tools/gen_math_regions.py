#!/usr/bin/env python3
"""Generate KNOWVERSE Math Kingdom regions 2-10 (data + locales).

Authoritative content source for regions R2..R10. Run from the project root:
    python3 tools/gen_math_regions.py
Writes data/kingdoms/math/region02.json .. region10.json and merges the new
locale keys into data/l10n.json (existing keys untouched).

GDD GAP (documented): the GDD/TDD v1.0 defines Math Kingdom learning
outcomes (number sense, operations, fractions, ratios, geometry,
measurement, algebraic thinking) and signature environments (number
forests, fraction caverns, geometry city, equation towers) but does NOT
define distinct themes for regions 2-10. The progression below follows
the doc's outcome list in order, rising difficulty, the §6.2 ten-stage
pattern, and §6.4 (every stage varies >= 2 dimensions: objective,
content set, interaction, narrative context — never just a number).

Every arithmetic answer is COMPUTED in Python here (never hand-typed):
builders assert options[correct_index] == str(computed answer), options
are unique, and correct_index is in range. The Godot validator
(ContentService.validate_all) re-checks the emitted JSON independently.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    2: dict(id="addition_valley", name_en="Addition Valley",
            name_ar="وادي الجمع", age="7_9", base=2,
            topic_en="addition and subtraction",
            topic_ar="الجمع والطرح",
            desc_en="Addition and subtraction within 100 — 10 stages",
            desc_ar="الجمع والطرح حتى 100 — 10 مراحل",
            guardian_en="Guardian of Sums", guardian_ar="حارس المجاميع"),
    3: dict(id="multiplication_meadow", name_en="Multiplication Meadow",
            name_ar="مرج الضرب", age="7_9", base=2,
            topic_en="multiplication", topic_ar="الضرب",
            desc_en="Multiplication tables from 2 to 9 — 10 stages",
            desc_ar="جداول الضرب من 2 إلى 9 — 10 مراحل",
            guardian_en="Guardian of Tables", guardian_ar="حارس جداول الضرب"),
    4: dict(id="division_river", name_en="Division River",
            name_ar="نهر القسمة", age="10_12", base=3,
            topic_en="division", topic_ar="القسمة",
            desc_en="Division and sharing equally — 10 stages",
            desc_ar="القسمة والمشاركة بالتساوي — 10 مراحل",
            guardian_en="Guardian of Sharing", guardian_ar="حارس القسمة العادلة"),
    5: dict(id="fraction_cavern", name_en="Fraction Cavern",
            name_ar="كهف الكسور", age="10_12", base=3,
            topic_en="fractions", topic_ar="الكسور",
            desc_en="Equivalent fractions, comparing and adding fractions — 10 stages",
            desc_ar="الكسور المتكافئة والمقارنة وجمع الكسور — 10 مراحل",
            guardian_en="Guardian of Fractions", guardian_ar="حارس الكسور"),
    6: dict(id="decimal_desert", name_en="Decimal Desert",
            name_ar="صحراء الأعداد العشرية", age="10_12", base=3,
            topic_en="decimals", topic_ar="الأعداد العشرية",
            desc_en="Decimals, tenths and hundredths, and money — 10 stages",
            desc_ar="الأعداد العشرية والأعشار وأجزاء المئة والنقود — 10 مراحل",
            guardian_en="Guardian of Decimals", guardian_ar="حارس الأعداد العشرية"),
    7: dict(id="geometry_city", name_en="Geometry City",
            name_ar="مدينة الهندسة", age="10_12", base=4,
            topic_en="geometry", topic_ar="الهندسة",
            desc_en="Shapes, angles, perimeter and area — 10 stages",
            desc_ar="الأشكال والزوايا والمحيط والمساحة — 10 مراحل",
            guardian_en="Guardian of Shapes", guardian_ar="حارس الأشكال"),
    8: dict(id="measure_mountain", name_en="Measure Mountain",
            name_ar="جبل القياس", age="10_12", base=4,
            topic_en="measurement", topic_ar="القياس",
            desc_en="Length, mass, capacity and time — 10 stages",
            desc_ar="الطول والكتلة والسعة والزمن — 10 مراحل",
            guardian_en="Guardian of Measures", guardian_ar="حارس القياسات"),
    9: dict(id="ratio_rapids", name_en="Ratio Rapids",
            name_ar="شلالات النِّسَب", age="13_14", base=4,
            topic_en="ratios and percentages", topic_ar="النِّسَب والنِّسَب المئوية",
            desc_en="Ratios, proportions and percentages — 10 stages",
            desc_ar="النِّسَب والتناسب والنِّسَب المئوية — 10 مراحل",
            guardian_en="Guardian of Ratios", guardian_ar="حارس النِّسَب"),
    10: dict(id="equation_tower", name_en="Equation Tower",
             name_ar="برج المعادلات", age="13_14", base=5,
             topic_en="equations and patterns", topic_ar="المعادلات والأنماط",
             desc_en="Missing numbers, equations and patterns — 10 stages",
             desc_ar="الأعداد الناقصة والمعادلات والأنماط — 10 مراحل",
             guardian_en="Master of Numbers", guardian_ar="سيّد الأعداد"),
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
    """One quiz question; text/hint/explanation authored here, answer computed."""
    def __init__(self, text_en, text_ar, options, correct_index, skill,
                 hint_en, hint_ar, exp_en, exp_ar):
        assert 0 <= correct_index < len(options)
        assert len(set(options)) == len(options), "dup options %s" % options
        self.text_en, self.text_ar = text_en, text_ar
        self.options = [str(o) for o in options]
        self.correct_index = correct_index
        self.skill = skill
        self.hint_en, self.hint_ar = hint_en, hint_ar
        self.exp_en, self.exp_ar = exp_en, exp_ar


def arith_q(op, a, b, seed, skill, hint_en, hint_ar):
    """Computed arithmetic question. op in + - x / (division: a divisible by b)."""
    if op == "+":
        c = a + b
        ds = (c + 1, c + 10, c - 1)
        t_en = "What is %d + %d?" % (a, b)
        t_ar = "ما ناتج %d + %d؟" % (a, b)
        e = "%d + %d = %d." % (a, b, c)
    elif op == "-":
        assert a > b
        c = a - b
        ds = (c + 1, c + 10, c - 1)
        t_en = "What is %d − %d?" % (a, b)
        t_ar = "ما ناتج %d − %d؟" % (a, b)
        e = "%d − %d = %d." % (a, b, c)
    elif op == "x":
        c = a * b
        ds = (c + a, c - a, c + 10)
        t_en = "What is %d × %d?" % (a, b)
        t_ar = "ما ناتج %d × %d؟" % (a, b)
        e = "%d × %d = %d." % (a, b, c)
    elif op == "/":
        assert a % b == 0, "%d not divisible by %d" % (a, b)
        c = a // b
        ds = (c + 1, c - 1, c + 2)
        t_en = "What is %d ÷ %d?" % (a, b)
        t_ar = "ما ناتج %d ÷ %d؟" % (a, b)
        e = "%d ÷ %d = %d." % (a, b, c)
    else:
        raise ValueError(op)
    options, ci = _opts4(c, ds[0], ds[1], ds[2], seed)
    assert options[ci] == str(c), "computed answer mismatch"
    return QSpec(t_en, t_ar, options, ci, skill, hint_en, hint_ar, e, e)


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


def missing_q(a, b, op, seed, skill):
    """Missing-number question: a ? b = c, find the missing operand."""
    if op == "+":
        c = a + b
        t_en = "What number goes in the box? %d + ☐ = %d" % (a, c)
        t_ar = "ما العدد الناقص؟ %d + ☐ = %d" % (a, c)
        e = "%d + %d = %d, so the missing number is %d." % (a, b, c, b)
        e_ar = "%d + %d = %d، إذن العدد الناقص هو %d." % (a, b, c, b)
        ds = (b + 1, b - 1, b + 10)
        ans = b
    elif op == "-":
        c = a - b
        t_en = "What number goes in the box? %d − ☐ = %d" % (a, c)
        t_ar = "ما العدد الناقص؟ %d − ☐ = %d" % (a, c)
        e = "%d − %d = %d, so the missing number is %d." % (a, b, c, b)
        e_ar = "%d − %d = %d، إذن العدد الناقص هو %d." % (a, b, c, b)
        ds = (b + 1, b - 1, b + 10)
        ans = b
    else:
        raise ValueError(op)
    options, ci = _opts4(ans, ds[0], ds[1], ds[2], seed)
    assert options[ci] == str(ans)
    return QSpec(t_en, t_ar, options, ci, skill,
                 "Work backwards from the answer.",
                 "اعمل بالعكس من الناتج.",
                 e, e_ar)


# Stage objective / instruction templates (§6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "NOVA shows you {t} with a guided example. Tap the correct answer."),
    2: ("Spot {t}", "Look carefully and recognise {t} in a new picture."),
    3: ("Practise {t}", "Try {t} on your own — take your time."),
    4: ("Use {t} in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer {t} puzzles", "Two steps this time — solve the first part, then the second."),
    8: ("A fast {t} challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "نوفا تعرّفك على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("ميّز {t}", "انظر جيداً وتعرّف على {t} في صورة جديدة."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك."),
    4: ("استخدم {t} في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز {t} الأطول", "خطوتان هذه المرة — حلّ الجزء الأول ثم الثاني."),
    8: ("تحدٍّ سريع في {t}", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
    9: ("مراجعة {t}", "مراجعة مختلطة للمنطقة كلها. أنت تعرف هذا!"),
    10: ("واجه {g}", "{g} بانتظارك! أجب جيداً لتفوز بالمنطقة."),
}


def _stage_texts(r, seq):
    meta = REGIONS[r]
    obj_en, inst_en = _PURPOSE[seq]
    obj_ar, inst_ar = _PURPOSE_AR[seq]
    obj_en = obj_en.format(t=meta["topic_en"], g=meta["guardian_en"])
    inst_en = inst_en.format(t=meta["topic_en"], g=meta["guardian_en"])
    obj_ar = obj_ar.format(t=meta["topic_ar"], g=meta["guardian_ar"])
    inst_ar = inst_ar.format(t=meta["topic_ar"], g=meta["guardian_ar"])
    return obj_en, inst_en, obj_ar, inst_ar


def _difficulty(r, seq):
    base = REGIONS[r]["base"]
    return min(5, base + {1: 0, 2: 0, 3: 0, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 1, 10: 2}[seq])


def _completion(n_questions):
    # Mirrors Region 1: 4Q -> 3, 5Q -> 4, 6Q -> 4.
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def quiz_stage(r, seq, questions, skills):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L("STAGE.MATH.R%d.S%02d.OBJECTIVE" % (r, seq), obj_en, obj_ar)
    L("STAGE.MATH.R%d.S%02d.INSTRUCTION" % (r, seq), inst_en, inst_ar)
    qs = []
    for i, q in enumerate(questions, start=1):
        L("STAGE.MATH.R%d.S%02d.Q%d.TEXT" % (r, seq, i), q.text_en, q.text_ar)
        L("STAGE.MATH.R%d.S%02d.Q%d.HINT" % (r, seq, i), q.hint_en, q.hint_ar)
        L("STAGE.MATH.R%d.S%02d.Q%d.EXPLANATION" % (r, seq, i), q.exp_en, q.exp_ar)
        qs.append({"id": "q%d" % i, "text_key": "STAGE.MATH.R%d.S%02d.Q%d.TEXT" % (r, seq, i),
                   "hint_key": "STAGE.MATH.R%d.S%02d.Q%d.HINT" % (r, seq, i),
                   "explanation_key": "STAGE.MATH.R%d.S%02d.Q%d.EXPLANATION" % (r, seq, i),
                   "options": q.options, "correct_index": q.correct_index,
                   "skill": q.skill})
    lk = {"objective": "STAGE.MATH.R%d.S%02d.OBJECTIVE" % (r, seq),
          "instruction": "STAGE.MATH.R%d.S%02d.INSTRUCTION" % (r, seq)}
    mech = {"allow_hint": True}
    reward = "standard_stage"
    if seq == 10:
        mech["guardian"] = True
        reward = "guardian_stage"
        lk["guardian"] = "STAGE.MATH.R%d.S10.GUARDIAN" % r
        lk["guardian_defeated"] = "STAGE.MATH.R%d.S10.GUARDIAN_DEFEATED" % r
        meta = REGIONS[r]
        L("STAGE.MATH.R%d.S10.GUARDIAN" % r, meta["guardian_en"], meta["guardian_ar"])
        L("STAGE.MATH.R%d.S10.GUARDIAN_DEFEATED" % r,
          "You defeated the %s! The Knowledge Book is closer to whole!" % meta["guardian_en"],
          "هزمت %s! كتاب المعرفة يقترب من الاكتمال!" % meta["guardian_ar"])
    return {"stage_id": "math_r%d_s%02d" % (r, seq), "kingdom_id": "math",
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "quiz", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": lk, "mechanic": mech,
            "content": {"questions": qs},
            "completion": _completion(len(qs)),
            "reward_policy": reward, "content_version": 1}


def puzzle_stage(r, seq, pairs, skills, followup=None, instruction_override=None):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    if instruction_override:
        inst_en, inst_ar = instruction_override
    L("STAGE.MATH.R%d.S%02d.OBJECTIVE" % (r, seq), obj_en, obj_ar)
    L("STAGE.MATH.R%d.S%02d.INSTRUCTION" % (r, seq), inst_en, inst_ar)
    content = {"pairs": [{"piece": p, "target": {"filled": f, "total": t}}
                          for (p, f, t) in pairs]}
    if followup is not None:
        text_en, text_ar, options, ci = followup
        L("STAGE.MATH.R%d.S%02d.FOLLOWUP.TEXT" % (r, seq), text_en, text_ar)
        content["followup"] = {"text_key": "STAGE.MATH.R%d.S%02d.FOLLOWUP.TEXT" % (r, seq),
                               "options": [str(o) for o in options], "correct_index": ci}
    n = len(pairs) + (1 if followup else 0)
    return {"stage_id": "math_r%d_s%02d" % (r, seq), "kingdom_id": "math",
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": "STAGE.MATH.R%d.S%02d.OBJECTIVE" % (r, seq),
                            "instruction": "STAGE.MATH.R%d.S%02d.INSTRUCTION" % (r, seq)},
            "mechanic": {"allow_hint": True, "pieces": len(pairs), "show_visual_model": True},
            "content": content, "completion": _completion(n),
            "reward_policy": "standard_stage", "content_version": 1}


def run_stage(r, seq, rule, items, need_correct, fall_speed, rule_en, rule_ar, skills):
    obj_en, inst_en, obj_ar, inst_ar = _stage_texts(r, seq)
    L("STAGE.MATH.R%d.S%02d.OBJECTIVE" % (r, seq), obj_en, obj_ar)
    L("STAGE.MATH.R%d.S%02d.INSTRUCTION" % (r, seq), inst_en, inst_ar)
    L("STAGE.MATH.R%d.S%02d.RULE" % (r, seq), rule_en, rule_ar)
    good = sum(1 for it in items
               if (rule == "even" and it % 2 == 0)
               or (rule == "multiple_of_3" and it % 3 == 0)
               or (rule == "multiple_of_5" and it % 5 == 0))
    assert len(items) >= 6 and good >= need_correct, \
        "run stage r%d s%d: only %d good items, need %d" % (r, seq, good, need_correct)
    return {"stage_id": "math_r%d_s%02d" % (r, seq), "kingdom_id": "math",
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "number_run", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": "STAGE.MATH.R%d.S%02d.OBJECTIVE" % (r, seq),
                            "instruction": "STAGE.MATH.R%d.S%02d.INSTRUCTION" % (r, seq)},
            "mechanic": {"allow_hint": True, "fall_speed_base": float(fall_speed)},
            "content": {"rule": rule, "rule_key": "STAGE.MATH.R%d.S%02d.RULE" % (r, seq),
                        "items": items, "need_correct": need_correct},
            "completion": {"minimum_correct": need_correct,
                           "required_actions": need_correct + 1},
            "reward_policy": "standard_stage", "content_version": 1}


H_ADD = "Add the ones first, then the tens."
H_ADD_AR = "اجمع الآحاد أولاً، ثم العشرات."
H_SUB = "Subtract the ones first, then the tens."
H_SUB_AR = "اطرح الآحاد أولاً، ثم العشرات."
H_MUL = "Think of the times table — or add the number again and again."
H_MUL_AR = "فكّر في جدول الضرب — أو اجمع العدد مرة بعد مرة."
H_DIV = "Division undoes multiplication: ask which number times the divisor gives the total."
H_DIV_AR = "القسمة عكس الضرب: اسأل أي عدد مضروباً في المقسوم عليه يعطي الناتج."

# ================================================================ REGION 2
def region2():
    r = 2
    s01 = quiz_stage(r, 1, [
        arith_q("+", 8, 5, 1, "addition", H_ADD, H_ADD_AR),
        arith_q("+", 14, 6, 2, "addition", H_ADD, H_ADD_AR),
        arith_q("+", 23, 15, 3, "addition", H_ADD, H_ADD_AR),
        concept_q("What does 7 + 5 mean?",
                  "ماذا يعني 7 + 5؟",
                  ["7 and 5 put together", "7 take away 5", "7 groups of 5", "7 times 5"],
                  0, "addition",
                  "The + sign means put groups together.",
                  "إشارة + تعني أن نجمع المجموعتين معاً.",
                  "7 + 5 means 7 and 5 put together: 12.",
                  "7 + 5 تعني 7 و5 معاً: 12."),
    ], ["addition"])
    s02 = quiz_stage(r, 2, [
        missing_q(8, 6, "+", 1, "addition"),
        concept_q("Which number sentence equals 15?",
                  "أي جملة عددية ناتجها 15؟",
                  ["7 + 8", "7 + 7", "9 + 5", "6 + 6"], 0, "addition",
                  "Add each pair and see which makes 15.",
                  "اجمع كل زوج وانظر أيها ناتجه 15.",
                  "7 + 8 = 15.",
                  "7 + 8 = 15."),
        arith_q("+", 36, 24, 3, "addition", H_ADD, H_ADD_AR),
        arith_q("-", 40, 15, 4, "subtraction", H_SUB, H_SUB_AR),
    ], ["addition", "subtraction"])
    s03 = quiz_stage(r, 3, [
        arith_q("+", 47, 32, 1, "addition", H_ADD, H_ADD_AR),
        arith_q("-", 83, 27, 2, "subtraction", H_SUB, H_SUB_AR),
        arith_q("+", 55, 45, 3, "addition", H_ADD, H_ADD_AR),
        arith_q("-", 70, 18, 4, "subtraction", H_SUB, H_SUB_AR),
    ], ["addition", "subtraction"])
    s04 = run_stage(r, 4, "multiple_of_5", [5, 7, 10, 3, 15, 8, 20, 11, 25, 6, 30, 9],
                    5, 280, "Catch the multiples of 5 — counting by 5s!",
                    "اجمع مضاعفات العدد 5 — العدّ بالخمسات!", ["addition", "number_sense"])
    s05 = quiz_stage(r, 5, [
        arith_q("+", 28, 17, 1, "addition", H_ADD, H_ADD_AR),
        arith_q("-", 64, 29, 2, "subtraction", H_SUB, H_SUB_AR),
        word_q("Sara has 24 apples. She buys 13 more. How many apples does she have now?",
               "مع سارة 24 تفاحة. اشترت 13 تفاحة أخرى. كم تفاحة معها الآن؟",
               37, [36, 38, 47], 3, "addition", H_ADD, H_ADD_AR,
               "24 + 13 = 37.", "24 + 13 = 37."),
        word_q("There are 50 balloons. 18 fly away. How many balloons are left?",
               "هناك 50 بالوناً. طار 18 بالوناً. كم بالوناً بقي؟",
               32, [31, 33, 42], 4, "subtraction", H_SUB, H_SUB_AR,
               "50 − 18 = 32.", "50 − 18 = 32."),
        concept_q("Which sum is greater than 50?",
                  "أي مجموع أكبر من 50؟",
                  ["27 + 19", "26 + 23", "30 + 30", "15 + 15"], 2, "addition",
                  "Add each pair: 46, 49, 60, 30.",
                  "اجمع كل زوج: 46، 49، 60، 30.",
                  "30 + 30 = 60, which is greater than 50.",
                  "30 + 30 = 60، وهو أكبر من 50."),
    ], ["addition", "subtraction", "number_sense"])
    s06 = quiz_stage(r, 6, [
        concept_q("Why is 34 + 25 = 59?",
                  "لماذا 34 + 25 = 59؟",
                  ["4 + 5 = 9 and 30 + 20 = 50", "5 + 4 = 9 and 3 + 2 = 5",
                   "34 is bigger than 25", "Because 9 is the biggest digit"],
                  0, "addition",
                  "Add ones to ones and tens to tens.",
                  "اجمع الآحاد مع الآحاد والعشرات مع العشرات.",
                  "Ones: 4 + 5 = 9. Tens: 30 + 20 = 50. So 59.",
                  "الآحاد: 4 + 5 = 9. العشرات: 30 + 20 = 50. إذن 59."),
        concept_q("Tom says 48 − 19 = 29. Is he right?",
                  "يقول توم إن 48 − 19 = 29. هل هو على صواب؟",
                  ["Yes, 48 − 19 = 29", "No, it is 31", "No, it is 39", "No, it is 27"],
                  0, "subtraction",
                  "Check: 48 − 20 = 28, so 48 − 19 is one more.",
                  "تحقق: 48 − 20 = 28، إذن 48 − 19 أكبر بواحد.",
                  "48 − 19 = 29. Tom is right!",
                  "48 − 19 = 29. توم على صواب!"),
        concept_q("Which is the best way to add 29 + 36?",
                  "ما أفضل طريقة لجمع 29 + 36؟",
                  ["30 + 36 − 1", "29 + 30", "20 + 30", "36 − 29"],
                  0, "addition",
                  "29 is 1 less than 30 — round it up, then take 1 away.",
                  "29 أقل من 30 بواحد — قرّبها إلى 30 ثم اطرح 1.",
                  "29 + 36 = 30 + 36 − 1 = 65.",
                  "29 + 36 = 30 + 36 − 1 = 65."),
        concept_q("Why do we regroup when adding 27 + 15?",
                  "لماذا نعيد التجميع عند جمع 27 + 15؟",
                  ["Because 7 + 5 = 12, more than 9", "Because 27 is odd",
                   "Because 15 is smaller", "Because 2 + 1 = 3"],
                  0, "addition",
                  "Look at the ones: 7 + 5 makes more than 9.",
                  "انظر إلى الآحاد: 7 + 5 أكبر من 9.",
                  "7 + 5 = 12 ones, so 10 ones regroup into 1 ten. 27 + 15 = 42.",
                  "7 + 5 = 12، أي أكثر من 9 آحاد، فنعيد تجميع 10 آحاد في عشرة واحدة. 27 + 15 = 42."),
    ], ["addition", "subtraction"])
    s07 = quiz_stage(r, 7, [
        word_q("Layla has 34 stickers. She buys 2 packs with 12 stickers in each pack. How many stickers does she have now?",
               "مع ليلى 34 ملصقاً. اشترت علبتين، في كل علبة 12 ملصقاً. كم ملصقاً معها الآن؟",
               58, [46, 57, 68], 1, "addition",
               "First find 2 packs of 12, then add 34.",
               "أولاً احسب ملصقات العلبتين، ثم أضف 34.",
               "2 packs of 12 = 24 stickers. 34 + 24 = 58.",
               "علبتان × 12 = 24 ملصقاً. 34 + 24 = 58."),
        word_q("Omar had 65 marbles. He lost 18, then he found 9. How many marbles does he have now?",
               "كان مع عمر 65 كرة زجاجية. فقد 18 كرة، ثم وجد 9 كرات. كم كرة معه الآن؟",
               56, [47, 55, 74], 2, "subtraction",
               "First subtract the lost marbles, then add the found ones.",
               "أولاً اطرح الكرات المفقودة، ثم أضف الكرات التي وجدها.",
               "65 − 18 = 47, then 47 + 9 = 56.",
               "65 − 18 = 47، ثم 47 + 9 = 56."),
        word_q("A baker made 40 cookies. He sold 15 in the morning and 12 in the afternoon. How many cookies are left?",
               "خبز خبّاز 40 قطعة بسكويت. باع 15 في الصباح و12 في المساء. كم قطعة بقيت؟",
               13, [12, 14, 27], 3, "subtraction",
               "Subtract both sales from 40.",
               "اطرح المبيعات كلها من 40.",
               "40 − 15 = 25, then 25 − 12 = 13.",
               "40 − 15 = 25، ثم 25 − 12 = 13."),
        word_q("NOVA collects 25 stars on Monday and 30 on Tuesday, then gives 10 stars to a friend. How many stars are left?",
               "جمعت نوفا 25 نجمة يوم الاثنين و30 يوم الثلاثاء، ثم أعطت 10 نجوم لصديق. كم نجمة بقيت؟",
               45, [44, 46, 55], 4, "addition",
               "Add Monday and Tuesday first, then subtract 10.",
               "اجمع نجوم الاثنين والثلاثاء أولاً، ثم اطرح 10.",
               "25 + 30 = 55, then 55 − 10 = 45.",
               "25 + 30 = 55، ثم 55 − 10 = 45."),
    ], ["addition", "subtraction"])
    s08 = run_stage(r, 8, "multiple_of_3", [3, 5, 9, 7, 12, 4, 15, 8, 18, 10, 21, 6],
                    6, 320, "Catch the multiples of 3 — counting by 3s, faster!",
                    "اجمع مضاعفات العدد 3 — العدّ بالثلاثات، وأسرع!", ["addition", "number_sense"])
    s09 = quiz_stage(r, 9, [
        arith_q("+", 63, 28, 1, "addition", H_ADD, H_ADD_AR),
        arith_q("-", 92, 45, 2, "subtraction", H_SUB, H_SUB_AR),
        arith_q("+", 19, 19, 3, "addition", H_ADD, H_ADD_AR),
        word_q("Adam has 52 books. He buys 17 more. How many books does he have now?",
               "مع آدم 52 كتاباً. اشترى 17 كتاباً أخرى. كم كتاباً معه الآن؟",
               69, [68, 70, 59], 4, "addition", H_ADD, H_ADD_AR,
               "52 + 17 = 69.", "52 + 17 = 69."),
        missing_q(40, 14, "-", 5, "subtraction"),
        concept_q("Which number is 10 more than 47?",
                  "أي عدد أكبر من 47 بعشرة؟",
                  ["57", "37", "47", "48"], 0, "number_sense",
                  "Add 10 to 47.",
                  "أضف 10 إلى 47.",
                  "47 + 10 = 57.",
                  "47 + 10 = 57."),
    ], ["addition", "subtraction", "number_sense"])
    s10 = quiz_stage(r, 10, [
        arith_q("+", 76, 24, 1, "addition", H_ADD, H_ADD_AR),
        arith_q("-", 100, 37, 2, "subtraction", H_SUB, H_SUB_AR),
        arith_q("+", 58, 43, 3, "addition", H_ADD, H_ADD_AR),
        arith_q("-", 81, 56, 4, "subtraction", H_SUB, H_SUB_AR),
        word_q("There are 48 children in the park. 17 go home, then 9 new children arrive. How many children are there now?",
               "في الحديقة 48 طفلاً. ذهب 17 طفلاً إلى البيت، ثم جاء 9 أطفال جدد. كم طفلاً هناك الآن؟",
               40, [39, 41, 56], 5, "subtraction",
               "First subtract 17, then add 9.",
               "أولاً اطرح 17، ثم أضف 9.",
               "48 − 17 = 31, then 31 + 9 = 40.",
               "48 − 17 = 31، ثم 31 + 9 = 40."),
        missing_q(45, 35, "+", 6, "addition"),
    ], ["addition", "subtraction", "number_sense"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    s01 = quiz_stage(r, 1, [
        arith_q("x", 3, 4, 1, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 2, 7, 2, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 5, 6, 3, "multiplication", H_MUL, H_MUL_AR),
        concept_q("What does 4 × 3 mean?",
                  "ماذا يعني 4 × 3؟",
                  ["4 groups of 3", "4 take away 3", "4 and 3 together", "4 shared by 3"],
                  0, "multiplication",
                  "× means groups of the same size.",
                  "× تعني مجموعات متساوية.",
                  "4 × 3 means 4 groups of 3: 3 + 3 + 3 + 3 = 12.",
                  "4 × 3 تعني 4 مجموعات من 3: 3 + 3 + 3 + 3 = 12."),
    ], ["multiplication"])
    s02 = quiz_stage(r, 2, [
        concept_q("Which multiplication equals 24?",
                  "أي عملية ضرب ناتجها 24؟",
                  ["4 × 6", "3 × 7", "5 × 4", "6 × 6"], 0, "multiplication",
                  "Multiply each pair and check.",
                  "اضرب كل زوج وتحقّق.",
                  "4 × 6 = 24.",
                  "4 × 6 = 24."),
        arith_q("x", 7, 3, 2, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 8, 2, 3, "multiplication", H_MUL, H_MUL_AR),
        concept_q("Sara has 5 bags with 4 oranges in each bag. Which multiplication finds the total?",
                  "مع سارة 5 أكياس، في كل كيس 4 برتقالات. أي عملية ضرب تجد المجموع؟",
                  ["5 × 4", "5 + 4", "5 − 4", "4 ÷ 5"], 0, "multiplication",
                  "5 equal groups of 4 means multiply.",
                  "5 مجموعات متساوية من 4 تعني الضرب.",
                  "5 × 4 = 20 oranges.",
                  "5 × 4 = 20 برتقالة."),
    ], ["multiplication"])
    s03 = quiz_stage(r, 3, [
        arith_q("x", 6, 7, 1, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 9, 4, 2, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 8, 8, 3, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 3, 9, 4, "multiplication", H_MUL, H_MUL_AR),
    ], ["multiplication"])
    s04 = run_stage(r, 4, "multiple_of_3", [3, 4, 6, 7, 9, 5, 12, 8, 15, 11, 18, 2],
                    5, 300, "Catch the multiples of 3 — the 3 times table!",
                    "اجمع مضاعفات العدد 3 — جدول الضرب في 3!", ["multiplication", "number_sense"])
    s05 = quiz_stage(r, 5, [
        arith_q("x", 4, 8, 1, "multiplication", H_MUL, H_MUL_AR),
        arith_q("+", 36, 28, 2, "addition", H_ADD, H_ADD_AR),
        word_q("A farmer plants 6 rows with 7 trees in each row. How many trees are there?",
               "زرع فلاح 6 صفوف، في كل صف 7 أشجار. كم شجرة هناك؟",
               42, [41, 43, 52], 3, "multiplication", H_MUL, H_MUL_AR,
               "6 × 7 = 42.", "6 × 7 = 42."),
        concept_q("Which is equal to 5 × 3?",
                  "أي مما يلي يساوي 5 × 3؟",
                  ["3 + 3 + 3 + 3 + 3", "5 + 3", "5 × 5 × 5", "3 × 3 × 3"],
                  0, "multiplication",
                  "5 × 3 is 3 added 5 times.",
                  "5 × 3 تعني جمع 3 خمس مرات.",
                  "5 × 3 = 3 + 3 + 3 + 3 + 3 = 15.",
                  "5 × 3 = 3 + 3 + 3 + 3 + 3 = 15."),
        arith_q("x", 9, 6, 5, "multiplication", H_MUL, H_MUL_AR),
    ], ["multiplication", "addition"])
    s06 = quiz_stage(r, 6, [
        concept_q("Why does 6 × 4 = 4 × 6?",
                  "لماذا 6 × 4 = 4 × 6؟",
                  ["Order does not change a product", "Because 6 is bigger than 4",
                   "Because both have a 6", "Because 24 is even"],
                  0, "multiplication",
                  "Turn the array around — the same dots, a different shape.",
                  "أدر المصفوفة — نفس النقاط، وشكل مختلف.",
                  "6 × 4 and 4 × 6 both make 24. Order does not matter in multiplication.",
                  "6 × 4 و4 × 6 ناتجهما 24. الترتيب لا يغيّر ناتج الضرب."),
        concept_q("Tom says 7 × 8 = 54. Is he right?",
                  "يقول توم إن 7 × 8 = 54. هل هو على صواب؟",
                  ["No, 7 × 8 = 56", "Yes, 7 × 8 = 54", "No, 7 × 8 = 48", "No, 7 × 8 = 64"],
                  0, "multiplication",
                  "Count by 7s: 7, 14, 21, 28, 35, 42, 49, 56.",
                  "عدّ بالسبعات: 7، 14، 21، 28، 35، 42، 49، 56.",
                  "7 × 8 = 56, so Tom is wrong.",
                  "7 × 8 = 56، إذن توم مخطئ."),
        concept_q("What is 9 × 0?",
                  "ما ناتج 9 × 0؟",
                  ["0", "9", "90", "1"], 0, "multiplication",
                  "Any number times 0 is 0.",
                  "أي عدد مضروباً في صفر يساوي صفراً.",
                  "9 × 0 = 0.",
                  "9 × 0 = 0."),
        concept_q("Which is the fastest way to work out 8 × 5?",
                  "ما أسرع طريقة لحساب 8 × 5؟",
                  ["Count by 5s eight times: 5, 10, 15, 20, 25, 30, 35, 40",
                   "Add 8 + 5", "Count by 8s five times: 8, 16, 24, 32, 40",
                   "Double 8 three times"],
                  2, "multiplication",
                  "8 × 5 means 8 fives or 5 eights — pick the shorter count.",
                  "8 × 5 تعني 8 خمسات أو 5 ثمانيات — اختر العدّ الأقصر.",
                  "5 × 8 = 40. Counting by 8s five times is quickest.",
                  "5 × 8 = 40. العدّ بالثمانيات خمس مرات هو الأسرع."),
    ], ["multiplication"])
    s07 = quiz_stage(r, 7, [
        word_q("A baker puts 8 cookies in each box. He fills 6 boxes, then eats 5 cookies himself. How many cookies are in the boxes now?",
               "يضع خبّاز 8 قطع بسكويت في كل علبة. ملأ 6 علب، ثم أكل 5 قطع بنفسه. كم قطعة بسكويت في العلب الآن؟",
               43, [42, 44, 53], 1, "multiplication",
               "First multiply, then subtract the 5 he ate.",
               "أولاً اضرب، ثم اطرح الـ 5 التي أكلها.",
               "6 × 8 = 48 cookies, then 48 − 5 = 43.",
               "6 × 8 = 48 قطعة، ثم 48 − 5 = 43."),
        word_q("Layla reads 9 pages every day. How many pages does she read in 7 days?",
               "تقرأ ليلى 9 صفحات كل يوم. كم صفحة تقرأ في 7 أيام؟",
               63, [62, 64, 56], 2, "multiplication", H_MUL, H_MUL_AR,
               "7 × 9 = 63.", "7 × 9 = 63."),
        word_q("There are 4 teams with 9 players each. 3 players are away. How many players are here?",
               "هناك 4 فرق، في كل فريق 9 لاعبين. 3 لاعبين غائبون. كم لاعباً حاضراً؟",
               33, [32, 34, 39], 3, "multiplication",
               "First multiply, then subtract the 3 away.",
               "أولاً اضرب، ثم اطرح الـ 3 الغائبين.",
               "4 × 9 = 36 players, then 36 − 3 = 33.",
               "4 × 9 = 36 لاعباً، ثم 36 − 3 = 33."),
        word_q("Omar buys 3 packs of pencils. Each pack has 12 pencils, and he gives 4 pencils to his sister. How many pencils does he keep?",
               "اشترى عمر 3 علب أقلام. في كل علبة 12 قلماً، وأعطى 4 أقلام لأخته. كم قلماً بقي معه؟",
               32, [31, 33, 36], 4, "multiplication",
               "First multiply, then subtract 4.",
               "أولاً اضرب، ثم اطرح 4.",
               "3 × 12 = 36 pencils, then 36 − 4 = 32.",
               "3 × 12 = 36 قلماً، ثم 36 − 4 = 32."),
    ], ["multiplication", "subtraction"])
    s08 = run_stage(r, 8, "multiple_of_5", [5, 3, 10, 7, 15, 4, 20, 9, 25, 6, 30, 8],
                    6, 340, "Catch the multiples of 5 — the 5 times table, faster!",
                    "اجمع مضاعفات العدد 5 — جدول الضرب في 5، وأسرع!", ["multiplication", "number_sense"])
    s09 = quiz_stage(r, 9, [
        arith_q("x", 7, 6, 1, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 5, 9, 2, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 8, 3, 3, "multiplication", H_MUL, H_MUL_AR),
        arith_q("+", 54, 29, 4, "addition", H_ADD, H_ADD_AR),
        concept_q("Which multiplication equals 36?",
                  "أي عملية ضرب ناتجها 36؟",
                  ["9 × 4", "8 × 4", "7 × 5", "6 × 5"], 0, "multiplication",
                  "Multiply each pair and check.",
                  "اضرب كل زوج وتحقّق.",
                  "9 × 4 = 36.",
                  "9 × 4 = 36."),
        arith_q("x", 6, 6, 6, "multiplication", H_MUL, H_MUL_AR),
    ], ["multiplication", "addition"])
    s10 = quiz_stage(r, 10, [
        arith_q("x", 8, 7, 1, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 9, 9, 2, "multiplication", H_MUL, H_MUL_AR),
        arith_q("x", 6, 9, 3, "multiplication", H_MUL, H_MUL_AR),
        word_q("A classroom has 7 rows of desks with 8 desks in each row. How many desks are there?",
               "في فصل 7 صفوف من المقاعد، في كل صف 8 مقاعد. كم مقعداً في الفصل؟",
               56, [55, 57, 64], 4, "multiplication", H_MUL, H_MUL_AR,
               "7 × 8 = 56.", "7 × 8 = 56."),
        arith_q("/", 56, 8, 5, "division", H_DIV, H_DIV_AR),
        concept_q("Which is equal to 7 × 5?",
                  "أي مما يلي يساوي 7 × 5؟",
                  ["5 + 5 + 5 + 5 + 5 + 5 + 5", "7 + 5", "7 × 7 × 7", "5 × 5"],
                  0, "multiplication",
                  "7 × 5 is 5 added 7 times.",
                  "7 × 5 تعني جمع 5 سبع مرات.",
                  "7 × 5 = 5 + 5 + 5 + 5 + 5 + 5 + 5 = 35.",
                  "7 × 5 = 5 + 5 + 5 + 5 + 5 + 5 + 5 = 35."),
    ], ["multiplication", "division"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    s01 = quiz_stage(r, 1, [
        arith_q("/", 12, 3, 1, "division", H_DIV, H_DIV_AR),
        arith_q("/", 20, 5, 2, "division", H_DIV, H_DIV_AR),
        arith_q("/", 18, 2, 3, "division", H_DIV, H_DIV_AR),
        concept_q("What does 12 ÷ 3 mean?",
                  "ماذا يعني 12 ÷ 3؟",
                  ["Share 12 into 3 equal groups", "12 groups of 3",
                   "12 take away 3", "12 times 3"],
                  0, "division",
                  "÷ means share equally or split into equal groups.",
                  "÷ تعني التوزيع بالتساوي أو التقسيم إلى مجموعات متساوية.",
                  "12 ÷ 3 means share 12 into 3 equal groups of 4.",
                  "12 ÷ 3 تعني توزيع 12 على 3 مجموعات متساوية من 4."),
    ], ["division"])
    s02 = quiz_stage(r, 2, [
        concept_q("Which division equals 5?",
                  "أي عملية قسمة ناتجها 5؟",
                  ["20 ÷ 4", "18 ÷ 3", "24 ÷ 6", "15 ÷ 5"], 0, "division",
                  "Divide each pair and check.",
                  "اقسم كل زوج وتحقّق.",
                  "20 ÷ 4 = 5.",
                  "20 ÷ 4 = 5."),
        arith_q("/", 24, 6, 2, "division", H_DIV, H_DIV_AR),
        arith_q("/", 35, 7, 3, "division", H_DIV, H_DIV_AR),
        concept_q("16 pencils are shared equally among 4 friends. Which division finds how many each friend gets?",
                  "وُزّعت 16 قلماً بالتساوي على 4 أصدقاء. أي عملية قسمة تجد نصيب كل صديق؟",
                  ["16 ÷ 4", "16 × 4", "16 + 4", "16 − 4"], 0, "division",
                  "Sharing equally means divide.",
                  "التوزيع بالتساوي يعني القسمة.",
                  "16 ÷ 4 = 4 pencils each.",
                  "16 ÷ 4 = 4 أقلام لكل صديق."),
    ], ["division"])
    s03 = quiz_stage(r, 3, [
        arith_q("/", 42, 6, 1, "division", H_DIV, H_DIV_AR),
        arith_q("/", 56, 8, 2, "division", H_DIV, H_DIV_AR),
        arith_q("/", 63, 9, 3, "division", H_DIV, H_DIV_AR),
        arith_q("/", 48, 8, 4, "division", H_DIV, H_DIV_AR),
    ], ["division"])
    s04 = run_stage(r, 4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 22, 11],
                    5, 300, "Catch the even numbers — numbers you can share by 2!",
                    "اجمع الأعداد الزوجية — الأعداد التي تقبل القسمة على 2!", ["division", "number_sense"])
    s05 = quiz_stage(r, 5, [
        arith_q("/", 45, 9, 1, "division", H_DIV, H_DIV_AR),
        arith_q("x", 7, 8, 2, "multiplication", H_MUL, H_MUL_AR),
        word_q("30 stickers are shared equally among 6 children. How many stickers does each child get?",
               "وُزّعت 30 ملصقاً بالتساوي على 6 أطفال. كم ملصقاً يأخذ كل طفل؟",
               5, [4, 6, 15], 3, "division", H_DIV, H_DIV_AR,
               "30 ÷ 6 = 5.", "30 ÷ 6 = 5."),
        concept_q("Which multiplication checks 42 ÷ 7 = 6?",
                  "أي عملية ضرب تتحقق من أن 42 ÷ 7 = 6؟",
                  ["6 × 7 = 42", "7 × 7 = 42", "6 × 6 = 42", "7 − 6 = 42"],
                  0, "division",
                  "Division and multiplication undo each other.",
                  "القسمة والضرب عكس بعضهما.",
                  "6 × 7 = 42, so 42 ÷ 7 = 6.",
                  "6 × 7 = 42، إذن 42 ÷ 7 = 6."),
        arith_q("/", 81, 9, 5, "division", H_DIV, H_DIV_AR),
    ], ["division", "multiplication"])
    s06 = quiz_stage(r, 6, [
        concept_q("There are 17 apples shared among 3 friends. What happens?",
                  "هناك 17 تفاحة وُزّعت على 3 أصدقاء. ماذا يحدث؟",
                  ["Each gets 5 and 2 are left over", "Each gets 6",
                   "Each gets 5 and none are left", "Each gets 4 and 5 are left"],
                  0, "division",
                  "3 × 5 = 15, and 17 − 15 = 2.",
                  "3 × 5 = 15، و17 − 15 = 2.",
                  "17 ÷ 3 = 5 remainder 2. Each friend gets 5 apples and 2 are left over.",
                  "17 ÷ 3 = 5 والباقي 2. كل صديق يأخذ 5 تفاحات ويتبقى تفاحتان."),
        concept_q("Why is 36 ÷ 4 = 9?",
                  "لماذا 36 ÷ 4 = 9؟",
                  ["Because 9 × 4 = 36", "Because 36 is bigger than 4",
                   "Because 3 + 6 = 9", "Because 4 is even"],
                  0, "division",
                  "Check with multiplication.",
                  "تحقق باستخدام الضرب.",
                  "9 × 4 = 36, so 36 ÷ 4 = 9.",
                  "9 × 4 = 36، إذن 36 ÷ 4 = 9."),
        concept_q("Can 25 be shared equally among 4 friends with nothing left over?",
                  "هل يمكن توزيع 25 بالتساوي على 4 أصدقاء دون باقٍ؟",
                  ["No — 4 × 6 = 24, so 1 is left over", "Yes — each gets 6",
                   "Yes — each gets 5", "No — each gets 7"],
                  0, "division",
                  "Try 4 × 6 = 24. One short of 25.",
                  "جرّب 4 × 6 = 24. ينقص واحد ليصبح 25.",
                  "25 ÷ 4 = 6 remainder 1. One is left over.",
                  "25 ÷ 4 = 6 والباقي 1. يتبقى واحد."),
        concept_q("Tom says 54 ÷ 6 = 8. Is he right?",
                  "يقول توم إن 54 ÷ 6 = 8. هل هو على صواب؟",
                  ["No, 54 ÷ 6 = 9", "Yes, 54 ÷ 6 = 8", "No, 54 ÷ 6 = 7", "No, 54 ÷ 6 = 10"],
                  0, "division",
                  "Check: 6 × 8 = 48, not 54.",
                  "تحقق: 6 × 8 = 48، وليس 54.",
                  "6 × 9 = 54, so 54 ÷ 6 = 9. Tom is wrong.",
                  "6 × 9 = 54، إذن 54 ÷ 6 = 9. توم مخطئ."),
    ], ["division"])
    s07 = quiz_stage(r, 7, [
        word_q("A teacher has 48 pencils. She puts 6 pencils in each box, then buys 2 more boxes of 6 pencils. How many pencils does she have now?",
               "مع معلمة 48 قلماً. وضعت 6 أقلام في كل علبة، ثم اشترت علبتين أخريين، في كل علبة 6 أقلام. كم قلماً معها الآن؟",
               60, [59, 61, 54], 1, "division",
               "First add the 2 new boxes, then multiply.",
               "أولاً أضف العلبتين الجديدتين، ثم اضرب.",
               "48 + 2 × 6 = 48 + 12 = 60 pencils.",
               "48 + 2 × 6 = 48 + 12 = 60 قلماً."),
        word_q("72 cupcakes are packed in boxes of 8. How many boxes are needed?",
               "يُرتب 72 قطعة كيك في علب، في كل علبة 8 قطع. كم علبة نحتاج؟",
               9, [8, 10, 12], 2, "division", H_DIV, H_DIV_AR,
               "72 ÷ 8 = 9.", "72 ÷ 8 = 9."),
        word_q("NOVA has 63 stars. She shares them equally among 7 friends. Each friend gives 2 stars back. How many stars does each friend have now?",
               "مع نوفا 63 نجمة. وزعتها بالتساوي على 7 أصدقاء. أعاد كل صديق نجمتين. كم نجمة مع كل صديق الآن؟",
               7, [6, 8, 9], 3, "division",
               "First divide, then subtract 2.",
               "أولاً اقسم، ثم اطرح 2.",
               "63 ÷ 7 = 9 stars each, then 9 − 2 = 7.",
               "63 ÷ 7 = 9 نجوم لكل صديق، ثم 9 − 2 = 7."),
        word_q("A farmer collects 90 eggs. He packs them in trays of 10, then sells 4 trays. How many eggs are left?",
               "جمع فلاح 90 بيضة. رتبها في صوانٍ، في كل صينية 10 بيضات، ثم باع 4 صوانٍ. كم بيضة بقيت؟",
               50, [49, 51, 40], 4, "division",
               "First find the trays, then subtract 4 trays of 10.",
               "أولاً احسب عدد الصواني، ثم اطرح 4 صوانٍ من 10.",
               "90 ÷ 10 = 9 trays. 9 − 4 = 5 trays left, 5 × 10 = 50 eggs.",
               "90 ÷ 10 = 9 صوانٍ. 9 − 4 = 5 صوانٍ، 5 × 10 = 50 بيضة."),
    ], ["division", "multiplication"])
    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 340, "Catch the multiples of 3 — numbers divisible by 3, faster!",
                    "اجمع مضاعفات العدد 3 — الأعداد التي تقبل القسمة على 3، وأسرع!", ["division", "number_sense"])
    s09 = quiz_stage(r, 9, [
        arith_q("/", 54, 6, 1, "division", H_DIV, H_DIV_AR),
        arith_q("/", 72, 8, 2, "division", H_DIV, H_DIV_AR),
        arith_q("x", 8, 6, 3, "multiplication", H_MUL, H_MUL_AR),
        arith_q("/", 36, 9, 4, "division", H_DIV, H_DIV_AR),
        word_q("40 children are split into 5 equal teams. How many children are in each team?",
               "قُسّم 40 طفلاً إلى 5 فرق متساوية. كم طفلاً في كل فريق؟",
               8, [7, 9, 10], 5, "division", H_DIV, H_DIV_AR,
               "40 ÷ 5 = 8.", "40 ÷ 5 = 8."),
        concept_q("Which division equals 7?",
                  "أي عملية قسمة ناتجها 7؟",
                  ["49 ÷ 7", "42 ÷ 7", "56 ÷ 7", "35 ÷ 7"], 0, "division",
                  "Divide each pair and check.",
                  "اقسم كل زوج وتحقّق.",
                  "49 ÷ 7 = 7.",
                  "49 ÷ 7 = 7."),
    ], ["division", "multiplication"])
    s10 = quiz_stage(r, 10, [
        arith_q("/", 63, 7, 1, "division", H_DIV, H_DIV_AR),
        arith_q("/", 81, 9, 2, "division", H_DIV, H_DIV_AR),
        arith_q("/", 64, 8, 3, "division", H_DIV, H_DIV_AR),
        word_q("A shop sells 96 pens in packs of 8. How many packs is that?",
               "يبيع متجر 96 قلماً في علب، في كل علبة 8 أقلام. كم علبة هذه؟",
               12, [11, 13, 14], 4, "division", H_DIV, H_DIV_AR,
               "96 ÷ 8 = 12.", "96 ÷ 8 = 12."),
        arith_q("x", 9, 7, 5, "multiplication", H_MUL, H_MUL_AR),
        concept_q("Which multiplication checks 72 ÷ 9 = 8?",
                  "أي عملية ضرب تتحقق من أن 72 ÷ 9 = 8؟",
                  ["8 × 9 = 72", "9 × 9 = 72", "8 × 8 = 72", "7 × 9 = 72"],
                  0, "division",
                  "Division and multiplication undo each other.",
                  "القسمة والضرب عكس بعضهما.",
                  "8 × 9 = 72, so 72 ÷ 9 = 8.",
                  "8 × 9 = 72، إذن 72 ÷ 9 = 8."),
    ], ["division", "multiplication"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ------------------------------------------------- fraction/decimal helpers
from fractions import Fraction


def _frac_str(f):
    return "%d/%d" % (f.numerator, f.denominator)


def frac_equiv_q(target, equal, wrongs, seed, skill="fraction_equivalence"):
    """Which fraction equals `target`? The correct option is `equal`
    (a different-looking form of the same value); wrongs are non-equal."""
    t, e = Fraction(target), Fraction(equal)
    assert t == e, "%s != %s" % (target, equal)
    assert target != equal, "equal form must look different from target"
    assert all(Fraction(w) != t for w in wrongs)
    options, ci = _opts4(_frac_str(e), *[_frac_str(Fraction(w)) for w in wrongs], seed)
    if t.numerator % e.numerator == 0 and t.denominator % e.denominator == 0 \
            and t.numerator // e.numerator == t.denominator // e.denominator:
        k = t.numerator // e.numerator
        how_en = "Multiply the top and bottom of %s by %d." % (_frac_str(e), k)
        how_ar = "اضرب البسط والمقام في %s في %d." % (_frac_str(e), k)
    else:
        k = e.numerator // t.numerator
        how_en = "Divide the top and bottom of %s by %d." % (_frac_str(e), k)
        how_ar = "اقسم البسط والمقام في %s على %d." % (_frac_str(e), k)
    return QSpec("Which fraction is equal to %s?" % _frac_str(t),
                 "أي كسر يساوي %s؟" % _frac_str(t),
                 options, ci, skill,
                 "Multiply or divide the top and bottom by the same number.",
                 "اضرب البسط والمقام في العدد نفسه أو اقسمهما عليه.",
                 "%s is equal to %s. %s" % (_frac_str(e), _frac_str(t), how_en),
                 "%s يساوي %s. %s" % (_frac_str(e), _frac_str(t), how_ar))


def frac_compare_q(f1, f2, seed):
    """Which is bigger, f1 or f2? (f1 != f2)."""
    a, b = Fraction(f1), Fraction(f2)
    assert a != b
    big = _frac_str(a) if a > b else _frac_str(b)
    options, ci = _opts4(big, _frac_str(a) if a < b else _frac_str(b),
                         "They are equal", "Cannot tell", seed)
    return QSpec("Which is bigger, %s or %s?" % (_frac_str(a), _frac_str(b)),
                 "أي الكسرين أكبر، %s أم %s؟" % (_frac_str(a), _frac_str(b)),
                 options, ci, "fraction_comparison",
                 "When the tops are the same, the smaller bottom means bigger pieces.",
                 "عند تساوي البسطين، المقام الأصغر يعني قطعاً أكبر.",
                 "%s is bigger than %s." % (big, _frac_str(b) if big == _frac_str(a) else _frac_str(a)),
                 "%s أكبر من %s." % (big, _frac_str(b) if big == _frac_str(a) else _frac_str(a)))


def frac_add_q(f1, f2, seed, skill="fraction_addition"):
    a, b = Fraction(f1), Fraction(f2)
    assert int(f1.split("/")[1]) == int(f2.split("/")[1]), "like denominators only"
    c = a + b
    cands = [c + Fraction(1, c.denominator), c - Fraction(1, c.denominator),
             Fraction(c.numerator + 1, c.denominator),
             Fraction(c.numerator, c.denominator + 1),
             Fraction(c.numerator + 2, c.denominator), Fraction(1, 1)]
    ds = []
    for cand in cands:
        s = _frac_str(cand)
        if cand > 0 and cand != c and s not in ds:
            ds.append(s)
        if len(ds) == 3:
            break
    assert len(ds) == 3, "could not build 3 distractors for %s" % c
    options, ci = _opts4(_frac_str(c), ds[0], ds[1], ds[2], seed)
    return QSpec("What is %s + %s?" % (_frac_str(a), _frac_str(b)),
                 "ما ناتج %s + %s؟" % (_frac_str(a), _frac_str(b)),
                 options, ci, skill,
                 "Add the tops; the bottom stays the same.",
                 "اجمع البسطين؛ والمقام يبقى كما هو.",
                 "%s + %s = %s." % (_frac_str(a), _frac_str(b), _frac_str(c)),
                 "%s + %s = %s." % (_frac_str(a), _frac_str(b), _frac_str(c)))


def frac_of_q(frac, whole, seed):
    f = Fraction(frac)
    assert (f * whole).denominator == 1
    c = int(f * whole)
    options, ci = _opts4(c, c + 1, c - 1, c + 2, seed)
    return QSpec("What is %s of %d?" % (_frac_str(f), whole),
                 "ما ناتج %s من %d؟" % (_frac_str(f), whole),
                 options, ci, "fraction_recognition",
                 "Divide the whole by the bottom, then multiply by the top.",
                 "اقسم الكل على المقام، ثم اضرب في البسط.",
                 "%s of %d = %d." % (_frac_str(f), whole, c),
                 "%s من %d = %d." % (_frac_str(f), whole, c))


def dec_q(op, a, b, seed, skill):
    """Decimal arithmetic with exact Decimal math; answers as plain strings."""
    from decimal import Decimal
    da, db = Decimal(str(a)), Decimal(str(b))
    if op == "+":
        c = da + db
        t_en, t_ar = "What is %s + %s?" % (a, b), "ما ناتج %s + %s؟" % (a, b)
        e = "%s + %s = %s." % (a, b, _dec(c))
    elif op == "-":
        assert da > db
        c = da - db
        t_en, t_ar = "What is %s − %s?" % (a, b), "ما ناتج %s − %s؟" % (a, b)
        e = "%s − %s = %s." % (a, b, _dec(c))
    else:
        raise ValueError(op)
    ds = [_dec(c + Decimal("0.1")), _dec(c - Decimal("0.1")), _dec(c + Decimal("1"))]
    ds = [d for d in ds if d != _dec(c)]
    assert len(ds) == 3, "decimal distractors collided for %s" % c
    options, ci = _opts4(_dec(c), ds[0], ds[1], ds[2], seed)
    assert options[ci] == _dec(c)
    return QSpec(t_en, t_ar, options, ci, skill,
                 "Line up the decimal points, then add or subtract.",
                 "رتّب الفواصل العشرية تحت بعضها، ثم اجمع أو اطرح.",
                 e, e)


def _dec(d):
    return str(d.normalize())


def dec_compare_q(a, b, seed):
    from decimal import Decimal
    da, db = Decimal(str(a)), Decimal(str(b))
    assert da != db
    big = str(a) if da > db else str(b)
    small = str(b) if da > db else str(a)
    options, ci = _opts4(big, small, "They are equal", "Cannot tell", seed)
    return QSpec("Which is bigger, %s or %s?" % (a, b),
                 "أي العددين أكبر، %s أم %s؟" % (a, b),
                 options, ci, "decimal_comparison",
                 "Compare the tenths first, then the hundredths.",
                 "قارن الأعشار أولاً، ثم أجزاء المئة.",
                 "%s is bigger than %s." % (big, small),
                 "%s أكبر من %s." % (big, small))


# ================================================================ REGION 5
def region5():
    r = 5
    s01 = quiz_stage(r, 1, [
        frac_equiv_q("2/4", "1/2", ["1/3", "2/3", "3/4"], 1),
        frac_equiv_q("2/8", "1/4", ["1/2", "1/3", "2/3"], 2),
        concept_q("What does the bottom number of a fraction tell us?",
                  "ماذا يخبرنا المقام (العدد السفلي) في الكسر؟",
                  ["How many equal parts the whole is split into",
                   "How many parts we take",
                   "How big the whole pizza is", "How many wholes there are"],
                  0, "fraction_recognition",
                  "The bottom number counts the parts of the whole.",
                  "العدد السفلي يعدّ أجزاء الكل.",
                  "The denominator tells us how many equal parts the whole is split into.",
                  "المقام يخبرنا إلى كم جزء متساوٍ قُسّم الكل."),
        frac_of_q("1/2", 12, 4),
    ], ["fraction_recognition", "fraction_equivalence"])
    s02 = puzzle_stage(r, 2, [("3/4", 3, 4), ("2/4", 2, 4), ("1/6", 1, 6), ("5/6", 5, 6)],
                       ["fraction_recognition"],
                       instruction_override=(
                           "Match each fraction chip to the pie that shows the same fraction.",
                           "طابق كل قطعة كسر مع الفطيرة التي تمثل الكسر نفسه."))
    s03 = quiz_stage(r, 3, [
        frac_equiv_q("2/4", "1/2", ["2/3", "3/4", "1/6"], 1),
        frac_add_q("1/4", "2/4", 2),
        frac_add_q("1/3", "1/3", 3),
        frac_compare_q("1/2", "1/3", 4),
    ], ["fraction_equivalence", "fraction_addition", "fraction_comparison"])
    s04 = run_stage(r, 4, "multiple_of_5", [5, 7, 10, 3, 15, 8, 20, 11, 25, 6, 30, 9],
                    5, 320, "Catch the multiples of 5 — count by 5s to build fifths!",
                    "اجمع مضاعفات العدد 5 — عدّ بالخمسات لتكوّن الأخماس!", ["fraction_recognition", "number_sense"])
    s05 = quiz_stage(r, 5, [
        frac_equiv_q("3/6", "1/2", ["3/4", "2/3", "1/6"], 1),
        frac_compare_q("2/3", "1/2", 2),
        frac_add_q("2/5", "1/5", 3),
        frac_of_q("1/4", 20, 4),
        concept_q("Which fraction is the same as 1 whole?",
                  "أي كسر يساوي واحداً صحيحاً؟",
                  ["4/4", "3/4", "1/4", "2/4"], 0, "fraction_recognition",
                  "A whole means all the parts are filled.",
                  "الواحد الصحيح يعني أن كل الأجزاء مملوءة.",
                  "4/4 means 4 parts out of 4 — the whole.",
                  "4/4 تعني 4 أجزاء من 4 — أي الواحد الصحيح."),
    ], ["fraction_equivalence", "fraction_comparison", "fraction_addition", "fraction_recognition"])
    s06 = quiz_stage(r, 6, [
        concept_q("Noura says 1/3 is bigger than 1/2 because 3 is bigger than 2. Is she right?",
                  "تقول نورا إن 1/3 أكبر من 1/2 لأن 3 أكبر من 2. هل هي على صواب؟",
                  ["No — the more parts, the smaller each part",
                   "Yes, Noura is right",
                   "They are equal", "Cannot tell"],
                  0, "fraction_comparison",
                  "Think of sharing a pizza: more friends means smaller slices.",
                  "فكّر في تقسيم بيتزا: كلما زاد عدد الأصدقاء صغرت القطع.",
                  "1/2 is bigger than 1/3. More parts means smaller pieces.",
                  "1/2 أكبر من 1/3. كلما زادت الأجزاء صغرت القطعة."),
        frac_compare_q("3/4", "2/3", 2),
        concept_q("Why is 2/4 the same as 1/2?",
                  "لماذا 2/4 يساوي 1/2؟",
                  ["Both show half of the whole", "Because 2 is half of 4 in the top only",
                   "Because 4 is even", "They are not the same"],
                  0, "fraction_equivalence",
                  "Draw both pies — how much is filled?",
                  "ارسم الفطيرتين — كم المقدار المملوء؟",
                  "2 parts out of 4 is the same amount as 1 part out of 2: a half.",
                  "جزآن من 4 يساويان جزءاً واحداً من 2: أي النصف."),
        frac_add_q("1/6", "2/6", 4),
    ], ["fraction_comparison", "fraction_equivalence", "fraction_addition"])
    s07 = puzzle_stage(r, 7, [("1/6", 1, 6), ("2/6", 2, 6), ("3/6", 3, 6), ("4/6", 4, 6)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths make 1/2?",
                                 "كم سدساً يكوّن النصف (1/2)؟",
                                 ["2", "3", "4", "6"], 1),
                       instruction_override=(
                           "Build the sixths family, then answer the follow-up question.",
                           "كوّن عائلة الأسداس، ثم أجب عن السؤال التالي."))
    s08 = run_stage(r, 8, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 22, 11],
                    6, 360, "Catch the even numbers — halves hide in evens, faster!",
                    "اجمع الأعداد الزوجية — الأنصاف تختبئ في الزوجيات، وأسرع!", ["fraction_recognition", "number_sense"])
    s09 = quiz_stage(r, 9, [
        frac_equiv_q("4/6", "2/3", ["4/5", "3/4", "1/6"], 1),
        frac_compare_q("1/4", "1/6", 2),
        frac_add_q("3/8", "2/8", 3),
        frac_of_q("3/4", 12, 4),
        frac_equiv_q("6/9", "2/3", ["1/2", "3/4", "1/4"], 5),
        concept_q("Which fraction is bigger than 1/2?",
                  "أي كسر أكبر من 1/2؟",
                  ["3/4", "1/4", "2/5", "1/3"], 0, "fraction_comparison",
                  "A fraction bigger than a half fills more than half the pie.",
                  "الكسر الأكبر من النصف يملأ أكثر من نصف الفطيرة.",
                  "3/4 is bigger than 1/2.",
                  "3/4 أكبر من 1/2."),
    ], ["fraction_equivalence", "fraction_comparison", "fraction_addition", "fraction_recognition"])
    s10 = quiz_stage(r, 10, [
        frac_equiv_q("6/8", "3/4", ["6/7", "5/6", "1/2"], 1),
        frac_add_q("1/5", "3/5", 2),
        frac_compare_q("5/6", "3/4", 3),
        frac_of_q("2/3", 15, 4),
        concept_q("A pizza is cut into 8 equal slices. Omar eats 3 slices and Layla eats 2 slices. What fraction of the pizza is left?",
                  "قُطّعت بيتزا إلى 8 قطع متساوية. أكل عمر 3 قطع وأكلت ليلى قطعتين. ما الكسر المتبقي من البيتزا؟",
                  ["3/8", "5/8", "2/8", "1/8"], 0, "fraction_addition",
                  "First add what they ate, then subtract from the whole.",
                  "أولاً اجمع ما أكلاه، ثم اطرح من الكل.",
                  "They ate 3/8 + 2/8 = 5/8. The whole is 8/8, so 8/8 − 5/8 = 3/8 is left.",
                  "أكلا 3/8 + 2/8 = 5/8. والكل 8/8، إذن 8/8 − 5/8 = 3/8 متبقٍ."),
        frac_equiv_q("2/6", "1/3", ["1/4", "2/5", "3/4"], 6),
    ], ["fraction_equivalence", "fraction_addition", "fraction_comparison", "fraction_recognition"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    s01 = quiz_stage(r, 1, [
        concept_q("What does the digit 5 mean in 0.5?",
                  "ماذا يعني الرقم 5 في 0.5؟",
                  ["5 tenths", "5 wholes", "5 hundredths", "5 tens"],
                  0, "decimal_recognition",
                  "The first digit after the point is tenths.",
                  "أول رقم بعد الفاصلة هو الأعشار.",
                  "In 0.5, the 5 means 5 tenths.",
                  "في 0.5، الرقم 5 يعني 5 أعشار."),
        dec_compare_q("0.5", "0.35", 2),
        concept_q("Which decimal is equal to 1/2?",
                  "أي عدد عشري يساوي 1/2؟",
                  ["0.5", "0.2", "0.25", "0.75"], 0, "decimal_recognition",
                  "One half of 1 is 0.5.",
                  "نصف الواحد هو 0.5.",
                  "1/2 = 0.5.",
                  "1/2 = 0.5."),
        dec_q("+", "0.3", "0.4", 4, "decimal_addition"),
    ], ["decimal_recognition", "decimal_comparison", "decimal_addition"])
    s02 = puzzle_stage(r, 2, [("0.5", 1, 2), ("0.25", 1, 4), ("0.75", 3, 4), ("0.2", 1, 5)],
                       ["decimal_recognition"],
                       instruction_override=(
                           "Match each decimal to the pie that shows the same part.",
                           "طابق كل عدد عشري مع الفطيرة التي تمثل الجزء نفسه."))
    s03 = quiz_stage(r, 3, [
        dec_q("+", "0.25", "0.5", 1, "decimal_addition"),
        dec_q("-", "0.9", "0.4", 2, "decimal_addition"),
        dec_compare_q("0.75", "0.8", 3),
        dec_q("+", "1.2", "0.8", 4, "decimal_addition"),
    ], ["decimal_addition", "decimal_comparison"])
    s04 = run_stage(r, 4, "multiple_of_5", [5, 7, 10, 3, 15, 8, 20, 11, 25, 6, 30, 9],
                    5, 320, "Catch the multiples of 5 — tenths are counted in 5s too!",
                    "اجمع مضاعفات العدد 5 — الأعشار تُعدّ بالخمسات أيضاً!", ["decimal_recognition", "number_sense"])
    s05 = quiz_stage(r, 5, [
        dec_compare_q("0.6", "0.59", 1),
        dec_q("+", "0.35", "0.25", 2, "decimal_addition"),
        concept_q("Sara has 2.50 pounds. She buys a pencil for 1.25 pounds. How much money is left?",
                  "مع سارة 2.50 جنيه. اشترت قلماً بـ 1.25 جنيه. كم بقي معها؟",
                  ["1.25 pounds", "1.50 pounds", "3.75 pounds", "1.00 pounds"],
                  0, "decimal_addition",
                  "Subtract the price from what she had.",
                  "اطرح السعر مما كان معها.",
                  "2.50 − 1.25 = 1.25 pounds.",
                  "2.50 − 1.25 = 1.25 جنيه."),
        dec_q("-", "1.5", "0.7", 4, "decimal_addition"),
        concept_q("Which decimal is equal to 3/4?",
                  "أي عدد عشري يساوي 3/4؟",
                  ["0.75", "0.34", "0.43", "0.7"], 0, "decimal_recognition",
                  "3 out of 4 is 75 out of 100.",
                  "3 من 4 تساوي 75 من 100.",
                  "3/4 = 0.75.",
                  "3/4 = 0.75."),
    ], ["decimal_comparison", "decimal_addition", "decimal_recognition"])
    s06 = quiz_stage(r, 6, [
        concept_q("Why is 0.5 bigger than 0.35?",
                  "لماذا 0.5 أكبر من 0.35؟",
                  ["0.5 = 0.50, and 50 hundredths is more than 35 hundredths",
                   "Because 5 is bigger than 3", "Because 0.35 has more digits",
                   "They are equal"],
                  0, "decimal_comparison",
                  "Write both with the same number of digits after the point.",
                  "اكتب العددين بنفس عدد الأرقام بعد الفاصلة.",
                  "0.5 = 0.50. 50 hundredths is more than 35 hundredths.",
                  "0.5 = 0.50. و50 جزءاً من المئة أكبر من 35 جزءاً."),
        dec_compare_q("0.09", "0.1", 2),
        concept_q("Tom says 0.25 + 0.25 = 0.50. Is he right?",
                  "يقول توم إن 0.25 + 0.25 = 0.50. هل هو على صواب؟",
                  ["Yes, two quarters make a half", "No, it is 0.40",
                   "No, it is 0.05", "No, it is 0.75"],
                  0, "decimal_addition",
                  "A quarter plus a quarter is a half.",
                  "ربع زائد ربع يساوي نصفاً.",
                  "0.25 + 0.25 = 0.50. Tom is right!",
                  "0.25 + 0.25 = 0.50. توم على صواب!"),
        dec_q("+", "0.6", "0.7", 4, "decimal_addition"),
    ], ["decimal_comparison", "decimal_addition"])
    s07 = quiz_stage(r, 7, [
        word_q("Omar runs 1.5 km on Saturday and 2.5 km on Sunday. How far does he run in total?",
               "جرى عمر 1.5 كم يوم السبت و2.5 كم يوم الأحد. كم جرى في المجموع؟",
               4, [3.5, 4.5, 3], 1, "decimal_addition",
               "Add the two distances.",
               "اجمع المسافتين.",
               "1.5 + 2.5 = 4 km.",
               "1.5 + 2.5 = 4 كم."),
        word_q("A bottle holds 0.75 litres. Layla drinks 0.25 litres. How much is left?",
               "زجاجة بها 0.75 لتر. شربت ليلى 0.25 لتر. كم بقي؟",
               0.5, [0.4, 0.6, 1], 2, "decimal_addition",
               "Subtract what she drank.",
               "اطرح ما شربته.",
               "0.75 − 0.25 = 0.5 litres.",
               "0.75 − 0.25 = 0.5 لتر."),
        word_q("NOVA buys 3 notebooks for 1.2 pounds each. How much does she pay?",
               "اشترت نوفا 3 كراسات، سعر كل كراسة 1.2 جنيه. كم دفعت؟",
               3.6, [3.5, 3.7, 4.2], 3, "decimal_addition",
               "Add 1.2 three times: 1.2 + 1.2 + 1.2.",
               "اجمع 1.2 ثلاث مرات: 1.2 + 1.2 + 1.2.",
               "3 × 1.2 = 3.6 pounds.",
               "3 × 1.2 = 3.6 جنيه."),
        word_q("A ribbon is 2.4 metres long. Sara cuts off 0.9 metres. How long is the ribbon now?",
               "شريط طوله 2.4 متر. قصّت سارة منه 0.9 متر. كم طول الشريط الآن؟",
               1.5, [1.4, 1.6, 3.3], 4, "decimal_addition",
               "Subtract the cut piece.",
               "اطرح الجزء المقصوص.",
               "2.4 − 0.9 = 1.5 metres.",
               "2.4 − 0.9 = 1.5 متر."),
    ], ["decimal_addition"])
    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 360, "Catch the multiples of 3 — hundredths hide in 3s, faster!",
                    "اجمع مضاعفات العدد 3 — أجزاء المئة تختبئ في الثلاثات، وأسرع!", ["decimal_recognition", "number_sense"])
    s09 = quiz_stage(r, 9, [
        dec_compare_q("0.45", "0.5", 1),
        dec_q("+", "0.8", "0.6", 2, "decimal_addition"),
        dec_q("-", "1.1", "0.3", 3, "decimal_addition"),
        concept_q("Which decimal is equal to 1/4?",
                  "أي عدد عشري يساوي 1/4؟",
                  ["0.25", "0.4", "0.14", "0.5"], 0, "decimal_recognition",
                  "One quarter of 1 is 0.25.",
                  "ربع الواحد هو 0.25.",
                  "1/4 = 0.25.",
                  "1/4 = 0.25."),
        dec_compare_q("0.99", "1.0", 5),
        dec_q("+", "0.55", "0.45", 6, "decimal_addition"),
    ], ["decimal_comparison", "decimal_addition", "decimal_recognition"])
    s10 = quiz_stage(r, 10, [
        dec_q("+", "1.75", "0.25", 1, "decimal_addition"),
        dec_compare_q("0.125", "0.13", 2),
        dec_q("-", "3.4", "1.6", 3, "decimal_addition"),
        word_q("A shop sells pencils for 0.75 pounds each. How much do 4 pencils cost?",
               "يبيع متجر الأقلام بسعر 0.75 جنيه للقلم. كم ثمن 4 أقلام؟",
               3, [2.5, 3.5, 4], 4, "decimal_addition",
               "Add 0.75 four times.",
               "اجمع 0.75 أربع مرات.",
               "4 × 0.75 = 3 pounds.",
               "4 × 0.75 = 3 جنيهات."),
        concept_q("Which is the smallest decimal?",
                  "أي عدد عشري هو الأصغر؟",
                  ["0.09", "0.1", "0.2", "0.11"], 0, "decimal_comparison",
                  "Compare the tenths: 0.09 has 0 tenths.",
                  "قارن الأعشار: 0.09 ليس فيه أعشار.",
                  "0.09 is the smallest.",
                  "0.09 هو الأصغر."),
        dec_q("+", "2.35", "1.65", 6, "decimal_addition"),
    ], ["decimal_addition", "decimal_comparison", "decimal_recognition"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ------------------------------------------------- geometry/measure helpers
def perim_q(l, w, seed, skill="perimeter"):
    c = 2 * (l + w)
    options, ci = _opts4(c, c + 2, c - 2, l * w, seed)
    return QSpec("What is the perimeter of a rectangle %d cm long and %d cm wide?" % (l, w),
                 "ما محيط مستطيل طوله %d سم وعرضه %d سم؟" % (l, w),
                 options, ci, skill,
                 "Add all four sides: length + width + length + width.",
                 "اجمع الأضلاع الأربعة: الطول + العرض + الطول + العرض.",
                 "Perimeter = 2 × (%d + %d) = %d cm." % (l, w, c),
                 "المحيط = 2 × (%d + %d) = %d سم." % (l, w, c))


def area_q(l, w, seed, skill="area"):
    c = l * w
    options, ci = _opts4(c, c + l, c - l, 2 * (l + w), seed)
    return QSpec("What is the area of a rectangle %d cm long and %d cm wide?" % (l, w),
                 "ما مساحة مستطيل طوله %d سم وعرضه %d سم؟" % (l, w),
                 options, ci, skill,
                 "Area of a rectangle = length × width.",
                 "مساحة المستطيل = الطول × العرض.",
                 "Area = %d × %d = %d square cm." % (l, w, c),
                 "المساحة = %d × %d = %d سم مربع." % (l, w, c))


def conv_q(value, from_en, from_ar, to_en, to_ar, factor, seed, skill):
    c = value * factor
    ds = (c + factor, c - factor if c > factor else c + 2 * factor, c * 10)
    options, ci = _opts4(c, ds[0], ds[1], ds[2], seed)
    return QSpec("How many %s are in %d %s?" % (to_en, value, from_en),
                 "كم %s في %d %s؟" % (to_ar, value, from_ar),
                 options, ci, skill,
                 "Multiply by %d." % factor,
                 "اضرب في %d." % factor,
                 "%d %s = %d %s." % (value, from_en, c, to_en),
                 "%d %s = %d %s." % (value, from_ar, c, to_ar))


# ================================================================ REGION 7
def region7():
    r = 7
    s01 = quiz_stage(r, 1, [
        concept_q("Which shape has 4 sides of equal length?",
                  "أي شكل له 4 أضلاع متساوية في الطول؟",
                  ["Square", "Triangle", "Circle", "Rectangle"], 0, "geometry_shapes",
                  "Count the sides — and check if they are all the same length.",
                  "عدّ الأضلاع — وتحقّق هل كلها بنفس الطول.",
                  "A square has 4 equal sides.",
                  "المربع له 4 أضلاع متساوية."),
        concept_q("How many sides does a hexagon have?",
                  "كم ضلعاً للشكل السداسي؟",
                  ["6", "5", "7", "8"], 0, "geometry_shapes",
                  "Hexa- means six.",
                  "«سداسي» تعني ستة.",
                  "A hexagon has 6 sides.",
                  "الشكل السداسي له 6 أضلاع."),
        concept_q("Which shape has no straight sides at all?",
                  "أي شكل ليس له أضلاع مستقيمة إطلاقاً؟",
                  ["Circle", "Square", "Triangle", "Pentagon"], 0, "geometry_shapes",
                  "Which shape is round all the way?",
                  "أي شكل دائري تماماً؟",
                  "A circle is round — it has no straight sides.",
                  "الدائرة مستديرة — ليس لها أضلاع مستقيمة."),
        concept_q("How many vertices (corners) does a triangle have?",
                  "كم رأساً (زاوية) للمثلث؟",
                  ["3", "4", "2", "6"], 0, "geometry_shapes",
                  "Count the corners where two sides meet.",
                  "عدّ الزوايا حيث يلتقي ضلعان.",
                  "A triangle has 3 vertices.",
                  "المثلث له 3 رؤوس."),
    ], ["geometry_shapes"])
    s02 = quiz_stage(r, 2, [
        concept_q("Which of these is a rectangle?",
                  "أي مما يلي مستطيل؟",
                  ["A shape with 4 sides and 4 right angles, longer than it is wide",
                   "A shape with 3 sides", "A round shape", "A shape with 5 sides"],
                  0, "geometry_shapes",
                  "A rectangle has 4 sides and 4 square corners.",
                  "المستطيل له 4 أضلاع و4 زوايا قائمة.",
                  "A rectangle has 4 sides and 4 right angles.",
                  "المستطيل له 4 أضلاع و4 زوايا قائمة."),
        concept_q("How many sides does a pentagon have?",
                  "كم ضلعاً للشكل الخماسي؟",
                  ["5", "4", "6", "3"], 0, "geometry_shapes",
                  "Penta- means five.",
                  "«خماسي» تعني خمسة.",
                  "A pentagon has 5 sides.",
                  "الشكل الخماسي له 5 أضلاع."),
        concept_q("Which shape is this? It has 3 sides and 3 corners.",
                  "ما هذا الشكل؟ له 3 أضلاع و3 زوايا.",
                  ["Triangle", "Square", "Circle", "Hexagon"], 0, "geometry_shapes",
                  "Tri- means three.",
                  "«مثلث» تعني ثلاثة.",
                  "A triangle has 3 sides and 3 corners.",
                  "المثلث له 3 أضلاع و3 زوايا."),
        concept_q("Which shape has 4 right angles but its sides are NOT all equal?",
                  "أي شكل له 4 زوايا قائمة لكن أضلاعه ليست كلها متساوية؟",
                  ["Rectangle", "Square", "Triangle", "Circle"], 0, "geometry_shapes",
                  "A square has 4 right angles too — but all its sides are equal.",
                  "المربع له 4 زوايا قائمة أيضاً — لكن كل أضلاعه متساوية.",
                  "A rectangle has 4 right angles, with opposite sides equal.",
                  "المستطيل له 4 زوايا قائمة، وأضلاعه المتقابلة متساوية."),
    ], ["geometry_shapes"])
    s03 = quiz_stage(r, 3, [
        concept_q("What is a right angle?",
                  "ما الزاوية القائمة؟",
                  ["An angle of 90°", "An angle of 45°", "An angle of 180°", "An angle of 30°"],
                  0, "geometry_angles",
                  "A right angle is a square corner, like the corner of a book.",
                  "الزاوية القائمة زاوية مربعة، مثل زاوية الكتاب.",
                  "A right angle measures 90°.",
                  "الزاوية القائمة قياسها 90 درجة."),
        concept_q("Which angle is smaller than a right angle?",
                  "أي زاوية أصغر من الزاوية القائمة؟",
                  ["45°", "90°", "120°", "180°"], 0, "geometry_angles",
                  "An acute angle is smaller than 90°.",
                  "الزاوية الحادة أصغر من 90 درجة.",
                  "45° is smaller than 90° — it is an acute angle.",
                  "45 درجة أصغر من 90 درجة — إنها زاوية حادة."),
        concept_q("What do we call an angle bigger than 90° but smaller than 180°?",
                  "ماذا نسمي الزاوية الأكبر من 90 درجة والأصغر من 180 درجة؟",
                  ["Obtuse angle", "Right angle", "Acute angle", "Straight angle"],
                  0, "geometry_angles",
                  "Obtuse angles are wide and open.",
                  "الزاوية المنفرجة واسعة ومفتوحة.",
                  "An obtuse angle is bigger than 90° and smaller than 180°.",
                  "الزاوية المنفرجة أكبر من 90 درجة وأصغر من 180 درجة."),
        concept_q("How many degrees are in a straight angle (a straight line)?",
                  "كم درجة في الزاوية المستقيمة (الخط المستقيم)؟",
                  ["180°", "90°", "360°", "45°"], 0, "geometry_angles",
                  "A straight line is two right angles put together.",
                  "الخط المستقيم زاويتان قائمتان معاً.",
                  "A straight angle is 180°.",
                  "الزاوية المستقيمة 180 درجة."),
    ], ["geometry_angles"])
    s04 = run_stage(r, 4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 22, 11],
                    5, 340, "Catch the even numbers — even-sided shapes need evens!",
                    "اجمع الأعداد الزوجية — الأشكال زوجية الأضلاع تحتاج الزوجيات!", ["geometry_shapes", "number_sense"])
    s05 = quiz_stage(r, 5, [
        perim_q(5, 3, 1),
        concept_q("How many right angles does a rectangle have?",
                  "كم زاوية قائمة في المستطيل؟",
                  ["4", "2", "1", "0"], 0, "geometry_angles",
                  "Every corner of a rectangle is a square corner.",
                  "كل زاوية في المستطيل زاوية مربعة.",
                  "A rectangle has 4 right angles.",
                  "المستطيل له 4 زوايا قائمة."),
        area_q(6, 4, 3),
        concept_q("Which shape has 8 sides?",
                  "أي شكل له 8 أضلاع؟",
                  ["Octagon", "Hexagon", "Pentagon", "Square"], 0, "geometry_shapes",
                  "Octa- means eight.",
                  "«ثماني» تعني ثمانية.",
                  "An octagon has 8 sides.",
                  "الشكل الثماني له 8 أضلاع."),
        concept_q("What is the name of a 3-sided shape with all sides equal?",
                  "ما اسم الشكل الثلاثي الذي كل أضلاعه متساوية؟",
                  ["Equilateral triangle", "Right triangle", "Square", "Rectangle"],
                  0, "geometry_shapes",
                  "Equilateral means all sides equal.",
                  "«متساوي الأضلاع» تعني كل الأضلاع متساوية.",
                  "An equilateral triangle has 3 equal sides.",
                  "المثلث متساوي الأضلاع له 3 أضلاع متساوية."),
    ], ["perimeter", "area", "geometry_angles", "geometry_shapes"])
    s06 = quiz_stage(r, 6, [
        concept_q("Why does a square have 4 right angles?",
                  "لماذا للمربع 4 زوايا قائمة؟",
                  ["Its sides meet at square corners", "Because it has 4 sides",
                   "Because it is small", "Because it is red"],
                  0, "geometry_angles",
                  "Think about how the sides meet.",
                  "فكّر في كيفية التقاء الأضلاع.",
                  "A square's sides meet at 90° corners — that is what makes it a square.",
                  "أضلاع المربع تلتقي في زوايا 90 درجة — وهذا ما يجعله مربعاً."),
        concept_q("NOVA draws a shape with 4 sides: two long and two short, and 4 right angles. What is it?",
                  "رسمت نوفا شكلاً له 4 أضلاع: ضلعان طويلان وضلعان قصيران، و4 زوايا قائمة. ما هو؟",
                  ["Rectangle", "Square", "Triangle", "Circle"], 0, "geometry_shapes",
                  "A square needs ALL sides equal.",
                  "المربع يحتاج كل الأضلاع متساوية.",
                  "A rectangle: 4 right angles, opposite sides equal.",
                  "مستطيل: 4 زوايا قائمة، والأضلاع المتقابلة متساوية."),
        concept_q("Which angle is an obtuse angle?",
                  "أي زاوية منفرجة؟",
                  ["120°", "90°", "45°", "30°"], 0, "geometry_angles",
                  "Obtuse means bigger than 90°.",
                  "المنفرجة تعني أكبر من 90 درجة.",
                  "120° is bigger than 90° and smaller than 180° — obtuse.",
                  "120 درجة أكبر من 90 وأصغر من 180 — منفرجة."),
        concept_q("Tom says a triangle can have 2 right angles. Is he right?",
                  "يقول توم إن المثلث يمكن أن تكون فيه زاويتان قائمتان. هل هو على صواب؟",
                  ["No — the angles of a triangle add up to 180°",
                   "Yes — any triangle can", "Yes — if it is big enough",
                   "No — a triangle has no right angles"],
                  0, "geometry_angles",
                  "The three angles of a triangle add up to 180°.",
                  "زوايا المثلث الثلاث مجموعها 180 درجة.",
                  "Two right angles would already make 180°, leaving 0° for the third angle. Impossible!",
                  "زاويتان قائمتان مجموعهما 180 درجة، فلا يبقى شيء للزاوية الثالثة. مستحيل!"),
    ], ["geometry_angles", "geometry_shapes"])
    s07 = quiz_stage(r, 7, [
        word_q("A garden is a rectangle 9 m long and 4 m wide. A fence goes all around it. How long is the fence?",
               "حديقة مستطيلة طولها 9 م وعرضها 4 م. سياج يحيط بها من كل الجهات. كم طول السياج؟",
               26, [25, 27, 36], 1, "perimeter",
               "Perimeter = 2 × (length + width).",
               "المحيط = 2 × (الطول + العرض).",
               "Perimeter = 2 × (9 + 4) = 26 m.",
               "المحيط = 2 × (9 + 4) = 26 م."),
        word_q("A carpet is 5 m long and 3 m wide. What is its area?",
               "سجادة طولها 5 م وعرضها 3 م. ما مساحتها؟",
               15, [14, 16, 8], 2, "area",
               "Area = length × width.",
               "المساحة = الطول × العرض.",
               "Area = 5 × 3 = 15 square metres.",
               "المساحة = 5 × 3 = 15 متراً مربعاً."),
        word_q("A square garden has sides of 7 m. What is its perimeter?",
               "حديقة مربعة طول ضلعها 7 م. ما محيطها؟",
               28, [27, 29, 49], 3, "perimeter",
               "A square has 4 equal sides: 4 × 7.",
               "المربع له 4 أضلاع متساوية: 4 × 7.",
               "Perimeter = 4 × 7 = 28 m.",
               "المحيط = 4 × 7 = 28 م."),
        word_q("A tile is a square with sides of 6 cm. What is its area?",
               "بلاطة مربعة طول ضلعها 6 سم. ما مساحتها؟",
               36, [35, 37, 24], 4, "area",
               "Area of a square = side × side.",
               "مساحة المربع = الضلع × الضلع.",
               "Area = 6 × 6 = 36 square cm.",
               "المساحة = 6 × 6 = 36 سم مربع."),
    ], ["perimeter", "area"])
    s08 = run_stage(r, 8, "multiple_of_5", [5, 3, 10, 7, 15, 4, 20, 9, 25, 6, 30, 8],
                    6, 380, "Catch the multiples of 5 — five-sided pentagons love 5s, faster!",
                    "اجمع مضاعفات العدد 5 — الخماسيات تحب الخمسات، وأسرع!", ["geometry_shapes", "number_sense"])
    s09 = quiz_stage(r, 9, [
        concept_q("How many sides does a heptagon have?",
                  "كم ضلعاً للشكل السباعي؟",
                  ["7", "6", "8", "5"], 0, "geometry_shapes",
                  "Hepta- means seven.",
                  "«سباعي» تعني سبعة.",
                  "A heptagon has 7 sides.",
                  "الشكل السباعي له 7 أضلاع."),
        perim_q(8, 5, 2),
        area_q(7, 3, 3),
        concept_q("Which angle is a right angle?",
                  "أي زاوية قائمة؟",
                  ["90°", "60°", "100°", "180°"], 0, "geometry_angles",
                  "A right angle is exactly 90°.",
                  "الزاوية القائمة 90 درجة بالضبط.",
                  "90° is a right angle.",
                  "90 درجة زاوية قائمة."),
        concept_q("A shape has 6 equal sides and 6 equal angles. What is it?",
                  "شكل له 6 أضلاع متساوية و6 زوايا متساوية. ما هو؟",
                  ["Regular hexagon", "Square", "Pentagon", "Octagon"],
                  0, "geometry_shapes",
                  "Regular means all sides and angles equal; hexa means six.",
                  "«منتظم» تعني كل الأضلاع والزوايا متساوية؛ و«سداسي» تعني ستة.",
                  "A regular hexagon has 6 equal sides and 6 equal angles.",
                  "السداسي المنتظم له 6 أضلاع متساوية و6 زوايا متساوية."),
        concept_q("What is the perimeter of a square with sides of 9 cm?",
                  "ما محيط مربع طول ضلعه 9 سم؟",
                  ["36 cm", "18 cm", "81 cm", "27 cm"], 0, "perimeter",
                  "A square has 4 equal sides: 4 × 9.",
                  "المربع له 4 أضلاع متساوية: 4 × 9.",
                  "Perimeter = 4 × 9 = 36 cm.",
                  "المحيط = 4 × 9 = 36 سم."),
    ], ["geometry_shapes", "perimeter", "area", "geometry_angles"])
    s10 = quiz_stage(r, 10, [
        perim_q(12, 7, 1),
        area_q(9, 8, 2),
        concept_q("Which shape has the most sides?",
                  "أي شكل له أكبر عدد من الأضلاع؟",
                  ["Decagon (10 sides)", "Octagon (8 sides)", "Hexagon (6 sides)", "Pentagon (5 sides)"],
                  0, "geometry_shapes",
                  "Deca- means ten.",
                  "«عشاري» تعني عشرة.",
                  "A decagon has 10 sides — the most here.",
                  "الشكل العشاري له 10 أضلاع — وهو الأكبر هنا."),
        word_q("A rectangular playground is 15 m long and 10 m wide. What is its area?",
               "ملعب مستطيل طوله 15 م وعرضه 10 م. ما مساحته؟",
               150, [149, 151, 50], 4, "area",
               "Area = length × width.",
               "المساحة = الطول × العرض.",
               "Area = 15 × 10 = 150 square metres.",
               "المساحة = 15 × 10 = 150 متراً مربعاً."),
        concept_q("How many right angles are in a square and a rectangle put together?",
                  "كم زاوية قائمة في مربع ومستطيل معاً؟",
                  ["8", "4", "6", "2"], 0, "geometry_angles",
                  "A square has 4 right angles and a rectangle has 4.",
                  "المربع له 4 زوايا قائمة والمستطيل له 4.",
                  "4 + 4 = 8 right angles.",
                  "4 + 4 = 8 زوايا قائمة."),
        area_q(11, 5, 6),
    ], ["perimeter", "area", "geometry_shapes", "geometry_angles"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    s01 = quiz_stage(r, 1, [
        conv_q(3, "metres", "أمتار", "centimetres", "سنتيمتراً", 100, 1, "measurement_length"),
        conv_q(2, "kilograms", "كيلوجرامات", "grams", "جراماً", 1000, 2, "measurement_mass"),
        concept_q("Which is longer: 1 metre or 90 centimetres?",
                  "أيهما أطول: متر واحد أم 90 سنتيمتراً؟",
                  ["1 metre", "90 centimetres", "They are equal", "Cannot tell"],
                  0, "measurement_length",
                  "1 metre = 100 centimetres.",
                  "المتر الواحد = 100 سنتيمتر.",
                  "1 metre = 100 cm, which is longer than 90 cm.",
                  "المتر الواحد = 100 سم، وهو أطول من 90 سم."),
        conv_q(4, "litres", "لترات", "millilitres", "ملليلتراً", 1000, 4, "measurement_capacity"),
    ], ["measurement_length", "measurement_mass", "measurement_capacity"])
    s02 = quiz_stage(r, 2, [
        concept_q("Which unit would you use to measure the length of a classroom?",
                  "أي وحدة تستخدم لقياس طول فصل دراسي؟",
                  ["Metres", "Millimetres", "Kilograms", "Litres"],
                  0, "measurement_length",
                  "A classroom is several metres long.",
                  "الفصل الدراسي طوله عدة أمتار.",
                  "Metres are the right unit for a classroom.",
                  "الأمتار هي الوحدة المناسبة للفصل الدراسي."),
        concept_q("Which unit would you use to weigh an apple?",
                  "أي وحدة تستخدم لوزن تفاحة؟",
                  ["Grams", "Kilograms", "Metres", "Hours"],
                  0, "measurement_mass",
                  "An apple is light — a few hundred grams.",
                  "التفاحة خفيفة — بضع مئات من الجرامات.",
                  "Grams are the right unit for an apple.",
                  "الجرامات هي الوحدة المناسبة للتفاحة."),
        conv_q(5, "hours", "ساعات", "minutes", "دقيقةً", 60, 3, "measurement_time"),
        concept_q("Which holds more: 2 litres or 1500 millilitres?",
                  "أيهما أكبر: لتران أم 1500 ملليلتر؟",
                  ["2 litres", "1500 millilitres", "They are equal", "Cannot tell"],
                  0, "measurement_capacity",
                  "2 litres = 2000 millilitres.",
                  "اللتران = 2000 ملليلتر.",
                  "2 litres = 2000 ml, which is more than 1500 ml.",
                  "اللتران = 2000 ملليلتر، وهو أكبر من 1500 ملليلتر."),
    ], ["measurement_length", "measurement_mass", "measurement_time", "measurement_capacity"])
    s03 = quiz_stage(r, 3, [
        conv_q(7, "metres", "أمتار", "centimetres", "سنتيمتراً", 100, 1, "measurement_length"),
        conv_q(6, "kilograms", "كيلوجرامات", "grams", "جراماً", 1000, 2, "measurement_mass"),
        conv_q(3, "hours", "ساعات", "minutes", "دقيقةً", 60, 3, "measurement_time"),
        conv_q(2, "litres", "لترات", "millilitres", "ملليلتراً", 1000, 4, "measurement_capacity"),
    ], ["measurement_length", "measurement_mass", "measurement_time", "measurement_capacity"])
    s04 = run_stage(r, 4, "multiple_of_5", [5, 7, 10, 3, 15, 8, 20, 11, 25, 6, 30, 9],
                    5, 340, "Catch the multiples of 5 — the 5-minute marks on a clock!",
                    "اجمع مضاعفات العدد 5 — علامات الدقائق الخمس على الساعة!", ["measurement_time", "number_sense"])
    s05 = quiz_stage(r, 5, [
        concept_q("Sara's ribbon is 250 cm long. How long is it in metres?",
                  "طول شريط سارة 250 سم. كم طوله بالأمتار؟",
                  ["2.5 m", "25 m", "2 m", "0.25 m"], 0, "measurement_length",
                  "100 cm = 1 m, so divide by 100.",
                  "100 سم = 1 م، إذن اقسم على 100.",
                  "250 cm ÷ 100 = 2.5 m.",
                  "250 سم ÷ 100 = 2.5 م."),
        concept_q("A bag of rice weighs 3 kg. How many grams is that?",
                  "كيس أرز وزنه 3 كجم. كم جراماً هذا؟",
                  ["3000 g", "300 g", "30 g", "3 g"], 0, "measurement_mass",
                  "1 kg = 1000 g.",
                  "الكيلوجرام الواحد = 1000 جرام.",
                  "3 kg = 3000 g.",
                  "3 كجم = 3000 جرام."),
        conv_q(8, "minutes", "دقائق", "seconds", "ثانيةً", 60, 3, "measurement_time"),
        concept_q("Which is heavier: 2 kg or 2500 g?",
                  "أيهما أثقل: 2 كجم أم 2500 جرام؟",
                  ["2500 g", "2 kg", "They are equal", "Cannot tell"],
                  0, "measurement_mass",
                  "2 kg = 2000 g.",
                  "2 كجم = 2000 جرام.",
                  "2500 g is more than 2000 g.",
                  "2500 جرام أكبر من 2000 جرام."),
        conv_q(9, "metres", "أمتار", "centimetres", "سنتيمتراً", 100, 5, "measurement_length"),
    ], ["measurement_length", "measurement_mass", "measurement_time"])
    s06 = quiz_stage(r, 6, [
        concept_q("Why do we measure a road in kilometres, not centimetres?",
                  "لماذا نقيس الطريق بالكيلومترات وليس بالسنتيمترات؟",
                  ["The numbers would be huge in centimetres",
                   "Because roads are red", "Because centimetres are only for water",
                   "Because kilometres are smaller"],
                  0, "measurement_length",
                  "Pick a unit that fits the size — big things need big units.",
                  "اختر وحدة تناسب الحجم — الأشياء الكبيرة تحتاج وحدات كبيرة.",
                  "A 5 km road is 500,000 cm — kilometres keep the number small.",
                  "طريق طوله 5 كم يساوي 500,000 سم — الكيلومترات تُبقي العدد صغيراً."),
        concept_q("A jug holds 1 litre. Omar pours out 300 ml. How much is left?",
                  "إبريق به لتر واحد. سكب عمر 300 ملليلتر. كم بقي؟",
                  ["700 ml", "300 ml", "1300 ml", "100 ml"], 0, "measurement_capacity",
                  "1 litre = 1000 ml.",
                  "اللتر الواحد = 1000 ملليلتر.",
                  "1000 ml − 300 ml = 700 ml.",
                  "1000 ملليلتر − 300 ملليلتر = 700 ملليلتر."),
        concept_q("Tom says 1 hour 30 minutes is the same as 90 minutes. Is he right?",
                  "يقول توم إن ساعة و30 دقيقة هي نفسها 90 دقيقة. هل هو على صواب؟",
                  ["Yes — 1 hour is 60 minutes, plus 30 is 90",
                   "No — it is 130 minutes", "No — it is 60 minutes", "No — it is 30 minutes"],
                  0, "measurement_time",
                  "1 hour = 60 minutes.",
                  "الساعة الواحدة = 60 دقيقة.",
                  "60 + 30 = 90 minutes. Tom is right!",
                  "60 + 30 = 90 دقيقة. توم على صواب!"),
        concept_q("Which is the best unit to measure the mass of an elephant?",
                  "ما أفضل وحدة لقياس كتلة فيل؟",
                  ["Kilograms", "Grams", "Millilitres", "Centimetres"],
                  0, "measurement_mass",
                  "An elephant weighs thousands of kilograms.",
                  "الفيل يزن آلاف الكيلوجرامات.",
                  "Kilograms — grams would give a huge number.",
                  "الكيلوجرامات — الجرامات ستعطي عدداً ضخماً."),
    ], ["measurement_length", "measurement_capacity", "measurement_time", "measurement_mass"])
    s07 = quiz_stage(r, 7, [
        word_q("A film starts at 3:00 and lasts 45 minutes. What time does it end?",
               "يبدأ فيلم الساعة 3:00 ويستمر 45 دقيقة. في أي وقت ينتهي؟",
               "3:45", ["3:30", "4:45", "3:15"], 1, "measurement_time",
               "Add 45 minutes to 3:00.",
               "أضف 45 دقيقة إلى 3:00.",
               "3:00 + 45 minutes = 3:45.",
               "3:00 + 45 دقيقة = 3:45."),
        word_q("Layla's journey takes 2 hours 15 minutes. She leaves at 9:00. When does she arrive?",
               "رحلة ليلى تستغرق ساعتين و15 دقيقة. غادرت الساعة 9:00. متى تصل؟",
               "11:15", ["11:00", "10:15", "12:15"], 2, "measurement_time",
               "Add 2 hours, then 15 minutes.",
               "أضف ساعتين، ثم 15 دقيقة.",
               "9:00 + 2 hours = 11:00, then + 15 minutes = 11:15.",
               "9:00 + ساعتان = 11:00، ثم + 15 دقيقة = 11:15."),
        word_q("A rope is 5 m long. Sara cuts off 2 m 30 cm. How much rope is left?",
               "حبل طوله 5 م. قصّت سارة منه مترين و30 سم. كم بقي من الحبل؟",
               "2 m 70 cm", ["2 m 30 cm", "3 m 70 cm", "2 m"], 3, "measurement_length",
               "5 m = 500 cm. 500 − 230 = 270 cm.",
               "5 م = 500 سم. 500 − 230 = 270 سم.",
               "5 m − 2 m 30 cm = 2 m 70 cm.",
               "5 م − متران و30 سم = متران و70 سم."),
        word_q("A tank holds 8 litres of water. 3 litres 500 ml are used. How much water is left?",
               "خزان به 8 لترات من الماء. استُخدم 3 لترات و500 ملليلتر. كم بقي من الماء؟",
               "4 litres 500 ml", ["4 litres", "5 litres 500 ml", "3 litres 500 ml"],
               4, "measurement_capacity",
               "8 litres = 8000 ml. 8000 − 3500 = 4500 ml.",
               "8 لترات = 8000 ملليلتر. 8000 − 3500 = 4500 ملليلتر.",
               "8 litres − 3 litres 500 ml = 4 litres 500 ml.",
               "8 لترات − 3 لترات و500 ملليلتر = 4 لترات و500 ملليلتر."),
    ], ["measurement_time", "measurement_length", "measurement_capacity"])
    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 380, "Catch the multiples of 3 — three of everything, faster!",
                    "اجمع مضاعفات العدد 3 — ثلاثة من كل شيء، وأسرع!", ["measurement_length", "number_sense"])
    s09 = quiz_stage(r, 9, [
        conv_q(12, "minutes", "دقيقة", "seconds", "ثانيةً", 60, 1, "measurement_time"),
        concept_q("Which is longer: 150 cm or 2 m?",
                  "أيهما أطول: 150 سم أم متران؟",
                  ["2 m", "150 cm", "They are equal", "Cannot tell"],
                  0, "measurement_length",
                  "2 m = 200 cm.",
                  "المتران = 200 سم.",
                  "2 m = 200 cm, which is longer than 150 cm.",
                  "المتران = 200 سم، وهو أطول من 150 سم."),
        conv_q(4, "kilograms", "كيلوجرامات", "grams", "جراماً", 1000, 3, "measurement_mass"),
        concept_q("A bottle holds 500 ml. How many bottles fill 2 litres?",
                  "زجاجة سعتها 500 ملليلتر. كم زجاجة تملأ لترين؟",
                  ["4", "2", "5", "10"], 0, "measurement_capacity",
                  "2 litres = 2000 ml.",
                  "اللتران = 2000 ملليلتر.",
                  "2000 ÷ 500 = 4 bottles.",
                  "2000 ÷ 500 = 4 زجاجات."),
        conv_q(6, "metres", "أمتار", "centimetres", "سنتيمتراً", 100, 5, "measurement_length"),
        concept_q("How many minutes are in 1 hour 45 minutes?",
                  "كم دقيقة في ساعة و45 دقيقة؟",
                  ["105", "145", "95", "60"], 0, "measurement_time",
                  "1 hour = 60 minutes.",
                  "الساعة الواحدة = 60 دقيقة.",
                  "60 + 45 = 105 minutes.",
                  "60 + 45 = 105 دقيقة."),
    ], ["measurement_time", "measurement_length", "measurement_mass", "measurement_capacity"])
    s10 = quiz_stage(r, 10, [
        concept_q("A runner covers 3 km in 30 minutes. How far does she run in 1 hour at the same speed?",
                  "قطعت عدّاءة 3 كم في 30 دقيقة. كم تقطع في ساعة بنفس السرعة؟",
                  ["6 km", "3 km", "9 km", "30 km"], 0, "measurement_length",
                  "1 hour is twice 30 minutes.",
                  "الساعة ضعف الـ 30 دقيقة.",
                  "Twice the time, twice the distance: 6 km.",
                  "ضعف الزمن يعني ضعف المسافة: 6 كم."),
        conv_q(11, "hours", "ساعة", "minutes", "دقيقةً", 60, 2, "measurement_time"),
        concept_q("Which is heavier: 5 kg of feathers or 5 kg of stones?",
                  "أيهما أثقل: 5 كجم من الريش أم 5 كجم من الحجارة؟",
                  ["They weigh the same", "The stones", "The feathers", "Cannot tell"],
                  0, "measurement_mass",
                  "Both are 5 kg!",
                  "كلاهما 5 كجم!",
                  "5 kg is 5 kg — they weigh the same.",
                  "5 كجم هي 5 كجم — وزنهما متساوٍ."),
        word_q("A baker needs 2 kg 500 g of flour. He has 1 kg 750 g. How much more flour does he need?",
               "يحتاج خبّاز إلى 2 كجم و500 جرام من الدقيق. لديه كجم و750 جراماً. كم يحتاج من الدقيق أيضاً؟",
               "750 g", ["500 g", "1 kg", "250 g"], 4, "measurement_mass",
               "2 kg 500 g = 2500 g; 1 kg 750 g = 1750 g.",
               "2 كجم و500 جرام = 2500 جرام؛ وكجم و750 جراماً = 1750 جراماً.",
               "2500 − 1750 = 750 g.",
               "2500 − 1750 = 750 جراماً."),
        conv_q(15, "metres", "متراً", "centimetres", "سنتيمتراً", 100, 5, "measurement_length"),
        concept_q("How many 250 ml cups fill a 2-litre jug?",
                  "كم كوباً سعة كل منها 250 ملليلتراً يملأ إبريقاً سعته لتران؟",
                  ["8", "4", "2", "10"], 0, "measurement_capacity",
                  "2 litres = 2000 ml.",
                  "اللتران = 2000 ملليلتر.",
                  "2000 ÷ 250 = 8 cups.",
                  "2000 ÷ 250 = 8 أكواب."),
    ], ["measurement_length", "measurement_time", "measurement_mass", "measurement_capacity"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ------------------------------------------------- ratio/algebra helpers
from math import gcd


def ratio_simplify_q(a, b, seed, skill="ratio"):
    g = gcd(a, b)
    sa, sb = a // g, b // g
    correct = "%d:%d" % (sa, sb)
    cands = ["%d:%d" % (sa + 1, sb), "%d:%d" % (sa, sb + 1), "%d:%d" % (a, b),
             "%d:%d" % (sb, sa)]
    ds = []
    for c in cands:
        if c != correct and c not in ds:
            ds.append(c)
        if len(ds) == 3:
            break
    options, ci = _opts4(correct, ds[0], ds[1], ds[2], seed)
    return QSpec("Simplify the ratio %d:%d." % (a, b),
                 "بسّط النسبة %d:%d." % (a, b),
                 options, ci, skill,
                 "Divide both parts by the same number.",
                 "اقسم الطرفين على العدد نفسه.",
                 "%d:%d simplifies to %s (divide both parts by %d)." % (a, b, correct, g),
                 "النسبة %d:%d تُبسّط إلى %s (اقسم الطرفين على %d)." % (a, b, correct, g))


def percent_q(p, n, seed, skill="percentage"):
    assert (p * n) % 100 == 0
    c = p * n // 100
    options, ci = _opts4(c, c + 5, c - 5 if c > 5 else c + 10, c * 2, seed)
    return QSpec("What is %d%% of %d?" % (p, n),
                 "ما ناتج %d%% من %d؟" % (p, n),
                 options, ci, skill,
                 "Find 1% first, then multiply.",
                 "أوجد 1% أولاً، ثم اضرب.",
                 "%d%% of %d = %d." % (p, n, c),
                 "%d%% من %d = %d." % (p, n, c))


def eq_q(kind, a, b, seed, skill="algebra_equations"):
    """One-step equation. kind: 'x+a=b', 'x-a=b', 'a*x=b', 'x/a=b'."""
    if kind == "x+a=b":
        c = b - a
        assert c > 0
        t_en, t_ar = "Solve for x: x + %d = %d" % (a, b), "حلّ المعادلة: س + %d = %d" % (a, b)
        e = "x = %d − %d = %d." % (b, a, c)
        e_ar = "س = %d − %d = %d." % (b, a, c)
    elif kind == "x-a=b":
        c = b + a
        t_en, t_ar = "Solve for x: x − %d = %d" % (a, b), "حلّ المعادلة: س − %d = %d" % (a, b)
        e = "x = %d + %d = %d." % (b, a, c)
        e_ar = "س = %d + %d = %d." % (b, a, c)
    elif kind == "a*x=b":
        assert b % a == 0
        c = b // a
        t_en, t_ar = "Solve for x: %d × x = %d" % (a, b), "حلّ المعادلة: %d × س = %d" % (a, b)
        e = "x = %d ÷ %d = %d." % (b, a, c)
        e_ar = "س = %d ÷ %d = %d." % (b, a, c)
    elif kind == "x/a=b":
        c = a * b
        t_en, t_ar = "Solve for x: x ÷ %d = %d" % (a, b), "حلّ المعادلة: س ÷ %d = %d" % (a, b)
        e = "x = %d × %d = %d." % (a, b, c)
        e_ar = "س = %d × %d = %d." % (a, b, c)
    else:
        raise ValueError(kind)
    options, ci = _opts4(c, c + 1, c - 1, c + 2, seed)
    return QSpec(t_en, t_ar, options, ci, skill,
                 "Undo the operation to find x.",
                 "اعكس العملية لإيجاد س.",
                 e, e_ar)


def seq_q(start, step, count, seed, skill="algebra_patterns", op="+"):
    nums = [start + i * step for i in range(count)]
    if op == "-":
        nums = [start - i * step for i in range(count)]
    nxt = nums[-1] + step if op == "+" else nums[-1] - step
    shown = ", ".join(str(n) for n in nums) + ", ?"
    options, ci = _opts4(nxt, nxt + step, nxt - step, nxt + 2 * step, seed)
    return QSpec("What is the next number? %s" % shown,
                 "ما العدد التالي؟ %s" % shown,
                 options, ci, skill,
                 "Find the pattern: how much changes each time?",
                 "جد النمط: كم يتغير العدد في كل مرة؟",
                 "The pattern adds %d each time: %s, %d." % (step, shown, nxt) if op == "+" else
                 "The pattern subtracts %d each time: %s, %d." % (step, shown, nxt),
                 "النمط يضيف %d في كل مرة: %s، %d." % (step, shown, nxt) if op == "+" else
                 "النمط يطرح %d في كل مرة: %s، %d." % (step, shown, nxt))


# ================================================================ REGION 9
def region9():
    r = 9
    s01 = quiz_stage(r, 1, [
        concept_q("What does the ratio 2:3 mean?",
                  "ماذا تعني النسبة 2:3؟",
                  ["For every 2 of one thing, there are 3 of another",
                   "2 take away 3", "2 times 3", "2 divided by 3 is 3"],
                  0, "ratio",
                  "A ratio compares two amounts.",
                  "النسبة تقارن بين مقدارين.",
                  "2:3 means for every 2 of one thing, there are 3 of another.",
                  "2:3 تعني أنه مقابل كل 2 من شيء، هناك 3 من شيء آخر."),
        ratio_simplify_q(4, 6, 2),
        concept_q("In a class there are 10 boys and 15 girls. What is the ratio of boys to girls?",
                  "في فصل 10 أولاد و15 بنتاً. ما نسبة الأولاد إلى البنات؟",
                  ["2:3", "10:15", "3:2", "1:5"], 0, "ratio",
                  "Simplify 10:15 by dividing both parts by 5.",
                  "بسّط 10:15 بقسمة الطرفين على 5.",
                  "10:15 simplifies to 2:3.",
                  "النسبة 10:15 تُبسّط إلى 2:3."),
        ratio_simplify_q(8, 12, 4),
    ], ["ratio"])
    s02 = quiz_stage(r, 2, [
        ratio_simplify_q(6, 9, 1),
        ratio_simplify_q(10, 15, 2),
        concept_q("Which ratio is the same as 1:2?",
                  "أي نسبة تساوي 1:2؟",
                  ["3:6", "2:1", "1:3", "2:3"], 0, "ratio",
                  "Multiply both parts of 1:2 by the same number.",
                  "اضرب طرفي 1:2 في العدد نفسه.",
                  "1:2 = 3:6.",
                  "1:2 = 3:6."),
        ratio_simplify_q(12, 18, 4),
    ], ["ratio"])
    s03 = quiz_stage(r, 3, [
        percent_q(50, 40, 1),
        percent_q(25, 80, 2),
        percent_q(10, 90, 3),
        percent_q(20, 60, 4),
    ], ["percentage"])
    s04 = run_stage(r, 4, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    5, 360, "Catch the multiples of 3 — ratios of 3 are everywhere!",
                    "اجمع مضاعفات العدد 3 — نسب الثلاثة في كل مكان!", ["ratio", "number_sense"])
    s05 = quiz_stage(r, 5, [
        ratio_simplify_q(15, 25, 1),
        percent_q(75, 40, 2),
        concept_q("A recipe uses 2 cups of flour for every 3 cups of sugar. How much flour is needed for 6 cups of sugar?",
                  "وصفة تستخدم كوبين من الدقيق مقابل كل 3 أكواب من السكر. كم كوب دقيق نحتاج لـ 6 أكواب سكر؟",
                  ["4 cups", "2 cups", "3 cups", "6 cups"], 0, "proportion",
                  "6 cups of sugar is double 3 cups, so double the flour too.",
                  "6 أكواب سكر ضعف 3 أكواب، إذن ضاعف الدقيق أيضاً.",
                  "2:3 = 4:6, so 4 cups of flour.",
                  "2:3 = 4:6، إذن 4 أكواب دقيق."),
        percent_q(30, 50, 4),
        ratio_simplify_q(18, 24, 5),
    ], ["ratio", "percentage", "proportion"])
    s06 = quiz_stage(r, 6, [
        concept_q("Why is the ratio 2:4 the same as 1:2?",
                  "لماذا النسبة 2:4 هي نفسها 1:2؟",
                  ["Both parts are divided by 2", "Because 2 is half of 4",
                   "Because 4 is bigger", "They are not the same"],
                  0, "ratio",
                  "Simplify by dividing both parts by the same number.",
                  "بسّط بقسمة الطرفين على العدد نفسه.",
                  "2:4 = 1:2 because 2 ÷ 2 = 1 and 4 ÷ 2 = 2.",
                  "2:4 = 1:2 لأن 2 ÷ 2 = 1 و4 ÷ 2 = 2."),
        concept_q("A shop gives a 20% discount on a 100-pound toy. How much is the discount?",
                  "متجر يخصم 20% من ثمن لعبة بـ 100 جنيه. كم قيمة الخصم؟",
                  ["20 pounds", "80 pounds", "10 pounds", "2 pounds"],
                  0, "percentage",
                  "20% of 100 is 20.",
                  "20% من 100 تساوي 20.",
                  "20% of 100 = 20 pounds.",
                  "20% من 100 = 20 جنيهاً."),
        concept_q("Tom says 25% is the same as 1/4. Is he right?",
                  "يقول توم إن 25% هي نفسها 1/4. هل هو على صواب؟",
                  ["Yes — 25 out of 100 is a quarter", "No — 25% is 1/2",
                   "No — 25% is 1/3", "No — 25% is 1/5"],
                  0, "percentage",
                  "Percent means out of 100: 25 out of 100 is a quarter.",
                  "النسبة المئوية تعني من 100: 25 من 100 هي الربع.",
                  "25% = 25/100 = 1/4. Tom is right!",
                  "25% = 25/100 = 1/4. توم على صواب!"),
        concept_q("Which is bigger: 40% or 2/5?",
                  "أيهما أكبر: 40% أم 2/5؟",
                  ["They are equal", "40%", "2/5", "Cannot tell"],
                  0, "percentage",
                  "2/5 as a percent is 40%.",
                  "2/5 كنسبة مئوية تساوي 40%.",
                  "2/5 = 40/100 = 40%. They are equal.",
                  "2/5 = 40/100 = 40%. إنهما متساويان."),
    ], ["ratio", "percentage"])
    s07 = quiz_stage(r, 7, [
        word_q("A school has 240 pupils. 25% of them walk to school. How many pupils walk?",
               "في مدرسة 240 تلميذاً. 25% منهم يمشون إلى المدرسة. كم تلميذاً يمشي؟",
               60, [59, 61, 80], 1, "percentage",
               "Find 25% of 240.",
               "أوجد 25% من 240.",
               "25% of 240 = 60 pupils.",
               "25% من 240 = 60 تلميذاً."),
        word_q("Orange juice is mixed in the ratio 1:4 (juice to water). How much water is needed for 2 litres of juice?",
               "يُخلط عصير البرتقال بنسبة 1:4 (عصير إلى ماء). كم ماء نحتاج لـ 2 لتر عصير؟",
               8, [7, 9, 6], 2, "proportion",
               "The ratio is 1 part juice to 4 parts water.",
               "النسبة جزء واحد عصير إلى 4 أجزاء ماء.",
               "2 litres of juice need 2 × 4 = 8 litres of water.",
               "لترا عصير يحتاجان إلى 2 × 4 = 8 لترات ماء."),
        word_q("A jacket costs 200 pounds. The shop gives a 10% discount. How much do you pay?",
               "جاكيت ثمنه 200 جنيه. المتجر يخصم 10%. كم تدفع؟",
               180, [179, 181, 190], 3, "percentage",
               "First find 10% of 200, then subtract.",
               "أولاً أوجد 10% من 200، ثم اطرح.",
               "10% of 200 = 20. 200 − 20 = 180 pounds.",
               "10% من 200 = 20. 200 − 20 = 180 جنيهاً."),
        word_q("In a box there are red and blue balls in the ratio 3:2. If there are 12 red balls, how many blue balls are there?",
               "في صندوق كرات حمراء وزرقاء بنسبة 3:2. إذا كان هناك 12 كرة حمراء، فكم كرة زرقاء؟",
               8, [7, 9, 6], 4, "ratio",
               "3 parts = 12 balls, so 1 part = 4 balls.",
               "3 أجزاء = 12 كرة، إذن الجزء الواحد = 4 كرات.",
               "1 part = 12 ÷ 3 = 4 balls. Blue = 2 × 4 = 8 balls.",
               "الجزء الواحد = 12 ÷ 3 = 4 كرات. الزرقاء = 2 × 4 = 8 كرات."),
    ], ["percentage", "proportion", "ratio"])
    s08 = run_stage(r, 8, "multiple_of_5", [5, 3, 10, 7, 15, 4, 20, 9, 25, 6, 30, 8],
                    6, 400, "Catch the multiples of 5 — 5% steps, faster!",
                    "اجمع مضاعفات العدد 5 — خطوات الـ 5%، وأسرع!", ["percentage", "number_sense"])
    s09 = quiz_stage(r, 9, [
        ratio_simplify_q(9, 15, 1),
        percent_q(60, 50, 2),
        percent_q(5, 200, 3),
        concept_q("Which ratio is the same as 4:10?",
                  "أي نسبة تساوي 4:10؟",
                  ["2:5", "1:3", "4:5", "2:10"], 0, "ratio",
                  "Divide both parts by 2.",
                  "اقسم الطرفين على 2.",
                  "4:10 = 2:5.",
                  "4:10 = 2:5."),
        ratio_simplify_q(20, 30, 5),
        percent_q(90, 30, 6),
    ], ["ratio", "percentage"])
    s10 = quiz_stage(r, 10, [
        word_q("A class has 30 pupils. The ratio of boys to girls is 2:3. How many girls are there?",
               "في فصل 30 تلميذاً. نسبة الأولاد إلى البنات 2:3. كم بنتاً في الفصل؟",
               18, [17, 19, 12], 1, "ratio",
               "2 + 3 = 5 parts in total.",
               "2 + 3 = 5 أجزاء في المجموع.",
               "5 parts = 30 pupils, so 1 part = 6. Girls = 3 × 6 = 18.",
               "5 أجزاء = 30 تلميذاً، إذن الجزء الواحد = 6. البنات = 3 × 6 = 18."),
        percent_q(15, 200, 2),
        ratio_simplify_q(28, 35, 3),
        concept_q("A price of 50 pounds rises by 10%. What is the new price?",
                  "سعر 50 جنيهاً ارتفع بنسبة 10%. ما السعر الجديد؟",
                  ["55 pounds", "60 pounds", "45 pounds", "51 pounds"],
                  0, "percentage",
                  "10% of 50 is 5, then add it.",
                  "10% من 50 تساوي 5، ثم أضفها.",
                  "50 + 5 = 55 pounds.",
                  "50 + 5 = 55 جنيهاً."),
        word_q("3 out of 4 pupils in a class passed a test. What percentage passed?",
               "نجح 3 من كل 4 تلاميذ في الفصل في اختبار. ما النسبة المئوية للناجحين؟",
               75, [74, 76, 25], 5, "percentage",
               "3 out of 4 is 3/4.",
               "3 من 4 هي 3/4.",
               "3/4 = 75%.",
               "3/4 = 75%."),
        percent_q(40, 250, 6),
    ], ["ratio", "percentage", "proportion"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    s01 = quiz_stage(r, 1, [
        eq_q("x+a=b", 7, 15, 1),
        eq_q("x+a=b", 9, 20, 2),
        concept_q("What does the letter x mean in x + 5 = 12?",
                  "ماذا يعني الحرف س في س + 5 = 12؟",
                  ["An unknown number we must find", "The number 5",
                   "The answer 12", "A multiplication sign"],
                  0, "algebra_equations",
                  "x stands for a number we do not know yet.",
                  "س ترمز لعدد لا نعرفه بعد.",
                  "x is an unknown number. x + 5 = 12, so x = 7.",
                  "س عدد مجهول. س + 5 = 12، إذن س = 7."),
        eq_q("a*x=b", 3, 21, 4),
    ], ["algebra_equations"])
    s02 = quiz_stage(r, 2, [
        eq_q("x-a=b", 9, 4, 1),
        eq_q("x/a=b", 4, 5, 2),
        eq_q("a*x=b", 6, 42, 3),
        concept_q("Which equation has the answer x = 8?",
                  "أي معادلة حلها س = 8؟",
                  ["x + 3 = 11", "x + 3 = 10", "x − 3 = 12", "2 × x = 12"],
                  0, "algebra_equations",
                  "Try x = 8 in each equation.",
                  "جرّب س = 8 في كل معادلة.",
                  "8 + 3 = 11, so x + 3 = 11 has the answer x = 8.",
                  "8 + 3 = 11، إذن معادلة س + 3 = 11 حلها س = 8."),
    ], ["algebra_equations"])
    s03 = quiz_stage(r, 3, [
        seq_q(2, 2, 4, 1),
        seq_q(5, 5, 4, 2),
        seq_q(100, 10, 4, 3, op="-"),
        seq_q(3, 3, 4, 4),
    ], ["algebra_patterns"])
    s04 = run_stage(r, 4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 22, 11],
                    5, 360, "Catch the even numbers — even steps in every pattern!",
                    "اجمع الأعداد الزوجية — خطوات زوجية في كل نمط!", ["algebra_patterns", "number_sense"])
    s05 = quiz_stage(r, 5, [
        eq_q("x+a=b", 13, 30, 1),
        seq_q(7, 7, 4, 2),
        word_q("NOVA thinks of a number. She adds 12 and gets 25. What number did she think of?",
               "فكرت نوفا في عدد. أضافت إليه 12 فأصبح 25. ما العدد الذي فكرت فيه؟",
               13, [12, 14, 37], 3, "algebra_equations",
               "Undo the addition: 25 − 12.",
               "اعكس الجمع: 25 − 12.",
               "x + 12 = 25, so x = 13.",
               "س + 12 = 25، إذن س = 13."),
        eq_q("a*x=b", 8, 64, 4),
        seq_q(48, 8, 4, 5, op="-"),
    ], ["algebra_equations", "algebra_patterns"])
    s06 = quiz_stage(r, 6, [
        concept_q("Why do we subtract to solve x + 9 = 17?",
                  "لماذا نطرح لحل المعادلة س + 9 = 17؟",
                  ["Subtraction undoes addition", "Because 9 is bigger than 7",
                   "Because x is small", "Because 17 is odd"],
                  0, "algebra_equations",
                  "Addition and subtraction undo each other.",
                  "الجمع والطرح عكس بعضهما.",
                  "x = 17 − 9 = 8. Subtraction undoes the + 9.",
                  "س = 17 − 9 = 8. الطرح يعكس الـ + 9."),
        concept_q("Tom says the pattern 4, 8, 12, 16 goes up by 3 each time. Is he right?",
                  "يقول توم إن النمط 4، 8، 12، 16 يزيد بمقدار 3 في كل مرة. هل هو على صواب؟",
                  ["No — it goes up by 4 each time", "Yes — it goes up by 3",
                   "No — it goes up by 2", "No — it goes down"],
                  0, "algebra_patterns",
                  "Subtract each number from the next one.",
                  "اطرح كل عدد من العدد الذي يليه.",
                  "8 − 4 = 4, 12 − 8 = 4. The pattern goes up by 4.",
                  "8 − 4 = 4، 12 − 8 = 4. النمط يزيد بمقدار 4."),
        concept_q("Which number completes the pattern? 1, 4, 9, 16, ?",
                  "ما العدد الذي يكمل النمط؟ 1، 4، 9، 16، ؟",
                  ["25", "20", "24", "18"], 0, "algebra_patterns",
                  "These are square numbers: 1×1, 2×2, 3×3, 4×4.",
                  "هذه أعداد مربعة: 1×1، 2×2، 3×3، 4×4.",
                  "The next square number is 5 × 5 = 25.",
                  "العدد المربع التالي هو 5 × 5 = 25."),
        eq_q("x-a=b", 15, 11, 4),
    ], ["algebra_equations", "algebra_patterns"])
    s07 = quiz_stage(r, 7, [
        word_q("A book costs 45 pounds. Omar pays with 60 pounds. How much change does he get? Write it as an equation: 60 − x = 45. What is x?",
               "كتاب ثمنه 45 جنيهاً. دفع عمر 60 جنيهاً. كم الباقي؟ اكتبها كمعادلة: 60 − س = 45. ما قيمة س؟",
               15, [14, 16, 25], 1, "algebra_equations",
               "60 − 45 = 15.",
               "60 − 45 = 15.",
               "60 − x = 45, so x = 60 − 45 = 15 pounds.",
               "60 − س = 45، إذن س = 60 − 45 = 15 جنيهاً."),
        word_q("There are 5 bags with the same number of marbles in each. There are 40 marbles in total. How many marbles are in each bag?",
               "هناك 5 أكياس، في كل كيس نفس عدد الكرات الزجاجية. المجموع 40 كرة. كم كرة في كل كيس؟",
               8, [7, 9, 10], 2, "algebra_equations",
               "5 × x = 40.",
               "5 × س = 40.",
               "5 × x = 40, so x = 40 ÷ 5 = 8.",
               "5 × س = 40، إذن س = 40 ÷ 5 = 8."),
        word_q("Layla saves 6 pounds every week. How many weeks does she need to save 48 pounds?",
               "توفّر ليلى 6 جنيهات كل أسبوع. كم أسبوعاً تحتاج لتوفير 48 جنيهاً؟",
               8, [7, 9, 6], 3, "algebra_equations",
               "6 × x = 48.",
               "6 × س = 48.",
               "6 × x = 48, so x = 48 ÷ 6 = 8 weeks.",
               "6 × س = 48، إذن س = 48 ÷ 6 = 8 أسابيع."),
        word_q("A sequence is 2, 6, 18, 54. What is the next number?",
               "متتابعة: 2، 6، 18، 54. ما العدد التالي؟",
               162, [108, 72, 160], 4, "algebra_patterns",
               "Each number is multiplied by 3.",
               "كل عدد يُضرب في 3.",
               "2 × 3 = 6, 6 × 3 = 18, 18 × 3 = 54, so 54 × 3 = 162.",
               "2 × 3 = 6، 6 × 3 = 18، 18 × 3 = 54، إذن 54 × 3 = 162."),
    ], ["algebra_equations", "algebra_patterns"])
    s08 = run_stage(r, 8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 400, "Catch the multiples of 3 — patterns of 3, faster!",
                    "اجمع مضاعفات العدد 3 — أنماط الثلاثة، وأسرع!", ["algebra_patterns", "number_sense"])
    s09 = quiz_stage(r, 9, [
        eq_q("x+a=b", 25, 60, 1),
        seq_q(11, 11, 4, 2),
        eq_q("x/a=b", 5, 9, 3),
        concept_q("Which equation has the answer x = 6?",
                  "أي معادلة حلها س = 6؟",
                  ["7 × x = 42", "x + 4 = 11", "x − 4 = 11", "x ÷ 3 = 3"],
                  0, "algebra_equations",
                  "Try x = 6 in each equation.",
                  "جرّب س = 6 في كل معادلة.",
                  "7 × 6 = 42, so 7 × x = 42 has the answer x = 6.",
                  "7 × 6 = 42، إذن معادلة 7 × س = 42 حلها س = 6."),
        eq_q("a*x=b", 9, 81, 5),
        seq_q(1, 2, 4, 6),
    ], ["algebra_equations", "algebra_patterns"])
    s10 = quiz_stage(r, 10, [
        eq_q("x+a=b", 38, 100, 1),
        eq_q("a*x=b", 7, 84, 2),
        word_q("The Master of Numbers thinks of a number. He multiplies it by 5, then adds 7, and gets 42. What is the number?",
               "فكّر سيّد الأعداد في عدد. ضربه في 5، ثم أضاف 7، فأصبح 42. ما العدد؟",
               7, [6, 8, 35], 3, "algebra_equations",
               "Work backwards: 42 − 7 = 35, then 35 ÷ 5.",
               "اعمل بالعكس: 42 − 7 = 35، ثم 35 ÷ 5.",
               "Work backwards: 42 − 7 = 35, and 35 ÷ 5 = 7.",
               "بالعكس: 42 − 7 = 35، و35 ÷ 5 = 7."),
        seq_q(3, 3, 4, 4),
        eq_q("x-a=b", 27, 19, 5),
        concept_q("What is the next square number after 36?",
                  "ما العدد المربع التالي بعد 36؟",
                  ["49", "42", "48", "64"], 0, "algebra_patterns",
                  "36 = 6 × 6. The next square is 7 × 7.",
                  "36 = 6 × 6. المربع التالي هو 7 × 7.",
                  "7 × 7 = 49.",
                  "7 × 7 = 49."),
    ], ["algebra_equations", "algebra_patterns"])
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
        L("REGION.MATH.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.MATH.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "math_r%d_s%02d" % (r, i)
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": "math",
               "name_key": "REGION.MATH.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "math", "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # UI keys for the Math Kingdom region-select screen + generic guardian.
    L("MATH.KINGDOM.TITLE", "Math Kingdom", "مملكة الرياضيات")
    L("REGION.REGION_LOCKED", "Finish the previous region to unlock this one",
      "أكمل المنطقة السابقة لفتح هذه المنطقة")
    L("REGION.STARS", "Stars", "النجوم")
    L("STAGE.GUARDIAN.TITLE", "Guardian Challenge", "تحدي الحارس")
    # Merge locales (existing keys untouched; abort on collision with different text).
    l10n_path = os.path.join(ROOT, "data", "l10n.json")
    with open(l10n_path, encoding="utf-8") as f:
        existing = json.load(f)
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
        len(existing) - len(L10N), len(L10N), len(existing)))
    # Global sanity: unique stage ids, every referenced locale key exists.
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
        fu = content.get("followup", {})
        if fu:
            assert fu["text_key"] in existing
    print("OK: 90 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

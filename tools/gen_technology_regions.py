#!/usr/bin/env python3
"""Generate KNOWVERSE Technology Kingdom Regions 1-10 (data + locales).

Authoritative content source for Technology R1..R10. Run from the project root:
    python3 tools/gen_technology_regions.py
Writes data/kingdoms/technology/region01.json .. region10.json and
data/l10n_fragments/technology.json (new keys only, both languages).
It does NOT touch data/l10n.json or data/kingdoms.json (the coordinator
merges the fragment and wires the regions in).

GDD GAP (documented): the GDD/TDD v1.0 defines the Technology Kingdom
learning outcomes (computational thinking, sequencing, algorithms,
debugging, binary concepts, robotics, AI literacy, digital safety),
signature environments (a friendly robot city, circuit tunnels, coding
gardens, a digital observatory), the activity set (Code Runner, Robot
Builder, Algorithm Maze, Binary Puzzle, Circuit Master, Debug Challenge,
AI Explorer, Cyber Detective, Robot Battle, Technology Guardian) and the
story (reboot the city by building algorithms and debugging faulty
systems), but it does NOT define per-region themes. The mapping below is
therefore the documented local choice, following the doc's outcome /
activity list in order with rising difficulty, the section 6.2 ten-stage
pattern, and section 6.4 (every stage varies >= 2 dimensions: objective,
content set, interaction, narrative context -- never just a number):

    R1  robot_city          What is a robot: machines follow instructions.
                            Robot Friend. Ages 7-9.
    R2  sequences           Sequences and order: first, next, last.
                            Guardian of Order. Ages 7-9.
    R3  algorithms          Algorithms: step-by-step instructions.
                            Algorithm Master. Ages 10-12.
    R4  binary_garden       Binary: 0s and 1s, how computers count.
                            Binary Keeper. Ages 10-12.
    R5  circuits            Circuits and electricity in devices.
                            Circuit Master. Ages 10-12.
    R6  debugging           Debugging: finding and fixing mistakes.
                            Debug Detective. Ages 10-12.
    R7  robots              How robots sense and move.
                            Robot Builder. Ages 13-14.
    R8  ai_explorer         AI: what it is and what it cannot do.
                            AI Guide. Ages 13-14.
    R9  digital_safety      Staying safe online.
                            Cyber Guardian. Ages 13-14.
    R10 digital_observatory Technology Guardian: mixed mastery of the
                            whole kingdom. Ages 13-14.

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the
Language/Science generators: quiz options and puzzle pieces are literal
data strings. Binary options are language-neutral numbers / binary
strings ("1010", "8"). Algorithm / debugging options are short step
descriptions in simple English ("Take two slices of bread",
"Turn the switch on"); the question, hint and explanation locale keys
(AR+EN) always make the task clear in both language modes, and the
options use only short concrete words a child can read in either mode.
Puzzle pieces are fractions; every puzzle is framed by counts in the
subject that the instruction states and the generator asserts
(e.g. "2 of 4 circuit parts are wires", "2 of 4 bits are 1 in 1010").
Number Run items are numbers: the rule is framed by a count the child
just computed (e.g. "1 byte has 8 bits, and 8 is even").

FACTS (computed / asserted in Python, never hand-typed):
binary: int("101",2)==5, int("100",2)==4, int("1010",2)==10,
int("1111",2)==15, int("1000",2)==8; 1 byte = 8 bits; 1 KB = 1024
bytes; 8 bits store 256 values. Algorithm orders are provably correct
(toast: bread in -> wait -> pop up -> jam; road: stop, look, listen,
cross). Digital safety is age-appropriate and friendly, no scare
tactics (never share passwords, tell a trusted adult, kind words
online). AI literacy is honest (AI can help write and draw, but it can
make mistakes and does not feel or know everything).

Modeled on tools/gen_language_regions.py (same L() helper, stage
builders, _place/_opts4 helpers) and the science region02.json sample
shape. Quiz stages always have exactly 4 questions, completion
{minimum_correct: 3, required_actions: 4}. Stage 10 is a guardian
stage (mechanic.guardian, reward_policy guardian_stage), as in the
sample. Difficulty = _DIFF[seq] + (region_number - 1), capped at 5.
Fall speed: 280 for R1 rising to 400 for R10, +40 on s08.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "technology"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="robot_city", name_en="Robot City",
            name_ar="مدينة الروبوتات", age="7_9", fall=280,
            topic_en="robots and instructions",
            topic_ar="الروبوتات والتعليمات",
            desc_en="What is a robot: machines that follow instructions — 10 stages",
            desc_ar="ما هو الروبوت: آلات تتبع التعليمات — 10 مراحل",
            guardian_en="Robot Friend", guardian_ar="صديق الروبوت",
            skill="robot_basics"),
    2: dict(id="sequences", name_en="Sequences",
            name_ar="التسلسل", age="7_9", fall=293,
            topic_en="sequences and order",
            topic_ar="التسلسل والترتيب",
            desc_en="Sequences and order: first, next, last — 10 stages",
            desc_ar="التسلسل والترتيب: أولاً، ثم، أخيراً — 10 مراحل",
            guardian_en="Guardian of Order", guardian_ar="حارس الترتيب",
            skill="sequencing"),
    3: dict(id="algorithms", name_en="Algorithms",
            name_ar="الخوارزميات", age="10_12", fall=307,
            topic_en="algorithms",
            topic_ar="الخوارزميات",
            desc_en="Algorithms: step-by-step instructions — 10 stages",
            desc_ar="الخوارزميات: تعليمات خطوة بخطوة — 10 مراحل",
            guardian_en="Algorithm Master", guardian_ar="سيد الخوارزميات",
            skill="algorithm_steps"),
    4: dict(id="binary_garden", name_en="Binary Garden",
            name_ar="حديقة الأعداد الثنائية", age="10_12", fall=320,
            topic_en="binary numbers",
            topic_ar="الأعداد الثنائية",
            desc_en="Binary: 0s and 1s, how computers count — 10 stages",
            desc_ar="الأعداد الثنائية: الصفر والواحد، كيف تعد الحواسيب — 10 مراحل",
            guardian_en="Binary Keeper", guardian_ar="حارس الأعداد الثنائية",
            skill="binary_numbers"),
    5: dict(id="circuits", name_en="Circuits",
            name_ar="الدوائر", age="10_12", fall=333,
            topic_en="circuits and electricity",
            topic_ar="الدوائر والكهرباء",
            desc_en="Circuits and electricity in devices — 10 stages",
            desc_ar="الدوائر والكهرباء في الأجهزة — 10 مراحل",
            guardian_en="Circuit Master", guardian_ar="سيد الدوائر",
            skill="circuit_basics"),
    6: dict(id="debugging", name_en="Debugging",
            name_ar="تصحيح الأخطاء", age="10_12", fall=347,
            topic_en="debugging",
            topic_ar="تصحيح الأخطاء",
            desc_en="Debugging: finding and fixing mistakes — 10 stages",
            desc_ar="تصحيح الأخطاء: إيجاد الأخطاء وإصلاحها — 10 مراحل",
            guardian_en="Debug Detective", guardian_ar="محقق الأخطاء",
            skill="debugging"),
    7: dict(id="robots", name_en="Robots",
            name_ar="الروبوتات", age="13_14", fall=360,
            topic_en="how robots sense and move",
            topic_ar="كيف تحس الروبوتات وتتحرك",
            desc_en="How robots sense and move — 10 stages",
            desc_ar="كيف تحس الروبوتات وتتحرك — 10 مراحل",
            guardian_en="Robot Builder", guardian_ar="بانِي الروبوتات",
            skill="robot_sensors"),
    8: dict(id="ai_explorer", name_en="AI Explorer",
            name_ar="مستكشف الذكاء الاصطناعي", age="13_14", fall=373,
            topic_en="artificial intelligence",
            topic_ar="الذكاء الاصطناعي",
            desc_en="AI: what it is and what it cannot do — 10 stages",
            desc_ar="الذكاء الاصطناعي: ما هو وما الذي لا يستطيع فعله — 10 مراحل",
            guardian_en="AI Guide", guardian_ar="مرشد الذكاء الاصطناعي",
            skill="ai_literacy"),
    9: dict(id="digital_safety", name_en="Digital Safety",
            name_ar="الأمان الرقمي", age="13_14", fall=387,
            topic_en="staying safe online",
            topic_ar="البقاء آمناً على الإنترنت",
            desc_en="Staying safe online — 10 stages",
            desc_ar="البقاء آمناً على الإنترنت — 10 مراحل",
            guardian_en="Cyber Guardian", guardian_ar="الحارس السيبراني",
            skill="online_safety"),
    10: dict(id="digital_observatory", name_en="Digital Observatory",
             name_ar="المرصد الرقمي", age="13_14", fall=400,
             topic_en="the whole Technology Kingdom",
             topic_ar="مملكة التكنولوجيا كلها",
             desc_en="Technology Guardian: mixed mastery of the whole kingdom — 10 stages",
             desc_ar="حارس التكنولوجيا: مراجعة شاملة لمملكة التكنولوجيا كلها — 10 مراحل",
             guardian_en="Technology Guardian", guardian_ar="حارس التكنولوجيا",
             skill="technology_mastery"),
}

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 4), (4, 6), (5, 6)]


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


def qq(text_en, text_ar, correct, d1, d2, d3, skill,
       hint_en, hint_ar, exp_en, exp_ar, seed):
    """Build a QSpec from correct + 3 distractors, placed by seed."""
    options, ci = _opts4(correct, d1, d2, d3, seed)
    return QSpec(text_en, text_ar, options, ci, skill,
                 hint_en, hint_ar, exp_en, exp_ar)


def variant(q, shift):
    """Reuse a question with its options rotated (new correct_index)."""
    n = len(q.options)
    opts = q.options[shift % n:] + q.options[:shift % n]
    ci = (q.correct_index - shift) % n
    assert opts[ci] == q.options[q.correct_index], "variant broke correct answer"
    return QSpec(q.text_en, q.text_ar, opts, ci, q.skill,
                 q.hint_en, q.hint_ar, q.exp_en, q.exp_ar)


def count_pairs(specs):
    """Puzzle pairs from (filled, total) count specs; assert pie art exists."""
    pairs = []
    for (filled, total) in specs:
        assert (filled, total) in ALLOWED_PIES, \
            "no pie for %d/%d" % (filled, total)
        assert 0 <= filled <= total and total >= 1
        pairs.append(("%d/%d" % (filled, total), filled, total))
    assert len(pairs) >= 2, "puzzle needs >= 2 pairs"
    assert len(set(p for p, _, _ in pairs)) == len(pairs), "duplicate pieces"
    return pairs


def check_rule_count(rule, count, what):
    """The number-run rule must match the framing count."""
    if rule == "even":
        assert count % 2 == 0, "rule even but %s is %d" % (what, count)
    elif rule == "multiple_of_3":
        assert count % 3 == 0, "rule multiple_of_3 but %s is %d" % (what, count)
    elif rule == "multiple_of_5":
        assert count % 5 == 0, "rule multiple_of_5 but %s is %d" % (what, count)
    else:
        raise AssertionError("unknown rule %s" % rule)


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Tap the correct answer."),
    2: ("Spot the parts", "Count the parts in each picture, then match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use it in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer puzzles", "Count carefully, match the fractions, then answer the follow-up question."),
    8: ("A fast number challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("لاحظ الأجزاء", "عُدّ الأجزاء في كل صورة، ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدمه في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ الألغاز الأطول", "عُدّ بعناية، وطابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع في الأعداد", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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


def _completion(n_questions):
    # Quiz stages always have 4 questions -> 3 correct, 4 actions.
    # Puzzle/run stages mirror the model generator (n-1 / n).
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def _lk(r, seq, suffix):
    return "STAGE.TECHNOLOGY.R%d.S%02d.%s" % (r, seq, suffix)


def quiz_stage(r, seq, questions, skills):
    assert len(questions) == 4, "quiz stage r%d s%d has %d questions" % (r, seq, len(questions))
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
          "You defeated the %s! The robot city lights up again!" % meta["guardian_en"],
          "هزمت %s! أضاءت مدينة الروبوتات من جديد!" % meta["guardian_ar"])
    return {"stage_id": "technology_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    return {"stage_id": "technology_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content, "completion": _completion(n),
            "reward_policy": "standard_stage", "content_version": 1}


def run_stage(r, seq, rule, count, what, items, need_correct, fall_speed, rule_en, rule_ar, skills):
    check_rule_count(rule, count, what)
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
    return {"stage_id": "technology_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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


# Number-run item sets (good counts asserted in run_stage).
EVEN10 = [2, 5, 8, 3, 12, 7, 20, 9, 14, 6]
EVEN12 = [2, 5, 8, 3, 12, 7, 20, 9, 14, 6, 4, 11]
MULT3_10 = [3, 7, 9, 4, 12, 8, 15, 5, 21, 10]
MULT3_12 = [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6]
MULT5_10 = [5, 7, 10, 4, 15, 8, 20, 6, 25, 9]
MULT5_12 = [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3]


# ================================================================ REGION 1
def region1():
    r = 1
    q1 = [
        qq("What is a robot?",
           "ما هو الروبوت؟",
           "A machine that follows instructions", "A kind of animal",
           "A kind of food", "A cloud in the sky", "robot_basics",
           "A robot is a machine, not an animal.",
           "الروبوت آلة وليس حيواناً.",
           "A robot is a machine that follows instructions to do jobs.",
           "الروبوت آلة تتبع التعليمات لتؤدي المهام.", 0),
        qq("Which part helps a robot move?",
           "أي جزء يساعد الروبوت على الحركة؟",
           "Wheels", "A hat", "A spoon", "A pillow", "robot_parts",
           "Look at what rolls under the robot.",
           "انظر إلى ما يتدحرج تحت الروبوت.",
           "Wheels help a robot move around.",
           "العجلات تساعد الروبوت على الحركة.", 1),
        qq("What does a robot need to work?",
           "ماذا يحتاج الروبوت ليعمل؟",
           "Instructions and power", "Only water", "Only a song", "Only sleep",
           "robot_basics",
           "A robot needs to know what to do, and it needs energy.",
           "يحتاج الروبوت أن يعرف ماذا يفعل، ويحتاج إلى طاقة.",
           "A robot needs instructions and power to work.",
           "يحتاج الروبوت إلى تعليمات وطاقة ليعمل.", 2),
        qq("What can a robot do?",
           "ماذا يمكن أن يفعل الروبوت؟",
           "Help people do jobs", "Grow like a plant", "Eat lunch", "Sleep in a bed",
           "robot_basics",
           "Robots help people with jobs that are hard or boring.",
           "الروبوتات تساعد الناس في المهام الصعبة أو المملة.",
           "A robot can help people do jobs.",
           "يمكن للروبوت أن يساعد الناس في أداء المهام.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["robot_basics"])

    s02 = puzzle_stage(r, 2, count_pairs([(1, 2), (2, 4), (1, 4), (3, 4)]),
                       ["fraction_recognition", "robot_parts"],
                       instruction_override=(
                           "Look at the robot: 1 of its 2 eyes is blue. "
                           "2 of its 4 wheels are red. 1 of its 4 arms holds a ball. "
                           "3 of its 4 lights are on. Match each fraction to the pie that shows it.",
                           "انظر إلى الروبوت: 1 من عينيه الاثنتين زرقاء. "
                           "و2 من عجلاته الأربع حمراء. و1 من أذرعه الأربعة يمسك كرة. "
                           "و3 من أضوائه الأربعة مضاءة. طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("Which of these is a robot?",
           "أي من هذه الأشياء روبوت؟",
           "A toy car that follows a path", "A rock", "A tree", "A cup",
           "robot_basics",
           "A robot is a machine that follows instructions.",
           "الروبوت آلة تتبع التعليمات.",
           "A toy car that follows a path is a machine following instructions.",
           "سيارة لعبة تتبع مساراً هي آلة تتبع التعليمات.", 0),
        qq("What tells a robot what to do?",
           "ما الذي يخبر الروبوت بما يجب أن يفعله؟",
           "Instructions", "The wind", "A dream", "A rainbow", "robot_basics",
           "Robots follow steps that people give them.",
           "الروبوتات تتبع خطوات يعطيها لها الناس.",
           "Instructions tell a robot what to do.",
           "التعليمات تخبر الروبوت بما يجب أن يفعله.", 1),
        qq("Which part helps a robot see?",
           "أي جزء يساعد الروبوت على الرؤية؟",
           "A sensor eye", "A shoe", "A sock", "A spoon", "robot_parts",
           "A robot sees with a camera or a sensor, like an eye.",
           "يرى الروبوت بكاميرا أو حساس، مثل العين.",
           "A sensor eye helps a robot see.",
           "عين الحساس تساعد الروبوت على الرؤية.", 2),
        qq("What can a robot arm do?",
           "ماذا يمكن أن تفعل ذراع الروبوت؟",
           "Pick things up", "Drink water", "Grow leaves", "Sleep", "robot_parts",
           "Robot arms in factories pick things up and move them.",
           "أذرع الروبوتات في المصانع تلتقط الأشياء وتنقلها.",
           "A robot arm can pick things up.",
           "يمكن لذراع الروبوت أن تلتقط الأشياء.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["robot_basics", "robot_parts"])

    s04 = run_stage(r, 4, "even", 4, "robot wheels", EVEN10, 5, 280.0,
                    "Catch the even numbers! A robot has 4 wheels, and 4 is even.",
                    "اجمع الأعداد الزوجية! الروبوت له 4 عجلات، والعدد 4 زوجي.",
                    ["number_sense", "robot_basics"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["robot_basics", "robot_parts"])

    q6 = [
        qq("Why do robots need instructions?",
           "لماذا تحتاج الروبوتات إلى تعليمات؟",
           "So they know what to do", "So they can sleep", "So they grow taller",
           "So they can eat", "technology_reasoning",
           "Without instructions, a robot would not know its job.",
           "بدون تعليمات، لن يعرف الروبوت مهمته.",
           "Robots need instructions so they know what to do.",
           "تحتاج الروبوتات إلى تعليمات لتعرف ماذا تفعل.", 0),
        qq("Why do robots have wheels?",
           "لماذا للروبوتات عجلات؟",
           "To move around", "To drink water", "To take a nap", "To grow",
           "technology_reasoning",
           "Wheels roll — they are for moving.",
           "العجلات تتدحرج — وهي للحركة.",
           "Robots have wheels to move around.",
           "للروبوتات عجلات لتتحرك.", 1),
        qq("Why does a robot stop when its battery is empty?",
           "لماذا يتوقف الروبوت عندما تفرغ بطاريته؟",
           "It has no power left", "It is angry", "It is bored", "It is cold",
           "technology_reasoning",
           "A battery gives power; empty means no power.",
           "البطارية تعطي الطاقة؛ وفراغها يعني لا طاقة.",
           "A robot stops because it has no power left.",
           "يتوقف الروبوت لأنه لم يتبق لديه طاقة.", 2),
        qq("Why do people build robots?",
           "لماذا يبني الناس الروبوتات؟",
           "To help with hard or boring jobs", "To make the sky blue",
           "To grow trees", "To stop the rain", "technology_reasoning",
           "Robots do jobs that are hard, boring or dangerous for people.",
           "الروبوتات تؤدي مهام صعبة أو مملة أو خطرة على الناس.",
           "People build robots to help with hard or boring jobs.",
           "يبني الناس الروبوتات للمساعدة في المهام الصعبة أو المملة.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(3, 4), (1, 2), (2, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "robot_parts"],
                       followup=("How many of the 4 robot lights are on?",
                                 "كم عدد أضواء الروبوت الأربعة المضيئة؟",
                                 ["3", "2", "4", "1"], 0),
                       instruction_override=(
                           "Look at the robot: 3 of its 4 lights are on. "
                           "1 of its 2 eyes is blue. 2 of its 6 bolts are gold. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الروبوت: 3 من أضوائه الأربعة مضاءة. "
                           "و1 من عينيه الاثنتين زرقاء. و2 من مساميره الستة ذهبية. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 3, "robot dance moves", MULT3_12, 6, 320.0,
                    "Catch the multiples of 3! The robot dance has 3 moves.",
                    "اجمع مضاعفات العدد 3! رقصة الروبوت فيها 3 حركات.",
                    ["number_sense", "robot_basics"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["robot_basics", "robot_parts", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["robot_basics", "robot_parts"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
def region2():
    r = 2
    q1 = [
        qq("What comes first when you brush your teeth?",
           "ما أول خطوة عندما تغسل أسنانك؟",
           "Pick up the toothbrush", "Rinse your mouth", "Put the toothbrush away",
           "Spit the water out", "sequencing",
           "First means the very first step.",
           "«أولاً» تعني الخطوة الأولى تماماً.",
           "First you pick up the toothbrush.",
           "أولاً تلتقط فرشاة الأسنان.", 0),
        qq("What is the first step to put on shoes?",
           "ما أول خطوة لارتداء الحذاء؟",
           "Pick up the shoes", "Tie the laces", "Walk outside", "Take the shoes off",
           "sequencing",
           "You cannot tie laces before you pick up the shoes.",
           "لا يمكنك ربط الأربطة قبل التقاط الحذاء.",
           "First you pick up the shoes.",
           "أولاً تلتقط الحذاء.", 1),
        qq("What comes after «wake up» in the morning?",
           "ماذا يأتي بعد «الاستيقاظ» في الصباح؟",
           "Get out of bed", "Go to sleep", "Dream", "Close your eyes",
           "sequencing",
           "After waking up, you get out of bed.",
           "بعد الاستيقاظ، تنهض من السرير.",
           "After «wake up» comes «get out of bed».",
           "بعد «الاستيقاظ» يأتي «النهوض من السرير».", 2),
        qq("Which word means the step that comes first?",
           "أي كلمة تعني الخطوة التي تأتي أولاً؟",
           "First", "Last", "Middle", "Never", "sequencing",
           "First is the word for the beginning.",
           "«First» هي كلمة البداية.",
           "«First» means the step that comes first.",
           "كلمة «First» تعني الخطوة التي تأتي أولاً.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["sequencing"])

    s02 = puzzle_stage(r, 2, count_pairs([(1, 2), (1, 3), (2, 3), (3, 4)]),
                       ["fraction_recognition", "sequencing"],
                       instruction_override=(
                           "Look at the steps: 1 of the 2 shoes is on. "
                           "1 of the 3 lunch steps is «wash hands». "
                           "2 of the 3 morning steps are done. "
                           "3 of the 4 bedtime steps are done. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الخطوات: 1 من الحذاءين مرتدى. "
                           "و1 من خطوات الغداء الثلاث هي «اغسل يديك». "
                           "و2 من خطوات الصباح الثلاث منجزة. "
                           "و3 من خطوات النوم الأربع منجزة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("Wash hands, then eat lunch. What comes first?",
           "اغسل يديك، ثم تناول الغداء. ما الذي يأتي أولاً؟",
           "Wash hands", "Eat lunch", "Sleep", "Play", "sequencing",
           "The order is: wash hands first, then eat.",
           "الترتيب هو: اغسل يديك أولاً، ثم تناول الطعام.",
           "«Wash hands» comes first.",
           "«اغسل يديك» يأتي أولاً.", 0),
        qq("What is the last step of making a bed?",
           "ما آخر خطوة في ترتيب السرير؟",
           "Put the pillow on top", "Take the blanket off", "Jump on the bed",
           "Hide under the blanket", "sequencing",
           "The pillow goes on top at the very end.",
           "توضع الوسادة في الأعلى في النهاية.",
           "The last step is to put the pillow on top.",
           "آخر خطوة هي وضع الوسادة في الأعلى.", 1),
        qq("What comes next: 1. Open the book, 2. Read the story, 3. ?",
           "ماذا يأتي بعد ذلك: 1. افتح الكتاب، 2. اقرأ القصة، 3. ؟",
           "Close the book", "Throw the book", "Eat the book", "Wash the book",
           "sequencing",
           "After reading, you close the book.",
           "بعد القراءة، تغلق الكتاب.",
           "Next comes «Close the book».",
           "بعد ذلك يأتي «أغلق الكتاب».", 2),
        qq("Which is the correct order?",
           "ما الترتيب الصحيح؟",
           "Wake up, wash face, eat breakfast",
           "Eat breakfast, wake up, wash face",
           "Wash face, eat breakfast, wake up",
           "Wake up, eat breakfast, sleep", "sequencing",
           "Morning order: wake up, wash, then eat.",
           "ترتيب الصباح: استيقظ، اغسل وجهك، ثم تناول الفطور.",
           "The correct order is: wake up, wash face, eat breakfast.",
           "الترتيب الصحيح هو: استيقظ، اغسل وجهك، تناول الفطور.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["sequencing"])

    s04 = run_stage(r, 4, "multiple_of_5", 5, "morning routine steps", MULT5_10, 5, 293.0,
                    "Catch the multiples of 5! The morning routine has 5 steps.",
                    "اجمع مضاعفات العدد 5! روتين الصباح فيه 5 خطوات.",
                    ["number_sense", "sequencing"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["sequencing"])

    q6 = [
        qq("Why does order matter when you make a sandwich?",
           "لماذا يهم الترتيب عند صنع شطيرة؟",
           "The steps only work in order", "Bread likes to wait",
           "Jam is faster", "Plates get tired", "technology_reasoning",
           "You cannot eat the sandwich before you make it.",
           "لا يمكنك أكل الشطيرة قبل صنعها.",
           "The steps only work in order.",
           "الخطوات تعمل فقط بالترتيب الصحيح.", 0),
        qq("Why do we say «first, next, last»?",
           "لماذا نقول «أولاً، ثم، أخيراً»؟",
           "To show the order of steps", "To make words longer",
           "To hide the steps", "To count to 100", "technology_reasoning",
           "These words tell us which step comes when.",
           "هذه الكلمات تخبرنا أي خطوة تأتي ومتى.",
           "We say «first, next, last» to show the order of steps.",
           "نقول «أولاً، ثم، أخيراً» لتوضيح ترتيب الخطوات.", 1),
        qq("What happens if you put on shoes before socks?",
           "ماذا يحدث إذا ارتديت الحذاء قبل الجوارب؟",
           "It feels wrong and uncomfortable", "The shoes disappear",
           "The socks fly away", "Nothing at all happens", "technology_reasoning",
           "Shoes go over socks — the wrong order feels bad.",
           "الحذاء يلبس فوق الجوارب — الترتيب الخاطئ يشعرك بالضيق.",
           "It feels wrong and uncomfortable.",
           "ستشعر بالضيق وعدم الراحة.", 2),
        qq("Why do we practise steps in order?",
           "لماذا نتدرب على الخطوات بالترتيب؟",
           "So we do not forget a step", "So the steps get shorter",
           "So we can skip lunch", "So the day gets longer", "technology_reasoning",
           "Practising in order helps us remember every step.",
           "التدرب بالترتيب يساعدنا على تذكر كل خطوة.",
           "We practise steps in order so we do not forget a step.",
           "نتدرب على الخطوات بالترتيب حتى لا ننسى أي خطوة.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(2, 4), (1, 6), (3, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "sequencing"],
                       followup=("How many of the 6 steps are done?",
                                 "كم عدد الخطوات الست المنجزة؟",
                                 ["3", "2", "6", "1"], 0),
                       instruction_override=(
                           "Look at the steps: 2 of the 4 morning steps are done. "
                           "1 of the 6 blocks is red. 3 of the 6 steps are done. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الخطوات: 2 من خطوات الصباح الأربع منجزة. "
                           "و1 من المكعبات الستة أحمر. و3 من الخطوات الست منجزة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 6, "tower blocks", EVEN12, 6, 333.0,
                    "Catch the even numbers! The tower has 6 blocks, and 6 is even.",
                    "اجمع الأعداد الزوجية! البرج فيه 6 مكعبات، والعدد 6 زوجي.",
                    ["number_sense", "sequencing"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["sequencing", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["sequencing"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    q1 = [
        qq("What is an algorithm?",
           "ما هي الخوارزمية؟",
           "Step-by-step instructions to do a job", "A kind of robot",
           "A kind of food", "A magic spell", "algorithm_steps",
           "An algorithm is a list of steps in order.",
           "الخوارزمية قائمة خطوات بالترتيب.",
           "An algorithm is step-by-step instructions to do a job.",
           "الخوارزمية هي تعليمات خطوة بخطوة لأداء مهمة.", 0),
        qq("Which of these is an algorithm?",
           "أي من هذه الأشياء خوارزمية؟",
           "A recipe for making a cake", "A rock", "A cloud",
           "A song about rain", "algorithm_steps",
           "A recipe lists steps in order — that is an algorithm.",
           "الوصفة تسرد خطوات بالترتيب — هذه خوارزمية.",
           "A recipe for making a cake is an algorithm.",
           "وصفة صنع الكعكة خوارزمية.", 1),
        qq("What is the first step in the algorithm «make a sandwich»?",
           "ما أول خطوة في خوارزمية «صنع شطيرة»؟",
           "Take two slices of bread", "Eat the sandwich",
           "Put the sandwich on a plate", "Cut the sandwich", "algorithm_steps",
           "You need bread before you can do anything else.",
           "تحتاج الخبز قبل أن تفعل أي شيء آخر.",
           "The first step is to take two slices of bread.",
           "أول خطوة هي أخذ شريحتي خبز.", 2),
        qq("How many steps are in this algorithm: 1. Open the door, 2. Walk in, 3. Close the door?",
           "كم عدد خطوات هذه الخوارزمية: 1. افتح الباب، 2. ادخل، 3. أغلق الباب؟",
           "3", "2", "5", "1", "algorithm_steps",
           "Count the numbered steps.",
           "عُدّ الخطوات المرقمة.",
           "There are 3 steps in this algorithm.",
           "يوجد 3 خطوات في هذه الخوارزمية.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["algorithm_steps"])

    s02 = puzzle_stage(r, 2, count_pairs([(1, 2), (2, 3), (1, 3), (3, 4)]),
                       ["fraction_recognition", "algorithm_steps"],
                       instruction_override=(
                           "Look at the jobs: 1 of the 2 sandwich steps is done. "
                           "2 of the 3 recipe steps use bread. "
                           "1 of the 3 dance moves is first. "
                           "3 of the 4 robot steps are done. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى المهام: 1 من خطوتي الشطيرة منجزة. "
                           "و2 من خطوات الوصفة الثلاث تستخدم الخبز. "
                           "و1 من حركات الرقص الثلاث هي الأولى. "
                           "و3 من خطوات الروبوت الأربع منجزة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("What is the next step after «put the bread in the toaster»?",
           "ما الخطوة التالية بعد «ضع الخبز في المحمصة»؟",
           "Wait for the toast to pop up", "Put jam on the bread",
           "Eat the toast", "Buy new bread", "algorithm_steps",
           "The toast must pop up before you can eat it or add jam.",
           "يجب أن يخرج الخبز المحمص قبل أن تأكله أو تضع المربى.",
           "Next you wait for the toast to pop up.",
           "بعد ذلك تنتظر خروج الخبز المحمص.", 0),
        qq("Which step comes last when you plant a seed?",
           "أي خطوة تأتي أخيراً عند زراعة بذرة؟",
           "Water the seed", "Dig a hole", "Put the seed in the hole",
           "Buy the seeds", "algorithm_steps",
           "Order: buy, dig, put the seed in, then water.",
           "الترتيب: اشترِ، احفر، ضع البذرة، ثم اسقِ.",
           "The last step is to water the seed.",
           "آخر خطوة هي سقي البذرة.", 1),
        qq("Which algorithm helps you cross the road safely?",
           "أي خوارزمية تساعدك على عبور الطريق بأمان؟",
           "Stop, look, listen, cross", "Run fast, close your eyes",
           "Cross, look, stop", "Listen, run, stop", "algorithm_steps",
           "Safe order: stop, look, listen, then cross.",
           "الترتيب الآمن: توقف، انظر، استمع، ثم اعبر.",
           "«Stop, look, listen, cross» is the safe algorithm.",
           "«توقف، انظر، استمع، اعبر» هي الخوارزمية الآمنة.", 2),
        qq("What is the second step in: 1. Turn on the computer, 2. Open the drawing app, 3. Draw a picture?",
           "ما الخطوة الثانية في: 1. شغّل الحاسوب، 2. افتح تطبيق الرسم، 3. ارسم صورة؟",
           "Open the drawing app", "Turn on the computer", "Draw a picture",
           "Turn off the computer", "algorithm_steps",
           "Step 2 is the middle step.",
           "الخطوة 2 هي الخطوة الوسطى.",
           "The second step is to open the drawing app.",
           "الخطوة الثانية هي فتح تطبيق الرسم.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["algorithm_steps"])

    s04 = run_stage(r, 4, "multiple_of_3", 3, "sandwich recipe steps", MULT3_10, 5, 307.0,
                    "Catch the multiples of 3! The sandwich recipe has 3 steps.",
                    "اجمع مضاعفات العدد 3! وصفة الشطيرة فيها 3 خطوات.",
                    ["number_sense", "algorithm_steps"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["algorithm_steps"])

    q6 = [
        qq("Why must algorithm steps be in the right order?",
           "لماذا يجب أن تكون خطوات الخوارزمية بالترتيب الصحيح؟",
           "The job will not work if steps are mixed up",
           "Computers like long lists", "Steps get bored", "Paper runs out",
           "technology_reasoning",
           "Mixed-up steps give a mixed-up result.",
           "الخطوات المختلطة تعطي نتيجة مختلطة.",
           "The job will not work if steps are mixed up.",
           "لن تنجح المهمة إذا اختلط ترتيب الخطوات.", 0),
        qq("Why do we write algorithms down?",
           "لماذا نكتب الخوارزميات؟",
           "So anyone can follow the same steps", "So the paper looks nice",
           "So we forget faster", "So robots get tired", "technology_reasoning",
           "Written steps can be shared and followed again.",
           "الخطوات المكتوبة يمكن مشاركتها واتباعها مجدداً.",
           "We write algorithms down so anyone can follow the same steps.",
           "نكتب الخوارزميات حتى يستطيع أي شخص اتباع نفس الخطوات.", 1),
        qq("What happens if an algorithm misses a step?",
           "ماذا يحدث إذا فقدت الخوارزمية خطوة؟",
           "The job may go wrong or stop", "The job gets faster",
           "The job becomes magic", "Nothing changes", "technology_reasoning",
           "A missing step leaves the job unfinished.",
           "الخطوة المفقودة تترك المهمة غير مكتملة.",
           "The job may go wrong or stop.",
           "قد تخطئ المهمة أو تتوقف.", 2),
        qq("Why is «brush your teeth» an algorithm?",
           "لماذا يُعد «غسل الأسنان» خوارزمية؟",
           "It has clear steps in order", "It uses water", "It takes 2 minutes",
           "It needs a toothbrush", "technology_reasoning",
           "An algorithm is clear steps in order — brushing teeth has them.",
           "الخوارزمية خطوات واضحة بالترتيب — وغسل الأسنان له خطوات.",
           "«Brush your teeth» is an algorithm because it has clear steps in order.",
           "«غسل الأسنان» خوارزمية لأنه خطوات واضحة بالترتيب.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(2, 6), (4, 6), (1, 5)]),
                       ["fraction_recognition", "fraction_multi_step", "algorithm_steps"],
                       followup=("How many of the 6 dance moves are done?",
                                 "كم عدد حركات الرقص الست المنجزة؟",
                                 ["4", "2", "6", "1"], 0),
                       instruction_override=(
                           "Look at the jobs: 2 of the 6 cake steps are done. "
                           "4 of the 6 dance moves are done. "
                           "1 of the 5 robot steps is first. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى المهام: 2 من خطوات الكعكة الست منجزة. "
                           "و4 من حركات الرقص الست منجزة. "
                           "و1 من خطوات الروبوت الخمس هي الأولى. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, "robot dance moves", MULT5_12, 6, 347.0,
                    "Catch the multiples of 5! The robot dance has 5 moves.",
                    "اجمع مضاعفات العدد 5! رقصة الروبوت فيها 5 حركات.",
                    ["number_sense", "algorithm_steps"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["algorithm_steps", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["algorithm_steps"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    # Binary facts, computed and asserted (never hand-typed).
    assert int("101", 2) == 5 and int("100", 2) == 4
    assert int("1010", 2) == 10 and int("1111", 2) == 15
    assert int("1000", 2) == 8 and int("110", 2) == 6
    assert int("111", 2) == 7 and int("1001", 2) == 9
    assert 2 ** 8 == 256  # 8 bits store 256 values
    q1 = [
        qq("How many different digits does binary use?",
           "كم عدد الأرقام المختلفة التي يستخدمها النظام الثنائي؟",
           "2", "3", "10", "5", "binary_numbers",
           "Binary uses only two digits.",
           "النظام الثنائي يستخدم رقمين فقط.",
           "Binary uses 2 digits: 0 and 1.",
           "يستخدم النظام الثنائي رقمين: 0 و 1.", 0),
        qq("What is the binary number 101 in decimal?",
           "ما العدد الثنائي 101 بالعدد العشري؟",
           "5", "4", "6", "3", "binary_numbers",
           "101 means 4 + 0 + 1.",
           "101 تعني 4 + 0 + 1.",
           "101 in binary is 5 in decimal.",
           "العدد الثنائي 101 يساوي 5 عشرياً.", 1),
        qq("How many bits are in 1 byte?",
           "كم عدد البتات في بايت واحد؟",
           "8", "4", "2", "10", "bytes_bits",
           "A byte is a group of 8 bits.",
           "البايت مجموعة من 8 بتات.",
           "1 byte has 8 bits.",
           "البايت الواحد فيه 8 بتات.", 2),
        qq("Which binary number means 10?",
           "أي عدد ثنائي يعني 10؟",
           "1010", "1001", "1100", "1011", "binary_numbers",
           "1010 means 8 + 0 + 2 + 0 = 10.",
           "1010 تعني 8 + 0 + 2 + 0 = 10.",
           "1010 in binary is 10 in decimal.",
           "العدد الثنائي 1010 يساوي 10 عشرياً.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["binary_numbers"])

    # Bits that are 1: "10" -> 1/2, "1010" -> 2/4, "1110" -> 3/4, "1000" -> 1/4.
    assert "10".count("1") == 1 and "1010".count("1") == 2
    assert "1110".count("1") == 3 and "1000".count("1") == 1
    s02 = puzzle_stage(r, 2, count_pairs([(1, 2), (2, 4), (3, 4), (1, 4)]),
                       ["fraction_recognition", "binary_numbers"],
                       instruction_override=(
                           "Count the 1s in each binary number: in «10», 1 of the 2 bits is 1. "
                           "In «1010», 2 of the 4 bits are 1. In «1110», 3 of the 4 bits are 1. "
                           "In «1000», 1 of the 4 bits is 1. "
                           "Match each fraction to the pie that shows it.",
                           "عُدّ الواحدات في كل عدد ثنائي: في «10»، 1 من البتين هو 1. "
                           "وفي «1010»، 2 من البتات الأربعة هي 1. وفي «1110»، 3 من البتات الأربعة هي 1. "
                           "وفي «1000»، 1 من البتات الأربعة هو 1. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("What is 100 in binary as a decimal number?",
           "ما العدد الثنائي 100 بالعدد العشري؟",
           "4", "3", "5", "2", "binary_numbers",
           "100 means 4 + 0 + 0.",
           "100 تعني 4 + 0 + 0.",
           "100 in binary is 4 in decimal.",
           "العدد الثنائي 100 يساوي 4 عشرياً.", 0),
        qq("What is 1111 in binary as a decimal number?",
           "ما العدد الثنائي 1111 بالعدد العشري؟",
           "15", "14", "13", "16", "binary_numbers",
           "1111 means 8 + 4 + 2 + 1.",
           "1111 تعني 8 + 4 + 2 + 1.",
           "1111 in binary is 15 in decimal.",
           "العدد الثنائي 1111 يساوي 15 عشرياً.", 1),
        qq("How many bytes are in 1 kilobyte (KB)?",
           "كم عدد البايتات في كيلوبايت واحد؟",
           "1024", "100", "1000", "512", "bytes_bits",
           "1 KB is 1024 bytes.",
           "الكيلوبايت الواحد 1024 بايت.",
           "1 kilobyte (KB) has 1024 bytes.",
           "الكيلوبايت الواحد فيه 1024 بايت.", 2),
        qq("Which binary number means 8?",
           "أي عدد ثنائي يعني 8؟",
           "1000", "0111", "1010", "1100", "binary_numbers",
           "1000 means 8 + 0 + 0 + 0.",
           "1000 تعني 8 + 0 + 0 + 0.",
           "1000 in binary is 8 in decimal.",
           "العدد الثنائي 1000 يساوي 8 عشرياً.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["binary_numbers", "bytes_bits"])

    s04 = run_stage(r, 4, "even", 8, "bits in a byte", EVEN10, 5, 320.0,
                    "Catch the even numbers! 1 byte has 8 bits, and 8 is even.",
                    "اجمع الأعداد الزوجية! البايت الواحد فيه 8 بتات، والعدد 8 زوجي.",
                    ["number_sense", "binary_numbers"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["binary_numbers", "bytes_bits"])

    q6 = [
        qq("Why do computers use binary?",
           "لماذا تستخدم الحواسيب النظام الثنائي؟",
           "They work with tiny switches that are on or off",
           "They like the number 2", "Binary is faster to write",
           "Binary has no mistakes", "technology_reasoning",
           "A computer switch has only two states: on or off.",
           "مفتاح الحاسوب له حالتان فقط: مفتوح أو مغلق.",
           "Computers use binary because they work with tiny switches that are on or off.",
           "تستخدم الحواسيب النظام الثنائي لأنها تعمل بمفاتيح صغيرة مفتوحة أو مغلقة.", 0),
        qq("Why is 1010 equal to 10?",
           "لماذا يساوي 1010 العدد 10؟",
           "8 + 2 = 10", "1 + 0 + 1 + 0 = 2", "10 + 10 = 20",
           "1 + 0 = 1", "technology_reasoning",
           "Each place in binary is worth 8, 4, 2, 1.",
           "كل خانة في النظام الثنائي قيمتها 8 أو 4 أو 2 أو 1.",
           "1010 means 8 + 0 + 2 + 0, and 8 + 2 = 10.",
           "1010 تعني 8 + 0 + 2 + 0، و 8 + 2 = 10.", 1),
        qq("Why does 1 byte have 8 bits?",
           "لماذا يحتوي البايت الواحد على 8 بتات؟",
           "8 bits can store 256 different values, enough for one letter",
           "Because 8 is lucky", "Because computers have 8 fingers",
           "Because 8 is the biggest number", "technology_reasoning",
           "256 values are enough for every letter, digit and sign.",
           "256 قيمة تكفي لكل حرف ورقم وعلامة.",
           "8 bits can store 256 different values, enough for one letter.",
           "8 بتات تستطيع تخزين 256 قيمة مختلفة، تكفي لحرف واحد.", 2),
        qq("Why is binary good for computers?",
           "لماذا النظام الثنائي جيد للحواسيب؟",
           "On and off are easy for a machine to tell apart",
           "It uses pretty numbers", "It is hard to read", "It needs no power",
           "technology_reasoning",
           "A machine can easily tell on from off.",
           "تستطيع الآلة تمييز المفتوح من المغلق بسهولة.",
           "Binary is good because on and off are easy for a machine to tell apart.",
           "النظام الثنائي جيد لأن المفتوح والمغلق سهل تمييزهما على الآلة.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    # Bits that are 1: "101" -> 2/3, "1101" -> 3/4, "100000" -> 1/6.
    assert "101".count("1") == 2 and "1101".count("1") == 3
    assert "100000".count("1") == 1 and len("100000") == 6
    s07 = puzzle_stage(r, 7, count_pairs([(2, 3), (3, 4), (1, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "binary_numbers"],
                       followup=("How many bits in 1010 are 1?",
                                 "كم عدد البتات في 1010 التي تساوي 1؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Count the 1s: in «101», 2 of the 3 bits are 1. "
                           "In «1101», 3 of the 4 bits are 1. "
                           "In «100000», 1 of the 6 bits is 1. "
                           "Match the fractions, then answer the question.",
                           "عُدّ الواحدات: في «101»، 2 من البتات الثلاثة هي 1. "
                           "وفي «1101»، 3 من البتات الأربعة هي 1. "
                           "وفي «100000»، 1 من البتات الستة هو 1. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, "bits in the code 10101", MULT5_12, 6, 360.0,
                    "Catch the multiples of 5! The code 10101 has 5 bits.",
                    "اجمع مضاعفات العدد 5! الكود 10101 فيه 5 بتات.",
                    ["number_sense", "binary_numbers"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["binary_numbers", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["binary_numbers", "bytes_bits"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    q1 = [
        qq("What is a circuit?",
           "ما هي الدائرة الكهربائية؟",
           "A path that electricity travels around", "A kind of battery",
           "A kind of light", "A road for cars", "circuit_basics",
           "Electricity travels around a path, like a road.",
           "الكهرباء تسافر في مسار، مثل الطريق.",
           "A circuit is a path that electricity travels around.",
           "الدائرة الكهربائية مسار تسافر فيه الكهرباء.", 0),
        qq("What does a battery do in a circuit?",
           "ماذا تفعل البطارية في الدائرة؟",
           "It gives power", "It makes light", "It stops the power",
           "It cools the wires", "circuit_basics",
           "The battery is the power source.",
           "البطارية هي مصدر الطاقة.",
           "A battery gives power to the circuit.",
           "البطارية تعطي الطاقة للدائرة.", 1),
        qq("What do wires do?",
           "ماذا تفعل الأسلاك؟",
           "They carry electricity", "They make sound", "They store water",
           "They make the battery", "circuit_basics",
           "Wires are the roads electricity travels on.",
           "الأسلاك هي الطرق التي تسافر عليها الكهرباء.",
           "Wires carry electricity around the circuit.",
           "الأسلاك تحمل الكهرباء في الدائرة.", 2),
        qq("What happens if a circuit is broken (open)?",
           "ماذا يحدث إذا انقطعت الدائرة؟",
           "The light goes out", "The light gets brighter",
           "The battery gets bigger", "The wires get longer", "circuit_basics",
           "Electricity cannot travel around a broken path.",
           "لا تستطيع الكهرباء السفر في مسار مكسور.",
           "If a circuit is broken, the light goes out.",
           "إذا انقطعت الدائرة، ينطفئ الضوء.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["circuit_basics"])

    s02 = puzzle_stage(r, 2, count_pairs([(2, 4), (1, 2), (3, 4), (1, 3)]),
                       ["fraction_recognition", "circuit_basics"],
                       instruction_override=(
                           "Look at the circuit: 2 of the 4 circuit parts are wires. "
                           "1 of the 2 batteries is new. 3 of the 4 lights are on. "
                           "1 of the 3 switches is off. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الدائرة: 2 من أجزاء الدائرة الأربعة أسلاك. "
                           "و1 من البطاريتين جديدة. و3 من الأضواء الأربعة مضاءة. "
                           "و1 من المفاتيح الثلاثة مغلق. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("Which part makes light in a circuit?",
           "أي جزء يصنع الضوء في الدائرة؟",
           "A bulb", "A wire", "A battery", "A switch", "circuit_basics",
           "The bulb is the part that lights up.",
           "المصباح هو الجزء الذي يضيء.",
           "A bulb makes light in a circuit.",
           "المصباح يصنع الضوء في الدائرة.", 0),
        qq("What does a switch do?",
           "ماذا يفعل المفتاح؟",
           "It turns the circuit on or off", "It makes the battery",
           "It changes the colour of wires", "It stores light", "circuit_basics",
           "A switch opens or closes the path.",
           "المفتاح يفتح المسار أو يغلقه.",
           "A switch turns the circuit on or off.",
           "المفتاح يشغّل الدائرة أو يطفئها.", 1),
        qq("How many wires does a simple circuit need to make a bulb light?",
           "كم سلكاً تحتاج دائرة بسيطة لإضاءة مصباح؟",
           "2", "1", "5", "0", "circuit_basics",
           "Electricity must go to the bulb and back — two wires.",
           "يجب أن تذهب الكهرباء إلى المصباح وتعود — سلكان.",
           "A simple circuit needs 2 wires: one each way.",
           "الدائرة البسيطة تحتاج سلكين: واحد في كل اتجاه.", 2),
        qq("What happens when you close the switch?",
           "ماذا يحدث عندما تغلق المفتاح؟",
           "Electricity flows and the bulb lights", "The battery stops",
           "The wires melt", "The bulb breaks", "circuit_basics",
           "Closing the switch completes the path.",
           "إغلاق المفتاح يكمل المسار.",
           "When you close the switch, electricity flows and the bulb lights.",
           "عندما تغلق المفتاح، تسري الكهرباء ويضيء المصباح.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["circuit_basics"])

    s04 = run_stage(r, 4, "multiple_of_3", 3, "wires in the circuit", MULT3_10, 5, 333.0,
                    "Catch the multiples of 3! The circuit has 3 wires.",
                    "اجمع مضاعفات العدد 3! الدائرة فيها 3 أسلاك.",
                    ["number_sense", "circuit_basics"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["circuit_basics"])

    q6 = [
        qq("Why does a bulb need a complete circuit?",
           "لماذا يحتاج المصباح إلى دائرة كاملة؟",
           "Electricity must travel all the way around",
           "The bulb gets lonely", "Wires get cold", "Batteries need rest",
           "technology_reasoning",
           "A break anywhere stops the flow.",
           "أي انقطاع يوقف التدفق.",
           "A bulb needs a complete circuit because electricity must travel all the way around.",
           "يحتاج المصباح إلى دائرة كاملة لأن الكهرباء يجب أن تسافر حولها كلها.", 0),
        qq("Why do we never touch bare wires?",
           "لماذا لا نلمس الأسلاك المكشوفة أبداً؟",
           "Electricity can hurt us", "Wires are dirty",
           "Wires are too hot always", "Wires are sticky", "technology_reasoning",
           "Electricity in a wire can give a painful shock.",
           "الكهرباء في السلك يمكن أن تسبب صدمة مؤلمة.",
           "We never touch bare wires because electricity can hurt us.",
           "لا نلمس الأسلاك المكشوفة أبداً لأن الكهرباء يمكن أن تؤذينا.", 1),
        qq("Why does a switch help?",
           "لماذا يساعدنا المفتاح؟",
           "We can turn things on and off safely", "It makes the light brighter",
           "It charges the battery", "It makes wires longer", "technology_reasoning",
           "A switch lets us control the flow safely.",
           "المفتاح يتيح لنا التحكم في التدفق بأمان.",
           "A switch helps because we can turn things on and off safely.",
           "يساعدنا المفتاح لأننا نستطيع تشغيل الأشياء وإطفاءها بأمان.", 2),
        qq("Why does a battery run out?",
           "لماذا تفرغ البطارية؟",
           "It uses up its stored energy", "It gets too cold",
           "It gets too big", "The wires eat it", "technology_reasoning",
           "A battery holds only a limited amount of energy.",
           "البطارية تحمل كمية محدودة من الطاقة.",
           "A battery runs out because it uses up its stored energy.",
           "تفرغ البطارية لأنها تستهلك طاقتها المخزنة.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(1, 5), (2, 6), (4, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "circuit_basics"],
                       followup=("How many of the 6 lights are on?",
                                 "كم عدد الأضواء الستة المضيئة؟",
                                 ["4", "2", "6", "1"], 0),
                       instruction_override=(
                           "Look at the circuit: 1 of the 5 circuit parts is a battery. "
                           "2 of the 6 wires are red. 4 of the 6 lights are on. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الدائرة: 1 من أجزاء الدائرة الخمسة بطارية. "
                           "و2 من الأسلاك الستة حمراء. و4 من الأضواء الستة مضاءة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 6, "parts in the circuit", EVEN12, 6, 373.0,
                    "Catch the even numbers! The circuit has 6 parts, and 6 is even.",
                    "اجمع الأعداد الزوجية! الدائرة فيها 6 أجزاء، والعدد 6 زوجي.",
                    ["number_sense", "circuit_basics"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["circuit_basics", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["circuit_basics"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    q1 = [
        qq("What is a bug?",
           "ما هو الخطأ البرمجي (bug)؟",
           "A mistake in a program", "A real insect living in the computer",
           "A kind of robot", "A broken screen", "debugging",
           "In programs, a «bug» means a mistake.",
           "في البرامج، كلمة «bug» تعني خطأ.",
           "A bug is a mistake in a program.",
           "الخطأ البرمجي هو خطأ في برنامج.", 0),
        qq("What is debugging?",
           "ما هو تصحيح الأخطاء (debugging)؟",
           "Finding and fixing mistakes", "Catching insects",
           "Breaking the computer", "Deleting everything", "debugging",
           "Debugging means finding mistakes and fixing them.",
           "تصحيح الأخطاء يعني إيجاد الأخطاء وإصلاحها.",
           "Debugging is finding and fixing mistakes.",
           "تصحيح الأخطاء هو إيجاد الأخطاء وإصلاحها.", 1),
        qq("A robot should go forward but goes backward. What should you check first?",
           "الروبوت يجب أن يتحرك للأمام لكنه يتحرك للخلف. ماذا تفحص أولاً؟",
           "The step that says which way to go", "The colour of the robot",
           "The time of day", "The robot's name", "debugging",
           "The direction step is the one that can be wrong.",
           "خطوة الاتجاه هي التي يمكن أن تكون خاطئة.",
           "Check the step that says which way to go.",
           "افحص الخطوة التي تحدد الاتجاه.", 2),
        qq("What do you do after you fix a bug?",
           "ماذا تفعل بعد إصلاح خطأ؟",
           "Test it again to check it works", "Throw the robot away",
           "Never use it again", "Hide the mistake", "debugging",
           "Always test a fix to be sure it works.",
           "اختبر الإصلاح دائماً للتأكد من نجاحه.",
           "After you fix a bug, test it again to check it works.",
           "بعد إصلاح الخطأ، اختبره مجدداً للتأكد من أنه يعمل.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["debugging"])

    s02 = puzzle_stage(r, 2, count_pairs([(1, 4), (2, 4), (3, 4), (1, 2)]),
                       ["fraction_recognition", "debugging"],
                       instruction_override=(
                           "Look at the program: 1 of the 4 lines has a bug. "
                           "2 of the 4 lines are correct. 3 of the 4 steps work. "
                           "1 of the 2 robots is fixed. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى البرنامج: 1 من الأسطر الأربعة فيه خطأ. "
                           "و2 من الأسطر الأربعة صحيحة. و3 من الخطوات الأربع تعمل. "
                           "و1 من الروبوتين تم إصلاحه. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("The robot does not move at all. What is a good first check?",
           "الروبوت لا يتحرك إطلاقاً. ما أول فحص جيد؟",
           "Is it switched on and charged?", "Is it happy?",
           "Is it raining?", "Is it Tuesday?", "debugging",
           "A robot needs power and to be switched on.",
           "الروبوت يحتاج طاقة وأن يكون مشغّلاً.",
           "First check: is it switched on and charged?",
           "أول فحص: هل هو مشغّل ومشحون؟", 0),
        qq("The robot should turn right but the steps say «turn left». What is the bug?",
           "الروبوت يجب أن يدور يميناً لكن الخطوات تقول «دُر يساراً». ما الخطأ؟",
           "The turn step says the wrong way", "The robot is too slow",
           "The steps are too short", "The robot is red", "debugging",
           "The step and the job do not match.",
           "الخطوة والمهمة لا تتطابقان.",
           "The bug is that the turn step says the wrong way.",
           "الخطأ هو أن خطوة الدوران تقول الاتجاه الخاطئ.", 1),
        qq("A program says «add 2 + 2» and the answer is 5. What is wrong?",
           "برنامج يقول «اجمع 2 + 2» والإجابة 5. ما الخطأ؟",
           "The answer step is wrong", "2 is wrong",
           "The computer is tired", "5 is the right answer", "debugging",
           "2 + 2 is 4, not 5.",
           "2 + 2 تساوي 4 وليس 5.",
           "The answer step is wrong: 2 + 2 is 4.",
           "خطوة الإجابة خاطئة: 2 + 2 تساوي 4.", 2),
        qq("Which is the best way to find a bug?",
           "ما أفضل طريقة لإيجاد خطأ؟",
           "Test one step at a time", "Change everything at once",
           "Guess and hope", "Ask the robot to fix itself", "debugging",
           "Testing one step at a time shows exactly where it breaks.",
           "اختبار خطوة واحدة في كل مرة يظهر أين يحدث الخلل بالضبط.",
           "The best way is to test one step at a time.",
           "أفضل طريقة هي اختبار خطوة واحدة في كل مرة.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["debugging"])

    s04 = run_stage(r, 4, "even", 4, "lines in the program", EVEN10, 5, 347.0,
                    "Catch the even numbers! The program has 4 lines, and 4 is even.",
                    "اجمع الأعداد الزوجية! البرنامج فيه 4 أسطر، والعدد 4 زوجي.",
                    ["number_sense", "debugging"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["debugging"])

    q6 = [
        qq("Why do we test after fixing a bug?",
           "لماذا نختبر بعد إصلاح خطأ؟",
           "To make sure the fix really works", "To make the robot happy",
           "To waste time", "To find new bugs to keep", "technology_reasoning",
           "A fix can be wrong too — testing proves it works.",
           "الإصلاح نفسه قد يكون خاطئاً — الاختبار يثبت نجاحه.",
           "We test after fixing a bug to make sure the fix really works.",
           "نختبر بعد إصلاح الخطأ للتأكد من نجاح الإصلاح فعلاً.", 0),
        qq("Why is it good to find bugs?",
           "لماذا من الجيد إيجاد الأخطاء؟",
           "Fixing them makes the program work well", "Bugs are fun to keep",
           "Programs need bugs", "Bugs make robots faster", "technology_reasoning",
           "Every bug you fix makes the program better.",
           "كل خطأ تصلحه يجعل البرنامج أفضل.",
           "Finding bugs is good because fixing them makes the program work well.",
           "إيجاد الأخطاء جيد لأن إصلاحها يجعل البرنامج يعمل بشكل جيد.", 1),
        qq("Why do programmers check their work step by step?",
           "لماذا يفحص المبرمجون عملهم خطوة بخطوة؟",
           "Small mistakes are easier to find early", "Steps like attention",
           "Computers get bored", "It makes the program longer",
           "technology_reasoning",
           "A small mistake is easy to fix; a big mess is hard.",
           "الخطأ الصغير سهل الإصلاح؛ والفوضى الكبيرة صعبة.",
           "Programmers check step by step because small mistakes are easier to find early.",
           "يفحص المبرمجون خطوة بخطوة لأن الأخطاء الصغيرة أسهل في الإيجاد مبكراً.", 2),
        qq("What should you do if you cannot find a bug?",
           "ماذا تفعل إذا لم تستطع إيجاد خطأ؟",
           "Ask a friend or teacher to look with you", "Give up and hide it",
           "Delete everything", "Pretend it works", "technology_reasoning",
           "A fresh pair of eyes often sees what you missed.",
           "عين جديدة غالباً ما ترى ما فاتك.",
           "If you cannot find a bug, ask a friend or teacher to look with you.",
           "إذا لم تستطع إيجاد خطأ، اطلب من صديق أو معلم أن ينظر معك.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(1, 3), (2, 3), (1, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "debugging"],
                       followup=("How many of the 3 bugs are fixed?",
                                 "كم عدد الأخطاء الثلاثة التي تم إصلاحها؟",
                                 ["2", "3", "1", "0"], 0),
                       instruction_override=(
                           "Look at the hunt: 1 of the 3 clues is found. "
                           "2 of the 3 bugs are fixed. "
                           "1 of the 6 program lines has a bug. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى البحث: 1 من الأدلة الثلاثة تم إيجاده. "
                           "و2 من الأخطاء الثلاثة تم إصلاحها. "
                           "و1 من أسطر البرنامج الستة فيه خطأ. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 3, "clues in the bug hunt", MULT3_12, 6, 387.0,
                    "Catch the multiples of 3! The bug hunt has 3 clues.",
                    "اجمع مضاعفات العدد 3! البحث عن الأخطاء فيه 3 أدلة.",
                    ["number_sense", "debugging"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["debugging", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["debugging"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    q1 = [
        qq("What is a sensor?",
           "ما هو الحساس؟",
           "A part that feels or sees the world", "A kind of wheel",
           "A kind of battery", "A robot's hat", "robot_sensors",
           "A sensor is how a robot notices the world.",
           "الحساس هو كيف يلاحظ الروبوت العالم.",
           "A sensor is a part that feels or sees the world.",
           "الحساس جزء يحس بالعالم أو يراه.", 0),
        qq("Which sensor helps a robot see light?",
           "أي حساس يساعد الروبوت على رؤية الضوء؟",
           "A light sensor", "A sound sensor", "A touch sensor",
           "A smell sensor", "robot_sensors",
           "Light is seen by a light sensor.",
           "الضوء يُرى بحساس الضوء.",
           "A light sensor helps a robot see light.",
           "حساس الضوء يساعد الروبوت على رؤية الضوء.", 1),
        qq("How does a robot know it bumped into a wall?",
           "كيف يعرف الروبوت أنه اصطدم بجدار؟",
           "Its touch sensor feels it", "It hears the wall",
           "It smells the wall", "It guesses", "robot_sensors",
           "Touch sensors feel bumps.",
           "حساسات اللمس تشعر بالاصطدام.",
           "Its touch sensor feels the bump.",
           "حساس اللمس يشعر بالاصطدام.", 2),
        qq("What helps a robot move?",
           "ما الذي يساعد الروبوت على الحركة؟",
           "Motors", "Its eyes", "Its ears", "Its paint", "robot_movement",
           "Motors turn wheels and move arms.",
           "المحركات تدير العجلات وتحرك الأذرع.",
           "Motors help a robot move.",
           "المحركات تساعد الروبوت على الحركة.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["robot_sensors", "robot_movement"])

    s02 = puzzle_stage(r, 2, count_pairs([(1, 2), (2, 4), (1, 4), (3, 4)]),
                       ["fraction_recognition", "robot_sensors"],
                       instruction_override=(
                           "Look at the robot: 1 of its 2 sensors sees light. "
                           "2 of its 4 wheels turn. 1 of its 4 arms is up. "
                           "3 of its 4 sensors are on. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الروبوت: 1 من حساسيه الاثنين يرى الضوء. "
                           "و2 من عجلاته الأربع تدور. و1 من أذرعه الأربعة مرفوع. "
                           "و3 من حساساته الأربعة مشغّلة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("What does a distance sensor do?",
           "ماذا يفعل حساس المسافة؟",
           "It measures how far away things are", "It measures the time",
           "It measures the robot's colour", "It measures the robot's name",
           "robot_sensors",
           "Distance means how far away something is.",
           "المسافة تعني بُعد الشيء.",
           "A distance sensor measures how far away things are.",
           "حساس المسافة يقيس بُعد الأشياء.", 0),
        qq("A robot vacuum cleans a room. What does it use to avoid the stairs?",
           "مكنسة روبوت تنظف غرفة. ماذا تستخدم لتتجنب السلالم؟",
           "A drop sensor", "A music sensor", "A colour sensor",
           "A taste sensor", "robot_sensors",
           "A drop sensor sees a sudden drop, like stairs.",
           "حساس السقوط يرى الانخفاض المفاجئ، مثل السلالم.",
           "It uses a drop sensor to avoid the stairs.",
           "تستخدم حساس السقوط لتتجنب السلالم.", 1),
        qq("Which part turns a robot's wheels?",
           "أي جزء يدير عجلات الروبوت؟",
           "A motor", "A sensor", "A battery", "A wire", "robot_movement",
           "The battery gives power, but the motor does the turning.",
           "البطارية تعطي الطاقة، لكن المحرك هو الذي يدير.",
           "A motor turns a robot's wheels.",
           "المحرك يدير عجلات الروبوت.", 2),
        qq("How does a robot follow a black line on the floor?",
           "كيف يتبع الروبوت خطاً أسود على الأرض؟",
           "Its light sensor sees dark and light", "It remembers the line",
           "It asks a human", "It uses its ears", "robot_sensors",
           "A light sensor can tell dark floor from light floor.",
           "حساس الضوء يستطيع تمييز الأرض الداكنة من الفاتحة.",
           "Its light sensor sees dark and light, so it follows the line.",
           "حساس الضوء يرى الداكن والفاتح، فيتبع الخط.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["robot_sensors", "robot_movement"])

    s04 = run_stage(r, 4, "multiple_of_5", 5, "sensors on the robot", MULT5_10, 5, 360.0,
                    "Catch the multiples of 5! The robot has 5 sensors.",
                    "اجمع مضاعفات العدد 5! الروبوت فيه 5 حساسات.",
                    ["number_sense", "robot_sensors"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["robot_sensors", "robot_movement"])

    q6 = [
        qq("Why do robots need sensors?",
           "لماذا تحتاج الروبوتات إلى حساسات؟",
           "To know about the world around them", "To look nice",
           "To use more power", "To make noise", "technology_reasoning",
           "Without sensors a robot is blind to the world.",
           "بدون حساسات يكون الروبوت أعمى عن العالم.",
           "Robots need sensors to know about the world around them.",
           "تحتاج الروبوتات إلى حساسات لتعرف العالم من حولها.", 0),
        qq("Why does a robot stop before a wall?",
           "لماذا يتوقف الروبوت قبل الجدار؟",
           "Its sensor sees the wall and tells it to stop", "It gets tired",
           "It is afraid", "It wants to rest", "technology_reasoning",
           "The sensor sends a message: wall ahead, stop!",
           "الحساس يرسل رسالة: جدار أمامك، توقف!",
           "Its sensor sees the wall and tells it to stop.",
           "حساسه يرى الجدار ويخبره أن يتوقف.", 1),
        qq("Why do robot arms need motors at each joint?",
           "لماذا تحتاج أذرع الروبوتات إلى محرك عند كل مفصل؟",
           "Each joint must move on its own", "Motors make the arm heavier",
           "Joints get bored", "Motors paint the arm", "technology_reasoning",
           "An arm bends at each joint, and each bend needs its own motor.",
           "الذراع تنثني عند كل مفصل، وكل انثناء يحتاج محركه الخاص.",
           "Robot arms need motors at each joint because each joint must move on its own.",
           "تحتاج أذرع الروبوتات محركاً عند كل مفصل لأن كل مفصل يجب أن يتحرك وحده.", 2),
        qq("Why do self-driving cars use many sensors?",
           "لماذا تستخدم السيارات ذاتية القيادة حساسات كثيرة؟",
           "To see all around and stay safe", "To play music",
           "To use more electricity", "To look cool", "technology_reasoning",
           "A car must see the road, other cars and people in every direction.",
           "يجب أن ترى السيارة الطريق والسيارات الأخرى والناس في كل اتجاه.",
           "Self-driving cars use many sensors to see all around and stay safe.",
           "تستخدم السيارات ذاتية القيادة حساسات كثيرة لترى كل ما حولها وتبقى آمنة.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(2, 3), (1, 5), (2, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "robot_sensors"],
                       followup=("How many of the 3 sensors see the wall?",
                                 "كم عدد الحساسات الثلاثة التي ترى الجدار؟",
                                 ["2", "3", "1", "0"], 0),
                       instruction_override=(
                           "Look at the robot: 2 of its 3 sensors see the wall. "
                           "1 of its 5 wheels is big. 2 of its 6 motors are on. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الروبوت: 2 من حساساته الثلاثة ترى الجدار. "
                           "و1 من عجلاته الخمس كبيرة. و2 من محركاته الستة مشغّلة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 6, "legs on the robot", EVEN12, 6, 400.0,
                    "Catch the even numbers! The robot has 6 legs, and 6 is even.",
                    "اجمع الأعداد الزوجية! الروبوت له 6 أرجل، والعدد 6 زوجي.",
                    ["number_sense", "robot_movement"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["robot_sensors", "robot_movement", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["robot_sensors", "robot_movement"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    q1 = [
        qq("What is AI?",
           "ما هو الذكاء الاصطناعي؟",
           "A computer program that learns from examples",
           "A robot with feelings", "A magic brain", "A kind of animal",
           "ai_literacy",
           "AI learns from many examples, like you learn from practice.",
           "الذكاء الاصطناعي يتعلم من أمثلة كثيرة، كما تتعلم أنت من التدريب.",
           "AI is a computer program that learns from examples.",
           "الذكاء الاصطناعي برنامج حاسوب يتعلم من الأمثلة.", 0),
        qq("What can AI help you do?",
           "بماذا يمكن أن يساعدك الذكاء الاصطناعي؟",
           "Write a story or draw a picture", "Feel happy for you",
           "Know everything", "Eat lunch", "ai_literacy",
           "AI can help make stories and pictures.",
           "يمكن للذكاء الاصطناعي أن يساعد في صنع القصص والصور.",
           "AI can help you write a story or draw a picture.",
           "يمكن للذكاء الاصطناعي أن يساعدك في كتابة قصة أو رسم صورة.", 1),
        qq("Can AI feel happy or sad?",
           "هل يستطيع الذكاء الاصطناعي أن يشعر بالفرح أو الحزن؟",
           "No, it cannot feel", "Yes, it feels like we do",
           "Yes, when it is tired", "Only on Mondays", "ai_limits",
           "AI has no feelings — it only follows patterns it learned.",
           "الذكاء الاصطناعي ليس لديه مشاعر — إنه يتبع أنماطاً تعلمها فقط.",
           "No, AI cannot feel happy or sad.",
           "لا، لا يستطيع الذكاء الاصطناعي أن يشعر.", 2),
        qq("Where does AI learn from?",
           "من أين يتعلم الذكاء الاصطناعي؟",
           "Examples and information people give it", "From dreams",
           "From the Moon", "From magic", "ai_literacy",
           "People show AI many examples, and it learns from them.",
           "يعرض الناس على الذكاء الاصطناعي أمثلة كثيرة، فيتعلم منها.",
           "AI learns from examples and information people give it.",
           "يتعلم الذكاء الاصطناعي من الأمثلة والمعلومات التي يعطيها له الناس.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["ai_literacy", "ai_limits"])

    s02 = puzzle_stage(r, 2, count_pairs([(1, 4), (2, 4), (1, 2), (3, 4)]),
                       ["fraction_recognition", "ai_literacy"],
                       instruction_override=(
                           "Look at the pictures: 1 of the 4 pictures was drawn by AI. "
                           "2 of the 4 stories were written by AI. "
                           "1 of the 2 songs was made by AI. "
                           "3 of the 4 drawings are by a human. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الصور: 1 من الصور الأربع رسمها الذكاء الاصطناعي. "
                           "و2 من القصص الأربع كتبها الذكاء الاصطناعي. "
                           "و1 من الأغنيتين صنعها الذكاء الاصطناعي. "
                           "و3 من الرسوم الأربعة رسمها إنسان. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("Which of these is AI?",
           "أي من هذه الأشياء ذكاء اصطناعي؟",
           "A program that guesses the next word in a story",
           "A toaster that only heats bread", "A rock", "A bicycle",
           "ai_literacy",
           "AI learns patterns and makes guesses from them.",
           "الذكاء الاصطناعي يتعلم الأنماط ويخمن منها.",
           "A program that guesses the next word in a story is AI.",
           "برنامج يخمن الكلمة التالية في قصة هو ذكاء اصطناعي.", 0),
        qq("Can AI be wrong?",
           "هل يمكن أن يخطئ الذكاء الاصطناعي؟",
           "Yes, it can make mistakes", "No, never",
           "Only when it is angry", "Only at night", "ai_limits",
           "AI learns from examples, and examples can be wrong.",
           "يتعلم الذكاء الاصطناعي من الأمثلة، والأمثلة قد تكون خاطئة.",
           "Yes, AI can make mistakes.",
           "نعم، يمكن أن يخطئ الذكاء الاصطناعي.", 1),
        qq("What should you do if AI gives you a strange answer?",
           "ماذا تفعل إذا أعطاك الذكاء الاصطناعي إجابة غريبة؟",
           "Check it with a trusted adult or a book", "Believe it at once",
           "Share it with everyone", "Ask it again and again", "ai_limits",
           "Strange answers should always be checked.",
           "الإجابات الغريبة يجب التحقق منها دائماً.",
           "Check a strange AI answer with a trusted adult or a book.",
           "تحقق من إجابة الذكاء الاصطناعي الغريبة مع شخص بالغ تثق به أو كتاب.", 2),
        qq("Does AI know everything?",
           "هل يعرف الذكاء الاصطناعي كل شيء؟",
           "No, it only knows what it learned", "Yes, everything",
           "Yes, about the future too", "Only about robots", "ai_limits",
           "AI knows only what it learned from its examples.",
           "الذكاء الاصطناعي يعرف فقط ما تعلمه من أمثلته.",
           "No, AI only knows what it learned.",
           "لا، الذكاء الاصطناعي يعرف فقط ما تعلمه.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["ai_literacy", "ai_limits"])

    s04 = run_stage(r, 4, "even", 4, "pictures the AI drew", EVEN10, 5, 373.0,
                    "Catch the even numbers! The AI drew 4 pictures, and 4 is even.",
                    "اجمع الأعداد الزوجية! رسم الذكاء الاصطناعي 4 صور، والعدد 4 زوجي.",
                    ["number_sense", "ai_literacy"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["ai_literacy", "ai_limits"])

    q6 = [
        qq("Why can AI make mistakes?",
           "لماذا يمكن أن يخطئ الذكاء الاصطناعي؟",
           "It learns from examples, and examples can be wrong or incomplete",
           "It is lazy", "It does not like us", "It is broken",
           "technology_reasoning",
           "If the examples are wrong, what AI learns is wrong too.",
           "إذا كانت الأمثلة خاطئة، فما يتعلمه الذكاء الاصطناعي خاطئ أيضاً.",
           "AI can make mistakes because it learns from examples, and examples can be wrong or incomplete.",
           "يمكن أن يخطئ الذكاء الاصطناعي لأنه يتعلم من الأمثلة، والأمثلة قد تكون خاطئة أو ناقصة.", 0),
        qq("Why should you not believe everything AI says?",
           "لماذا لا يجب أن تصدق كل ما يقوله الذكاء الاصطناعي؟",
           "AI can be wrong, so check important facts",
           "AI is always joking", "AI hates books", "AI is too fast",
           "technology_reasoning",
           "Important facts deserve a second check.",
           "الحقائق المهمة تستحق تحققاً ثانياً.",
           "Do not believe everything AI says because AI can be wrong, so check important facts.",
           "لا تصدق كل ما يقوله الذكاء الاصطناعي لأنه قد يخطئ، فتحقق من الحقائق المهمة.", 1),
        qq("Why do people use AI?",
           "لماذا يستخدم الناس الذكاء الاصطناعي؟",
           "It can help with writing, drawing and hard jobs",
           "It can think for us always", "It knows the future",
           "It never needs checking", "technology_reasoning",
           "AI is a helper, not a replacement for thinking.",
           "الذكاء الاصطناعي مساعد وليس بديلاً عن التفكير.",
           "People use AI because it can help with writing, drawing and hard jobs.",
           "يستخدم الناس الذكاء الاصطناعي لأنه يساعد في الكتابة والرسم والمهام الصعبة.", 2),
        qq("Why is AI not a person?",
           "لماذا الذكاء الاصطناعي ليس شخصاً؟",
           "It has no feelings or thoughts of its own",
           "It is too smart", "It lives in a computer", "It cannot talk",
           "technology_reasoning",
           "AI can talk and draw, but it does not feel or think like you.",
           "يمكن للذكاء الاصطناعي أن يتحدث ويرسم، لكنه لا يشعر ولا يفكر مثلك.",
           "AI is not a person because it has no feelings or thoughts of its own.",
           "الذكاء الاصطناعي ليس شخصاً لأنه ليس لديه مشاعر أو أفكار خاصة به.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(1, 3), (2, 6), (5, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "ai_literacy"],
                       followup=("How many of the 6 facts are true?",
                                 "كم عدد الحقائق الست الصحيحة؟",
                                 ["5", "2", "6", "1"], 0),
                       instruction_override=(
                           "Look at the answers: 1 of the 3 answers was checked. "
                           "2 of the 6 pictures are by AI. 5 of the 6 facts are true. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الإجابات: 1 من الإجابات الثلاث تم التحقق منها. "
                           "و2 من الصور الست من الذكاء الاصطناعي. و5 من الحقائق الست صحيحة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 3, "verses in the AI song", MULT3_12, 6, 413.0,
                    "Catch the multiples of 3! The AI song has 3 verses.",
                    "اجمع مضاعفات العدد 3! أغنية الذكاء الاصطناعي فيها 3 مقاطع.",
                    ["number_sense", "ai_literacy"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["ai_literacy", "ai_limits", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["ai_literacy", "ai_limits"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    q1 = [
        qq("What is a password?",
           "ما هي كلمة المرور؟",
           "A secret word that keeps your account safe", "Your name",
           "A kind of game", "A picture", "online_safety",
           "A password is secret — only you should know it.",
           "كلمة المرور سرية — يجب أن تعرفها أنت فقط.",
           "A password is a secret word that keeps your account safe.",
           "كلمة المرور كلمة سرية تحافظ على أمان حسابك.", 0),
        qq("Who should you share your password with?",
           "مع من يجب أن تشارك كلمة مرورك؟",
           "Nobody — keep it secret", "Everyone online",
           "Strangers in games", "Anyone who asks nicely", "online_safety",
           "Passwords are secrets, even from kind strangers.",
           "كلمات المرور أسرار، حتى من الغرباء اللطفاء.",
           "Share your password with nobody — keep it secret.",
           "لا تشارك كلمة مرورك مع أحد — احتفظ بها سراً.", 1),
        qq("Someone online asks for your photo. What should you do?",
           "شخص على الإنترنت يطلب صورتك. ماذا تفعل؟",
           "Do not send it — tell a trusted adult", "Send it at once",
           "Send a photo of someone else", "Ask them for their photo first",
           "online_safety",
           "Photos are personal — a trusted adult can help you decide.",
           "الصور شخصية — شخص بالغ تثق به يمكنه مساعدتك في القرار.",
           "Do not send your photo — tell a trusted adult.",
           "لا ترسل صورتك — أخبر شخصاً بالغاً تثق به.", 2),
        qq("What is a trusted adult?",
           "من هو الشخص البالغ الموثوق به؟",
           "A parent, teacher or family member you trust", "Anyone online",
           "A famous person", "A stranger in a game", "online_safety",
           "A trusted adult is someone in real life who cares for you.",
           "الشخص البالغ الموثوق به شخص في حياتك يهتم بك.",
           "A trusted adult is a parent, teacher or family member you trust.",
           "الشخص البالغ الموثوق به هو أحد الوالدين أو معلم أو فرد من العائلة تثق به.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["online_safety"])

    s02 = puzzle_stage(r, 2, count_pairs([(3, 4), (1, 4), (1, 2), (2, 3)]),
                       ["fraction_recognition", "online_safety"],
                       instruction_override=(
                           "Look at the messages: 3 of the 4 messages are kind. "
                           "1 of the 4 messages asks for a password. "
                           "1 of the 2 photos is shared with family. "
                           "2 of the 3 rules are followed. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الرسائل: 3 من الرسائل الأربع لطيفة. "
                           "و1 من الرسائل الأربع تطلب كلمة مرور. "
                           "و1 من الصورتين مشاركة مع العائلة. "
                           "و2 من القواعد الثلاث متبعة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("What should you do if a message online makes you feel worried?",
           "ماذا تفعل إذا جعلتك رسالة على الإنترنت تشعر بالقلق؟",
           "Tell a trusted adult", "Keep it secret", "Reply angrily",
           "Share it with everyone", "online_safety",
           "Worried feelings are a sign to get help from an adult.",
           "مشاعر القلق علامة على أنك تحتاج مساعدة شخص بالغ.",
           "If a message worries you, tell a trusted adult.",
           "إذا أقلقتك رسالة، أخبر شخصاً بالغاً تثق به.", 0),
        qq("Which password is strongest?",
           "أي كلمة مرور هي الأقوى؟",
           "A long mix of letters, numbers and signs", "Your name",
           "1234", "password", "online_safety",
           "Long and mixed passwords are hard to guess.",
           "كلمات المرور الطويلة والمختلطة صعبة التخمين.",
           "A long mix of letters, numbers and signs is the strongest password.",
           "مزيج طويل من الحروف والأرقام والعلامات هو أقوى كلمة مرور.", 1),
        qq("What should you do before you post a photo online?",
           "ماذا تفعل قبل نشر صورة على الإنترنت؟",
           "Ask a trusted adult and think first", "Post it at once",
           "Post it and delete it later", "Ask a stranger", "online_safety",
           "Once a photo is online, it can be hard to take back.",
           "بمجرد نشر صورة على الإنترنت، قد يصعب استرجاعها.",
           "Before you post a photo, ask a trusted adult and think first.",
           "قبل نشر صورة، اسأل شخصاً بالغاً تثق به وفكر أولاً.", 2),
        qq("What does it mean to be kind online?",
           "ماذا يعني أن تكون لطيفاً على الإنترنت؟",
           "Use kind words and never hurt others", "Like every post",
           "Share everything", "Never talk to anyone", "online_safety",
           "Kind words make the internet a nicer place.",
           "الكلمات اللطيفة تجعل الإنترنت مكاناً أجمل.",
           "Being kind online means using kind words and never hurting others.",
           "أن تكون لطيفاً على الإنترنت يعني استخدام كلمات لطيفة وعدم إيذاء الآخرين.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["online_safety"])

    s04 = run_stage(r, 4, "multiple_of_5", 5, "safety rules", MULT5_10, 5, 387.0,
                    "Catch the multiples of 5! The safety rules are 5.",
                    "اجمع مضاعفات العدد 5! قواعد الأمان 5 قواعد.",
                    ["number_sense", "online_safety"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["online_safety"])

    q6 = [
        qq("Why should you never share your password?",
           "لماذا لا يجب أن تشارك كلمة مرورك أبداً؟",
           "Someone could use your account and pretend to be you",
           "Passwords are hard to remember", "Adults do not like passwords",
           "Passwords change colour", "technology_reasoning",
           "Your password is the key to your account.",
           "كلمة مرورك هي مفتاح حسابك.",
           "Never share your password because someone could use your account and pretend to be you.",
           "لا تشارك كلمة مرورك أبداً لأن شخصاً ما قد يستخدم حسابك ويتظاهر بأنه أنت.", 0),
        qq("Why should you tell an adult about a worrying message?",
           "لماذا يجب أن تخبر شخصاً بالغاً عن رسالة مقلقة؟",
           "Adults can help keep you safe", "Adults like messages",
           "It makes the message disappear", "It is a game rule",
           "technology_reasoning",
           "Adults know how to help and protect you.",
           "البالغون يعرفون كيف يساعدونك ويحمونك.",
           "Tell an adult about a worrying message because adults can help keep you safe.",
           "أخبر شخصاً بالغاً عن رسالة مقلقة لأن البالغين يمكنهم مساعدتك في البقاء آمناً.", 1),
        qq("Why do we think before we post?",
           "لماذا نفكر قبل أن ننشر؟",
           "Once online, things can be hard to take back",
           "Photos get tired", "The internet forgets fast",
           "Posts cost money", "technology_reasoning",
           "Things shared online can be copied and kept.",
           "الأشياء المنشورة على الإنترنت يمكن نسخها والاحتفاظ بها.",
           "We think before we post because once online, things can be hard to take back.",
           "نفكر قبل النشر لأنه بمجرد نشر شيء على الإنترنت، قد يصعب استرجاعه.", 2),
        qq("Why are kind words important online?",
           "لماذا الكلمات اللطيفة مهمة على الإنترنت؟",
           "Words can hurt feelings, even on a screen",
           "Kind words are longer", "Screens like kind words",
           "Kind words win prizes", "technology_reasoning",
           "A real person with real feelings reads your words.",
           "شخص حقيقي بمشاعر حقيقية يقرأ كلماتك.",
           "Kind words are important because words can hurt feelings, even on a screen.",
           "الكلمات اللطيفة مهمة لأن الكلمات يمكن أن تجرح المشاعر، حتى على الشاشة.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(1, 5), (2, 4), (3, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "online_safety"],
                       followup=("How many of the 4 passwords are strong?",
                                 "كم عدد كلمات المرور الأربع القوية؟",
                                 ["2", "3", "4", "1"], 0),
                       instruction_override=(
                           "Look at the messages: 1 of the 5 messages is from a stranger. "
                           "2 of the 4 passwords are strong. "
                           "3 of the 6 rules are about passwords. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الرسائل: 1 من الرسائل الخمس من شخص غريب. "
                           "و2 من كلمات المرور الأربع قوية. "
                           "و3 من القواعد الست عن كلمات المرور. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 6, "digits in the code", EVEN12, 6, 427.0,
                    "Catch the even numbers! The code has 6 digits, and 6 is even.",
                    "اجمع الأعداد الزوجية! الكود فيه 6 أرقام، والعدد 6 زوجي.",
                    ["number_sense", "online_safety"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["online_safety", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["online_safety"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    q1 = [
        qq("Which binary number means 5?",
           "أي عدد ثنائي يعني 5؟",
           "101", "110", "100", "111", "binary_numbers",
           "101 means 4 + 0 + 1 = 5.",
           "101 تعني 4 + 0 + 1 = 5.",
           "101 in binary is 5 in decimal.",
           "العدد الثنائي 101 يساوي 5 عشرياً.", 0),
        qq("What is an algorithm?",
           "ما هي الخوارزمية؟",
           "Step-by-step instructions to do a job", "A kind of robot",
           "A kind of food", "A magic spell", "algorithm_steps",
           "An algorithm is a list of steps in order.",
           "الخوارزمية قائمة خطوات بالترتيب.",
           "An algorithm is step-by-step instructions to do a job.",
           "الخوارزمية هي تعليمات خطوة بخطوة لأداء مهمة.", 1),
        qq("What does a battery do in a circuit?",
           "ماذا تفعل البطارية في الدائرة؟",
           "It gives power", "It makes light", "It stops the power",
           "It cools the wires", "circuit_basics",
           "The battery is the power source.",
           "البطارية هي مصدر الطاقة.",
           "A battery gives power to the circuit.",
           "البطارية تعطي الطاقة للدائرة.", 2),
        qq("What is debugging?",
           "ما هو تصحيح الأخطاء؟",
           "Finding and fixing mistakes", "Catching insects",
           "Breaking the computer", "Deleting everything", "debugging",
           "Debugging means finding mistakes and fixing them.",
           "تصحيح الأخطاء يعني إيجاد الأخطاء وإصلاحها.",
           "Debugging is finding and fixing mistakes.",
           "تصحيح الأخطاء هو إيجاد الأخطاء وإصلاحها.", 3),
    ]
    s01 = quiz_stage(r, 1, q1, ["technology_mastery"])

    s02 = puzzle_stage(r, 2, count_pairs([(2, 4), (1, 3), (3, 4), (1, 2)]),
                       ["fraction_recognition", "technology_mastery"],
                       instruction_override=(
                           "Look at the city: 2 of the 4 bits are 1 in 1010. "
                           "1 of the 3 steps is done. 3 of the 4 lights are on. "
                           "1 of the 2 robots is fixed. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى المدينة: 2 من البتات الأربعة هي 1 في 1010. "
                           "و1 من الخطوات الثلاث منجزة. و3 من الأضواء الأربعة مضاءة. "
                           "و1 من الروبوتين تم إصلاحه. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    q3 = [
        qq("How many bits are in 1 byte?",
           "كم عدد البتات في بايت واحد؟",
           "8", "4", "2", "10", "bytes_bits",
           "A byte is a group of 8 bits.",
           "البايت مجموعة من 8 بتات.",
           "1 byte has 8 bits.",
           "البايت الواحد فيه 8 بتات.", 0),
        qq("What tells a robot what to do?",
           "ما الذي يخبر الروبوت بما يجب أن يفعله؟",
           "Instructions", "The wind", "A dream", "A rainbow", "robot_basics",
           "Robots follow steps that people give them.",
           "الروبوتات تتبع خطوات يعطيها لها الناس.",
           "Instructions tell a robot what to do.",
           "التعليمات تخبر الروبوت بما يجب أن يفعله.", 1),
        qq("What does a switch do?",
           "ماذا يفعل المفتاح؟",
           "It turns the circuit on or off", "It makes the battery",
           "It changes the colour of wires", "It stores light", "circuit_basics",
           "A switch opens or closes the path.",
           "المفتاح يفتح المسار أو يغلقه.",
           "A switch turns the circuit on or off.",
           "المفتاح يشغّل الدائرة أو يطفئها.", 2),
        qq("Can AI feel happy or sad?",
           "هل يستطيع الذكاء الاصطناعي أن يشعر بالفرح أو الحزن؟",
           "No, it cannot feel", "Yes, it feels like we do",
           "Yes, when it is tired", "Only on Mondays", "ai_limits",
           "AI has no feelings — it only follows patterns it learned.",
           "الذكاء الاصطناعي ليس لديه مشاعر — إنه يتبع أنماطاً تعلمها فقط.",
           "No, AI cannot feel happy or sad.",
           "لا، لا يستطيع الذكاء الاصطناعي أن يشعر.", 3),
    ]
    s03 = quiz_stage(r, 3, q3, ["technology_mastery"])

    s04 = run_stage(r, 4, "even", 10, "robots in the city", EVEN10, 5, 400.0,
                    "Catch the even numbers! The city has 10 robots, and 10 is even.",
                    "اجمع الأعداد الزوجية! المدينة فيها 10 روبوتات، والعدد 10 زوجي.",
                    ["number_sense", "technology_mastery"])

    s05 = quiz_stage(r, 5, [variant(q1[0], 1), variant(q3[1], 2),
                            variant(q1[2], 3), variant(q3[3], 1)],
                     ["technology_mastery"])

    q6 = [
        qq("Why do computers use binary?",
           "لماذا تستخدم الحواسيب النظام الثنائي؟",
           "They work with tiny switches that are on or off",
           "They like the number 2", "Binary is faster to write",
           "Binary has no mistakes", "technology_reasoning",
           "A computer switch has only two states: on or off.",
           "مفتاح الحاسوب له حالتان فقط: مفتوح أو مغلق.",
           "Computers use binary because they work with tiny switches that are on or off.",
           "تستخدم الحواسيب النظام الثنائي لأنها تعمل بمفاتيح صغيرة مفتوحة أو مغلقة.", 0),
        qq("Why must algorithm steps be in the right order?",
           "لماذا يجب أن تكون خطوات الخوارزمية بالترتيب الصحيح؟",
           "The job will not work if steps are mixed up",
           "Computers like long lists", "Steps get bored", "Paper runs out",
           "technology_reasoning",
           "Mixed-up steps give a mixed-up result.",
           "الخطوات المختلطة تعطي نتيجة مختلطة.",
           "The job will not work if steps are mixed up.",
           "لن تنجح المهمة إذا اختلط ترتيب الخطوات.", 1),
        qq("Why should you never share your password?",
           "لماذا لا يجب أن تشارك كلمة مرورك أبداً؟",
           "Someone could use your account and pretend to be you",
           "Passwords are hard to remember", "Adults do not like passwords",
           "Passwords change colour", "technology_reasoning",
           "Your password is the key to your account.",
           "كلمة مرورك هي مفتاح حسابك.",
           "Never share your password because someone could use your account and pretend to be you.",
           "لا تشارك كلمة مرورك أبداً لأن شخصاً ما قد يستخدم حسابك ويتظاهر بأنه أنت.", 2),
        qq("Why do robots need sensors?",
           "لماذا تحتاج الروبوتات إلى حساسات؟",
           "To know about the world around them", "To look nice",
           "To use more power", "To make noise", "technology_reasoning",
           "Without sensors a robot is blind to the world.",
           "بدون حساسات يكون الروبوت أعمى عن العالم.",
           "Robots need sensors to know about the world around them.",
           "تحتاج الروبوتات إلى حساسات لتعرف العالم من حولها.", 3),
    ]
    s06 = quiz_stage(r, 6, q6, ["technology_reasoning"])

    s07 = puzzle_stage(r, 7, count_pairs([(1, 6), (2, 3), (4, 6)]),
                       ["fraction_recognition", "fraction_multi_step", "technology_mastery"],
                       followup=("How many of the 6 lights are on?",
                                 "كم عدد الأضواء الستة المضيئة؟",
                                 ["4", "2", "6", "1"], 0),
                       instruction_override=(
                           "Look at the city: 1 of the 6 bits is 1 in 100000. "
                           "2 of the 3 bugs are fixed. 4 of the 6 lights are on. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى المدينة: 1 من البتات الستة هو 1 في 100000. "
                           "و2 من الأخطاء الثلاثة تم إصلاحها. و4 من الأضواء الستة مضاءة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 9, "questions in the final test", MULT3_12, 6, 440.0,
                    "Catch the multiples of 3! The final test has 9 questions.",
                    "اجمع مضاعفات العدد 3! الاختبار النهائي فيه 9 أسئلة.",
                    ["number_sense", "technology_mastery"])

    s09 = quiz_stage(r, 9, [variant(q1[1], 2), variant(q3[0], 1),
                            variant(q6[0], 3), variant(q1[3], 2)],
                     ["technology_mastery", "technology_reasoning"])

    s10 = quiz_stage(r, 10, [variant(q1[0], 3), variant(q3[2], 1),
                             variant(q6[2], 2), variant(q3[3], 3)],
                     ["technology_mastery"])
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
    tech_dir = os.path.join(ROOT, "data", "kingdoms", "technology")
    os.makedirs(tech_dir, exist_ok=True)
    frag_dir = os.path.join(ROOT, "data", "l10n_fragments")
    os.makedirs(frag_dir, exist_ok=True)
    for r in range(1, 11):
        meta = REGIONS[r]
        L("REGION.TECHNOLOGY.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.TECHNOLOGY.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "technology_r%d_s%02d" % (r, i)
            assert st["difficulty"] == min(5, _DIFF[i] + r - 1), \
                "difficulty wrong: %s" % st["stage_id"]
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.TECHNOLOGY.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(tech_dir, "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # Fragment: new keys only, same flat format as data/l10n.json.
    # Never touches data/l10n.json or data/kingdoms.json.
    frag_path = os.path.join(frag_dir, "technology.json")
    lines = ["{"]
    for i, k in enumerate(sorted(L10N.keys())):
        comma = "," if i < len(L10N) - 1 else ""
        lines.append(_fmt_l10n_entry(k, L10N[k]) + comma)
    lines.append("}")
    with open(frag_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("fragment: %s (%d keys)" % (frag_path, len(L10N)))
    # Global sanity: unique stage ids, every referenced locale key exists
    # in the fragment, no placeholder text, no forbidden pie fractions.
    ids = [st["stage_id"] for st in all_stages]
    assert len(set(ids)) == len(ids) == 100, "stage id problem"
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
        for pair in content.get("pairs", []):
            t = pair["target"]
            assert (t["filled"], t["total"]) in ALLOWED_PIES, "bad pie %s" % pair
    for k, v in L10N.items():
        assert v["ar"] and v["en"], "empty locale string %s" % k
        for lang in ("ar", "en"):
            assert "TODO" not in v[lang] and "placeholder" not in v[lang].lower(), \
                "placeholder in %s %s" % (k, lang)
    print("OK: 100 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

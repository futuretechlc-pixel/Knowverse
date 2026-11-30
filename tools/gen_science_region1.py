#!/usr/bin/env python3
"""Generate KNOWVERSE Science Kingdom Region 1: Discovery Lab (data + locales).

Authoritative content source for Science R1. Run from the project root:
    python3 tools/gen_science_region1.py
Writes data/kingdoms/science/region01.json and merges the new locale keys
into data/l10n.json (existing keys untouched; aborts on a collision with
different text).

GDD GAP (documented): the GDD/TDD v1.0 defines the Science Kingdom learning
outcomes (scientific observation, physics, matter, energy, biology,
electricity, forces, experiments, scientific reasoning) and signature
environments (a safe discovery lab, energy valley, cell gardens, machine
observatory) and the activity set (Lab Explorer, Gravity Test, Science
Detective, Experiment Master, Science Guardian), but it does NOT define
Science Region 1 in detail. The theme choice below is therefore local to
this region, not a fix for the gap: Region 1 is the "Discovery Lab" — the
safe discovery lab where a young scientist learns the scientific method
(observe -> ask -> predict -> test -> explain), the five senses, living vs
non-living, and fractions in nature (water on Earth, water in the body,
oxygen in the air). The story thread is Stabilize the Research Station
through prediction, testing and explanation, ending in the Science
Guardian challenge.

Every fact is checked for ages 7-14. The numbers used are the standard
"about" figures taught at this age: ~3/4 of Earth's surface is water
(~71%), ~1/2 of the day is daylight (day and night average out over the
year), ~2/3 of the body is water (children are ~60-65%), ~1/5 of the air
is oxygen (~21%). All are worded with "about" / "نحو" so the approximation
is honest. The Sun "moving" question teaches the standard correction:
Earth turns; the Sun does not travel around Earth.

Modeled on tools/gen_math_regions.py: the same L() helper (duplicate /
empty asserts), the same stage builders, the same merge logic, the same
validation. Quiz options are literal data strings, not locale keys
(pre-existing slice pattern, same as Math). Puzzle pies use only the pies
that exist: 1/2, 1/3, 1/4, 1/5, 1/6, 2/3, 2/4, 2/6, 3/4, 3/6, 4/6, 5/6.
There is NO 4/4 pie (the template silently falls back to a wrong image),
so no 4/4 pair is ever used here.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "science"
REGION_ID = "discovery_lab"
AGE = "7_9"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


def K(seq, suffix):
    """Locale key prefix for stage `seq`: STAGE.SCIENCE.R1.Sxx.<suffix>."""
    return "STAGE.SCIENCE.R1.S%02d.%s" % (seq, suffix)


# ---------------------------------------------------------------- helpers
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


# Stage objective / instruction texts (§6.2 purposes), Science R1.
_PURPOSE = {
    1: ("Meet science in the Discovery Lab",
        "NOVA shows you how scientists work: observe, predict, then test. Tap the correct answer."),
    2: ("Spot fractions in nature",
        "About 3/4 of Earth's surface is covered by water. About 1/2 of the day is daylight. "
        "About 2/3 of your body is water. About 1/5 of the air we breathe is oxygen. "
        "Match each fraction to the pie that shows it."),
    3: ("Practise the five senses",
        "Use your senses — take your time and choose the sense that fits."),
    4: ("Use even numbers in an experiment",
        "Play Number Run and catch only the even numbers for the experiment."),
    5: ("Check what you learned",
        "A mix of everything so far: senses, living things and water."),
    6: ("Explain why",
        "Think and explain: why is this answer right?"),
    7: ("Solve the water puzzle",
        "About 3/4 of Earth's surface is covered by water. Match the quarter "
        "fractions, then answer: how many quarters is that?"),
    8: ("A fast gravity-test challenge",
        "Number Run again — faster now. Catch only the multiples of 3 for the gravity-test machine!"),
    9: ("Review the Discovery Lab",
        "A mixed review of the whole region. You know this!"),
    10: ("Face the Science Guardian",
        "The Science Guardian is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على العلوم في مختبر الاكتشاف",
        "نوفا تعرّفك كيف يعمل العلماء: لاحظ، وتنبأ، ثم اختبر. اضغط على الإجابة الصحيحة."),
    2: ("لاحظ الكسور في الطبيعة",
        "نحو 3/4 من سطح الأرض مغطى بالماء. ونحو 1/2 اليوم ضوء نهار. "
        "ونحو 2/3 من جسمك ماء. ونحو 1/5 من الهواء الذي نتنفسه أكسجين. "
        "طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على الحواس الخمس",
        "استخدم حواسك — خذ وقتك واختر الحاسة المناسبة."),
    4: ("استخدم الأعداد الزوجية في تجربة",
        "العب «جري الأعداد» واجمع الأعداد الزوجية للتجربة فقط."),
    5: ("تحقّق مما تعلّمته",
        "مزيج من كل ما سبق: الحواس والكائنات الحية والماء."),
    6: ("فسّر لماذا",
        "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ لغز الماء",
        "نحو 3/4 من سطح الأرض مغطى بالماء. طابق كسور الأرباع، ثم أجب: كم ربعاً هذا؟"),
    8: ("تحدٍّ سريع في اختبار الجاذبية",
        "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع مضاعفات العدد 3 لآلة اختبار الجاذبية فقط!"),
    9: ("مراجعة مختبر الاكتشاف",
        "مراجعة مختلطة للمنطقة كلها. أنت تعرف هذا!"),
    10: ("واجه حارس العلوم",
        "حارس العلوم بانتظارك! أجب جيداً لتفوز بالمنطقة."),
}

_DIFFICULTY = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 2, 8: 3, 9: 2, 10: 3}


def _completion(n_questions):
    # Mirrors Math Region 1: 4Q -> 3, 5Q -> 4, 6Q -> 4.
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def _stage_texts(seq):
    obj_en, inst_en = _PURPOSE[seq]
    obj_ar, inst_ar = _PURPOSE_AR[seq]
    L(K(seq, "OBJECTIVE"), obj_en, obj_ar)
    L(K(seq, "INSTRUCTION"), inst_en, inst_ar)
    return {"objective": K(seq, "OBJECTIVE"),
            "instruction": K(seq, "INSTRUCTION")}


def quiz_stage(seq, questions, skills):
    lk = _stage_texts(seq)
    qs = []
    for i, q in enumerate(questions, start=1):
        L(K(seq, "Q%d.TEXT" % i), q.text_en, q.text_ar)
        L(K(seq, "Q%d.HINT" % i), q.hint_en, q.hint_ar)
        L(K(seq, "Q%d.EXPLANATION" % i), q.exp_en, q.exp_ar)
        qs.append({"id": "q%d" % i, "text_key": K(seq, "Q%d.TEXT" % i),
                   "hint_key": K(seq, "Q%d.HINT" % i),
                   "explanation_key": K(seq, "Q%d.EXPLANATION" % i),
                   "options": q.options, "correct_index": q.correct_index,
                   "skill": q.skill})
    mech = {"allow_hint": True}
    reward = "standard_stage"
    if seq == 10:
        mech["guardian"] = True
        reward = "guardian_stage"
        lk["guardian"] = K(10, "GUARDIAN")
        lk["guardian_defeated"] = K(10, "GUARDIAN_DEFEATED")
        L(K(10, "GUARDIAN"), "Science Guardian", "حارس العلوم")
        L(K(10, "GUARDIAN_DEFEATED"),
          "You defeated the Science Guardian! The Knowledge Book is closer to whole!",
          "هزمت حارس العلوم! كتاب المعرفة يقترب من الاكتمال!")
    return {"stage_id": "science_r1_s%02d" % seq, "kingdom_id": KINGDOM,
            "region_id": REGION_ID, "sequence_number": seq,
            "template_id": "quiz", "age_band": AGE,
            "difficulty": _DIFFICULTY[seq], "skills": skills,
            "locale_keys": lk, "mechanic": mech,
            "content": {"questions": qs},
            "completion": _completion(len(qs)),
            "reward_policy": reward, "content_version": 1}


def puzzle_stage(seq, pairs, skills, followup=None):
    lk = _stage_texts(seq)
    for piece, filled, total in pairs:
        assert piece != "4/4", "no 4/4 pie exists — never use a 4/4 pair"
        assert 0 <= filled <= total and total >= 1, "bad pie target %s" % (piece,)
        assert (filled, total) in [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                                   (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                                   (4, 6), (5, 6)], "no such pie: %d/%d" % (filled, total)
    assert len(pairs) >= 2, "puzzle needs >= 2 pairs"
    assert len(set(p for p, _, _ in pairs)) == len(pairs), "duplicate pieces"
    content = {"pairs": [{"piece": p, "target": {"filled": f, "total": t}}
                         for (p, f, t) in pairs]}
    if followup is not None:
        text_en, text_ar, options, ci = followup
        assert len(set(options)) == len(options), "dup followup options"
        assert 0 <= ci < len(options), "followup correct_index out of range"
        L(K(seq, "FOLLOWUP.TEXT"), text_en, text_ar)
        content["followup"] = {"text_key": K(seq, "FOLLOWUP.TEXT"),
                               "options": [str(o) for o in options],
                               "correct_index": ci}
    n = len(pairs) + (1 if followup else 0)
    return {"stage_id": "science_r1_s%02d" % seq, "kingdom_id": KINGDOM,
            "region_id": REGION_ID, "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": AGE,
            "difficulty": _DIFFICULTY[seq], "skills": skills,
            "locale_keys": lk,
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content, "completion": _completion(n),
            "reward_policy": "standard_stage", "content_version": 1}


def run_stage(seq, rule, items, need_correct, fall_speed, rule_en, rule_ar, skills):
    lk = _stage_texts(seq)
    L(K(seq, "RULE"), rule_en, rule_ar)
    assert rule in ("even", "multiple_of_3", "multiple_of_5"), "unknown rule %s" % rule
    good = sum(1 for it in items
               if (rule == "even" and it % 2 == 0)
               or (rule == "multiple_of_3" and it % 3 == 0)
               or (rule == "multiple_of_5" and it % 5 == 0))
    assert len(items) >= 6 and good >= need_correct, \
        "run stage s%02d: only %d good items, need %d" % (seq, good, need_correct)
    return {"stage_id": "science_r1_s%02d" % seq, "kingdom_id": KINGDOM,
            "region_id": REGION_ID, "sequence_number": seq,
            "template_id": "number_run", "age_band": AGE,
            "difficulty": _DIFFICULTY[seq], "skills": skills,
            "locale_keys": lk,
            "mechanic": {"allow_hint": True, "fall_speed_base": float(fall_speed)},
            "content": {"rule": rule, "rule_key": K(seq, "RULE"),
                        "items": items, "need_correct": need_correct},
            "completion": {"minimum_correct": need_correct,
                           "required_actions": need_correct + 1},
            "reward_policy": "standard_stage", "content_version": 1}


# ================================================================ STAGES
def build_stages():
    s01 = quiz_stage(1, [
        concept_q("What do scientists do first?",
                  "ماذا يفعل العلماء أولاً؟",
                  ["Observe carefully", "Guess without looking",
                   "Hide the results", "Stop asking questions"],
                  0, "scientific_method",
                  "Scientists start by looking closely at the world around them.",
                  "يبدأ العلماء بالنظر عن قرب إلى العالم من حولهم.",
                  "Scientists observe first — they watch carefully, then ask a question.",
                  "يراقب العلماء أولاً — يشاهدون بعناية، ثم يطرحون سؤالاً."),
        concept_q("What is a prediction?",
                  "ما التنبؤ؟",
                  ["A fact you already know", "A guess you can test",
                   "A story about magic", "A question with no answer"],
                  1, "scientific_method",
                  "A prediction is a smart guess about what will happen.",
                  "التنبؤ تخمين ذكي لما سيحدث.",
                  "A prediction is a guess you can test with an experiment.",
                  "التنبؤ تخمين يمكنك اختباره بتجربة."),
        concept_q("You predicted that a plant grows faster in sunlight. What do you do next?",
                  "تنبأتَ أن النبات ينمو أسرع في ضوء الشمس. ماذا تفعل بعد ذلك؟",
                  ["Forget about it", "Tell everyone you were right",
                   "Test it with an experiment", "Hide your prediction"],
                  2, "scientific_method",
                  "Predictions are tested, never just believed.",
                  "التنبؤات تُختبَر، ولا تُصدَّق دون اختبار.",
                  "Test your prediction with an experiment — then see what really happens.",
                  "اختبر تنبؤك بتجربة — ثم انظر ماذا يحدث فعلاً."),
        concept_q("Which tool helps you see tiny things up close?",
                  "أي أداة تساعدك على رؤية الأشياء الصغيرة عن قرب؟",
                  ["Umbrella", "Hammer", "Spoon", "Magnifying glass"],
                  3, "scientific_method",
                  "It makes small things look big.",
                  "إنها تجعل الأشياء الصغيرة تبدو كبيرة.",
                  "A magnifying glass makes tiny things look bigger so you can observe them.",
                  "العدسة المكبّرة تجعل الأشياء الصغيرة تبدو أكبر لتستطيع مراقبتها."),
    ], ["scientific_method"])

    s02 = puzzle_stage(2, [("3/4", 3, 4), ("1/2", 1, 2),
                           ("2/3", 2, 3), ("1/5", 1, 5)],
                       ["fraction_recognition"])

    s03 = quiz_stage(3, [
        concept_q("Which sense tells you a lemon is sour?",
                  "أي حاسة تخبرك أن الليمون حامض؟",
                  ["Taste", "Touch", "Smell", "Hearing"],
                  0, "five_senses",
                  "Sour is a flavour you notice in your mouth.",
                  "الحامض نكهة تلاحظها في فمك.",
                  "Taste tells you a lemon is sour.",
                  "حاسة التذوق تخبرك أن الليمون حامض."),
        concept_q("Which sense tells you ice is cold?",
                  "أي حاسة تخبرك أن الثلج بارد؟",
                  ["Smell", "Touch", "Sight", "Taste"],
                  1, "five_senses",
                  "You feel cold when you hold the ice.",
                  "تشعر بالبرودة عندما تمسك الثلج.",
                  "Touch tells you ice is cold.",
                  "حاسة اللمس تخبرك أن الثلج بارد."),
        concept_q("Which sense tells you flowers smell sweet?",
                  "أي حاسة تخبرك أن رائحة الزهور حلوة؟",
                  ["Hearing", "Taste", "Smell", "Touch"],
                  2, "five_senses",
                  "You notice a smell with your nose.",
                  "تلاحظ الرائحة بأنفك.",
                  "Smell tells you flowers smell sweet.",
                  "حاسة الشم تخبرك أن رائحة الزهور حلوة."),
        concept_q("Which sense tells you birds are singing?",
                  "أي حاسة تخبرك أن الطيور تغنّي؟",
                  ["Sight", "Smell", "Taste", "Hearing"],
                  3, "five_senses",
                  "Singing is a sound.",
                  "الغناء صوت.",
                  "Hearing tells you birds are singing.",
                  "حاسة السمع تخبرك أن الطيور تغنّي."),
    ], ["five_senses"])

    s04 = run_stage(4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6], 5, 260.0,
                    "Catch the even numbers for the experiment! An even number can be "
                    "split into two equal groups — like your 2 eyes.",
                    "اجمع الأعداد الزوجية للتجربة! العدد الزوجي يمكن تقسيمه إلى مجموعتين "
                    "متساويتين — مثل عينيك الاثنتين.",
                    ["number_sense"])

    s05 = quiz_stage(5, [
        concept_q("Which sense tells you a drum is loud?",
                  "أي حاسة تخبرك أن الطبل صوته عالٍ؟",
                  ["Hearing", "Taste", "Smell", "Touch"],
                  0, "five_senses",
                  "Loud is something you notice with your ears.",
                  "الصوت العالي شيء تلاحظه بأذنيك.",
                  "Hearing tells you a drum is loud.",
                  "حاسة السمع تخبرك أن الطبل صوته عالٍ."),
        concept_q("Which one of these is living?",
                  "أي مما يلي كائن حي؟",
                  ["A stone", "A plant", "A chair", "A toy car"],
                  1, "living_things",
                  "Living things grow and need food and water.",
                  "الكائنات الحية تنمو وتحتاج إلى غذاء وماء.",
                  "A plant is living — it grows and needs sunlight and water.",
                  "النبات كائن حي — ينمو ويحتاج إلى ضوء الشمس والماء."),
        concept_q("Why is a stone not alive?",
                  "لماذا الحجر ليس كائناً حياً؟",
                  ["It is heavy", "It does not grow", "It is grey", "It is cold"],
                  1, "living_things",
                  "Think about what living things do that a stone never does.",
                  "فكّر فيما تفعله الكائنات الحية ولا يفعله الحجر أبداً.",
                  "A stone does not grow, eat or make new stones — it is not alive.",
                  "الحجر لا ينمو ولا يأكل ولا يصنع حجارة جديدة — إنه ليس حياً."),
        concept_q("A plant grows taller every week. What does that tell you?",
                  "النبات يزداد طولاً كل أسبوع. ماذا يخبرك ذلك؟",
                  ["It is a rock", "It is a toy", "It is alive", "It is water"],
                  2, "living_things",
                  "Growing is something only living things do.",
                  "النمو شيء لا تفعله إلا الكائنات الحية.",
                  "Growing is a sign of life — the plant is alive.",
                  "النمو علامة على الحياة — النبات حي."),
        concept_q("About how much of Earth's surface is covered by water?",
                  "نحو كم من سطح الأرض مغطى بالماء؟",
                  ["1/4", "1/2", "3/4", "1/5"],
                  2, "fraction_recognition",
                  "Remember the Discovery Lab pies — most of Earth is water.",
                  "تذكّر فطائر مختبر الاكتشاف — معظم الأرض ماء.",
                  "About 3/4 of Earth's surface is covered by water.",
                  "نحو 3/4 من سطح الأرض مغطى بالماء."),
    ], ["five_senses", "living_things", "fraction_recognition"])

    s06 = quiz_stage(6, [
        concept_q("Why do plants need sunlight?",
                  "لماذا تحتاج النباتات إلى ضوء الشمس؟",
                  ["To sleep", "To make their food", "To hide from rain",
                   "To grow roots only"],
                  1, "scientific_reasoning",
                  "Plants use sunlight to make something they need to live.",
                  "تستخدم النباتات ضوء الشمس لصنع شيء تحتاجه لتعيش.",
                  "Plants use sunlight to make their food — that is how they grow.",
                  "تستخدم النباتات ضوء الشمس لصنع غذائها — وهكذا تنمو."),
        concept_q("Why does ice melt in the Sun?",
                  "لماذا يذوب الثلج في الشمس؟",
                  ["The ice gets tired", "The Sun's heat warms it",
                   "The Sun pushes it", "The wind paints it"],
                  1, "scientific_reasoning",
                  "What does the Sun give off that warms things?",
                  "ماذا تعطي الشمس مما يدفئ الأشياء؟",
                  "The Sun's heat warms the ice, so it melts into water.",
                  "حرارة الشمس تدفئ الثلج، فيذوب ويتحول إلى ماء."),
        concept_q("The Sun looks like it moves across the sky. Why?",
                  "تبدو الشمس كأنها تتحرك عبر السماء. لماذا؟",
                  ["The Sun runs around Earth", "The clouds push the Sun",
                   "Earth turns", "The sky moves"],
                  2, "scientific_reasoning",
                  "It is Earth that moves, not the Sun.",
                  "الأرض هي التي تتحرك، وليست الشمس.",
                  "Earth turns as it spins, so the Sun looks like it moves across the sky.",
                  "الأرض تدور حول نفسها، فتبدو الشمس كأنها تتحرك عبر السماء."),
        concept_q("Why do we drink water?",
                  "لماذا نشرب الماء؟",
                  ["To make our hair blue", "To sleep better only",
                   "To grow taller in one day", "Our bodies need it to live"],
                  3, "scientific_reasoning",
                  "Your body is mostly water — it needs more every day.",
                  "جسمك معظمه ماء — ويحتاج إلى المزيد كل يوم.",
                  "Our bodies need water to live and stay healthy.",
                  "أجسامنا تحتاج إلى الماء لتعيش وتبقى بصحة جيدة."),
    ], ["scientific_reasoning"])

    s07 = puzzle_stage(7, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4)],
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many quarters of Earth's surface are covered by water?",
                                 "كم ربعاً من سطح الأرض مغطى بالماء؟",
                                 ["2", "3", "4", "1"], 1))

    s08 = run_stage(8, "multiple_of_3", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 300.0,
                    "The gravity-test machine only takes multiples of 3! Catch them as they fall.",
                    "آلة اختبار الجاذبية تقبل مضاعفات العدد 3 فقط! اجمعها وهي تسقط.",
                    ["number_sense"])

    s09 = quiz_stage(9, [
        concept_q("What do scientists do first?",
                  "ماذا يفعل العلماء أولاً؟",
                  ["Observe carefully", "Guess without looking",
                   "Hide the results", "Stop asking questions"],
                  0, "scientific_method",
                  "Scientists start by looking closely at the world around them.",
                  "يبدأ العلماء بالنظر عن قرب إلى العالم من حولهم.",
                  "Scientists observe first — they watch carefully, then ask a question.",
                  "يراقب العلماء أولاً — يشاهدون بعناية، ثم يطرحون سؤالاً."),
        concept_q("Which tool helps you see tiny things up close?",
                  "أي أداة تساعدك على رؤية الأشياء الصغيرة عن قرب؟",
                  ["Spoon", "Hammer", "Magnifying glass", "Umbrella"],
                  2, "scientific_method",
                  "It makes small things look big.",
                  "إنها تجعل الأشياء الصغيرة تبدو كبيرة.",
                  "A magnifying glass makes tiny things look bigger so you can observe them.",
                  "العدسة المكبّرة تجعل الأشياء الصغيرة تبدو أكبر لتستطيع مراقبتها."),
        concept_q("Which sense tells you a lemon is sour?",
                  "أي حاسة تخبرك أن الليمون حامض؟",
                  ["Smell", "Taste", "Touch", "Hearing"],
                  1, "five_senses",
                  "Sour is a flavour you notice in your mouth.",
                  "الحامض نكهة تلاحظها في فمك.",
                  "Taste tells you a lemon is sour.",
                  "حاسة التذوق تخبرك أن الليمون حامض."),
        concept_q("Which one of these is living?",
                  "أي مما يلي كائن حي؟",
                  ["A stone", "A chair", "A plant", "A toy car"],
                  2, "living_things",
                  "Living things grow and need food and water.",
                  "الكائنات الحية تنمو وتحتاج إلى غذاء وماء.",
                  "A plant is living — it grows and needs sunlight and water.",
                  "النبات كائن حي — ينمو ويحتاج إلى ضوء الشمس والماء."),
        concept_q("About how much of Earth's surface is covered by water?",
                  "نحو كم من سطح الأرض مغطى بالماء؟",
                  ["1/2", "3/4", "1/5", "1/4"],
                  1, "fraction_recognition",
                  "Remember the Discovery Lab pies — most of Earth is water.",
                  "تذكّر فطائر مختبر الاكتشاف — معظم الأرض ماء.",
                  "About 3/4 of Earth's surface is covered by water.",
                  "نحو 3/4 من سطح الأرض مغطى بالماء."),
        concept_q("Why does ice melt in the Sun?",
                  "لماذا يذوب الثلج في الشمس؟",
                  ["The Sun pushes it", "The Sun's heat warms it",
                   "The ice gets tired", "The wind paints it"],
                  1, "scientific_reasoning",
                  "What does the Sun give off that warms things?",
                  "ماذا تعطي الشمس مما يدفئ الأشياء؟",
                  "The Sun's heat warms the ice, so it melts into water.",
                  "حرارة الشمس تدفئ الثلج، فيذوب ويتحول إلى ماء."),
    ], ["scientific_method", "five_senses", "living_things",
        "fraction_recognition", "scientific_reasoning"])

    s10 = quiz_stage(10, [
        concept_q("What is a prediction?",
                  "ما التنبؤ؟",
                  ["A fact you already know", "A guess you can test",
                   "A story about magic", "A question with no answer"],
                  1, "scientific_method",
                  "A prediction is a smart guess about what will happen.",
                  "التنبؤ تخمين ذكي لما سيحدث.",
                  "A prediction is a guess you can test with an experiment.",
                  "التنبؤ تخمين يمكنك اختباره بتجربة."),
        concept_q("Why do plants need sunlight?",
                  "لماذا تحتاج النباتات إلى ضوء الشمس؟",
                  ["To sleep", "To make their food", "To hide from rain",
                   "To grow roots only"],
                  1, "scientific_reasoning",
                  "Plants use sunlight to make something they need to live.",
                  "تستخدم النباتات ضوء الشمس لصنع شيء تحتاجه لتعيش.",
                  "Plants use sunlight to make their food — that is how they grow.",
                  "تستخدم النباتات ضوء الشمس لصنع غذائها — وهكذا تنمو."),
        concept_q("The Sun looks like it moves across the sky. Why?",
                  "تبدو الشمس كأنها تتحرك عبر السماء. لماذا؟",
                  ["The Sun runs around Earth", "The clouds push the Sun",
                   "The sky moves", "Earth turns"],
                  3, "scientific_reasoning",
                  "It is Earth that moves, not the Sun.",
                  "الأرض هي التي تتحرك، وليست الشمس.",
                  "Earth turns as it spins, so the Sun looks like it moves across the sky.",
                  "الأرض تدور حول نفسها، فتبدو الشمس كأنها تتحرك عبر السماء."),
        concept_q("About how much of the air we breathe is oxygen?",
                  "نحو كم من الهواء الذي نتنفسه أكسجين؟",
                  ["1/2", "1/3", "1/5", "3/4"],
                  2, "fraction_recognition",
                  "Remember the Discovery Lab pies — oxygen is about one part in five.",
                  "تذكّر فطائر مختبر الاكتشاف — الأكسجين نحو جزء واحد من خمسة.",
                  "About 1/5 of the air we breathe is oxygen.",
                  "نحو 1/5 من الهواء الذي نتنفسه أكسجين."),
        concept_q("Which one of these can grow?",
                  "أي مما يلي يمكن أن ينمو؟",
                  ["A stone", "A plant", "A chair", "A toy car"],
                  1, "living_things",
                  "Growing is something only living things do.",
                  "النمو شيء لا تفعله إلا الكائنات الحية.",
                  "A plant can grow — growing is a sign of life.",
                  "النبات يمكن أن ينمو — النمو علامة على الحياة."),
        concept_q("After you test your prediction, what should you do?",
                  "بعد أن تختبر تنبؤك، ماذا يجب أن تفعل؟",
                  ["Hide the results", "Explain what happened",
                   "Forget the test", "Stop asking questions"],
                  1, "scientific_method",
                  "A scientist shares what the test showed.",
                  "العالِم يشارك ما أظهره الاختبار.",
                  "Explain what happened — that is how science moves forward.",
                  "فسّر ما حدث — وهكذا يتقدم العلم."),
    ], ["scientific_method", "scientific_reasoning", "fraction_recognition",
        "living_things"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ emitter
def _fmt_l10n_entry(key, val):
    return '%s: {"ar": %s, "en": %s}' % (
        json.dumps(key, ensure_ascii=False),
        json.dumps(val["ar"], ensure_ascii=False),
        json.dumps(val["en"], ensure_ascii=False))


def main():
    L("REGION.SCIENCE.R1.NAME", "Discovery Lab", "مختبر الاكتشاف")
    L("REGION.SCIENCE.R1.DESC",
      "Meet science in the Discovery Lab — observe, predict and test — 10 stages",
      "تعرّف على العلوم في مختبر الاكتشاف — لاحظ وتنبأ واختبر — 10 مراحل")
    stages = build_stages()
    assert len(stages) == 10, "expected 10 stages, got %d" % len(stages)
    for i, st in enumerate(stages, start=1):
        assert st["sequence_number"] == i, "sequence break at %d" % i
        assert st["stage_id"] == "science_r1_s%02d" % i, "stage id break at %d" % i
    doc = {"content_version": 1, "kingdom_id": KINGDOM,
           "name_key": "REGION.SCIENCE.R1.NAME", "region_id": REGION_ID,
           "stages": stages}
    out = os.path.join(ROOT, "data", "kingdoms", "science", "region01.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    print("wrote %s (%d stages)" % (out, len(stages)))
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
    ids = [st["stage_id"] for st in stages]
    assert len(set(ids)) == len(ids) == 10, "stage id problem"
    for st in stages:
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
    print("OK: 10 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

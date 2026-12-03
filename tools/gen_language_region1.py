#!/usr/bin/env python3
"""Generate KNOWVERSE Language Kingdom Region 1: Letter Garden (data + locales).

Authoritative content source for Language R1. Run from the project root:
    python3 tools/gen_language_region1.py
Writes data/kingdoms/language/region01.json and merges the new locale keys
into data/l10n.json (existing keys untouched; aborts on a collision with
different text).

GDD GAP (documented): the GDD/TDD v1.0 defines the Language Kingdom
learning outcomes (literacy, Arabic, English, reading comprehension,
spelling, vocabulary, grammar, sentence construction), signature
environments (a living library, letter gardens, punctuation bridges, a
tower of stories), the activity set (Word Hunter, Letter Builder, Sentence
Master, Missing Word, Word Race, Spell Challenge, Reading Detective,
Translation Quest, Grammar Puzzle, Final Word Battle) and the story
(Restore missing words and help the Library Guardian rebuild a story),
but it does NOT define Language Region 1 in detail. The theme choice
below is therefore local to this region, not a fix for the gap: Region 1
is the "Letter Garden" — the letter garden where a young reader learns
that letters make words, words have meanings in both languages, words
have first letters and rhymes, vowels hide inside words, and sentences
need capitals, spaces and full stops. The story thread is the Library
Guardian's missing words, ending in the Library Guardian challenge.

DESIGN CONSTRAINT (options are data, not locale keys): quiz options and
puzzle pieces are literal data strings — the SAME text shows in Arabic
mode and in English mode. The stages are designed so this is a feature,
not a bug: the options ARE the learning content. Questions whose options
are English words ask (in the child's own language, via locale keys) for
a meaning, a first letter, a rhyme, or a correct spelling — so an
Arabic-mode child learns English words and an English-mode child
practises English spelling and vocabulary. Questions whose options are
Arabic words ask for the English meaning of an Arabic word — so an
English-mode child learns Arabic words and an Arabic-mode child checks
what they know. The question text, hint and explanation are locale keys
(AR+EN) and always make the task clear in both languages. Puzzle pieces
are fractions (the puzzle template only shows fraction pies): the stages
count vowels and consonants inside words, exactly as Science counted
fractions in nature. Number Run items are numbers (the template only
knows even / multiple_of_3 / multiple_of_5): the stages tie the rule to
a word's letter count — "fish" has 4 letters, and 4 is even; "story"
has 5 letters, so multiples of 5.

Every word, spelling, meaning and grammar point is checked for ages
7-9. Vowel counts: cat = 1 vowel of 3 letters (1/3), bee = 2 of 3
(2/3), fish = 1 of 4 (1/4), moon = 2 of 4 (2/4); fish has 3 consonants
of 4 letters (3/4). Rhymes: cat/hat, sun/fun. Meanings: qittah/cat,
shams/sun, qamar/moon. Alphabet order: B->C, D->E. Spelling: cat is
c-a-t, not k-a-t.

Modeled on tools/gen_science_region1.py: the same L() helper (duplicate /
empty asserts), the same stage builders, the same merge logic, the same
validation. Puzzle pies use only the pies that exist: 1/2, 1/3, 1/4,
1/5, 1/6, 2/3, 2/4, 2/6, 3/4, 3/6, 4/4, 4/6, 5/6 (pie_4_4.png exists
since the Science-complete batch fixed it).

WORKSTREAM B (pilot): Region 1's stages are MIXED stages (template_id
"mixed", 2-3 sections — see tools/gen_mixed_sections.py). build_stages()
still produces the old single-template stages as the content source;
main() converts them with gen_mixed_sections.convert_region().
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_mixed_sections as mixed

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "language"
REGION_ID = "letter_garden"
AGE = "7_9"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


def K(seq, suffix):
    """Locale key prefix for stage `seq`: STAGE.LANGUAGE.R1.Sxx.<suffix>."""
    return "STAGE.LANGUAGE.R1.S%02d.%s" % (seq, suffix)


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


# Stage objective / instruction texts (§6.2 purposes), Language R1.
_PURPOSE = {
    1: ("Meet words in the Letter Garden",
        "Letters join together to make words, and words make stories. Tap the correct answer."),
    2: ("Spot vowels hiding in words",
        "Vowels are the letters a, e, i, o, u. 'cat' has 3 letters and 1 vowel, so it is 1/3. "
        "'moon' has 4 letters and 2 vowels, so it is 2/4. Count the vowels, "
        "then match each fraction to the pie that shows it."),
    3: ("Practise letters and sounds",
        "Use what you know about letters — take your time and choose the answer that fits."),
    4: ("Count letters, catch even numbers",
        "The word 'fish' has 4 letters — and 4 is an even number! Play Number Run and catch only the even numbers."),
    5: ("Check what you learned",
        "A mix of everything so far: letters, words and meanings."),
    6: ("Explain why",
        "Think and explain: why is this answer right?"),
    7: ("Solve the letter puzzle",
        "Vowels are a, e, i, o, u. Consonants are all the other letters. 'fish' has 4 letters: "
        "1 vowel (i) and 3 consonants (f, s, h). 'moon' has 4 letters: 2 vowels (o, o). "
        "Match the fractions, then answer the question."),
    8: ("A fast word-count challenge",
        "The word 'story' has 5 letters! Number Run again — faster now. Catch only the multiples of 5!"),
    9: ("Review the Letter Garden",
        "A mixed review of the whole region. You know this!"),
    10: ("Face the Library Guardian",
        "The Library Guardian is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على الكلمات في حديقة الحروف",
        "الحروف تنضم معاً لتكوّن كلمات، والكلمات تكوّن قصصاً. اضغط على الإجابة الصحيحة."),
    2: ("لاحظ حروف العلّة المختبئة في الكلمات",
        "حروف العلّة هي a و e و i و o و u. كلمة «cat» فيها 3 حروف وحرف علّة واحد، فهي 1/3. "
        "وكلمة «moon» فيها 4 حروف وحرفا علّة، فهي 2/4. عُدّ حروف العلّة، "
        "ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على الحروف والأصوات",
        "استخدم ما تعرفه عن الحروف — خذ وقتك واختر الإجابة المناسبة."),
    4: ("عُدّ الحروف واجمع الأعداد الزوجية",
        "كلمة «fish» فيها 4 حروف — والعدد 4 عدد زوجي! العب «جري الأعداد» واجمع الأعداد الزوجية فقط."),
    5: ("تحقّق مما تعلّمته",
        "مزيج من كل ما سبق: الحروف والكلمات والمعاني."),
    6: ("فسّر لماذا",
        "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ لغز الحروف",
        "حروف العلّة هي a و e و i و o و u، وحروف السكون هي باقي الحروف. كلمة «fish» فيها 4 حروف: "
        "حرف علّة واحد (i) و3 حروف ساكنة (f و s و h). وكلمة «moon» فيها 4 حروف: حرفا علّة (o و o). "
        "طابق الكسور، ثم أجب عن السؤال."),
    8: ("تحدٍّ سريع في عدّ الحروف",
        "كلمة «story» فيها 5 حروف! «جري الأعداد» مرة أخرى — أسرع الآن. اجمع مضاعفات العدد 5 فقط!"),
    9: ("مراجعة حديقة الحروف",
        "مراجعة مختلطة للمنطقة كلها. أنت تعرف هذا!"),
    10: ("واجه حارس المكتبة",
        "حارس المكتبة بانتظارك! أجب جيداً لتفوز بالمنطقة."),
}

_DIFFICULTY = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 2, 8: 3, 9: 2, 10: 3}


def _completion(n_questions):
    # Mirrors Science Region 1: 4Q -> 3, 5Q -> 4, 6Q -> 4.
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
        L(K(10, "GUARDIAN"), "Library Guardian", "حارس المكتبة")
        L(K(10, "GUARDIAN_DEFEATED"),
          "You defeated the Library Guardian! The missing words are back in the story!",
          "هزمت حارس المكتبة! الكلمات المفقودة عادت إلى القصة!")
    return {"stage_id": "language_r1_s%02d" % seq, "kingdom_id": KINGDOM,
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
        assert 0 <= filled <= total and total >= 1, "bad pie target %s" % (piece,)
        assert (filled, total) in [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                                   (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                                   (4, 4), (4, 6), (5, 6)], "no such pie: %d/%d" % (filled, total)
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
    return {"stage_id": "language_r1_s%02d" % seq, "kingdom_id": KINGDOM,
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
    return {"stage_id": "language_r1_s%02d" % seq, "kingdom_id": KINGDOM,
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
        concept_q("What do letters make when they join together?",
                  "ماذا تكوّن الحروف عندما تنضم معاً؟",
                  ["Words", "Numbers", "Pies", "Rocks"],
                  0, "word_meaning",
                  "Think of 'cat' — c + a + t makes a word.",
                  "فكّر في كلمة «cat» — الحروف c و a و t تكوّن كلمة.",
                  "Letters join together to make words — and words make sentences and stories.",
                  "الحروف تنضم معاً لتكوّن كلمات — والكلمات تكوّن جملاً وقصصاً."),
        concept_q("Which one of these is a word?",
                  "أي مما يلي كلمة؟",
                  ["cat", "cta", "atc", "tca"],
                  0, "word_recognition",
                  "A word is letters in the right order — it means something.",
                  "الكلمة حروف بالترتيب الصحيح — ولها معنى.",
                  "'cat' is a word — it means a small animal that says 'meow'. The others are just mixed-up letters.",
                  "«cat» كلمة — تعني حيواناً صغيراً يقول «مواء». أما البقية فحروف مختلطة فقط."),
        concept_q("What does the Arabic word «قطة» mean in English?",
                  "ما معنى الكلمة العربية «قطة» بالإنجليزية؟",
                  ["cat", "dog", "bird", "fish"],
                  0, "word_meaning",
                  "It is the animal that says 'meow'.",
                  "إنه الحيوان الذي يقول «مواء».",
                  "«قطة» means 'cat' in English.",
                  "«قطة» تعني 'cat' بالإنجليزية."),
        concept_q("What does the Arabic word «شمس» mean in English?",
                  "ما معنى الكلمة العربية «شمس» بالإنجليزية؟",
                  ["sun", "moon", "star", "sky"],
                  0, "word_meaning",
                  "It shines in the sky during the day.",
                  "إنها تشرق في السماء أثناء النهار.",
                  "«شمس» means 'sun' in English.",
                  "«شمس» تعني 'sun' بالإنجليزية."),
    ], ["word_meaning", "word_recognition"])

    # Vowels in words: cat 1/3, bee 2/3, fish 1/4, moon 2/4.
    s02 = puzzle_stage(2, [("1/3", 1, 3), ("2/3", 2, 3),
                           ("1/4", 1, 4), ("2/4", 2, 4)],
                       ["vowel_counting", "fraction_recognition"])

    s03 = quiz_stage(3, [
        concept_q("Which letter comes after B?",
                  "أي حرف يأتي بعد الحرف B؟",
                  ["C", "A", "D", "Z"],
                  0, "letter_order",
                  "Sing the alphabet song: A, B, ... what comes next?",
                  "غنِّ أغنية الحروف: A و B... ما الذي يأتي بعد ذلك؟",
                  "The alphabet goes A, B, C — C comes after B.",
                  "الحروف الأبجدية تسير A ثم B ثم C — فالحرف C يأتي بعد B."),
        concept_q("Which word starts with the letter S?",
                  "أي كلمة تبدأ بالحرف S؟",
                  ["sun", "moon", "cat", "dog"],
                  0, "word_sounds",
                  "Say each word slowly and listen to its first sound.",
                  "انطق كل كلمة ببطء واستمع إلى صوتها الأول.",
                  "'sun' starts with S — s-s-sun!",
                  "كلمة «sun» تبدأ بالحرف S."),
        concept_q("Which word rhymes with 'cat'?",
                  "أي كلمة لها نفس القافية مع كلمة «cat»؟",
                  ["hat", "dog", "sun", "red"],
                  0, "word_sounds",
                  "Rhyming words end with the same sound — 'cat' ends with 'at'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «cat» تنتهي بصوت «at».",
                  "'hat' rhymes with 'cat' — both end with 'at'.",
                  "كلمة «hat» لها نفس قافية «cat» — كلتاهما تنتهي بـ «at»."),
        concept_q("Which letter does the word 'apple' start with?",
                  "بأي حرف تبدأ كلمة «apple»؟",
                  ["A", "B", "C", "D"],
                  0, "letter_order",
                  "Look at the first letter of 'apple'.",
                  "انظر إلى الحرف الأول من كلمة «apple».",
                  "'apple' starts with A — A for apple!",
                  "كلمة «apple» تبدأ بالحرف A."),
    ], ["letter_order", "word_sounds"])

    s04 = run_stage(4, "even", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6], 5, 260.0,
                    "Catch the even numbers! The word 'fish' has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة «fish» فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(5, [
        concept_q("Which letter comes after D?",
                  "أي حرف يأتي بعد الحرف D؟",
                  ["E", "C", "F", "A"],
                  0, "letter_order",
                  "Sing the alphabet: A, B, C, D, ... what comes next?",
                  "غنِّ الحروف: A و B و C و D... ما الذي يأتي بعد ذلك؟",
                  "The alphabet goes A, B, C, D, E — E comes after D.",
                  "الحروف تسير A ثم B ثم C ثم D ثم E — فالحرف E يأتي بعد D."),
        concept_q("What does the Arabic word «قمر» mean in English?",
                  "ما معنى الكلمة العربية «قمر» بالإنجليزية؟",
                  ["moon", "sun", "star", "sky"],
                  0, "word_meaning",
                  "It shines in the sky at night.",
                  "إنه يضيء في السماء ليلاً.",
                  "«قمر» means 'moon' in English.",
                  "«قمر» تعني 'moon' بالإنجليزية."),
        concept_q("Which word rhymes with 'sun'?",
                  "أي كلمة لها نفس القافية مع كلمة «sun»؟",
                  ["fun", "cat", "dog", "red"],
                  0, "word_sounds",
                  "Rhyming words end with the same sound — 'sun' ends with 'un'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «sun» تنتهي بصوت «un».",
                  "'fun' rhymes with 'sun' — both end with 'un'.",
                  "كلمة «fun» لها نفس قافية «sun» — كلتاهما تنتهي بـ «un»."),
        concept_q("Which one of these is a word?",
                  "أي مما يلي كلمة؟",
                  ["dog", "gdo", "odg", "dgo"],
                  0, "word_recognition",
                  "A word is letters in the right order — it means something.",
                  "الكلمة حروف بالترتيب الصحيح — ولها معنى.",
                  "'dog' is a word — it means a friendly animal that barks.",
                  "«dog» كلمة — تعني حيواناً أليفاً ينبح."),
        concept_q("Which word starts with the letter M?",
                  "أي كلمة تبدأ بالحرف M؟",
                  ["moon", "sun", "cat", "fish"],
                  0, "word_sounds",
                  "Say each word slowly and listen to its first sound.",
                  "انطق كل كلمة ببطء واستمع إلى صوتها الأول.",
                  "'moon' starts with M — m-m-moon!",
                  "كلمة «moon» تبدأ بالحرف M."),
    ], ["letter_order", "word_meaning", "word_sounds", "word_recognition"])

    s06 = quiz_stage(6, [
        concept_q("Why do we put a capital letter at the start of a sentence?",
                  "لماذا نضع حرفاً كبيراً في بداية الجملة؟",
                  ["To make the sentence pretty only", "To show the sentence is starting",
                   "To make the words longer", "To hide the sentence"],
                  1, "grammar_reasoning",
                  "A capital letter is a sign that tells the reader something is beginning.",
                  "الحرف الكبير علامة تخبر القارئ أن شيئاً ما يبدأ.",
                  "A capital letter shows the reader that a new sentence is starting.",
                  "الحرف الكبير يُظهر للقارئ أن جملة جديدة تبدأ."),
        concept_q("Why is 'kat' not the right way to write 'cat'?",
                  "لماذا كتابة «kat» ليست الطريقة الصحيحة لكتابة «cat»؟",
                  ["It is too short", "It is spelled with the wrong letter",
                   "It has no vowels", "It is too long"],
                  1, "spelling_reasoning",
                  "Every word has one correct spelling — check the first letter.",
                  "كل كلمة لها تهجئة صحيحة واحدة — تحقّق من الحرف الأول.",
                  "'cat' is spelled c-a-t. 'kat' uses the wrong first letter.",
                  "كلمة «cat» تُهجّى c-a-t، وكلمة «kat» تستخدم حرفاً أولاً خاطئاً."),
        concept_q("Why do we put spaces between words?",
                  "لماذا نضع مسافات بين الكلمات؟",
                  ["To make words shorter",
                   "So we can see where one word ends and the next begins",
                   "To use more paper", "To make the page colourful"],
                  1, "grammar_reasoning",
                  "Without spaces, words would run together and be hard to read.",
                  "بدون مسافات تتلاصق الكلمات ويصعب قراءتها.",
                  "Spaces show where one word ends and the next begins, so we can read easily.",
                  "المسافات تُظهر أين تنتهي كلمة وتبدأ أخرى، حتى نقرأ بسهولة."),
        concept_q("Why do we put a full stop at the end of a sentence?",
                  "لماذا نضع نقطة في نهاية الجملة؟",
                  ["To show the sentence is finished", "To make the sentence longer",
                   "To hide the words", "To start a new word"],
                  0, "grammar_reasoning",
                  "A full stop is a sign that tells the reader the sentence is done.",
                  "النقطة علامة تخبر القارئ أن الجملة انتهت.",
                  "A full stop shows the reader that the sentence is finished.",
                  "النقطة تُظهر للقارئ أن الجملة انتهت."),
    ], ["grammar_reasoning", "spelling_reasoning"])

    # Quarters: 1/4 = vowels in fish, 2/4 = vowels in moon, 3/4 = consonants in fish.
    s07 = puzzle_stage(7, [("1/4", 1, 4), ("2/4", 2, 4), ("3/4", 3, 4)],
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many quarters of the letters in 'fish' are consonants?",
                                 "كم ربعاً من حروف كلمة «fish» حروف ساكنة؟",
                                 ["2", "3", "4", "1"], 1))

    s08 = run_stage(8, "multiple_of_5", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    6, 300.0,
                    "Catch the multiples of 5! The word 'story' has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة «story» فيها 5 حروف.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(9, [
        concept_q("What do letters make when they join together?",
                  "ماذا تكوّن الحروف عندما تنضم معاً؟",
                  ["Words", "Numbers", "Pies", "Rocks"],
                  0, "word_meaning",
                  "Think of 'cat' — c + a + t makes a word.",
                  "فكّر في كلمة «cat» — الحروف c و a و t تكوّن كلمة.",
                  "Letters join together to make words — and words make sentences and stories.",
                  "الحروف تنضم معاً لتكوّن كلمات — والكلمات تكوّن جملاً وقصصاً."),
        concept_q("Which letter comes after B?",
                  "أي حرف يأتي بعد الحرف B؟",
                  ["A", "C", "D", "Z"],
                  1, "letter_order",
                  "Sing the alphabet song: A, B, ... what comes next?",
                  "غنِّ أغنية الحروف: A و B... ما الذي يأتي بعد ذلك؟",
                  "The alphabet goes A, B, C — C comes after B.",
                  "الحروف الأبجدية تسير A ثم B ثم C — فالحرف C يأتي بعد B."),
        concept_q("Which word rhymes with 'cat'?",
                  "أي كلمة لها نفس القافية مع كلمة «cat»؟",
                  ["dog", "hat", "sun", "red"],
                  1, "word_sounds",
                  "Rhyming words end with the same sound — 'cat' ends with 'at'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «cat» تنتهي بصوت «at».",
                  "'hat' rhymes with 'cat' — both end with 'at'.",
                  "كلمة «hat» لها نفس قافية «cat» — كلتاهما تنتهي بـ «at»."),
        concept_q("What does the Arabic word «شمس» mean in English?",
                  "ما معنى الكلمة العربية «شمس» بالإنجليزية؟",
                  ["moon", "sun", "star", "sky"],
                  1, "word_meaning",
                  "It shines in the sky during the day.",
                  "إنها تشرق في السماء أثناء النهار.",
                  "«شمس» means 'sun' in English.",
                  "«شمس» تعني 'sun' بالإنجليزية."),
        concept_q("Why do we put spaces between words?",
                  "لماذا نضع مسافات بين الكلمات؟",
                  ["To make words shorter",
                   "So we can see where one word ends and the next begins",
                   "To use more paper", "To make the page colourful"],
                  1, "grammar_reasoning",
                  "Without spaces, words would run together and be hard to read.",
                  "بدون مسافات تتلاصق الكلمات ويصعب قراءتها.",
                  "Spaces show where one word ends and the next begins, so we can read easily.",
                  "المسافات تُظهر أين تنتهي كلمة وتبدأ أخرى، حتى نقرأ بسهولة."),
        concept_q("Which word starts with the letter S?",
                  "أي كلمة تبدأ بالحرف S؟",
                  ["moon", "sun", "cat", "dog"],
                  1, "word_sounds",
                  "Say each word slowly and listen to its first sound.",
                  "انطق كل كلمة ببطء واستمع إلى صوتها الأول.",
                  "'sun' starts with S — s-s-sun!",
                  "كلمة «sun» تبدأ بالحرف S."),
    ], ["word_meaning", "letter_order", "word_sounds", "grammar_reasoning"])

    s10 = quiz_stage(10, [
        concept_q("What does the Arabic word «قطة» mean in English?",
                  "ما معنى الكلمة العربية «قطة» بالإنجليزية؟",
                  ["dog", "cat", "bird", "fish"],
                  1, "word_meaning",
                  "It is the animal that says 'meow'.",
                  "إنه الحيوان الذي يقول «مواء».",
                  "«قطة» means 'cat' in English.",
                  "«قطة» تعني 'cat' بالإنجليزية."),
        concept_q("Which letter comes after D?",
                  "أي حرف يأتي بعد الحرف D؟",
                  ["C", "F", "E", "A"],
                  2, "letter_order",
                  "Sing the alphabet: A, B, C, D, ... what comes next?",
                  "غنِّ الحروف: A و B و C و D... ما الذي يأتي بعد ذلك؟",
                  "The alphabet goes A, B, C, D, E — E comes after D.",
                  "الحروف تسير A ثم B ثم C ثم D ثم E — فالحرف E يأتي بعد D."),
        concept_q("Which word rhymes with 'sun'?",
                  "أي كلمة لها نفس القافية مع كلمة «sun»؟",
                  ["cat", "dog", "fun", "red"],
                  2, "word_sounds",
                  "Rhyming words end with the same sound — 'sun' ends with 'un'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «sun» تنتهي بصوت «un».",
                  "'fun' rhymes with 'sun' — both end with 'un'.",
                  "كلمة «fun» لها نفس قافية «sun» — كلتاهما تنتهي بـ «un»."),
        concept_q("Why is 'kat' not the right way to write 'cat'?",
                  "لماذا كتابة «kat» ليست الطريقة الصحيحة لكتابة «cat»؟",
                  ["It is too short", "It is spelled with the wrong letter",
                   "It has no vowels", "It is too long"],
                  1, "spelling_reasoning",
                  "Every word has one correct spelling — check the first letter.",
                  "كل كلمة لها تهجئة صحيحة واحدة — تحقّق من الحرف الأول.",
                  "'cat' is spelled c-a-t. 'kat' uses the wrong first letter.",
                  "كلمة «cat» تُهجّى c-a-t، وكلمة «kat» تستخدم حرفاً أولاً خاطئاً."),
        concept_q("The word 'moon' has 4 letters. How many are vowels?",
                  "كلمة «moon» فيها 4 حروف. كم حرفاً منها حروف علّة؟",
                  ["1", "3", "2", "4"],
                  2, "vowel_counting",
                  "Vowels are a, e, i, o, u — count them in m-o-o-n.",
                  "حروف العلّة هي a و e و i و o و u — عُدّها في كلمة m-o-o-n.",
                  "'moon' has 2 vowels: o and o.",
                  "كلمة «moon» فيها حرفا علّة: o و o."),
        concept_q("Which one of these is a word?",
                  "أي مما يلي كلمة؟",
                  ["cta", "tca", "cat", "atc"],
                  2, "word_recognition",
                  "A word is letters in the right order — it means something.",
                  "الكلمة حروف بالترتيب الصحيح — ولها معنى.",
                  "'cat' is a word — it means a small animal that says 'meow'. The others are just mixed-up letters.",
                  "«cat» كلمة — تعني حيواناً صغيراً يقول «مواء». أما البقية فحروف مختلطة فقط."),
    ], ["word_meaning", "letter_order", "word_sounds", "spelling_reasoning",
        "vowel_counting", "word_recognition"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ emitter
def _fmt_l10n_entry(key, val):
    return '%s: {"ar": %s, "en": %s}' % (
        json.dumps(key, ensure_ascii=False),
        json.dumps(val["ar"], ensure_ascii=False),
        json.dumps(val["en"], ensure_ascii=False))


def main():
    L("REGION.LANGUAGE.R1.NAME", "Letter Garden", "حديقة الحروف")
    L("REGION.LANGUAGE.R1.DESC",
      "Learn letters and first words in the Letter Garden — 10 stages",
      "تعلّم الحروف والكلمات الأولى في حديقة الحروف — 10 مراحل")
    existing_l10n = json.load(open(os.path.join(ROOT, "data", "l10n.json"),
                                   encoding="utf-8"))
    for key, (en, ar) in mixed.UI_KEYS.items():
        L(key, en, ar)
    old_stages = build_stages()
    assert len(old_stages) == 10, "expected 10 stages, got %d" % len(old_stages)
    # Workstream B: Region 1 stages are MIXED stages; the old builders
    # stay as the content source, gen_mixed_sections converts them.
    stages = mixed.convert_region(
        1, old_stages, L, existing_l10n, REGION_ID, AGE,
        lambda seq: _DIFFICULTY[seq])
    assert len(stages) == 10, "expected 10 stages, got %d" % len(stages)
    for i, st in enumerate(stages, start=1):
        assert st["sequence_number"] == i, "sequence break at %d" % i
        assert st["stage_id"] == "language_r1_s%02d" % i, "stage id break at %d" % i
        assert st["template_id"] == "mixed"
    doc = {"content_version": 1, "kingdom_id": KINGDOM,
           "name_key": "REGION.LANGUAGE.R1.NAME", "region_id": REGION_ID,
           "stages": stages}
    out = os.path.join(ROOT, "data", "kingdoms", "language", "region01.json")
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
        assert st["template_id"] == "mixed"
        assert 2 <= len(st["content"]["sections"]) <= 3, "bad section count"
        assert st["types"] == [s["type"] for s in st["content"]["sections"]]
        for sec in st["content"]["sections"]:
            assert sec["prompt_key"] in existing, "missing key %s" % sec["prompt_key"]
            for q in sec.get("questions", []):
                for kk in ("text_key", "hint_key", "explanation_key"):
                    assert q[kk] in existing, "missing key %s" % q[kk]
                assert q["options"][q["correct_index"]] is not None
            for it in sec.get("items", []):
                if not isinstance(it, dict):
                    continue  # number_run items are plain ints
                assert it["text_key"] in existing, "missing key %s" % it["text_key"]
                if "options" in it:
                    assert it["options"][it["correct_index"]] is not None
            if "rule_key" in sec:
                assert sec["rule_key"] in existing
            fu = sec.get("followup", {})
            if fu:
                assert fu["text_key"] in existing
    print("OK: 10 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

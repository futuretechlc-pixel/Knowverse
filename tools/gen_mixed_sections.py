#!/usr/bin/env python3
"""Shared mixed-stage conversion for the Language Kingdom pilot (Workstream B).

Single source for the difficulty -> question-type / timer mapping, and for
deriving the new question types from the region's existing quiz questions.

DIFFICULTY -> TYPE POOL (the validator envelope; the planner below is
stricter about what it actually uses):
    D1: quiz, picture_choice, true_false, puzzle_drag_drop, number_run
    D2: D1 + fill_gap
    D3: D2 + match_pairs, order_sequence, timed_round
    D4: D3 (same pool; timed rounds get shorter)
    D5: D3 (same pool; timed rounds get shortest)
Puzzle / Number Run are anchor sections: every region already plays them
at stages 2/7 (puzzle) and 4/8 (run) at every difficulty, so they are in
every pool. timed_round enters the pool at D3 so the Region 1 guardian
(difficulty 3) can be a TIMED MIX; the planner only uses timed_round
outside guardians at D4+. Timer per timed question:
    D1 20s, D2 15s, D3 12s, D4 10s, D5 8s.

STAGE PLAN (per sequence number; filtered by what the region can fill):
    s01: D1 [picture_choice, true_false] | D2 [picture_choice, fill_gap]
         | D3+ [quiz, true_false]
    s02: [puzzle_drag_drop, fill_gap] (D2+) | [puzzle_drag_drop, true_false] (D1)
    s03: [quiz, fill_gap] (D2+) | [quiz, true_false] (D1)
    s04: [number_run, timed_round] (D4+) | [number_run, quiz]
    s05: [quiz, match_pairs] (D3+ and pairs exist) | [quiz, true_false]
    s06: [quiz, order_sequence] (D3+ and order items exist)
         | [quiz, fill_gap] (D2+) | [quiz, true_false] (D1)
    s07: [puzzle_drag_drop, match_pairs] (D3+ and pairs exist)
         | [puzzle_drag_drop, fill_gap] (D2+) | [puzzle_drag_drop, true_false] (D1)
    s08: [number_run, timed_round] (D4+)
         | [number_run, order_sequence] (D3+ and order items exist)
         | [number_run, quiz]
    s09: 3 sections [quiz, match_pairs, fill_gap] (D3+ and pairs exist)
         | [quiz, true_false, fill_gap] (D2+)
         | [quiz, true_false, picture_choice] (D1)
    s10: TIMED MIX, always [timed_round, quiz, puzzle_drag_drop|number_run]
         (third section: puzzle for even regions, run for odd regions)

DERIVATION: true/false, fill-gap and match-pairs items are derived from
the region's existing quiz questions by pattern-matching the question
text (English and Arabic must both match; a question that matches no
pattern stays quiz-only). The source question's hint/explanation/skill
are reused. Order-sequence items are authored here (R1 alphabet order,
R4 sentences, R7 spell-the-word, R10 review) plus the two R4 questions
that already ask to put words in order. Picture-choice items use only
existing repo pictures (pets + treasures, verified real, no words).

Used by tools/gen_language_region1.py (R1) and tools/gen_language_regions.py
(R2..R10). Both scripts pass their own L() registrar; this module never
writes files itself.
"""
import re

# ---------------------------------------------------------------- mapping
DIFFICULTY_TYPE_POOLS = {
    1: ["quiz", "picture_choice", "true_false", "puzzle_drag_drop", "number_run"],
    2: ["quiz", "picture_choice", "true_false", "fill_gap", "puzzle_drag_drop", "number_run"],
    3: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence",
        "timed_round", "puzzle_drag_drop", "number_run"],
    4: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence",
        "timed_round", "puzzle_drag_drop", "number_run"],
    5: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence",
        "timed_round", "puzzle_drag_drop", "number_run"],
}

TIMED_SECONDS_PER_QUESTION = {1: 20, 2: 15, 3: 12, 4: 10, 5: 8}

SECTION_PROMPTS = {
    "quiz": ("Answer each question.", "أجب عن كل سؤال."),
    "timed_round": ("Answer fast — the clock is ticking!", "أجب بسرعة — الساعة تدق!"),
    "true_false": ("True or false?", "صح أم خطأ؟"),
    "fill_gap": ("Fill the missing word.", "املأ الكلمة الناقصة."),
    "picture_choice": ("Tap the picture that matches.", "اضغط على الصورة المطابقة."),
    "match_pairs": ("Match each word with its partner.", "طابق كل كلمة مع شريكتها."),
    "order_sequence": ("Put them in the right order.", "رتّبها بالترتيب الصحيح."),
}

UI_KEYS = {
    "UI.TRUE": ("True", "صحيح"),
    "UI.FALSE": ("False", "خطأ"),
    "UI.TIME_UP": ("Time's up!", "انتهى الوقت!"),
    "UI.TIME_LEFT": ("Time left", "الوقت المتبقي"),
    "UI.SECTION": ("Section", "القسم"),
}

# ---------------------------------------------------------------- pictures
# Only pictures verified by eye in the repo: three pets and three
# treasures, all transparent PNGs with no readable words. (chest_open.png
# is excluded: magenta background, not a clean option tile. coin.png has a
# star embossed on it, so star_full.png is not used as an option next to
# it — the coin/star pair would confuse a child.)
PICTURE_SETS = {
    "animals": [
        ("cat", "res://art/characters/pet_cat.png"),
        ("fox", "res://art/characters/pet_fox.png"),
        ("owl", "res://art/characters/pet_owl.png"),
    ],
    "treasures": [
        ("coin", "res://art/items/coin.png"),
        ("gem", "res://art/items/gem.png"),
        ("heart", "res://art/items/heart_full.png"),
    ],
}

PICTURE_PROMPTS = {
    "cat": ("Which picture shows a cat?", "أي صورة تُظهر قطة؟"),
    "fox": ("Which picture shows a fox?", "أي صورة تُظهر ثعلباً؟"),
    "owl": ("Which picture shows an owl?", "أي صورة تُظهر بومة؟"),
    "coin": ("Which picture shows a coin?", "أي صورة تُظهر عملة معدنية؟"),
    "gem": ("Which picture shows a gem?", "أي صورة تُظهر جوهرة؟"),
    "heart": ("Which picture shows a heart?", "أي صورة تُظهر قلباً؟"),
}

PICTURE_CYCLE = ["cat", "fox", "owl", "coin", "gem", "heart"]

# ---------------------------------------------------------------- order items
# Tokens are stored in the CORRECT order; the activity shuffles them.
# R1: alphabet order. R4: short sentences (the "." is its own token).
# R7: spell the word from its definition. R10 reuses R4 + R7.
ORDER_ITEMS = {
    1: [
        {"tokens": ["A", "B", "C", "D"], "skill": "letter_order",
         "text_en": "Put the letters in alphabet order.",
         "text_ar": "رتّب الحروف بالترتيب الأبجدي."},
        {"tokens": ["M", "N", "O", "P"], "skill": "letter_order",
         "text_en": "Put the letters in alphabet order.",
         "text_ar": "رتّب الحروف بالترتيب الأبجدي."},
    ],
    4: [
        {"tokens": ["The", "cat", "sat", "on", "the", "mat", "."], "skill": "sentence_building",
         "text_en": "Put the words in the right order to make a sentence.",
         "text_ar": "رتّب الكلمات بالترتيب الصحيح لتكوين جملة."},
        {"tokens": ["The", "dog", "runs", "fast", "."], "skill": "sentence_building",
         "text_en": "Put the words in the right order to make a sentence.",
         "text_ar": "رتّب الكلمات بالترتيب الصحيح لتكوين جملة."},
        {"tokens": ["I", "see", "a", "red", "bird", "."], "skill": "sentence_building",
         "text_en": "Put the words in the right order to make a sentence.",
         "text_ar": "رتّب الكلمات بالترتيب الصحيح لتكوين جملة."},
        {"tokens": ["The", "sun", "is", "hot", "today", "."], "skill": "sentence_building",
         "text_en": "Put the words in the right order to make a sentence.",
         "text_ar": "رتّب الكلمات بالترتيب الصحيح لتكوين جملة."},
    ],
    7: [
        {"tokens": list("knight"), "skill": "spelling",
         "text_en": "Order the letters to spell the word: a soldier who rides a horse.",
         "text_ar": "رتّب الحروف لتهجئة الكلمة: جندي يركب حصاناً."},
        {"tokens": list("write"), "skill": "spelling",
         "text_en": "Order the letters to spell the word: to put words on paper.",
         "text_ar": "رتّب الحروف لتهجئة الكلمة: أن تكتب كلمات على الورق."},
        {"tokens": list("light"), "skill": "spelling",
         "text_en": "Order the letters to spell the word: what the sun gives us.",
         "text_ar": "رتّب الحروف لتهجئة الكلمة: ما تعطينا إياه الشمس."},
        {"tokens": list("lamb"), "skill": "spelling",
         "text_en": "Order the letters to spell the word: a baby sheep.",
         "text_ar": "رتّب الحروف لتهجئة الكلمة: خروف صغير."},
        {"tokens": list("thumb"), "skill": "spelling",
         "text_en": "Order the letters to spell the word: the short thick finger.",
         "text_ar": "رتّب الحروف لتهجئة الكلمة: الإصبع القصير السميك."},
        {"tokens": list("bright"), "skill": "spelling",
         "text_en": "Order the letters to spell the word: full of light.",
         "text_ar": "رتّب الحروف لتهجئة الكلمة: مليء بالضوء."},
    ],
}


def order_items_for_region(r):
    if r == 10:
        return ORDER_ITEMS[4] + ORDER_ITEMS[7]
    return list(ORDER_ITEMS.get(r, []))


# ------------------------------------------------------- question patterns
# Each pattern: en/ar regexes (same group layout in both languages),
# statement templates for true/false (tf_*) and fill-gap (fg_*), and how
# to build a match pair ("xy": left=X right=Y, "yx": left=Y right=X).
# {X} = the word/letter the question is about, {Y} = the correct option
# (or a distractor for a false statement), {F} = the word family.
PATTERNS = [
    dict(name="ar_meaning",
         en=r"^What does the Arabic word «(.+?)» mean in English\?$",
         ar=r"^ما معنى الكلمة العربية «(.+?)» بالإنجليزية؟$",
         groups={"X": 1},
         tf_en="The Arabic word «{X}» means '{Y}' in English.",
         tf_ar="الكلمة العربية «{X}» تعني «{Y}» بالإنجليزية.",
         fg_en="The Arabic word «{X}» means ___ in English.",
         fg_ar="الكلمة العربية «{X}» تعني ___ بالإنجليزية.",
         mp="xy"),
    dict(name="en_meaning_ar",
         en=r"^What does the word '(.+?)' mean in Arabic\?$",
         ar=r"^ما معنى كلمة «(.+?)» بالعربية؟$",
         groups={"X": 1},
         tf_en="The word '{X}' means «{Y}» in Arabic.",
         tf_ar="كلمة «{X}» تعني «{Y}» بالعربية.",
         fg_en="The word '{X}' means ___ in Arabic.",
         fg_ar="كلمة «{X}» تعني ___ بالعربية.",
         mp="xy"),
    dict(name="en_meaning_ar2",
         en=r"^What does '(.+?)' mean in Arabic\?$",
         ar=r"^ما معنى كلمة «(.+?)» بالعربية؟$",
         groups={"X": 1},
         tf_en="The word '{X}' means «{Y}» in Arabic.",
         tf_ar="كلمة «{X}» تعني «{Y}» بالعربية.",
         fg_en="The word '{X}' means ___ in Arabic.",
         fg_ar="كلمة «{X}» تعني ___ بالعربية.",
         mp="xy"),
    dict(name="means_bare",
         en=r"^What does '(.+?)' mean\?$",
         ar=r"^ماذا تعني كلمة «(.+?)»؟$",
         groups={"X": 1},
         tf_en="'{X}' means '{Y}'.",
         tf_ar="كلمة «{X}» تعني «{Y}».",
         fg_en="'{X}' means ___.",
         fg_ar="كلمة «{X}» تعني ___.",
         mp="xy"),
    dict(name="means_word",
         en=r"^Which word means '(.+?)'\?$",
         ar=r"^أي كلمة تعني «(.+?)»؟$",
         groups={"X": 1},
         same_groups=[],
         tf_en="The word '{Y}' means '{X}'.",
         tf_ar="كلمة «{Y}» تعني «{X}».",
         fg_en="The word ___ means '{X}'.",
         fg_ar="الكلمة التي تعني «{X}» هي ___.",
         mp="yx"),
    dict(name="opposite",
         en=r"^What is the opposite of '(.+?)'\?$",
         ar=r"^ما عكس كلمة «(.+?)»؟$",
         groups={"X": 1},
         tf_en="'{Y}' is the opposite of '{X}'.",
         tf_ar="كلمة «{Y}» هي عكس كلمة «{X}».",
         fg_en="The opposite of '{X}' is ___.",
         fg_ar="عكس كلمة «{X}» هو ___.",
         mp="xy"),
    dict(name="rhyme",
         en=r"^Which word rhymes with '(.+?)'\?$",
         ar=r"^أي كلمة لها نفس القافية مع كلمة «(.+?)»؟$",
         groups={"X": 1},
         tf_en="'{Y}' rhymes with '{X}'.",
         tf_ar="كلمة «{Y}» لها نفس قافية «{X}».",
         fg_en="'{X}' rhymes with ___.",
         fg_ar="الكلمة التي لها نفس قافية «{X}» هي ___.",
         mp="xy"),
    dict(name="family",
         en=r"^Which word is in the '(.+?)' family, like '(.+?)'\?$",
         ar=r"^أي كلمة من عائلة «(.+?)» مثل كلمة «(.+?)»؟$",
         groups={"F": 1, "X": 2},
         tf_en="'{Y}' is in the '{F}' family.",
         tf_ar="كلمة «{Y}» من عائلة «{F}».",
         fg_en="A word in the '{F}' family is ___.",
         fg_ar="كلمة من عائلة «{F}» هي ___.",
         mp="xy"),
    dict(name="plural",
         en=r"^What is the plural of '(.+?)'\?$",
         ar=r"^ما جمع كلمة «(.+?)»؟$",
         groups={"X": 1},
         tf_en="The plural of '{X}' is '{Y}'.",
         tf_ar="جمع كلمة «{X}» هو «{Y}».",
         fg_en="The plural of '{X}' is ___.",
         fg_ar="جمع كلمة «{X}» هو ___.",
         mp="xy"),
    dict(name="past",
         en=r"^What is the past tense of '(.+?)'\?$",
         ar=r"^ما زمن الماضي من الفعل «(.+?)»؟$",
         groups={"X": 1},
         tf_en="The past tense of '{X}' is '{Y}'.",
         tf_ar="زمن الماضي من «{X}» هو «{Y}».",
         fg_en="The past tense of '{X}' is ___.",
         fg_ar="زمن الماضي من «{X}» هو ___.",
         mp="xy"),
    dict(name="letter_after",
         en=r"^Which letter comes after ([A-Za-z])\?$",
         ar=r"^أي حرف يأتي بعد الحرف ([A-Za-z])؟$",
         groups={"X": 1},
         tf_en="The letter after '{X}' is '{Y}'.",
         tf_ar="الحرف الذي يأتي بعد «{X}» هو «{Y}».",
         fg_en="The letter after '{X}' is ___.",
         fg_ar="الحرف الذي يأتي بعد «{X}» هو ___.",
         mp="xy"),
    dict(name="starts_with_letter",
         en=r"^Which word starts with the letter ([A-Za-z])\?$",
         ar=r"^أي كلمة تبدأ بالحرف ([A-Za-z])؟$",
         groups={"X": 1},
         tf_en="The word '{Y}' starts with the letter '{X}'.",
         tf_ar="كلمة «{Y}» تبدأ بالحرف «{X}».",
         fg_en="The word ___ starts with the letter '{X}'.",
         fg_ar="الكلمة التي تبدأ بالحرف «{X}» هي ___.",
         mp="yx"),
    dict(name="word_starts_with",
         en=r"^Which letter does the word '(.+?)' start with\?$",
         ar=r"^بأي حرف تبدأ كلمة «(.+?)»؟$",
         groups={"X": 1},
         tf_en="The word '{X}' starts with the letter '{Y}'.",
         tf_ar="كلمة «{X}» تبدأ بالحرف «{Y}».",
         fg_en="The word '{X}' starts with the letter ___.",
         fg_ar="كلمة «{X}» تبدأ بالحرف ___.",
         mp="xy"),
    dict(name="silent",
         en=r"^Which word has a silent '(.+?)'( at the end)?\?$",
         ar=r"^أي كلمة فيها حرف «(.+?)» صامت( في النهاية)?؟$",
         groups={"X": 1},
         tf_en="'{Y}' has a silent '{X}'.",
         tf_ar="كلمة «{Y}» فيها حرف «{X}» صامت.",
         fg_en="The word with a silent '{X}' is ___.",
         fg_ar="الكلمة التي فيها حرف «{X}» صامت هي ___.",
         mp="yx"),
    dict(name="double",
         en=r"^Which word has a double '(.+?)'\?$",
         ar=r"^أي كلمة فيها حرف «(.+?)» مزدوج؟$",
         groups={"X": 1},
         tf_en="'{Y}' has a double '{X}'.",
         tf_ar="كلمة «{Y}» فيها حرف «{X}» مزدوج.",
         fg_en="The word with a double '{X}' is ___.",
         fg_ar="الكلمة التي فيها حرف «{X}» مزدوج هي ___.",
         mp="yx"),
    dict(name="ends_with",
         en=r"^Which word ends with '(.+?)'\?$",
         ar=r"^أي كلمة تنتهي بـ «(.+?)»؟$",
         groups={"X": 1},
         tf_en="'{Y}' ends with '{X}'.",
         tf_ar="كلمة «{Y}» تنتهي بـ «{X}».",
         fg_en="The word ending with '{X}' is ___.",
         fg_ar="الكلمة التي تنتهي بـ «{X}» هي ___.",
         mp="yx"),
    dict(name="animal_sound",
         en=r"^Which animal says '(.+?)'\?$",
         ar=r"^أي حيوان يقول «(.+?)»؟$",
         groups={"X": 1},
         same_groups=[],
         tf_en="The {Y} says '{X}'.",
         tf_ar="«{Y}» تقول «{X}».",
         fg_en="The ___ says '{X}'.",
         fg_ar="___ يقول «{X}».",
         mp="yx"),
    dict(name="superlative",
         en=r"^Which is the superlative of '(.+?)'\?$",
         ar=r"^أي كلمة هي صيغة التفضيل من «(.+?)»؟$",
         groups={"X": 1},
         tf_en="The superlative of '{X}' is '{Y}'.",
         tf_ar="صيغة التفضيل من «{X}» هي «{Y}».",
         fg_en="The superlative of '{X}' is ___.",
         fg_ar="صيغة التفضيل من «{X}» هي ___.",
         mp="xy"),
    dict(name="comparative",
         en=r"^Which is the comparative of '(.+?)'\?$",
         ar=r"^أي كلمة هي صيغة المقارنة من «(.+?)»؟$",
         groups={"X": 1},
         tf_en="The comparative of '{X}' is '{Y}'.",
         tf_ar="صيغة المقارنة من «{X}» هي «{Y}».",
         fg_en="The comparative of '{X}' is ___.",
         fg_ar="صيغة المقارنة من «{X}» هي ___.",
         mp="xy"),
    dict(name="cloze",
         en=r"^(.+ ___ .+)\. Which word completes the sentence\?$",
         ar=r"^(.+ ___ .+)\. أي كلمة تكمل الجملة؟$",
         groups={"S": 1},
         same_groups=[],
         tf_en="{S_FILLED}.",
         tf_ar="{S_FILLED}.",
         fg_en="{S}.",
         fg_ar="{S}.",
         mp=None),
    dict(name="redo",
         en=r"^'(.+?)' means to do something ___\.$",
         ar=r"^كلمة «(.+?)» تعني أن تفعل شيئاً ___\.$",
         groups={"X": 1},
         tf_en="'{X}' means to do something '{Y}'.",
         tf_ar="كلمة «{X}» تعني أن تفعل شيئاً «{Y}».",
         fg_en="'{X}' means to do something ___.",
         fg_ar="كلمة «{X}» تعني أن تفعل شيئاً ___.",
         mp="xy"),
    dict(name="vowel_count",
         en=r"^The word '(.+?)' has \d+ letters\. How many are vowels\?$",
         ar=r"^كلمة «(.+?)» فيها \d+ حروف\. كم حرفاً منها حروف علّة؟$",
         groups={"X": 1},
         tf_en=None, tf_ar=None,  # Arabic number agreement is awkward; FG only.
         fg_en="The word '{X}' has ___ vowels.",
         fg_ar="كلمة «{X}» فيها ___ من حروف العلّة.",
         mp=None),
]

for _p in PATTERNS:
    _p["en_re"] = re.compile(_p["en"])
    _p["ar_re"] = re.compile(_p["ar"])


def _first_distractor(options, correct_index):
    for i, o in enumerate(options):
        if i != correct_index:
            return str(o)
    return str(options[0])


# The claim each "Which sentence ...?" question judges, so the derived
# true/false statement is self-contained (a bare sentence alone states
# nothing to judge).
SENTENCE_CLAIMS = {
    "Which sentence is in the right order?": (
        "This sentence is in the right order: '{S}'.",
        "هذه الجملة مرتبة ترتيباً صحيحاً: «{S}»."),
    "Which sentence starts with a capital letter?": (
        "This sentence starts with a capital letter: '{S}'.",
        "هذه الجملة تبدأ بحرف كبير: «{S}»."),
    "Which sentence ends with a full stop?": (
        "This sentence ends with a full stop: '{S}'.",
        "هذه الجملة تنتهي بنقطة: «{S}»."),
    "Which sentence tells us what happened?": (
        "This sentence tells us what happened: '{S}'.",
        "هذه الجملة تخبرنا بما حدث: «{S}»."),
}


def _sentence_choice_items(q, en, opts, ci):
    """'Which sentence ...?' questions: every option IS a sentence.
    True/false: each option sentence as a statement WITH the claim the
    question judges ("This sentence is in the right order: ..."), true
    only for the correct option. Fill-gap: blank the longest word of
    the correct sentence; the options are words from that same sentence.
    The item content is English in both locales (the sentences ARE the
    content). Returns (tf, fg) lists, or None when the question does
    not fit."""
    if not en.startswith("Which sentence"):
        return None
    if not all(o.endswith(".") for o in opts):
        return None
    tf = []
    claim = SENTENCE_CLAIMS.get(en)
    if claim is not None:
        for i, s in enumerate(opts):
            tf.append({"text_en": claim[0].format(S=s),
                       "text_ar": claim[1].format(S=s),
                       "correct": i == ci,
                       "hint_key": q.get("hint_key", ""),
                       "explanation_key": q.get("explanation_key", ""),
                       "skill": q.get("skill", "")})
    fg = []
    sent = opts[ci]
    words = sent[:-1].split(" ")
    distinct = []
    for w in words:
        if w not in distinct:
            distinct.append(w)
    if len(distinct) >= 3:
        # Blank a distinctive middle word, never the sentence starter.
        candidates = [w for w in distinct if w != words[0]] or distinct
        blanked = max(candidates, key=len)
        blank_idx = words.index(blanked)
        others = [w for w in distinct if w != blanked][:2]
        text = " ".join("___" if k == blank_idx else w
                        for k, w in enumerate(words)) + "."
        fg.append({"text_en": text, "text_ar": text,
                   "options": [blanked] + others, "correct_index": 0,
                   "hint_key": q.get("hint_key", ""),
                   "explanation_key": q.get("explanation_key", ""),
                   "skill": q.get("skill", "")})
    return tf, fg


def derive(questions, l10n):
    """Derive TF / FG / MP / OS items from a region's quiz questions.

    Returns dict with lists of *text* items (no locale keys yet — the
    caller registers keys when it builds a stage):
      tf: [{text_en, text_ar, correct, hint_key, explanation_key, skill}]
      fg: [{text_en, text_ar, options, correct_index, hint_key,
            explanation_key, skill}]
      mp: [{left, right, skill}]
      os: [{text_key, tokens, skill}]  (reuses the question's own key)
    Unmatched questions are reported in `unmatched` for the coverage log.
    """
    tf, fg, mp, os_items = [], [], [], []
    seen_tf, seen_fg, seen_mp = set(), set(), set()
    unmatched = []
    for q in questions:
        entry = l10n.get(q["text_key"])
        if entry is None:
            unmatched.append((q["text_key"], "<missing locale key>"))
            continue
        en, ar = entry["en"], entry["ar"]
        opts = [str(o) for o in q["options"]]
        ci = int(q["correct_index"])
        correct = opts[ci]
        distractor = _first_distractor(opts, ci)
        # Sentence-choice questions ("Which sentence ...?") derive
        # directly from their option sentences.
        sent_items = _sentence_choice_items(q, en, opts, ci)
        if sent_items is not None:
            s_tf, s_fg = sent_items
            for it in s_tf:
                key = (it["text_en"], it["correct"])
                if key not in seen_tf:
                    seen_tf.add(key)
                    tf.append(it)
            for it in s_fg:
                key = it["text_en"]
                if key not in seen_fg:
                    seen_fg.add(key)
                    fg.append(it)
            continue
        matched = False
        for pat in PATTERNS:
            m_en = pat["en_re"].match(en)
            if not m_en:
                continue
            m_ar = pat["ar_re"].match(ar)
            if not m_ar:
                # English matched but Arabic did not: do not guess.
                break
            groups = {}
            groups_ar = {}
            for name, idx in pat["groups"].items():
                groups[name] = m_en.group(idx)
                groups_ar[name] = m_ar.group(idx)
            for name in pat.get("same_groups", list(pat["groups"].keys())):
                assert groups[name] == groups_ar[name], \
                    "pattern %s: en/ar group %s differs: %r vs %r (q %s)" % (
                        pat["name"], name, groups[name], groups_ar[name],
                        q["text_key"])
            matched = True
            if pat["name"] == "cloze":
                sent_en, sent_ar = groups["S"], groups_ar["S"]
                fg_text = (sent_en + ".", sent_ar + ".")
                if fg_text not in seen_fg:
                    seen_fg.add(fg_text)
                    fg.append({"text_en": fg_text[0], "text_ar": fg_text[1],
                               "options": opts, "correct_index": ci,
                               "hint_key": q.get("hint_key", ""),
                               "explanation_key": q.get("explanation_key", ""),
                               "skill": q.get("skill", "")})
                for word, flag in ((correct, True), (distractor, False)):
                    st_en = sent_en.replace("___", word) + "."
                    st_ar = sent_ar.replace("___", word) + "."
                    key = (st_en, flag)
                    if key not in seen_tf:
                        seen_tf.add(key)
                        tf.append({"text_en": st_en, "text_ar": st_ar,
                                   "correct": flag,
                                   "hint_key": q.get("hint_key", ""),
                                   "explanation_key": q.get("explanation_key", ""),
                                   "skill": q.get("skill", "")})
            else:
                if pat.get("tf_en"):
                    for word, flag in ((correct, True), (distractor, False)):
                        g_en = dict(groups, Y=word)
                        g_ar = dict(groups_ar, Y=word)
                        st_en = pat["tf_en"].format(**g_en)
                        st_ar = pat["tf_ar"].format(**g_ar)
                        key = (st_en, flag)
                        if key not in seen_tf:
                            seen_tf.add(key)
                            tf.append({"text_en": st_en, "text_ar": st_ar,
                                       "correct": flag,
                                       "hint_key": q.get("hint_key", ""),
                                       "explanation_key": q.get("explanation_key", ""),
                                       "skill": q.get("skill", "")})
                if pat.get("fg_en"):
                    fg_text = (pat["fg_en"].format(**groups),
                               pat["fg_ar"].format(**groups_ar))
                    if fg_text not in seen_fg:
                        seen_fg.add(fg_text)
                        fg.append({"text_en": fg_text[0], "text_ar": fg_text[1],
                                   "options": opts, "correct_index": ci,
                                   "hint_key": q.get("hint_key", ""),
                                   "explanation_key": q.get("explanation_key", ""),
                                   "skill": q.get("skill", "")})
                if pat.get("mp"):
                    if pat["mp"] == "xy":
                        left, right = groups["X"], correct
                    else:
                        left, right = correct, groups["X"]
                    if (left, right) not in seen_mp:
                        seen_mp.add((left, right))
                        mp.append({"left": left, "right": right,
                                   "skill": q.get("skill", "")})
            break
        if not matched:
            # "Put the words in order" questions become order items.
            m_ord = re.match(r"^Put the words in order: '(.+?)'\.$", en)
            if m_ord:
                sentence = opts[ci]
                tokens = sentence[:-1].split(" ") if sentence.endswith(".") else sentence.split(" ")
                tokens = tokens + ["."] if sentence.endswith(".") else tokens
                assert len(set(tokens)) == len(tokens), \
                    "order tokens not distinct in %s: %s" % (q["text_key"], tokens)
                os_items.append({"text_key": q["text_key"], "tokens": tokens,
                                 "skill": q.get("skill", "")})
            else:
                unmatched.append((q["text_key"], en))
    return {"tf": tf, "fg": fg, "mp": mp, "os": os_items,
            "unmatched": unmatched}


# ---------------------------------------------------------------- pools
def build_pools(old_stages, l10n):
    """Collect a region's reusable content from its old-style stages."""
    questions, puzzles, runs = [], [], []
    for st in old_stages:
        c = st.get("content", {})
        if st["template_id"] == "quiz":
            questions.extend(c.get("questions", []))
        elif st["template_id"] == "puzzle_drag_drop":
            puzzles.append({"seq": st["sequence_number"],
                            "pairs": c.get("pairs", []),
                            "followup": c.get("followup", {}),
                            "instruction_key": st["locale_keys"]["instruction"]})
        elif st["template_id"] == "number_run":
            runs.append({"seq": st["sequence_number"],
                         "rule": c.get("rule", ""),
                         "rule_key": c.get("rule_key", ""),
                         "items": c.get("items", []),
                         "need_correct": c.get("need_correct", 1),
                         "fall_speed_base": st.get("mechanic", {}).get("fall_speed_base", 260.0),
                         "instruction_key": st["locale_keys"]["instruction"]})
    derived = derive(questions, l10n)
    return {"questions": questions, "puzzles": puzzles, "runs": runs,
            "tf": derived["tf"], "fg": derived["fg"], "mp": derived["mp"],
            "os": derived["os"], "unmatched": derived["unmatched"]}


# ---------------------------------------------------------------- planner
def plan_sections(difficulty, seq, avail):
    """Section types for one stage. avail: {mp, os, puzzle, run} bools."""
    d = difficulty
    if seq == 10:
        third = "puzzle_drag_drop" if avail.get("puzzle_third") else "number_run"
        return ["timed_round", "quiz", third]
    if seq == 9:
        if d >= 3 and avail.get("mp"):
            return ["quiz", "match_pairs", "fill_gap"]
        if d >= 2:
            return ["quiz", "true_false", "fill_gap"]
        return ["quiz", "true_false", "picture_choice"]
    if seq == 1:
        if d == 1:
            return ["picture_choice", "true_false"]
        if d == 2:
            return ["picture_choice", "fill_gap"]
        return ["quiz", "true_false"]
    if seq == 2:
        if d >= 2:
            return ["puzzle_drag_drop", "fill_gap"]
        return ["puzzle_drag_drop", "true_false"]
    if seq == 3:
        if d >= 2:
            return ["quiz", "fill_gap"]
        return ["quiz", "true_false"]
    if seq == 4:
        if d >= 4:
            return ["number_run", "timed_round"]
        return ["number_run", "quiz"]
    if seq == 5:
        if d >= 3 and avail.get("mp"):
            return ["quiz", "match_pairs"]
        return ["quiz", "true_false"]
    if seq == 6:
        if d >= 3 and avail.get("os"):
            return ["quiz", "order_sequence"]
        if d >= 2:
            return ["quiz", "fill_gap"]
        return ["quiz", "true_false"]
    if seq == 7:
        if d >= 3 and avail.get("mp"):
            return ["puzzle_drag_drop", "match_pairs"]
        if d >= 2:
            return ["puzzle_drag_drop", "fill_gap"]
        return ["puzzle_drag_drop", "true_false"]
    if seq == 8:
        if d >= 4:
            return ["number_run", "timed_round"]
        if d >= 3 and avail.get("os"):
            return ["number_run", "order_sequence"]
        return ["number_run", "quiz"]
    raise AssertionError("no plan for seq %d" % seq)


def section_max_score(section):
    t = section["type"]
    if t in ("quiz", "timed_round"):
        return len(section["questions"])
    if t in ("picture_choice", "true_false", "fill_gap", "order_sequence"):
        return len(section["items"])
    if t == "match_pairs":
        return len(section["pairs"])
    if t == "puzzle_drag_drop":
        return len(section["pairs"]) + (1 if section.get("followup") else 0)
    if t == "number_run":
        rule = section["rule"]
        def good(v):
            return (rule == "even" and v % 2 == 0) or \
                   (rule == "multiple_of_3" and v % 3 == 0) or \
                   (rule == "multiple_of_5" and v % 5 == 0)
        return sum(1 for v in section["items"] if good(v))
    raise AssertionError("unknown section type %s" % t)


def section_skills(section):
    out, seen = [], set()
    for lst in (section.get("questions", []), section.get("items", []),
                section.get("pairs", [])):
        for entry in lst:
            if not isinstance(entry, dict):
                continue  # number_run items are plain ints
            sk = entry.get("skill", "")
            if sk and sk not in seen:
                seen.add(sk)
                out.append(sk)
    return out


def _pick_tf(pool, seq):
    """One true + one false statement, from different source questions,
    alternating order by stage so True is not always first."""
    trues = [it for it in pool if it["correct"]]
    falses = [it for it in pool if not it["correct"]]
    assert trues and falses, "need true and false TF items"
    t = trues[seq % len(trues)]
    cands = [it for it in falses if it["hint_key"] != t["hint_key"]] or falses
    f = cands[(seq + 1) % len(cands)]
    return [t, f] if seq % 2 == 0 else [f, t]


def _pick_pairs(pool, start, n):
    """n pairs with distinct lefts AND distinct rights (the validator
    requires both; e.g. R9 has big->bigger and big->biggest)."""
    out, seen_left, seen_right, i = [], set(), set(), 0
    while len(out) < n and i < len(pool) * 2:
        p = pool[(start + i) % len(pool)]
        if p["left"] not in seen_left and p["right"] not in seen_right:
            seen_left.add(p["left"])
            seen_right.add(p["right"])
            out.append(p)
        i += 1
    assert len(out) == n, "match_pairs pool too small: need %d, have %d" % (n, len(pool))
    return out


def _pick(pool, start, n, key_fn=None):
    """n distinct items from pool starting at offset (wraps around)."""
    assert pool, "empty pool"
    key_fn = key_fn or str
    out, seen, i = [], set(), 0
    while len(out) < n and i < len(pool) * 2:
        item = pool[(start + i) % len(pool)]
        key = key_fn(item)
        if key not in seen:
            seen.add(key)
            out.append(item)
        i += 1
    assert len(out) == n, "pool too small: need %d distinct, have %d" % (n, len(pool))
    return out


def _distinct_questions(pool, start, n):
    out, seen, i = [], set(), 0
    while len(out) < n and i < len(pool) * 2:
        q = pool[(start + i) % len(pool)]
        if q["text_key"] not in seen:
            seen.add(q["text_key"])
            out.append(q)
        i += 1
    assert len(out) == n, "question pool too small"
    return out


# ---------------------------------------------------------------- builder
def mixed_stage(r, seq, old_stage, old_stages, pools, L, region_id, age,
                difficulty):
    """Build one mixed stage from an old-style stage + region pools."""
    avail = {
        "mp": len(pools["mp"]) >= 3,
        "os": len(order_items_for_region(r)) + len(pools["os"]) >= 2,
        "puzzle_third": (r % 2 == 0),
    }
    types = plan_sections(difficulty, seq, avail)
    for t in types:
        assert t in DIFFICULTY_TYPE_POOLS[difficulty], \
            "stage r%d s%d: type %s not in difficulty %d pool" % (r, seq, t, difficulty)
    old_by_seq = {st["sequence_number"]: st for st in old_stages}
    sections = []
    for i, t in enumerate(types):
        sections.append(_build_section(t, r, seq, i, pools, L, old_by_seq,
                                       old_stage))
    total = sum(section_max_score(s) for s in sections)
    skills = sorted({sk for s in sections for sk in section_skills(s)})
    lk = {"objective": old_stage["locale_keys"]["objective"],
          "instruction": old_stage["locale_keys"]["instruction"]}
    mech = {"allow_hint": True,
            "timed_seconds_per_question": TIMED_SECONDS_PER_QUESTION[difficulty]}
    reward = "standard_stage"
    if seq == 10:
        mech["guardian"] = True
        reward = "guardian_stage"
        lk["guardian"] = old_stage["locale_keys"]["guardian"]
        lk["guardian_defeated"] = old_stage["locale_keys"]["guardian_defeated"]
    return {"stage_id": "language_r%d_s%02d" % (r, seq), "kingdom_id": "language",
            "region_id": region_id, "sequence_number": seq,
            "template_id": "mixed", "types": types, "age_band": age,
            "difficulty": difficulty, "skills": skills,
            "locale_keys": lk, "mechanic": mech,
            "content": {"sections": sections},
            "completion": {"minimum_correct": total - 1 if total <= 5 else total - 2,
                           "required_actions": total},
            "reward_policy": reward, "content_version": 1}


def _prompt_key(L, r, seq, i, type_id):
    key = "STAGE.LANGUAGE.R%d.S%02d.SEC%d.PROMPT" % (r, seq, i)
    en, ar = SECTION_PROMPTS[type_id]
    L(key, en, ar)
    return key


def _build_section(type_id, r, seq, i, pools, L, old_by_seq, old_stage):
    if type_id == "quiz":
        src = old_by_seq.get(seq)
        if src is not None and src["template_id"] == "quiz":
            qs = src["content"]["questions"][:3]
        elif seq == 9:
            qs = _distinct_questions(pools["questions"], r * 2 + seq, 3)
        else:
            qs = _distinct_questions(pools["questions"], r + seq, 3)
        return {"type": "quiz", "prompt_key": _prompt_key(L, r, seq, i, "quiz"),
                "questions": qs}
    if type_id == "timed_round":
        qs = _distinct_questions(pools["questions"], r * 3 + seq, 3)
        return {"type": "timed_round",
                "prompt_key": _prompt_key(L, r, seq, i, "timed_round"),
                "seconds_per_question": TIMED_SECONDS_PER_QUESTION[
                    int(old_stage["difficulty"])],
                "questions": qs}
    if type_id == "true_false":
        # One true + one false statement, from different source questions.
        items = _pick_tf(pools["tf"], seq)
        out = []
        for j, it in enumerate(items):
            key = "STAGE.LANGUAGE.R%d.S%02d.TF%d.TEXT" % (r, seq, j)
            L(key, it["text_en"], it["text_ar"])
            out.append({"id": "tf%d" % (j + 1), "text_key": key,
                        "correct": it["correct"],
                        "hint_key": it["hint_key"],
                        "explanation_key": it["explanation_key"],
                        "skill": it["skill"]})
        return {"type": "true_false",
                "prompt_key": _prompt_key(L, r, seq, i, "true_false"),
                "items": out}
    if type_id == "fill_gap":
        items = _pick(pools["fg"], seq * 2 + 1, 2, key_fn=lambda it: it["hint_key"])
        out = []
        for j, it in enumerate(items):
            key = "STAGE.LANGUAGE.R%d.S%02d.FG%d.TEXT" % (r, seq, j)
            L(key, it["text_en"], it["text_ar"])
            out.append({"id": "fg%d" % (j + 1), "text_key": key,
                        "options": it["options"],
                        "correct_index": it["correct_index"],
                        "hint_key": it["hint_key"],
                        "explanation_key": it["explanation_key"],
                        "skill": it["skill"]})
        return {"type": "fill_gap",
                "prompt_key": _prompt_key(L, r, seq, i, "fill_gap"),
                "items": out}
    if type_id == "picture_choice":
        labels = [PICTURE_CYCLE[(seq * 2 + k) % len(PICTURE_CYCLE)] for k in range(2)]
        out = []
        for j, label in enumerate(labels):
            key = "STAGE.LANGUAGE.R%d.S%02d.PC%d.TEXT" % (r, seq, j)
            en, ar = PICTURE_PROMPTS[label]
            L(key, en, ar)
            set_name = "animals" if label in ("cat", "fox", "owl") else "treasures"
            options = [{"image": img, "label": lab}
                       for lab, img in PICTURE_SETS[set_name]]
            ci = [lab for lab, _ in PICTURE_SETS[set_name]].index(label)
            out.append({"id": "pc%d" % (j + 1), "text_key": key,
                        "options": options, "correct_index": ci,
                        "skill": "word_meaning"})
        return {"type": "picture_choice",
                "prompt_key": _prompt_key(L, r, seq, i, "picture_choice"),
                "items": out}
    if type_id == "match_pairs":
        pairs = _pick_pairs(pools["mp"], seq, 3)
        return {"type": "match_pairs",
                "prompt_key": _prompt_key(L, r, seq, i, "match_pairs"),
                "pairs": pairs}
    if type_id == "order_sequence":
        authored = order_items_for_region(r)
        derived = pools["os"]
        items = []
        if authored:
            picked = _pick(authored, seq, min(2, len(authored)))
            for j, it in enumerate(picked):
                key = "STAGE.LANGUAGE.R%d.S%02d.OS%d.TEXT" % (r, seq, j)
                L(key, it["text_en"], it["text_ar"])
                items.append({"id": "os%d" % (j + 1), "text_key": key,
                              "tokens": it["tokens"], "skill": it["skill"]})
        for j, it in enumerate(derived[:max(0, 2 - len(items))]):
            items.append({"id": "os%d" % (len(items) + 1),
                          "text_key": it["text_key"], "tokens": it["tokens"],
                          "skill": it["skill"]})
        assert len(items) >= 2, "region %d has < 2 order items" % r
        return {"type": "order_sequence",
                "prompt_key": _prompt_key(L, r, seq, i, "order_sequence"),
                "items": items}
    if type_id == "puzzle_drag_drop":
        src = None
        for pz in pools["puzzles"]:
            if pz["seq"] == seq:
                src = pz
                break
        if src is None:
            src = pools["puzzles"][1] if len(pools["puzzles"]) > 1 else pools["puzzles"][0]
        sec = {"type": "puzzle_drag_drop", "prompt_key": src["instruction_key"],
               "pairs": src["pairs"]}
        if src.get("followup"):
            sec["followup"] = src["followup"]
        return sec
    if type_id == "number_run":
        src = None
        for rn in pools["runs"]:
            if rn["seq"] == seq:
                src = rn
                break
        if src is None:
            src = pools["runs"][1] if len(pools["runs"]) > 1 else pools["runs"][0]
        return {"type": "number_run", "prompt_key": src["instruction_key"],
                "rule": src["rule"], "rule_key": src["rule_key"],
                "items": src["items"], "need_correct": src["need_correct"],
                "fall_speed_base": src["fall_speed_base"]}
    raise AssertionError("unknown section type %s" % type_id)


def convert_region(r, old_stages, L, existing_l10n, region_id, age,
                   difficulty_fn):
    """Convert one region's 10 old-style stages to mixed stages."""
    pools = build_pools(old_stages, existing_l10n)
    stages = []
    for seq in range(1, 11):
        old = old_stages[seq - 1]
        assert old["sequence_number"] == seq
        stages.append(mixed_stage(r, seq, old, old_stages, pools, L,
                                  region_id, age, difficulty_fn(seq)))
    print("R%d pools: questions=%d tf=%d fg=%d mp=%d os_derived=%d "
          "os_authored=%d unmatched=%d" % (
              r, len(pools["questions"]), len(pools["tf"]), len(pools["fg"]),
              len(pools["mp"]), len(pools["os"]),
              len(order_items_for_region(r)), len(pools["unmatched"])))
    for key, text in pools["unmatched"]:
        print("  R%d unmatched (stays quiz-only): %s" % (r, text))
    return stages

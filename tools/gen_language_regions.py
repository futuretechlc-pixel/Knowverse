#!/usr/bin/env python3
"""Generate KNOWVERSE Language Kingdom Regions 2-10 (data + locales).

Authoritative content source for Language R2..R10. Run from the project root:
    python3 tools/gen_language_regions.py
Writes data/kingdoms/language/region02.json .. region10.json, merges the new
locale keys into data/l10n.json (existing keys untouched; aborts on a
collision with different text), and appends the 9 new region entries to the
language kingdom in data/kingdoms.json (compact single-line style preserved).

GDD GAP (documented): the GDD/TDD v1.0 defines the Language Kingdom
learning outcomes (literacy, Arabic, English, reading comprehension,
spelling, vocabulary, grammar, sentence construction), signature
environments (a living library, letter gardens, punctuation bridges, a
tower of stories), the activity set (Word Hunter, Letter Builder,
Sentence Master, Missing Word, Word Race, Spell Challenge, Reading
Detective, Translation Quest, Grammar Puzzle, Final Word Battle) and the
story (restore missing words and help the Library Guardian rebuild a
story), but it does NOT define per-region themes for Language regions
2-10. The mapping below is therefore the documented local choice,
following the doc's outcome/activity list in order with rising
difficulty, the section 6.2 ten-stage pattern, and section 6.4 (every
stage varies >= 2 dimensions: objective, content set, interaction,
narrative context -- never just a number):

    R2  word_meadow       Everyday words + opposites (Word Hunter):
                          animals, colors, food words; big/small,
                          hot/cold, day/night. Guardian of Words.
    R3  rhyme_river       Rhymes + word families (-at, -og, -un, -ight,
                          -all). Rhyme Keeper.
    R4  story_forest      Sentences (Sentence Master): word order,
                          who/what/where, capital + full stop, simple
                          2-sentence stories. Story Weaver.
    R5  grammar_garden    Nouns, verbs, adjectives; plurals (cat->cats,
                          box->boxes, baby->babies, child->children);
                          a/an. Grammar Guardian.
    R6  translation_town  AR<->EN translation, themed sets: colors
                          (red, blue, green, yellow), animals (lion,
                          elephant, bird, fish), food (bread, apple,
                          milk, egg), body (hand, eye, head, foot).
                          Translation Master.
    R7  spelling_mountain Spelling patterns (Spell Challenge): silent
                          letters (knight, write, lamb, thumb), double
                          letters (butter, letter, apple), -ck/-sh/-ch,
                          -ight words. Spelling Sage.
    R8  reading_river     Reading comprehension (Reading Detective):
                          1-2 sentence passages as the question text,
                          then a question about it; missing words
                          (cloze). Guardian of Reading.
    R9  word_workshop     Word formation: prefixes (un-, re-, dis-),
                          suffixes (-ful, -less, -er, -est),
                          comparatives/superlatives (big/bigger/
                          biggest), past tense (walk->walked, run->ran,
                          eat->ate). Word Smith.
    R10 tower_of_stories  Final Word Battle: mixed mastery review of the
                          whole kingdom (letters, rhymes, grammar,
                          translation, spelling, reading, word
                          formation). Master of Stories.

DESIGN CONSTRAINT (options are data, not locale keys) — same as Language
R1 (see tools/gen_language_region1.py header): quiz options and puzzle
pieces are literal data strings. English-word options ask (in the child's
own language, via locale keys) for a meaning, a first letter, a rhyme, a
correct spelling or a grammar form; Arabic-word options ask for the
English meaning of an Arabic word. Puzzle pieces are fractions (the
puzzle template only shows fraction pies): the stages count vowels and
consonants inside words — computed in Python and asserted (see
count_vowels / count_consonants / vowel_pairs / consonant_pairs). Number
Run items are numbers (the template only knows even / multiple_of_3 /
multiple_of_5): the rule is tied to a word's letter count — "fish" has 4
letters, and 4 is even; "story" has 5 letters, so multiples of 5.

Every word, spelling, meaning and grammar point is checked for the
region's age band. Vowel counts (vowels are a, e, i, o, u; y is a
consonant here): cat 1/3, bee 2/3, bird 1/4, moon 2/4, night 1/5,
light 1/5, yellow 2/6, school 2/6, knight 1/6, babies 3/6, story 1/5,
happy 1/5. Consonants: fish 3/4, bird 3/4, frog 3/4, yellow 4/6,
school 4/6, knight 5/6, banana 3/6. Note: the only fifths pie is 1/5
(no pie_2_5/3_5/4_5/5_5.png), so a 5-letter word is used in a vowel
puzzle only when it has exactly 1 vowel (story, happy, night, light,
black), and 5-letter words are never used in consonant puzzles — the
generator asserts the allowed set, and it caught every one of these
during authoring.
Plurals: cat->cats, box->boxes, baby->babies, child->children.
Past tense: walk->walked, run->ran, eat->ate, go->went, see->saw,
write->wrote. Silent letters: knight (k), write (w), lamb (b),
thumb (b). -ight: night, light, right, bright.

Modeled on tools/gen_language_region1.py (same L() helper, stage
builders, merge logic) and tools/gen_science_regions.py (same
multi-region REGIONS dict, _place/_opts4 helpers, kingdoms.json append).
Quiz options are literal data strings, not locale keys (pre-existing
slice pattern, same as Math/Science/Language R1).

WORKSTREAM B (pilot): every Language stage is now a MIXED stage
(template_id "mixed", 2-3 sections from the difficulty pool — see
tools/gen_mixed_sections.py, the single source for the mapping). The
stage builders below still produce the old single-template stages as
the content source; main() converts them with
gen_mixed_sections.convert_region() before writing the region files.
No other kingdom is touched.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_mixed_sections as mixed

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "language"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    2: dict(id="word_meadow", name_en="Word Meadow",
            name_ar="مرج الكلمات", age="7_9", base=2, fall=280,
            topic_en="everyday words and opposites",
            topic_ar="الكلمات اليومية والأضداد",
            desc_en="Everyday words and opposites: animals, colors, food — 10 stages",
            desc_ar="الكلمات اليومية والأضداد: الحيوانات والألوان والطعام — 10 مراحل",
            guardian_en="Guardian of Words", guardian_ar="حارس الكلمات",
            skill="word_meaning"),
    3: dict(id="rhyme_river", name_en="Rhyme River",
            name_ar="نهر القوافي", age="7_9", base=2, fall=290,
            topic_en="rhymes and word families",
            topic_ar="القوافي وعائلات الكلمات",
            desc_en="Rhymes and word families: -at, -og, -un, -ight, -all — 10 stages",
            desc_ar="القوافي وعائلات الكلمات: ‎-at و -og و -un و -ight و -all — 10 مراحل",
            guardian_en="Rhyme Keeper", guardian_ar="حارس القافية",
            skill="rhymes"),
    4: dict(id="story_forest", name_en="Story Forest",
            name_ar="غابة القصص", age="10_12", base=3, fall=300,
            topic_en="sentences and stories",
            topic_ar="الجمل والقصص",
            desc_en="Sentences: word order, who/what/where, capitals and full stops — 10 stages",
            desc_ar="الجمل: ترتيب الكلمات، ومن وماذا وأين، والحروف الكبيرة والنقاط — 10 مراحل",
            guardian_en="Story Weaver", guardian_ar="ناسج القصص",
            skill="sentence_building"),
    5: dict(id="grammar_garden", name_en="Grammar Garden",
            name_ar="حديقة القواعد", age="10_12", base=3, fall=310,
            topic_en="grammar: nouns, verbs, adjectives and plurals",
            topic_ar="القواعد: الأسماء والأفعال والصفات والجمع",
            desc_en="Grammar: nouns, verbs, adjectives, plurals and a/an — 10 stages",
            desc_ar="القواعد: الأسماء والأفعال والصفات والجمع و a/an — 10 مراحل",
            guardian_en="Grammar Guardian", guardian_ar="حارس القواعد",
            skill="grammar"),
    6: dict(id="translation_town", name_en="Translation Town",
            name_ar="مدينة الترجمة", age="10_12", base=3, fall=320,
            topic_en="translation between Arabic and English",
            topic_ar="الترجمة بين العربية والإنجليزية",
            desc_en="Translation: colors, animals, food and body words, AR-EN — 10 stages",
            desc_ar="الترجمة: الألوان والحيوانات والطعام وأعضاء الجسم، عربي-إنجليزي — 10 مراحل",
            guardian_en="Translation Master", guardian_ar="سيد الترجمة",
            skill="translation"),
    7: dict(id="spelling_mountain", name_en="Spelling Mountain",
            name_ar="جبل الإملاء", age="10_12", base=3, fall=330,
            topic_en="spelling patterns",
            topic_ar="أنماط الإملاء",
            desc_en="Spelling: silent letters, double letters, -ck/-sh/-ch, -ight — 10 stages",
            desc_ar="الإملاء: الحروف الصامتة والحروف المزدوجة و -ck و -sh و -ch و -ight — 10 مراحل",
            guardian_en="Spelling Sage", guardian_ar="حكيم الإملاء",
            skill="spelling"),
    8: dict(id="reading_river", name_en="Reading River",
            name_ar="نهر القراءة", age="10_12", base=3, fall=340,
            topic_en="reading comprehension",
            topic_ar="فهم المقروء",
            desc_en="Reading: short stories, questions and missing words — 10 stages",
            desc_ar="القراءة: قصص قصيرة وأسئلة وكلمات مفقودة — 10 مراحل",
            guardian_en="Guardian of Reading", guardian_ar="حارس القراءة",
            skill="reading_comprehension"),
    9: dict(id="word_workshop", name_en="Word Workshop",
            name_ar="ورشة الكلمات", age="13_14", base=4, fall=360,
            topic_en="word formation",
            topic_ar="تكوين الكلمات",
            desc_en="Word formation: prefixes, suffixes, comparatives and past tense — 10 stages",
            desc_ar="تكوين الكلمات: البادئات واللاحقات والمقارنة وزمن الماضي — 10 مراحل",
            guardian_en="Word Smith", guardian_ar="صانع الكلمات",
            skill="word_formation"),
    10: dict(id="tower_of_stories", name_en="Tower of Stories",
             name_ar="برج القصص", age="13_14", base=5, fall=400,
             topic_en="the whole Language Kingdom",
             topic_ar="مملكة اللغة كلها",
             desc_en="Final Word Battle: mixed mastery of the whole kingdom — 10 stages",
             desc_ar="المعركة الأخيرة للكلمات: مراجعة شاملة لمملكة اللغة كلها — 10 مراحل",
             guardian_en="Master of Stories", guardian_ar="سيد القصص",
             skill="language_mastery"),
}

# Number-run rule per region (s04 rule, s08 rule): only even /
# multiple_of_3 / multiple_of_5, framed per region by a word's letter
# count (checked by check_rule_word).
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
                (4, 4), (4, 6), (5, 6)]


# ---------------------------------------------------------------- helpers
VOWELS = set("aeiou")


def count_vowels(word):
    return sum(1 for c in word.lower() if c in VOWELS)


def count_consonants(word):
    return sum(1 for c in word.lower() if c.isalpha() and c not in VOWELS)


def _pairs_from(words, counter, kind):
    pairs = []
    for w in words:
        n, t = counter(w), len(w)
        assert (n, t) in ALLOWED_PIES, \
            "no pie for %s in %s: %d/%d" % (kind, w, n, t)
        pairs.append(("%d/%d" % (n, t), n, t))
    assert len(set(p for p, _, _ in pairs)) == len(pairs), \
        "duplicate %s pieces %s" % (kind, words)
    return pairs


def vowel_pairs(words):
    """Puzzle pairs: fraction of the word's letters that are vowels."""
    return _pairs_from(words, count_vowels, "vowels")


def consonant_pairs(words):
    """Puzzle pairs: fraction of the word's letters that are consonants."""
    return _pairs_from(words, count_consonants, "consonants")


def check_rule_word(rule, word):
    """The number-run rule must match the framing word's letter count."""
    n = len(word)
    if rule == "even":
        assert n % 2 == 0, "rule even but %r has %d letters" % (word, n)
    elif rule == "multiple_of_3":
        assert n % 3 == 0, "rule multiple_of_3 but %r has %d letters" % (word, n)
    elif rule == "multiple_of_5":
        assert n % 5 == 0, "rule multiple_of_5 but %r has %d letters" % (word, n)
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


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Tap the correct answer."),
    2: ("Spot vowels hiding in words", "Vowels are the letters a, e, i, o, u. Count the vowels in each word, then match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use words in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer word puzzles", "Vowels are a, e, i, o, u. Consonants are all the other letters. Match the fractions, then answer the follow-up question."),
    8: ("A fast word-count challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("لاحظ حروف العلّة المختبئة في الكلمات", "حروف العلّة هي a و e و i و o و u. عُدّ حروف العلّة في كل كلمة، ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدم الكلمات في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز الكلمات الأطول", "حروف العلّة هي a و e و i و o و u، وحروف السكون هي باقي الحروف. طابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع في عدّ الحروف", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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
    # Mirrors Language R1, plus (base - 1) per region.
    return min(5, _DIFF[seq] + REGIONS[r]["base"] - 1)


def _completion(n_questions):
    # Mirrors Language Region 1: 4Q -> 3, 5Q -> 4, 6Q -> 4.
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def _lk(r, seq, suffix):
    return "STAGE.LANGUAGE.R%d.S%02d.%s" % (r, seq, suffix)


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
          "You defeated the %s! The missing words are back in the story!" % meta["guardian_en"],
          "هزمت %s! الكلمات المفقودة عادت إلى القصة!" % meta["guardian_ar"])
    return {"stage_id": "language_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    return {"stage_id": "language_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content, "completion": _completion(n),
            "reward_policy": "standard_stage", "content_version": 1}


def run_stage(r, seq, rule, word, items, need_correct, fall_speed, rule_en, rule_ar, skills):
    check_rule_word(rule, word)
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
    return {"stage_id": "language_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
        concept_q("What does the Arabic word «كلب» mean in English?",
                  "ما معنى الكلمة العربية «كلب» بالإنجليزية؟",
                  ["dog", "cat", "bird", "fish"],
                  0, "word_meaning",
                  "It is the animal that barks.",
                  "إنه الحيوان الذي ينبح.",
                  "«كلب» means 'dog' in English.",
                  "«كلب» تعني 'dog' بالإنجليزية."),
        concept_q("What does the word 'apple' mean in Arabic?",
                  "ما معنى كلمة «apple» بالعربية؟",
                  ["تفاح", "خبز", "حليب", "بيض"],
                  0, "word_meaning",
                  "It is a red fruit that grows on a tree.",
                  "إنها فاكهة حمراء تنمو على شجرة.",
                  "'apple' means «تفاح» in Arabic.",
                  "كلمة «apple» تعني «تفاح» بالعربية."),
        concept_q("What does the Arabic word «أحمر» mean in English?",
                  "ما معنى الكلمة العربية «أحمر» بالإنجليزية؟",
                  ["red", "blue", "green", "yellow"],
                  0, "word_meaning",
                  "It is the colour of a ripe tomato.",
                  "إنه لون الطماطم الناضجة.",
                  "«أحمر» means 'red' in English.",
                  "«أحمر» تعني 'red' بالإنجليزية."),
        concept_q("Which animal says 'meow'?",
                  "أي حيوان يقول «مواء»؟",
                  ["cat", "dog", "bird", "fish"],
                  0, "word_meaning",
                  "It is a small animal that purrs and likes milk.",
                  "إنه حيوان صغير يخرخر ويحب الحليب.",
                  "A cat says 'meow'.",
                  "القطة تقول «مواء»."),
    ], ["word_meaning"])

    # Vowels: cat 1/3, bee 2/3, bird 1/4, tree 2/4.
    s02 = puzzle_stage(r, 2, vowel_pairs(["cat", "bee", "bird", "tree"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'cat' has 3 letters and 1 vowel. "
                           "'bee' has 3 letters and 2 vowels. "
                           "'bird' has 4 letters and 1 vowel. "
                           "'tree' has 4 letters and 2 vowels. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «cat» فيها 3 حروف وحرف علّة واحد. "
                           "وكلمة «bee» فيها 3 حروف وحرفا علّة. "
                           "وكلمة «bird» فيها 4 حروف وحرف علّة واحد. "
                           "وكلمة «tree» فيها 4 حروف وحرفا علّة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What is the opposite of 'big'?",
                  "ما عكس كلمة «big»؟",
                  ["small", "large", "huge", "tall"],
                  0, "opposites",
                  "The opposite of big is a word for something tiny.",
                  "عكس كلمة «big» كلمة تعني شيئاً صغيراً جداً.",
                  "'small' is the opposite of 'big'.",
                  "كلمة «small» هي عكس كلمة «big»."),
        concept_q("What is the opposite of 'hot'?",
                  "ما عكس كلمة «hot»؟",
                  ["cold", "warm", "sunny", "bright"],
                  0, "opposites",
                  "Think of ice — it is the opposite of hot.",
                  "فكّر في الثلج — إنه عكس الحار.",
                  "'cold' is the opposite of 'hot'.",
                  "كلمة «cold» هي عكس كلمة «hot»."),
        concept_q("What is the opposite of 'day'?",
                  "ما عكس كلمة «day»؟",
                  ["night", "morning", "light", "sun"],
                  0, "opposites",
                  "Day is bright and night is dark.",
                  "النهار مضيء والليل مظلم.",
                  "'night' is the opposite of 'day'.",
                  "كلمة «night» هي عكس كلمة «day»."),
        concept_q("What does the Arabic word «صغير» mean in English?",
                  "ما معنى الكلمة العربية «صغير» بالإنجليزية؟",
                  ["small", "big", "tall", "long"],
                  0, "word_meaning",
                  "It is the opposite of «كبير».",
                  "إنها عكس كلمة «كبير».",
                  "«صغير» means 'small' in English.",
                  "«صغير» تعني 'small' بالإنجليزية."),
    ], ["opposites", "word_meaning"])

    s04 = run_stage(r, 4, "even", "moon", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],
                    5, 280.0,
                    "Catch the even numbers! The word 'moon' has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة «moon» فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("What does the Arabic word «كلب» mean in English?",
                  "ما معنى الكلمة العربية «كلب» بالإنجليزية؟",
                  ["cat", "dog", "bird", "fish"],
                  1, "word_meaning",
                  "It is the animal that barks.",
                  "إنه الحيوان الذي ينبح.",
                  "«كلب» means 'dog' in English.",
                  "«كلب» تعني 'dog' بالإنجليزية."),
        concept_q("What is the opposite of 'big'?",
                  "ما عكس كلمة «big»؟",
                  ["large", "huge", "small", "tall"],
                  2, "opposites",
                  "The opposite of big is a word for something tiny.",
                  "عكس كلمة «big» كلمة تعني شيئاً صغيراً جداً.",
                  "'small' is the opposite of 'big'.",
                  "كلمة «small» هي عكس كلمة «big»."),
        concept_q("What does the word 'apple' mean in Arabic?",
                  "ما معنى كلمة «apple» بالعربية؟",
                  ["خبز", "تفاح", "حليب", "بيض"],
                  1, "word_meaning",
                  "It is a red fruit that grows on a tree.",
                  "إنها فاكهة حمراء تنمو على شجرة.",
                  "'apple' means «تفاح» in Arabic.",
                  "كلمة «apple» تعني «تفاح» بالعربية."),
        concept_q("What does the Arabic word «أحمر» mean in English?",
                  "ما معنى الكلمة العربية «أحمر» بالإنجليزية؟",
                  ["blue", "green", "yellow", "red"],
                  3, "word_meaning",
                  "It is the colour of a ripe tomato.",
                  "إنه لون الطماطم الناضجة.",
                  "«أحمر» means 'red' in English.",
                  "«أحمر» تعني 'red' بالإنجليزية."),
        concept_q("What is the opposite of 'day'?",
                  "ما عكس كلمة «day»؟",
                  ["morning", "night", "light", "sun"],
                  1, "opposites",
                  "Day is bright and night is dark.",
                  "النهار مضيء والليل مظلم.",
                  "'night' is the opposite of 'day'.",
                  "كلمة «night» هي عكس كلمة «day»."),
    ], ["word_meaning", "opposites"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do we learn opposites?",
                  "لماذا نتعلم الأضداد؟",
                  ["To describe things clearly", "To make words longer",
                   "To hide meanings", "To count faster"],
                  0, "word_reasoning",
                  "Opposites help us say exactly what we mean.",
                  "الأضداد تساعدنا على قول ما نعنيه بدقة.",
                  "Opposites help us describe things clearly — big or small, hot or cold.",
                  "الأضداد تساعدنا على وصف الأشياء بوضوح — كبير أو صغير، حار أو بارد."),
        concept_q("Why is 'dog' the right English word for «كلب»?",
                  "لماذا كلمة «dog» هي الكلمة الإنجليزية الصحيحة لكلمة «كلب»؟",
                  ["It is the longest word", "It is the word English speakers use",
                   "It starts with D", "It has 3 letters"],
                  1, "word_reasoning",
                  "Each language has its own word for the same animal.",
                  "لكل لغة كلمتها الخاصة لنفس الحيوان.",
                  "'dog' is the word English speakers use for «كلب».",
                  "كلمة «dog» هي الكلمة التي يستخدمها الناطقون بالإنجليزية لكلمة «كلب»."),
        concept_q("Why are 'hot' and 'cold' opposites?",
                  "لماذا كلمتا «hot» و «cold» متضادتان؟",
                  ["They rhyme", "They mean very different things",
                   "They start with the same letter", "They are both animals"],
                  1, "word_reasoning",
                  "Opposites mean the most different things.",
                  "الأضداد تعني أشياء مختلفة تماماً.",
                  "'hot' and 'cold' mean very different things — that is what makes them opposites.",
                  "كلمتا «hot» و «cold» تعنيان شيئين مختلفين تماماً — وهذا ما يجعلهما متضادتين."),
        concept_q("Why does 'apple' start with A?",
                  "لماذا تبدأ كلمة «apple» بالحرف A؟",
                  ["Because it is red", "Because it is a fruit",
                   "Because its first letter is A", "Because it is sweet"],
                  2, "word_reasoning",
                  "Look at the first letter of 'apple'.",
                  "انظر إلى الحرف الأول من كلمة «apple».",
                  "'apple' starts with A because its first letter is A.",
                  "كلمة «apple» تبدأ بالحرف A لأن حرفها الأول هو A."),
    ], ["word_reasoning"])

    # Consonants: bird 3/4, moon 2/4, sun 2/3.
    s07 = puzzle_stage(r, 7, consonant_pairs(["bird", "moon", "sun"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many quarters of the letters in 'bird' are consonants?",
                                 "كم ربعاً من حروف كلمة «bird» حروف ساكنة؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "'bird' has 4 letters: 1 vowel (i) and 3 consonants (b, r, d). "
                           "'moon' has 4 letters: 2 vowels (o, o) and 2 consonants (m, n). "
                           "'sun' has 3 letters: 1 vowel (u) and 2 consonants (s, n). "
                           "Match the fractions, then answer the question.",
                           "كلمة «bird» فيها 4 حروف: حرف علّة واحد (i) و3 حروف ساكنة (b و r و d). "
                           "وكلمة «moon» فيها 4 حروف: حرفا علّة (o و o) وحرفان ساكنان (m و n). "
                           "وكلمة «sun» فيها 3 حروف: حرف علّة واحد (u) وحرفان ساكنان (s و n). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", "cat", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 320.0,
                    "Catch the multiples of 3! The word 'cat' has 3 letters.",
                    "اجمع مضاعفات العدد 3! كلمة «cat» فيها 3 حروف.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("What does the Arabic word «كلب» mean in English?",
                  "ما معنى الكلمة العربية «كلب» بالإنجليزية؟",
                  ["dog", "cat", "bird", "fish"],
                  0, "word_meaning",
                  "It is the animal that barks.",
                  "إنه الحيوان الذي ينبح.",
                  "«كلب» means 'dog' in English.",
                  "«كلب» تعني 'dog' بالإنجليزية."),
        concept_q("What is the opposite of 'hot'?",
                  "ما عكس كلمة «hot»؟",
                  ["warm", "cold", "sunny", "bright"],
                  1, "opposites",
                  "Think of ice — it is the opposite of hot.",
                  "فكّر في الثلج — إنه عكس الحار.",
                  "'cold' is the opposite of 'hot'.",
                  "كلمة «cold» هي عكس كلمة «hot»."),
        concept_q("What does the word 'apple' mean in Arabic?",
                  "ما معنى كلمة «apple» بالعربية؟",
                  ["تفاح", "خبز", "حليب", "بيض"],
                  0, "word_meaning",
                  "It is a red fruit that grows on a tree.",
                  "إنها فاكهة حمراء تنمو على شجرة.",
                  "'apple' means «تفاح» in Arabic.",
                  "كلمة «apple» تعني «تفاح» بالعربية."),
        concept_q("What does the Arabic word «أحمر» mean in English?",
                  "ما معنى الكلمة العربية «أحمر» بالإنجليزية؟",
                  ["red", "blue", "green", "yellow"],
                  0, "word_meaning",
                  "It is the colour of a ripe tomato.",
                  "إنه لون الطماطم الناضجة.",
                  "«أحمر» means 'red' in English.",
                  "«أحمر» تعني 'red' بالإنجليزية."),
        concept_q("What is the opposite of 'day'?",
                  "ما عكس كلمة «day»؟",
                  ["night", "morning", "light", "sun"],
                  0, "opposites",
                  "Day is bright and night is dark.",
                  "النهار مضيء والليل مظلم.",
                  "'night' is the opposite of 'day'.",
                  "كلمة «night» هي عكس كلمة «day»."),
        concept_q("Why do we learn opposites?",
                  "لماذا نتعلم الأضداد؟",
                  ["To make words longer", "To describe things clearly",
                   "To hide meanings", "To count faster"],
                  1, "word_reasoning",
                  "Opposites help us say exactly what we mean.",
                  "الأضداد تساعدنا على قول ما نعنيه بدقة.",
                  "Opposites help us describe things clearly — big or small, hot or cold.",
                  "الأضداد تساعدنا على وصف الأشياء بوضوح — كبير أو صغير، حار أو بارد."),
    ], ["word_meaning", "opposites", "word_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("What does the Arabic word «صغير» mean in English?",
                  "ما معنى الكلمة العربية «صغير» بالإنجليزية؟",
                  ["big", "small", "tall", "long"],
                  1, "word_meaning",
                  "It is the opposite of «كبير».",
                  "إنها عكس كلمة «كبير».",
                  "«صغير» means 'small' in English.",
                  "«صغير» تعني 'small' بالإنجليزية."),
        concept_q("What is the opposite of 'big'?",
                  "ما عكس كلمة «big»؟",
                  ["large", "small", "huge", "tall"],
                  1, "opposites",
                  "The opposite of big is a word for something tiny.",
                  "عكس كلمة «big» كلمة تعني شيئاً صغيراً جداً.",
                  "'small' is the opposite of 'big'.",
                  "كلمة «small» هي عكس كلمة «big»."),
        concept_q("What does the Arabic word «كلب» mean in English?",
                  "ما معنى الكلمة العربية «كلب» بالإنجليزية؟",
                  ["cat", "bird", "dog", "fish"],
                  2, "word_meaning",
                  "It is the animal that barks.",
                  "إنه الحيوان الذي ينبح.",
                  "«كلب» means 'dog' in English.",
                  "«كلب» تعني 'dog' بالإنجليزية."),
        concept_q("Which animal says 'meow'?",
                  "أي حيوان يقول «مواء»؟",
                  ["dog", "cat", "bird", "fish"],
                  1, "word_meaning",
                  "It is a small animal that purrs and likes milk.",
                  "إنه حيوان صغير يخرخر ويحب الحليب.",
                  "A cat says 'meow'.",
                  "القطة تقول «مواء»."),
        concept_q("What is the opposite of 'hot'?",
                  "ما عكس كلمة «hot»؟",
                  ["cold", "warm", "sunny", "bright"],
                  0, "opposites",
                  "Think of ice — it is the opposite of hot.",
                  "فكّر في الثلج — إنه عكس الحار.",
                  "'cold' is the opposite of 'hot'.",
                  "كلمة «cold» هي عكس كلمة «hot»."),
        concept_q("What does the word 'apple' mean in Arabic?",
                  "ما معنى كلمة «apple» بالعربية؟",
                  ["خبز", "حليب", "تفاح", "بيض"],
                  2, "word_meaning",
                  "It is a red fruit that grows on a tree.",
                  "إنها فاكهة حمراء تنمو على شجرة.",
                  "'apple' means «تفاح» in Arabic.",
                  "كلمة «apple» تعني «تفاح» بالعربية."),
    ], ["word_meaning", "opposites"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    s01 = quiz_stage(r, 1, [
        concept_q("Which word rhymes with 'cat'?",
                  "أي كلمة لها نفس القافية مع كلمة «cat»؟",
                  ["hat", "dog", "sun", "red"],
                  0, "rhymes",
                  "Rhyming words end with the same sound — 'cat' ends with 'at'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «cat» تنتهي بصوت «at».",
                  "'hat' rhymes with 'cat' — both end with 'at'.",
                  "كلمة «hat» لها نفس قافية «cat» — كلتاهما تنتهي بـ «at»."),
        concept_q("Which word rhymes with 'dog'?",
                  "أي كلمة لها نفس القافية مع كلمة «dog»؟",
                  ["frog", "cat", "bird", "fish"],
                  0, "rhymes",
                  "Rhyming words end with the same sound — 'dog' ends with 'og'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «dog» تنتهي بصوت «og».",
                  "'frog' rhymes with 'dog' — both end with 'og'.",
                  "كلمة «frog» لها نفس قافية «dog» — كلتاهما تنتهي بـ «og»."),
        concept_q("Which word rhymes with 'sun'?",
                  "أي كلمة لها نفس القافية مع كلمة «sun»؟",
                  ["fun", "cat", "dog", "red"],
                  0, "rhymes",
                  "Rhyming words end with the same sound — 'sun' ends with 'un'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «sun» تنتهي بصوت «un».",
                  "'fun' rhymes with 'sun' — both end with 'un'.",
                  "كلمة «fun» لها نفس قافية «sun» — كلتاهما تنتهي بـ «un»."),
        concept_q("Which word rhymes with 'night'?",
                  "أي كلمة لها نفس القافية مع كلمة «night»؟",
                  ["light", "dark", "day", "cold"],
                  0, "rhymes",
                  "Rhyming words end with the same sound — 'night' ends with 'ight'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «night» تنتهي بصوت «ight».",
                  "'light' rhymes with 'night' — both end with 'ight'.",
                  "كلمة «light» لها نفس قافية «night» — كلتاهما تنتهي بـ «ight»."),
    ], ["rhymes"])

    # Vowels: hat 1/3, frog 1/4, night 1/5, bee 2/3.
    s02 = puzzle_stage(r, 2, vowel_pairs(["hat", "frog", "night", "bee"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'hat' has 3 letters and 1 vowel. "
                           "'frog' has 4 letters and 1 vowel. "
                           "'night' has 5 letters and 1 vowel. "
                           "'bee' has 3 letters and 2 vowels. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «hat» فيها 3 حروف وحرف علّة واحد. "
                           "وكلمة «frog» فيها 4 حروف وحرف علّة واحد. "
                           "وكلمة «night» فيها 5 حروف وحرف علّة واحد. "
                           "وكلمة «bee» فيها 3 حروف وحرفا علّة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Which word is in the '-at' family, like 'cat'?",
                  "أي كلمة من عائلة «-at» مثل كلمة «cat»؟",
                  ["hat", "dog", "sun", "fish"],
                  0, "word_families",
                  "Words in the '-at' family all end with 'at'.",
                  "كلمات عائلة «-at» كلها تنتهي بـ «at».",
                  "'hat' is in the '-at' family — hat, cat, bat, mat.",
                  "كلمة «hat» من عائلة «-at» — hat و cat و bat و mat."),
        concept_q("Which word is in the '-og' family, like 'dog'?",
                  "أي كلمة من عائلة «-og» مثل كلمة «dog»؟",
                  ["log", "cat", "sun", "red"],
                  0, "word_families",
                  "Words in the '-og' family all end with 'og'.",
                  "كلمات عائلة «-og» كلها تنتهي بـ «og».",
                  "'log' is in the '-og' family — dog, frog, log.",
                  "كلمة «log» من عائلة «-og» — dog و frog و log."),
        concept_q("Which word is in the '-un' family, like 'sun'?",
                  "أي كلمة من عائلة «-un» مثل كلمة «sun»؟",
                  ["run", "cat", "dog", "red"],
                  0, "word_families",
                  "Words in the '-un' family all end with 'un'.",
                  "كلمات عائلة «-un» كلها تنتهي بـ «un».",
                  "'run' is in the '-un' family — sun, fun, run.",
                  "كلمة «run» من عائلة «-un» — sun و fun و run."),
        concept_q("Which word is in the '-all' family, like 'ball'?",
                  "أي كلمة من عائلة «-all» مثل كلمة «ball»؟",
                  ["tall", "cat", "dog", "sun"],
                  0, "word_families",
                  "Words in the '-all' family all end with 'all'.",
                  "كلمات عائلة «-all» كلها تنتهي بـ «all».",
                  "'tall' is in the '-all' family — ball, tall, fall.",
                  "كلمة «tall» من عائلة «-all» — ball و tall و fall."),
    ], ["word_families"])

    s04 = run_stage(r, 4, "multiple_of_5", "night", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    5, 290.0,
                    "Catch the multiples of 5! The word 'night' has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة «night» فيها 5 حروف.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which word rhymes with 'cat'?",
                  "أي كلمة لها نفس القافية مع كلمة «cat»؟",
                  ["dog", "hat", "sun", "red"],
                  1, "rhymes",
                  "Rhyming words end with the same sound — 'cat' ends with 'at'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «cat» تنتهي بصوت «at».",
                  "'hat' rhymes with 'cat' — both end with 'at'.",
                  "كلمة «hat» لها نفس قافية «cat» — كلتاهما تنتهي بـ «at»."),
        concept_q("Which word rhymes with 'dog'?",
                  "أي كلمة لها نفس القافية مع كلمة «dog»؟",
                  ["cat", "frog", "bird", "fish"],
                  1, "rhymes",
                  "Rhyming words end with the same sound — 'dog' ends with 'og'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «dog» تنتهي بصوت «og».",
                  "'frog' rhymes with 'dog' — both end with 'og'.",
                  "كلمة «frog» لها نفس قافية «dog» — كلتاهما تنتهي بـ «og»."),
        concept_q("Which word is in the '-at' family, like 'cat'?",
                  "أي كلمة من عائلة «-at» مثل كلمة «cat»؟",
                  ["dog", "sun", "hat", "fish"],
                  2, "word_families",
                  "Words in the '-at' family all end with 'at'.",
                  "كلمات عائلة «-at» كلها تنتهي بـ «at».",
                  "'hat' is in the '-at' family — hat, cat, bat, mat.",
                  "كلمة «hat» من عائلة «-at» — hat و cat و bat و mat."),
        concept_q("Which word rhymes with 'sun'?",
                  "أي كلمة لها نفس القافية مع كلمة «sun»؟",
                  ["cat", "dog", "fun", "red"],
                  2, "rhymes",
                  "Rhyming words end with the same sound — 'sun' ends with 'un'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «sun» تنتهي بصوت «un».",
                  "'fun' rhymes with 'sun' — both end with 'un'.",
                  "كلمة «fun» لها نفس قافية «sun» — كلتاهما تنتهي بـ «un»."),
        concept_q("Which word is in the '-un' family, like 'sun'?",
                  "أي كلمة من عائلة «-un» مثل كلمة «sun»؟",
                  ["cat", "dog", "red", "run"],
                  3, "word_families",
                  "Words in the '-un' family all end with 'un'.",
                  "كلمات عائلة «-un» كلها تنتهي بـ «un».",
                  "'run' is in the '-un' family — sun, fun, run.",
                  "كلمة «run» من عائلة «-un» — sun و fun و run."),
    ], ["rhymes", "word_families"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do rhyming words help us learn to read?",
                  "لماذا تساعدنا الكلمات المتقافية على تعلم القراءة؟",
                  ["They sound alike at the end, so we spot the pattern",
                   "They are always long words",
                   "They start with the same letter",
                   "They mean the same thing"],
                  0, "word_reasoning",
                  "Rhymes make a pattern our ears can hear.",
                  "القوافي تصنع نمطاً تسمعه آذاننا.",
                  "Rhyming words sound alike at the end, so we spot the pattern and read new words faster.",
                  "الكلمات المتقافية تتشابه في النهاية، فنلاحظ النمط ونقرأ الكلمات الجديدة أسرع."),
        concept_q("Why do 'cat' and 'hat' rhyme?",
                  "لماذا تتقافى كلمتا «cat» و «hat»؟",
                  ["They both end with 'at'", "They both start with the same letter",
                   "They are both animals", "They are both long words"],
                  0, "word_reasoning",
                  "Listen to the ending of each word.",
                  "استمع إلى نهاية كل كلمة.",
                  "'cat' and 'hat' rhyme because they both end with 'at'.",
                  "كلمتا «cat» و «hat» تتقافيان لأنهما تنتهيان بـ «at»."),
        concept_q("Why does 'dog' not rhyme with 'cat'?",
                  "لماذا لا تتقافى كلمة «dog» مع كلمة «cat»؟",
                  ["They end with different sounds", "They are different lengths",
                   "They start with different letters", "They are both animals"],
                  0, "word_reasoning",
                  "Rhymes must end with the same sound.",
                  "يجب أن تنتهي القوافي بنفس الصوت.",
                  "'dog' ends with 'og' and 'cat' ends with 'at' — different sounds, so they do not rhyme.",
                  "كلمة «dog» تنتهي بـ «og» وكلمة «cat» تنتهي بـ «at» — صوتان مختلفان، فلا تتقافيان."),
        concept_q("Why do we learn word families like '-at'?",
                  "لماذا نتعلم عائلات الكلمات مثل «-at»؟",
                  ["One pattern helps us read many words", "It makes words longer",
                   "It hides the meaning", "It changes the first letter"],
                  0, "word_reasoning",
                  "One pattern unlocks a whole family of words.",
                  "نمط واحد يفتح عائلة كاملة من الكلمات.",
                  "Learning '-at' helps us read cat, hat, bat and mat — one pattern, many words.",
                  "تعلّم «-at» يساعدنا على قراءة cat و hat و bat و mat — نمط واحد وكلمات كثيرة."),
    ], ["word_reasoning"])

    # Consonants: frog 3/4, school 4/6, sun 2/3.
    s07 = puzzle_stage(r, 7, consonant_pairs(["frog", "school", "sun"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many sixths of the letters in 'school' are consonants?",
                                 "كم سُدساً من حروف كلمة «school» حروف ساكنة؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "'frog' has 4 letters: 1 vowel (o) and 3 consonants (f, r, g). "
                           "'school' has 6 letters: 2 vowels (o, o) and 4 consonants (s, c, h, l). "
                           "'sun' has 3 letters: 1 vowel (u) and 2 consonants (s, n). "
                           "Match the fractions, then answer the question.",
                           "كلمة «frog» فيها 4 حروف: حرف علّة واحد (o) و3 حروف ساكنة (f و r و g). "
                           "وكلمة «school» فيها 6 حروف: حرفا علّة (o و o) و4 حروف ساكنة (s و c و h و l). "
                           "وكلمة «sun» فيها 3 حروف: حرف علّة واحد (u) وحرفان ساكنان (s و n). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", "frog", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],
                    5, 330.0,
                    "Catch the even numbers! The word 'frog' has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة «frog» فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which word rhymes with 'cat'?",
                  "أي كلمة لها نفس القافية مع كلمة «cat»؟",
                  ["hat", "dog", "sun", "red"],
                  0, "rhymes",
                  "Rhyming words end with the same sound — 'cat' ends with 'at'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «cat» تنتهي بصوت «at».",
                  "'hat' rhymes with 'cat' — both end with 'at'.",
                  "كلمة «hat» لها نفس قافية «cat» — كلتاهما تنتهي بـ «at»."),
        concept_q("Which word rhymes with 'night'?",
                  "أي كلمة لها نفس القافية مع كلمة «night»؟",
                  ["dark", "light", "day", "cold"],
                  1, "rhymes",
                  "Rhyming words end with the same sound — 'night' ends with 'ight'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «night» تنتهي بصوت «ight».",
                  "'light' rhymes with 'night' — both end with 'ight'.",
                  "كلمة «light» لها نفس قافية «night» — كلتاهما تنتهي بـ «ight»."),
        concept_q("Which word is in the '-og' family, like 'dog'?",
                  "أي كلمة من عائلة «-og» مثل كلمة «dog»؟",
                  ["cat", "log", "sun", "red"],
                  1, "word_families",
                  "Words in the '-og' family all end with 'og'.",
                  "كلمات عائلة «-og» كلها تنتهي بـ «og».",
                  "'log' is in the '-og' family — dog, frog, log.",
                  "كلمة «log» من عائلة «-og» — dog و frog و log."),
        concept_q("Which word rhymes with 'sun'?",
                  "أي كلمة لها نفس القافية مع كلمة «sun»؟",
                  ["fun", "cat", "dog", "red"],
                  0, "rhymes",
                  "Rhyming words end with the same sound — 'sun' ends with 'un'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «sun» تنتهي بصوت «un».",
                  "'fun' rhymes with 'sun' — both end with 'un'.",
                  "كلمة «fun» لها نفس قافية «sun» — كلتاهما تنتهي بـ «un»."),
        concept_q("Which word is in the '-all' family, like 'ball'?",
                  "أي كلمة من عائلة «-all» مثل كلمة «ball»؟",
                  ["cat", "dog", "tall", "sun"],
                  2, "word_families",
                  "Words in the '-all' family all end with 'all'.",
                  "كلمات عائلة «-all» كلها تنتهي بـ «all».",
                  "'tall' is in the '-all' family — ball, tall, fall.",
                  "كلمة «tall» من عائلة «-all» — ball و tall و fall."),
        concept_q("Why do 'cat' and 'hat' rhyme?",
                  "لماذا تتقافى كلمتا «cat» و «hat»؟",
                  ["They both start with the same letter", "They both end with 'at'",
                   "They are both animals", "They are both long words"],
                  1, "word_reasoning",
                  "Listen to the ending of each word.",
                  "استمع إلى نهاية كل كلمة.",
                  "'cat' and 'hat' rhyme because they both end with 'at'.",
                  "كلمتا «cat» و «hat» تتقافيان لأنهما تنتهيان بـ «at»."),
    ], ["rhymes", "word_families", "word_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which word rhymes with 'dog'?",
                  "أي كلمة لها نفس القافية مع كلمة «dog»؟",
                  ["cat", "bird", "frog", "fish"],
                  2, "rhymes",
                  "Rhyming words end with the same sound — 'dog' ends with 'og'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «dog» تنتهي بصوت «og».",
                  "'frog' rhymes with 'dog' — both end with 'og'.",
                  "كلمة «frog» لها نفس قافية «dog» — كلتاهما تنتهي بـ «og»."),
        concept_q("Which word is in the '-at' family, like 'cat'?",
                  "أي كلمة من عائلة «-at» مثل كلمة «cat»؟",
                  ["dog", "hat", "sun", "fish"],
                  1, "word_families",
                  "Words in the '-at' family all end with 'at'.",
                  "كلمات عائلة «-at» كلها تنتهي بـ «at».",
                  "'hat' is in the '-at' family — hat, cat, bat, mat.",
                  "كلمة «hat» من عائلة «-at» — hat و cat و bat و mat."),
        concept_q("Which word rhymes with 'night'?",
                  "أي كلمة لها نفس القافية مع كلمة «night»؟",
                  ["light", "dark", "day", "cold"],
                  0, "rhymes",
                  "Rhyming words end with the same sound — 'night' ends with 'ight'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «night» تنتهي بصوت «ight».",
                  "'light' rhymes with 'night' — both end with 'ight'.",
                  "كلمة «light» لها نفس قافية «night» — كلتاهما تنتهي بـ «ight»."),
        concept_q("Which word is in the '-un' family, like 'sun'?",
                  "أي كلمة من عائلة «-un» مثل كلمة «sun»؟",
                  ["cat", "run", "dog", "red"],
                  1, "word_families",
                  "Words in the '-un' family all end with 'un'.",
                  "كلمات عائلة «-un» كلها تنتهي بـ «un».",
                  "'run' is in the '-un' family — sun, fun, run.",
                  "كلمة «run» من عائلة «-un» — sun و fun و run."),
        concept_q("Which word rhymes with 'cat'?",
                  "أي كلمة لها نفس القافية مع كلمة «cat»؟",
                  ["dog", "sun", "hat", "red"],
                  2, "rhymes",
                  "Rhyming words end with the same sound — 'cat' ends with 'at'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «cat» تنتهي بصوت «at».",
                  "'hat' rhymes with 'cat' — both end with 'at'.",
                  "كلمة «hat» لها نفس قافية «cat» — كلتاهما تنتهي بـ «at»."),
        concept_q("Why do we learn word families like '-at'?",
                  "لماذا نتعلم عائلات الكلمات مثل «-at»؟",
                  ["It makes words longer", "One pattern helps us read many words",
                   "It hides the meaning", "It changes the first letter"],
                  1, "word_reasoning",
                  "One pattern unlocks a whole family of words.",
                  "نمط واحد يفتح عائلة كاملة من الكلمات.",
                  "Learning '-at' helps us read cat, hat, bat and mat — one pattern, many words.",
                  "تعلّم «-at» يساعدنا على قراءة cat و hat و bat و mat — نمط واحد وكلمات كثيرة."),
    ], ["rhymes", "word_families", "word_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    s01 = quiz_stage(r, 1, [
        concept_q("Which sentence is in the right order?",
                  "أي جملة مرتبة ترتيباً صحيحاً؟",
                  ["The cat sat on the mat.", "Cat the sat mat on the.",
                   "Sat cat the mat on.", "The mat cat on sat."],
                  0, "sentence_building",
                  "A sentence starts with who, then what they do.",
                  "الجملة تبدأ بمن، ثم بما يفعله.",
                  "'The cat sat on the mat.' is in the right order: who (the cat), what (sat), where (on the mat).",
                  "جملة «The cat sat on the mat.» مرتبة ترتيباً صحيحاً: من (the cat)، وماذا (sat)، وأين (on the mat)."),
        concept_q("In the sentence 'Sara reads a book', who reads?",
                  "في جملة «Sara reads a book»، من يقرأ؟",
                  ["Sara", "reads", "a book", "book"],
                  0, "sentence_building",
                  "Who does the action? Look at the first word.",
                  "من يقوم بالفعل؟ انظر إلى الكلمة الأولى.",
                  "Sara reads — Sara is the one who does the action.",
                  "سارة هي التي تقرأ — سارة هي من يقوم بالفعل."),
        concept_q("Which sentence starts with a capital letter?",
                  "أي جملة تبدأ بحرف كبير؟",
                  ["the dog runs.", "The dog runs.", "dog the runs.", "runs dog the."],
                  1, "sentence_building",
                  "A sentence always starts with a capital letter.",
                  "الجملة تبدأ دائماً بحرف كبير.",
                  "'The dog runs.' starts with a capital T.",
                  "جملة «The dog runs.» تبدأ بحرف T كبير."),
        concept_q("Which sentence ends with a full stop?",
                  "أي جملة تنتهي بنقطة؟",
                  ["The sun is hot", "The sun is hot.", "sun the is hot", "The sun hot is"],
                  1, "sentence_building",
                  "A full stop is the small dot at the end of a sentence.",
                  "النقطة هي النقطة الصغيرة في نهاية الجملة.",
                  "'The sun is hot.' ends with a full stop.",
                  "جملة «The sun is hot.» تنتهي بنقطة."),
    ], ["sentence_building"])

    # Vowels: cat 1/3, runs 1/4, story 1/5, moon 2/4.
    s02 = puzzle_stage(r, 2, vowel_pairs(["cat", "runs", "story", "moon"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'cat' has 3 letters and 1 vowel. "
                           "'runs' has 4 letters and 1 vowel. "
                           "'story' has 5 letters and 1 vowel. "
                           "'moon' has 4 letters and 2 vowels. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «cat» فيها 3 حروف وحرف علّة واحد. "
                           "وكلمة «runs» فيها 4 حروف وحرف علّة واحد. "
                           "وكلمة «story» فيها 5 حروف وحرف علّة واحد. "
                           "وكلمة «moon» فيها 4 حروف وحرفا علّة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Where does the story happen in 'Omar plays in the garden'?",
                  "أين تدور القصة في جملة «Omar plays in the garden»؟",
                  ["In the garden", "In the sea", "In the sky", "In the school"],
                  0, "sentence_building",
                  "Where does Omar play? Look at the end of the sentence.",
                  "أين يلعب عمر؟ انظر إلى نهاية الجملة.",
                  "Omar plays in the garden — that is where the story happens.",
                  "عمر يلعب في الحديقة — هذا هو مكان القصة."),
        concept_q("Which sentence tells us what happened?",
                  "أي جملة تخبرنا بما حدث؟",
                  ["The bird sang a song.", "Bird the song.",
                   "Sang bird the.", "The song bird."],
                  0, "sentence_building",
                  "A real sentence has a who and a what.",
                  "الجملة الحقيقية فيها من وماذا.",
                  "'The bird sang a song.' is a full sentence: the bird (who) sang (what).",
                  "جملة «The bird sang a song.» جملة كاملة: الطائر (من) غنّى (ماذا)."),
        concept_q("Which word tells us WHO in 'Lina drinks milk'?",
                  "أي كلمة تخبرنا بمن في جملة «Lina drinks milk»؟",
                  ["Lina", "drinks", "milk", "the"],
                  0, "sentence_building",
                  "Who drinks the milk?",
                  "من يشرب الحليب؟",
                  "Lina is the who — she drinks the milk.",
                  "لينا هي «من» — هي التي تشرب الحليب."),
        concept_q("Put the words in order: 'like / I / apples'.",
                  "رتّب الكلمات: «like / I / apples».",
                  ["I like apples.", "Apples I like.", "Like apples I.", "I apples like."],
                  0, "sentence_building",
                  "Start with I, then the action, then the thing.",
                  "ابدأ بـ I، ثم الفعل، ثم الشيء.",
                  "'I like apples.' — I (who), like (what), apples (thing).",
                  "«I like apples.» — أنا (من)، أحب (ماذا)، التفاح (الشيء)."),
    ], ["sentence_building"])

    s04 = run_stage(r, 4, "multiple_of_3", "dog", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    5, 300.0,
                    "Catch the multiples of 3! The word 'dog' has 3 letters.",
                    "اجمع مضاعفات العدد 3! كلمة «dog» فيها 3 حروف.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which sentence is in the right order?",
                  "أي جملة مرتبة ترتيباً صحيحاً؟",
                  ["Cat the sat mat on the.", "The cat sat on the mat.",
                   "Sat cat the mat on.", "The mat cat on sat."],
                  1, "sentence_building",
                  "A sentence starts with who, then what they do.",
                  "الجملة تبدأ بمن، ثم بما يفعله.",
                  "'The cat sat on the mat.' is in the right order: who (the cat), what (sat), where (on the mat).",
                  "جملة «The cat sat on the mat.» مرتبة ترتيباً صحيحاً: من (the cat)، وماذا (sat)، وأين (on the mat)."),
        concept_q("In the sentence 'Sara reads a book', who reads?",
                  "في جملة «Sara reads a book»، من يقرأ؟",
                  ["reads", "Sara", "a book", "book"],
                  1, "sentence_building",
                  "Who does the action? Look at the first word.",
                  "من يقوم بالفعل؟ انظر إلى الكلمة الأولى.",
                  "Sara reads — Sara is the one who does the action.",
                  "سارة هي التي تقرأ — سارة هي من يقوم بالفعل."),
        concept_q("Which sentence starts with a capital letter?",
                  "أي جملة تبدأ بحرف كبير؟",
                  ["the dog runs.", "dog the runs.", "The dog runs.", "runs dog the."],
                  2, "sentence_building",
                  "A sentence always starts with a capital letter.",
                  "الجملة تبدأ دائماً بحرف كبير.",
                  "'The dog runs.' starts with a capital T.",
                  "جملة «The dog runs.» تبدأ بحرف T كبير."),
        concept_q("Which sentence ends with a full stop?",
                  "أي جملة تنتهي بنقطة؟",
                  ["The sun is hot", "sun the is hot", "The sun hot is", "The sun is hot."],
                  3, "sentence_building",
                  "A full stop is the small dot at the end of a sentence.",
                  "النقطة هي النقطة الصغيرة في نهاية الجملة.",
                  "'The sun is hot.' ends with a full stop.",
                  "جملة «The sun is hot.» تنتهي بنقطة."),
        concept_q("Where does the story happen in 'Omar plays in the garden'?",
                  "أين تدور القصة في جملة «Omar plays in the garden»؟",
                  ["In the sea", "In the garden", "In the sky", "In the school"],
                  1, "sentence_building",
                  "Where does Omar play? Look at the end of the sentence.",
                  "أين يلعب عمر؟ انظر إلى نهاية الجملة.",
                  "Omar plays in the garden — that is where the story happens.",
                  "عمر يلعب في الحديقة — هذا هو مكان القصة."),
    ], ["sentence_building"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why does word order matter in a sentence?",
                  "لماذا يهم ترتيب الكلمات في الجملة؟",
                  ["The order tells us who does what", "It makes the sentence longer",
                   "It makes words prettier", "It hides the meaning"],
                  0, "sentence_reasoning",
                  "Mixed-up words cannot tell a story.",
                  "الكلمات المختلطة لا تستطيع أن تحكي قصة.",
                  "Word order tells us who does what — 'The cat sat' is clear, 'Sat cat the' is not.",
                  "ترتيب الكلمات يخبرنا من يفعل ماذا — جملة «The cat sat» واضحة، أما «Sat cat the» فليست كذلك."),
        concept_q("Why do we start a sentence with a capital letter?",
                  "لماذا نبدأ الجملة بحرف كبير؟",
                  ["To show a new sentence is starting", "To make the sentence longer",
                   "To hide the words", "To start a new word"],
                  0, "sentence_reasoning",
                  "A capital letter is a sign that tells the reader something is beginning.",
                  "الحرف الكبير علامة تخبر القارئ أن شيئاً ما يبدأ.",
                  "A capital letter shows the reader that a new sentence is starting.",
                  "الحرف الكبير يُظهر للقارئ أن جملة جديدة تبدأ."),
        concept_q("Why do we put a full stop at the end of a sentence?",
                  "لماذا نضع نقطة في نهاية الجملة؟",
                  ["To show the sentence is finished", "To make the sentence longer",
                   "To hide the words", "To start a new word"],
                  0, "sentence_reasoning",
                  "A full stop is a sign that tells the reader the sentence is done.",
                  "النقطة علامة تخبر القارئ أن الجملة انتهت.",
                  "A full stop shows the reader that the sentence is finished.",
                  "النقطة تُظهر للقارئ أن الجملة انتهت."),
        concept_q("Why do we ask 'who', 'what' and 'where' about a story?",
                  "لماذا نسأل «من» و«ماذا» و«أين» عن القصة؟",
                  ["To understand what happens in it", "To make the story longer",
                   "To count the words", "To change the ending"],
                  0, "sentence_reasoning",
                  "These questions help us follow the story.",
                  "هذه الأسئلة تساعدنا على متابعة القصة.",
                  "Asking who, what and where helps us understand what happens in the story.",
                  "سؤال «من» و«ماذا» و«أين» يساعدنا على فهم ما يحدث في القصة."),
    ], ["sentence_reasoning"])

    # Consonants: runs 3/4, moon 2/4, school 4/6.
    s07 = puzzle_stage(r, 7, consonant_pairs(["runs", "moon", "school"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many sixths of the letters in 'school' are consonants?",
                                 "كم سُدساً من حروف كلمة «school» حروف ساكنة؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "'runs' has 4 letters: 1 vowel (u) and 3 consonants (r, n, s). "
                           "'moon' has 4 letters: 2 vowels (o, o) and 2 consonants (m, n). "
                           "'school' has 6 letters: 2 vowels (o, o) and 4 consonants (s, c, h, l). "
                           "Match the fractions, then answer the question.",
                           "كلمة «runs» فيها 4 حروف: حرف علّة واحد (u) و3 حروف ساكنة (r و n و s). "
                           "وكلمة «moon» فيها 4 حروف: حرفا علّة (o و o) وحرفان ساكنان (m و n). "
                           "وكلمة «school» فيها 6 حروف: حرفا علّة (o و o) و4 حروف ساكنة (s و c و h و l). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", "story", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    6, 340.0,
                    "Catch the multiples of 5! The word 'story' has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة «story» فيها 5 حروف.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which sentence is in the right order?",
                  "أي جملة مرتبة ترتيباً صحيحاً؟",
                  ["The cat sat on the mat.", "Cat the sat mat on the.",
                   "Sat cat the mat on.", "The mat cat on sat."],
                  0, "sentence_building",
                  "A sentence starts with who, then what they do.",
                  "الجملة تبدأ بمن، ثم بما يفعله.",
                  "'The cat sat on the mat.' is in the right order: who (the cat), what (sat), where (on the mat).",
                  "جملة «The cat sat on the mat.» مرتبة ترتيباً صحيحاً: من (the cat)، وماذا (sat)، وأين (on the mat)."),
        concept_q("Which sentence starts with a capital letter?",
                  "أي جملة تبدأ بحرف كبير؟",
                  ["the dog runs.", "The dog runs.", "dog the runs.", "runs dog the."],
                  1, "sentence_building",
                  "A sentence always starts with a capital letter.",
                  "الجملة تبدأ دائماً بحرف كبير.",
                  "'The dog runs.' starts with a capital T.",
                  "جملة «The dog runs.» تبدأ بحرف T كبير."),
        concept_q("Which sentence ends with a full stop?",
                  "أي جملة تنتهي بنقطة؟",
                  ["The sun is hot", "The sun is hot.", "sun the is hot", "The sun hot is"],
                  1, "sentence_building",
                  "A full stop is the small dot at the end of a sentence.",
                  "النقطة هي النقطة الصغيرة في نهاية الجملة.",
                  "'The sun is hot.' ends with a full stop.",
                  "جملة «The sun is hot.» تنتهي بنقطة."),
        concept_q("Where does the story happen in 'Omar plays in the garden'?",
                  "أين تدور القصة في جملة «Omar plays in the garden»؟",
                  ["In the garden", "In the sea", "In the sky", "In the school"],
                  0, "sentence_building",
                  "Where does Omar play? Look at the end of the sentence.",
                  "أين يلعب عمر؟ انظر إلى نهاية الجملة.",
                  "Omar plays in the garden — that is where the story happens.",
                  "عمر يلعب في الحديقة — هذا هو مكان القصة."),
        concept_q("Which word tells us WHO in 'Lina drinks milk'?",
                  "أي كلمة تخبرنا بمن في جملة «Lina drinks milk»؟",
                  ["drinks", "Lina", "milk", "the"],
                  1, "sentence_building",
                  "Who drinks the milk?",
                  "من يشرب الحليب؟",
                  "Lina is the who — she drinks the milk.",
                  "لينا هي «من» — هي التي تشرب الحليب."),
        concept_q("Why does word order matter in a sentence?",
                  "لماذا يهم ترتيب الكلمات في الجملة؟",
                  ["It makes the sentence longer", "The order tells us who does what",
                   "It makes words prettier", "It hides the meaning"],
                  1, "sentence_reasoning",
                  "Mixed-up words cannot tell a story.",
                  "الكلمات المختلطة لا تستطيع أن تحكي قصة.",
                  "Word order tells us who does what — 'The cat sat' is clear, 'Sat cat the' is not.",
                  "ترتيب الكلمات يخبرنا من يفعل ماذا — جملة «The cat sat» واضحة، أما «Sat cat the» فليست كذلك."),
    ], ["sentence_building", "sentence_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Put the words in order: 'like / I / apples'.",
                  "رتّب الكلمات: «like / I / apples».",
                  ["Apples I like.", "I like apples.", "Like apples I.", "I apples like."],
                  1, "sentence_building",
                  "Start with I, then the action, then the thing.",
                  "ابدأ بـ I، ثم الفعل، ثم الشيء.",
                  "'I like apples.' — I (who), like (what), apples (thing).",
                  "«I like apples.» — أنا (من)، أحب (ماذا)، التفاح (الشيء)."),
        concept_q("In the sentence 'Sara reads a book', who reads?",
                  "في جملة «Sara reads a book»، من يقرأ؟",
                  ["Sara", "reads", "a book", "book"],
                  0, "sentence_building",
                  "Who does the action? Look at the first word.",
                  "من يقوم بالفعل؟ انظر إلى الكلمة الأولى.",
                  "Sara reads — Sara is the one who does the action.",
                  "سارة هي التي تقرأ — سارة هي من يقوم بالفعل."),
        concept_q("Which sentence tells us what happened?",
                  "أي جملة تخبرنا بما حدث؟",
                  ["Bird the song.", "The bird sang a song.",
                   "Sang bird the.", "The song bird."],
                  1, "sentence_building",
                  "A real sentence has a who and a what.",
                  "الجملة الحقيقية فيها من وماذا.",
                  "'The bird sang a song.' is a full sentence: the bird (who) sang (what).",
                  "جملة «The bird sang a song.» جملة كاملة: الطائر (من) غنّى (ماذا)."),
        concept_q("Which sentence starts with a capital letter?",
                  "أي جملة تبدأ بحرف كبير؟",
                  ["the dog runs.", "dog the runs.", "runs dog the.", "The dog runs."],
                  3, "sentence_building",
                  "A sentence always starts with a capital letter.",
                  "الجملة تبدأ دائماً بحرف كبير.",
                  "'The dog runs.' starts with a capital T.",
                  "جملة «The dog runs.» تبدأ بحرف T كبير."),
        concept_q("Which sentence ends with a full stop?",
                  "أي جملة تنتهي بنقطة؟",
                  ["The sun is hot", "sun the is hot", "The sun is hot.", "The sun hot is"],
                  2, "sentence_building",
                  "A full stop is the small dot at the end of a sentence.",
                  "النقطة هي النقطة الصغيرة في نهاية الجملة.",
                  "'The sun is hot.' ends with a full stop.",
                  "جملة «The sun is hot.» تنتهي بنقطة."),
        concept_q("Why do we put a full stop at the end of a sentence?",
                  "لماذا نضع نقطة في نهاية الجملة؟",
                  ["To make the sentence longer", "To show the sentence is finished",
                   "To hide the words", "To start a new word"],
                  1, "sentence_reasoning",
                  "A full stop is a sign that tells the reader the sentence is done.",
                  "النقطة علامة تخبر القارئ أن الجملة انتهت.",
                  "A full stop shows the reader that the sentence is finished.",
                  "النقطة تُظهر للقارئ أن الجملة انتهت."),
    ], ["sentence_building", "sentence_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    s01 = quiz_stage(r, 1, [
        concept_q("Which word is a noun (a person, place or thing)?",
                  "أي كلمة اسم (شخص أو مكان أو شيء)؟",
                  ["dog", "run", "happy", "quickly"],
                  0, "grammar",
                  "A noun names a person, a place or a thing.",
                  "الاسم يسمّي شخصاً أو مكاناً أو شيئاً.",
                  "'dog' is a noun — it names a thing (an animal). 'run' is a verb, 'happy' is an adjective.",
                  "كلمة «dog» اسم — تسمّي شيئاً (حيواناً). أما «run» ففعل، و«happy» فصفة."),
        concept_q("Which word is a verb (an action)?",
                  "أي كلمة فعل (عمل أو حركة)؟",
                  ["jump", "red", "house", "big"],
                  0, "grammar",
                  "A verb is something you do.",
                  "الفعل شيء تفعله.",
                  "'jump' is a verb — it is an action. 'red' and 'big' are adjectives, 'house' is a noun.",
                  "كلمة «jump» فعل — إنها حركة. أما «red» و«big» فصفتان، و«house» فاسم."),
        concept_q("Which word is an adjective (a describing word)?",
                  "أي كلمة صفة (كلمة وصف)؟",
                  ["blue", "sing", "table", "eat"],
                  0, "grammar",
                  "An adjective describes a noun — it tells us what it is like.",
                  "الصفة تصف الاسم — تخبرنا كيف هو.",
                  "'blue' is an adjective — it describes a colour. 'sing' and 'eat' are verbs, 'table' is a noun.",
                  "كلمة «blue» صفة — تصف لوناً. أما «sing» و«eat» ففعلان، و«table» فاسم."),
        concept_q("What is the plural of 'cat'?",
                  "ما جمع كلمة «cat»؟",
                  ["cats", "cates", "caties", "catz"],
                  0, "plurals",
                  "Most nouns add -s to make the plural.",
                  "معظم الأسماء تضيف -s لتكوين الجمع.",
                  "The plural of 'cat' is 'cats' — just add -s.",
                  "جمع كلمة «cat» هو «cats» — نضيف -s فقط."),
    ], ["grammar", "plurals"])

    # Vowels: cats 1/4, bee 2/3, babies 3/6, happy 1/5.
    s02 = puzzle_stage(r, 2, vowel_pairs(["cats", "bee", "babies", "happy"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'cats' has 4 letters and 1 vowel. "
                           "'bee' has 3 letters and 2 vowels. "
                           "'babies' has 6 letters and 3 vowels. "
                           "'happy' has 5 letters and 1 vowel. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «cats» فيها 4 حروف وحرف علّة واحد. "
                           "وكلمة «bee» فيها 3 حروف وحرفا علّة. "
                           "وكلمة «babies» فيها 6 حروف و3 حروف علّة. "
                           "وكلمة «happy» فيها 5 حروف وحرف علّة واحد. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What is the plural of 'box'?",
                  "ما جمع كلمة «box»؟",
                  ["boxs", "boxes", "boxies", "boxen"],
                  1, "plurals",
                  "Words ending in -x add -es in the plural.",
                  "الكلمات المنتهية بـ -x تضيف -es في الجمع.",
                  "The plural of 'box' is 'boxes'.",
                  "جمع كلمة «box» هو «boxes»."),
        concept_q("What is the plural of 'baby'?",
                  "ما جمع كلمة «baby»؟",
                  ["babys", "babies", "babyes", "baby"],
                  1, "plurals",
                  "Words ending in -y after a consonant change -y to -ies.",
                  "الكلمات المنتهية بـ -y بعد حرف ساكن تغيّر -y إلى -ies.",
                  "The plural of 'baby' is 'babies'.",
                  "جمع كلمة «baby» هو «babies»."),
        concept_q("What is the plural of 'child'?",
                  "ما جمع كلمة «child»؟",
                  ["childs", "childes", "children", "childrens"],
                  2, "plurals",
                  "Some words have a special plural — 'child' is one of them.",
                  "بعض الكلمات لها جمع خاص — وكلمة «child» منها.",
                  "The plural of 'child' is 'children'.",
                  "جمع كلمة «child» هو «children»."),
        concept_q("Which is correct: 'a apple' or 'an apple'?",
                  "أيها صحيح: «a apple» أم «an apple»؟",
                  ["a apple", "an apple", "an apples", "a apples"],
                  1, "plurals",
                  "We use 'an' before a word that starts with a vowel sound.",
                  "نستخدم «an» قبل الكلمة التي تبدأ بصوت حرف علّة.",
                  "'an apple' is correct — 'apple' starts with a vowel sound.",
                  "«an apple» صحيحة — كلمة «apple» تبدأ بصوت حرف علّة."),
    ], ["plurals"])

    s04 = run_stage(r, 4, "even", "book", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],
                    5, 310.0,
                    "Catch the even numbers! The word 'book' has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة «book» فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which word is a noun (a person, place or thing)?",
                  "أي كلمة اسم (شخص أو مكان أو شيء)؟",
                  ["run", "dog", "happy", "quickly"],
                  1, "grammar",
                  "A noun names a person, a place or a thing.",
                  "الاسم يسمّي شخصاً أو مكاناً أو شيئاً.",
                  "'dog' is a noun — it names a thing (an animal). 'run' is a verb, 'happy' is an adjective.",
                  "كلمة «dog» اسم — تسمّي شيئاً (حيواناً). أما «run» ففعل، و«happy» فصفة."),
        concept_q("Which word is a verb (an action)?",
                  "أي كلمة فعل (عمل أو حركة)؟",
                  ["red", "jump", "house", "big"],
                  1, "grammar",
                  "A verb is something you do.",
                  "الفعل شيء تفعله.",
                  "'jump' is a verb — it is an action. 'red' and 'big' are adjectives, 'house' is a noun.",
                  "كلمة «jump» فعل — إنها حركة. أما «red» و«big» فصفتان، و«house» فاسم."),
        concept_q("What is the plural of 'cat'?",
                  "ما جمع كلمة «cat»؟",
                  ["cates", "cats", "caties", "catz"],
                  1, "plurals",
                  "Most nouns add -s to make the plural.",
                  "معظم الأسماء تضيف -s لتكوين الجمع.",
                  "The plural of 'cat' is 'cats' — just add -s.",
                  "جمع كلمة «cat» هو «cats» — نضيف -s فقط."),
        concept_q("What is the plural of 'box'?",
                  "ما جمع كلمة «box»؟",
                  ["boxs", "boxies", "boxes", "boxen"],
                  2, "plurals",
                  "Words ending in -x add -es in the plural.",
                  "الكلمات المنتهية بـ -x تضيف -es في الجمع.",
                  "The plural of 'box' is 'boxes'.",
                  "جمع كلمة «box» هو «boxes»."),
        concept_q("Which is correct: 'a apple' or 'an apple'?",
                  "أيها صحيح: «a apple» أم «an apple»؟",
                  ["a apple", "an apples", "an apple", "a apples"],
                  2, "plurals",
                  "We use 'an' before a word that starts with a vowel sound.",
                  "نستخدم «an» قبل الكلمة التي تبدأ بصوت حرف علّة.",
                  "'an apple' is correct — 'apple' starts with a vowel sound.",
                  "«an apple» صحيحة — كلمة «apple» تبدأ بصوت حرف علّة."),
    ], ["grammar", "plurals"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do we say 'boxes' and not 'boxs'?",
                  "لماذا نقول «boxes» وليس «boxs»؟",
                  ["Words ending in -x add -es to sound right",
                   "Because 'box' is long", "Because 'box' is a noun",
                   "Because 'box' starts with B"],
                  0, "grammar_reasoning",
                  "Say 'boxs' out loud — it is hard to say!",
                  "انطق كلمة «boxs» بصوت عالٍ — إنها صعبة النطق!",
                  "Words ending in -x add -es so the plural is easy to say: boxes.",
                  "الكلمات المنتهية بـ -x تضيف -es حتى يكون الجمع سهل النطق: boxes."),
        concept_q("Why do we say 'an apple' but 'a dog'?",
                  "لماذا نقول «an apple» ولكن «a dog»؟",
                  ["'an' comes before a vowel sound", "'an' comes before a long word",
                   "'a' comes before a fruit", "'an' is for animals"],
                  0, "grammar_reasoning",
                  "Listen to the first sound of each word.",
                  "استمع إلى الصوت الأول من كل كلمة.",
                  "'apple' starts with a vowel sound, so we use 'an'. 'dog' starts with a consonant, so we use 'a'.",
                  "كلمة «apple» تبدأ بصوت حرف علّة، فنستخدم «an». أما «dog» فتبدأ بحرف ساكن، فنستخدم «a»."),
        concept_q("Why does 'baby' become 'babies' in the plural?",
                  "لماذا تتحول كلمة «baby» إلى «babies» في الجمع؟",
                  ["Words ending in -y after a consonant change -y to -ies",
                   "Because 'baby' is short", "Because 'baby' is a noun",
                   "Because 'baby' starts with B"],
                  0, "grammar_reasoning",
                  "Look at the letter before the -y.",
                  "انظر إلى الحرف الذي قبل -y.",
                  "'baby' ends in -y after a consonant (b), so -y changes to -ies: babies.",
                  "كلمة «baby» تنتهي بـ -y بعد حرف ساكن (b)، لذا تتحول -y إلى -ies: babies."),
        concept_q("Why do adjectives help a sentence?",
                  "لماذا تساعد الصفات الجملة؟",
                  ["They describe nouns, so we can picture them",
                   "They make sentences shorter", "They replace verbs",
                   "They hide the noun"],
                  0, "grammar_reasoning",
                  "A 'red ball' is easier to picture than just 'a ball'.",
                  "كرة «حمراء» أسهل في التخيل من مجرد «كرة».",
                  "Adjectives describe nouns, so we can picture them — 'a red ball', 'a big dog'.",
                  "الصفات تصف الأسماء، فنستطيع تخيلها — «a red ball» و«a big dog»."),
    ], ["grammar_reasoning"])

    # Consonants: cats 3/4, school 4/6, babies 3/6.
    s07 = puzzle_stage(r, 7, consonant_pairs(["cats", "school", "babies"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many sixths of the letters in 'babies' are vowels?",
                                 "كم سُدساً من حروف كلمة «babies» حروف علّة؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "'cats' has 4 letters: 1 vowel (a) and 3 consonants (c, t, s). "
                           "'school' has 6 letters: 2 vowels (o, o) and 4 consonants (s, c, h, l). "
                           "'babies' has 6 letters: 3 vowels (a, i, e) and 3 consonants (b, b, s). "
                           "Match the fractions, then answer the question.",
                           "كلمة «cats» فيها 4 حروف: حرف علّة واحد (a) و3 حروف ساكنة (c و t و s). "
                           "وكلمة «school» فيها 6 حروف: حرفا علّة (o و o) و4 حروف ساكنة (s و c و h و l). "
                           "وكلمة «babies» فيها 6 حروف: 3 حروف علّة (a و i و e) و3 حروف ساكنة (b و b و s). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", "pig", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 350.0,
                    "Catch the multiples of 3! The word 'pig' has 3 letters.",
                    "اجمع مضاعفات العدد 3! كلمة «pig» فيها 3 حروف.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which word is a noun (a person, place or thing)?",
                  "أي كلمة اسم (شخص أو مكان أو شيء)؟",
                  ["dog", "run", "happy", "quickly"],
                  0, "grammar",
                  "A noun names a person, a place or a thing.",
                  "الاسم يسمّي شخصاً أو مكاناً أو شيئاً.",
                  "'dog' is a noun — it names a thing (an animal). 'run' is a verb, 'happy' is an adjective.",
                  "كلمة «dog» اسم — تسمّي شيئاً (حيواناً). أما «run» ففعل، و«happy» فصفة."),
        concept_q("Which word is an adjective (a describing word)?",
                  "أي كلمة صفة (كلمة وصف)؟",
                  ["sing", "blue", "table", "eat"],
                  1, "grammar",
                  "An adjective describes a noun — it tells us what it is like.",
                  "الصفة تصف الاسم — تخبرنا كيف هو.",
                  "'blue' is an adjective — it describes a colour. 'sing' and 'eat' are verbs, 'table' is a noun.",
                  "كلمة «blue» صفة — تصف لوناً. أما «sing» و«eat» ففعلان، و«table» فاسم."),
        concept_q("What is the plural of 'box'?",
                  "ما جمع كلمة «box»؟",
                  ["boxes", "boxs", "boxies", "boxen"],
                  0, "plurals",
                  "Words ending in -x add -es in the plural.",
                  "الكلمات المنتهية بـ -x تضيف -es في الجمع.",
                  "The plural of 'box' is 'boxes'.",
                  "جمع كلمة «box» هو «boxes»."),
        concept_q("What is the plural of 'baby'?",
                  "ما جمع كلمة «baby»؟",
                  ["babys", "babies", "babyes", "baby"],
                  1, "plurals",
                  "Words ending in -y after a consonant change -y to -ies.",
                  "الكلمات المنتهية بـ -y بعد حرف ساكن تغيّر -y إلى -ies.",
                  "The plural of 'baby' is 'babies'.",
                  "جمع كلمة «baby» هو «babies»."),
        concept_q("What is the plural of 'child'?",
                  "ما جمع كلمة «child»؟",
                  ["childs", "children", "childes", "childrens"],
                  1, "plurals",
                  "Some words have a special plural — 'child' is one of them.",
                  "بعض الكلمات لها جمع خاص — وكلمة «child» منها.",
                  "The plural of 'child' is 'children'.",
                  "جمع كلمة «child» هو «children»."),
        concept_q("Why do we say 'an apple' but 'a dog'?",
                  "لماذا نقول «an apple» ولكن «a dog»؟",
                  ["'an' comes before a long word", "'an' comes before a vowel sound",
                   "'a' comes before a fruit", "'an' is for animals"],
                  1, "grammar_reasoning",
                  "Listen to the first sound of each word.",
                  "استمع إلى الصوت الأول من كل كلمة.",
                  "'apple' starts with a vowel sound, so we use 'an'. 'dog' starts with a consonant, so we use 'a'.",
                  "كلمة «apple» تبدأ بصوت حرف علّة، فنستخدم «an». أما «dog» فتبدأ بحرف ساكن، فنستخدم «a»."),
    ], ["grammar", "plurals", "grammar_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which word is a verb (an action)?",
                  "أي كلمة فعل (عمل أو حركة)؟",
                  ["red", "house", "jump", "big"],
                  2, "grammar",
                  "A verb is something you do.",
                  "الفعل شيء تفعله.",
                  "'jump' is a verb — it is an action. 'red' and 'big' are adjectives, 'house' is a noun.",
                  "كلمة «jump» فعل — إنها حركة. أما «red» و«big» فصفتان، و«house» فاسم."),
        concept_q("What is the plural of 'cat'?",
                  "ما جمع كلمة «cat»؟",
                  ["cats", "cates", "caties", "catz"],
                  0, "plurals",
                  "Most nouns add -s to make the plural.",
                  "معظم الأسماء تضيف -s لتكوين الجمع.",
                  "The plural of 'cat' is 'cats' — just add -s.",
                  "جمع كلمة «cat» هو «cats» — نضيف -s فقط."),
        concept_q("What is the plural of 'baby'?",
                  "ما جمع كلمة «baby»؟",
                  ["babys", "babyes", "babies", "baby"],
                  2, "plurals",
                  "Words ending in -y after a consonant change -y to -ies.",
                  "الكلمات المنتهية بـ -y بعد حرف ساكن تغيّر -y إلى -ies.",
                  "The plural of 'baby' is 'babies'.",
                  "جمع كلمة «baby» هو «babies»."),
        concept_q("Which is correct: 'a apple' or 'an apple'?",
                  "أيها صحيح: «a apple» أم «an apple»؟",
                  ["a apple", "an apple", "an apples", "a apples"],
                  1, "plurals",
                  "We use 'an' before a word that starts with a vowel sound.",
                  "نستخدم «an» قبل الكلمة التي تبدأ بصوت حرف علّة.",
                  "'an apple' is correct — 'apple' starts with a vowel sound.",
                  "«an apple» صحيحة — كلمة «apple» تبدأ بصوت حرف علّة."),
        concept_q("Which word is a noun (a person, place or thing)?",
                  "أي كلمة اسم (شخص أو مكان أو شيء)؟",
                  ["run", "happy", "dog", "quickly"],
                  2, "grammar",
                  "A noun names a person, a place or a thing.",
                  "الاسم يسمّي شخصاً أو مكاناً أو شيئاً.",
                  "'dog' is a noun — it names a thing (an animal). 'run' is a verb, 'happy' is an adjective.",
                  "كلمة «dog» اسم — تسمّي شيئاً (حيواناً). أما «run» ففعل، و«happy» فصفة."),
        concept_q("Why does 'baby' become 'babies' in the plural?",
                  "لماذا تتحول كلمة «baby» إلى «babies» في الجمع؟",
                  ["Because 'baby' is short", "Words ending in -y after a consonant change -y to -ies",
                   "Because 'baby' is a noun", "Because 'baby' starts with B"],
                  1, "grammar_reasoning",
                  "Look at the letter before the -y.",
                  "انظر إلى الحرف الذي قبل -y.",
                  "'baby' ends in -y after a consonant (b), so -y changes to -ies: babies.",
                  "كلمة «baby» تنتهي بـ -y بعد حرف ساكن (b)، لذا تتحول -y إلى -ies: babies."),
    ], ["grammar", "plurals", "grammar_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    s01 = quiz_stage(r, 1, [
        concept_q("What does the Arabic word «أحمر» mean in English?",
                  "ما معنى الكلمة العربية «أحمر» بالإنجليزية؟",
                  ["red", "blue", "green", "yellow"],
                  0, "translation",
                  "It is the colour of a ripe tomato.",
                  "إنه لون الطماطم الناضجة.",
                  "«أحمر» means 'red' in English.",
                  "«أحمر» تعني 'red' بالإنجليزية."),
        concept_q("What does the Arabic word «أزرق» mean in English?",
                  "ما معنى الكلمة العربية «أزرق» بالإنجليزية؟",
                  ["blue", "red", "green", "yellow"],
                  0, "translation",
                  "It is the colour of the sky on a clear day.",
                  "إنه لون السماء في يوم صافٍ.",
                  "«أزرق» means 'blue' in English.",
                  "«أزرق» تعني 'blue' بالإنجليزية."),
        concept_q("What does 'green' mean in Arabic?",
                  "ما معنى كلمة «green» بالعربية؟",
                  ["أخضر", "أحمر", "أزرق", "أصفر"],
                  0, "translation",
                  "It is the colour of grass and leaves.",
                  "إنه لون العشب والأوراق.",
                  "'green' means «أخضر» in Arabic.",
                  "كلمة «green» تعني «أخضر» بالعربية."),
        concept_q("What does the Arabic word «أصفر» mean in English?",
                  "ما معنى الكلمة العربية «أصفر» بالإنجليزية؟",
                  ["yellow", "red", "blue", "green"],
                  0, "translation",
                  "It is the colour of the sun and lemons.",
                  "إنه لون الشمس والليمون.",
                  "«أصفر» means 'yellow' in English.",
                  "«أصفر» تعني 'yellow' بالإنجليزية."),
    ], ["translation"])

    # Vowels: red 1/3, blue 2/4, black 1/5, yellow 2/6.
    s02 = puzzle_stage(r, 2, vowel_pairs(["red", "blue", "black", "yellow"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'red' has 3 letters and 1 vowel. "
                           "'blue' has 4 letters and 2 vowels. "
                           "'black' has 5 letters and 1 vowel. "
                           "'yellow' has 6 letters and 2 vowels. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «red» فيها 3 حروف وحرف علّة واحد. "
                           "وكلمة «blue» فيها 4 حروف وحرفا علّة. "
                           "وكلمة «black» فيها 5 حروف وحرف علّة واحد. "
                           "وكلمة «yellow» فيها 6 حروف وحرفا علّة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What does the Arabic word «أسد» mean in English?",
                  "ما معنى الكلمة العربية «أسد» بالإنجليزية؟",
                  ["lion", "elephant", "bird", "fish"],
                  0, "translation",
                  "It is the king of animals, with a big mane.",
                  "إنه ملك الحيوانات، وله عُرف كبير.",
                  "«أسد» means 'lion' in English.",
                  "«أسد» تعني 'lion' بالإنجليزية."),
        concept_q("What does the Arabic word «فيل» mean in English?",
                  "ما معنى الكلمة العربية «فيل» بالإنجليزية؟",
                  ["elephant", "lion", "bird", "fish"],
                  0, "translation",
                  "It is the biggest land animal, with a long trunk.",
                  "إنه أكبر حيوان بري، وله خرطوم طويل.",
                  "«فيل» means 'elephant' in English.",
                  "«فيل» تعني 'elephant' بالإنجليزية."),
        concept_q("What does 'bird' mean in Arabic?",
                  "ما معنى كلمة «bird» بالعربية؟",
                  ["عصفور", "أسد", "فيل", "سمكة"],
                  0, "translation",
                  "It flies in the sky and sings.",
                  "إنه يطير في السماء ويغني.",
                  "'bird' means «عصفور» in Arabic.",
                  "كلمة «bird» تعني «عصفور» بالعربية."),
        concept_q("What does the Arabic word «سمكة» mean in English?",
                  "ما معنى الكلمة العربية «سمكة» بالإنجليزية؟",
                  ["fish", "bird", "lion", "elephant"],
                  0, "translation",
                  "It swims in the water with fins.",
                  "إنها تسبح في الماء بزعانفها.",
                  "«سمكة» means 'fish' in English.",
                  "«سمكة» تعني 'fish' بالإنجليزية."),
    ], ["translation"])

    s04 = run_stage(r, 4, "multiple_of_5", "apple", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    5, 320.0,
                    "Catch the multiples of 5! The word 'apple' has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة «apple» فيها 5 حروف.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("What does the Arabic word «خبز» mean in English?",
                  "ما معنى الكلمة العربية «خبز» بالإنجليزية؟",
                  ["bread", "apple", "milk", "egg"],
                  0, "translation",
                  "It is made from flour and baked in an oven.",
                  "إنه مصنوع من الدقيق ويُخبز في الفرن.",
                  "«خبز» means 'bread' in English.",
                  "«خبز» تعني 'bread' بالإنجليزية."),
        concept_q("What does the Arabic word «تفاح» mean in English?",
                  "ما معنى الكلمة العربية «تفاح» بالإنجليزية؟",
                  ["apple", "bread", "milk", "egg"],
                  0, "translation",
                  "It is a red fruit that grows on a tree.",
                  "إنها فاكهة حمراء تنمو على شجرة.",
                  "«تفاح» means 'apple' in English.",
                  "«تفاح» تعني 'apple' بالإنجليزية."),
        concept_q("What does 'milk' mean in Arabic?",
                  "ما معنى كلمة «milk» بالعربية؟",
                  ["حليب", "خبز", "تفاح", "بيض"],
                  0, "translation",
                  "It is a white drink that comes from cows.",
                  "إنه مشروب أبيض يأتي من الأبقار.",
                  "'milk' means «حليب» in Arabic.",
                  "كلمة «milk» تعني «حليب» بالعربية."),
        concept_q("What does the Arabic word «بيض» mean in English?",
                  "ما معنى الكلمة العربية «بيض» بالإنجليزية؟",
                  ["egg", "bread", "apple", "milk"],
                  0, "translation",
                  "It comes from a hen and we eat it for breakfast.",
                  "إنه يأتي من الدجاجة ونأكله في الفطور.",
                  "«بيض» means 'egg' in English.",
                  "«بيض» تعني 'egg' بالإنجليزية."),
        concept_q("What does 'hand' mean in Arabic?",
                  "ما معنى كلمة «hand» بالعربية؟",
                  ["يد", "عين", "رأس", "قدم"],
                  0, "translation",
                  "It is the part of your body you write with.",
                  "إنه الجزء من جسمك الذي تكتب به.",
                  "'hand' means «يد» in Arabic.",
                  "كلمة «hand» تعني «يد» بالعربية."),
    ], ["translation"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do we learn words in two languages?",
                  "لماذا نتعلم الكلمات بلغتين؟",
                  ["To talk to more people and read more books",
                   "To make words longer", "To forget our first language",
                   "To count faster"],
                  0, "translation_reasoning",
                  "Two languages open two worlds of people and books.",
                  "لغتان تفتحان عالمين من الناس والكتب.",
                  "Learning words in two languages lets us talk to more people and read more books.",
                  "تعلّم الكلمات بلغتين يتيح لنا التحدث إلى مزيد من الناس وقراءة مزيد من الكتب."),
        concept_q("Why does 'red' mean «أحمر»?",
                  "لماذا تعني كلمة «red» كلمة «أحمر»؟",
                  ["It is the word English speakers use for that colour",
                   "Because it starts with R", "Because it is short",
                   "Because it rhymes with 'bed'"],
                  0, "translation_reasoning",
                  "Each language has its own word for the same colour.",
                  "لكل لغة كلمتها الخاصة لنفس اللون.",
                  "'red' is the word English speakers use for the colour «أحمر».",
                  "كلمة «red» هي الكلمة التي يستخدمها الناطقون بالإنجليزية للون «أحمر»."),
        concept_q("Why do some words look the same in both languages?",
                  "لماذا تبدو بعض الكلمات متشابهة في اللغتين؟",
                  ["They do not — every language has its own words",
                   "Because all words are English",
                   "Because colours are the same",
                   "Because animals are the same"],
                  0, "translation_reasoning",
                  "Arabic and English use different letters and different words.",
                  "العربية والإنجليزية تستخدمان حروفاً وكلمات مختلفة.",
                  "Arabic and English words are different — «أسد» and 'lion' look nothing alike, but they mean the same animal.",
                  "الكلمات العربية والإنجليزية مختلفة — «أسد» و«lion» لا تتشابهان، لكنهما تعنيان نفس الحيوان."),
        concept_q("Why is it useful to know body words like 'hand' and 'eye'?",
                  "لماذا من المفيد معرفة كلمات الجسم مثل «hand» و«eye»؟",
                  ["To talk about yourself and ask for help",
                   "To count your fingers", "To make sentences longer",
                   "To name colours"],
                  0, "translation_reasoning",
                  "Body words help us say how we feel and what hurts.",
                  "كلمات الجسم تساعدنا على قول ما نشعر به وما يؤلمنا.",
                  "Body words let us talk about ourselves and ask for help — 'my hand hurts'.",
                  "كلمات الجسم تتيح لنا التحدث عن أنفسنا وطلب المساعدة — «my hand hurts»."),
    ], ["translation_reasoning"])

    # Consonants: blue 2/4, banana 3/6, yellow 4/6.
    s07 = puzzle_stage(r, 7, consonant_pairs(["blue", "banana", "yellow"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many sixths of the letters in 'yellow' are consonants?",
                                 "كم سُدساً من حروف كلمة «yellow» حروف ساكنة؟",
                                 ["2", "3", "4", "1"], 2),
                       instruction_override=(
                           "'blue' has 4 letters: 2 vowels (u, e) and 2 consonants (b, l). "
                           "'banana' has 6 letters: 3 vowels (a, a, a) and 3 consonants (b, n, n). "
                           "'yellow' has 6 letters: 2 vowels (e, o) and 4 consonants (y, l, l, w). "
                           "Match the fractions, then answer the question.",
                           "كلمة «blue» فيها 4 حروف: حرفا علّة (u و e) وحرفان ساكنان (b و l). "
                           "وكلمة «banana» فيها 6 حروف: 3 حروف علّة (a و a و a) و3 حروف ساكنة (b و n و n). "
                           "وكلمة «yellow» فيها 6 حروف: حرفا علّة (e و o) و4 حروف ساكنة (y و l و l و w). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", "fish", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],
                    5, 360.0,
                    "Catch the even numbers! The word 'fish' has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة «fish» فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("What does the Arabic word «أحمر» mean in English?",
                  "ما معنى الكلمة العربية «أحمر» بالإنجليزية؟",
                  ["blue", "red", "green", "yellow"],
                  1, "translation",
                  "It is the colour of a ripe tomato.",
                  "إنه لون الطماطم الناضجة.",
                  "«أحمر» means 'red' in English.",
                  "«أحمر» تعني 'red' بالإنجليزية."),
        concept_q("What does the Arabic word «أسد» mean in English?",
                  "ما معنى الكلمة العربية «أسد» بالإنجليزية؟",
                  ["elephant", "lion", "bird", "fish"],
                  1, "translation",
                  "It is the king of animals, with a big mane.",
                  "إنه ملك الحيوانات، وله عُرف كبير.",
                  "«أسد» means 'lion' in English.",
                  "«أسد» تعني 'lion' بالإنجليزية."),
        concept_q("What does 'green' mean in Arabic?",
                  "ما معنى كلمة «green» بالعربية؟",
                  ["أحمر", "أخضر", "أزرق", "أصفر"],
                  1, "translation",
                  "It is the colour of grass and leaves.",
                  "إنه لون العشب والأوراق.",
                  "'green' means «أخضر» in Arabic.",
                  "كلمة «green» تعني «أخضر» بالعربية."),
        concept_q("What does the Arabic word «سمكة» mean in English?",
                  "ما معنى الكلمة العربية «سمكة» بالإنجليزية؟",
                  ["bird", "fish", "lion", "elephant"],
                  1, "translation",
                  "It swims in the water with fins.",
                  "إنها تسبح في الماء بزعانفها.",
                  "«سمكة» means 'fish' in English.",
                  "«سمكة» تعني 'fish' بالإنجليزية."),
        concept_q("What does 'hand' mean in Arabic?",
                  "ما معنى كلمة «hand» بالعربية؟",
                  ["عين", "يد", "رأس", "قدم"],
                  1, "translation",
                  "It is the part of your body you write with.",
                  "إنه الجزء من جسمك الذي تكتب به.",
                  "'hand' means «يد» in Arabic.",
                  "كلمة «hand» تعني «يد» بالعربية."),
        concept_q("What does the Arabic word «أصفر» mean in English?",
                  "ما معنى الكلمة العربية «أصفر» بالإنجليزية؟",
                  ["yellow", "red", "blue", "green"],
                  0, "translation",
                  "It is the colour of the sun and lemons.",
                  "إنه لون الشمس والليمون.",
                  "«أصفر» means 'yellow' in English.",
                  "«أصفر» تعني 'yellow' بالإنجليزية."),
    ], ["translation"])

    s10 = quiz_stage(r, 10, [
        concept_q("What does the Arabic word «عين» mean in English?",
                  "ما معنى الكلمة العربية «عين» بالإنجليزية؟",
                  ["eye", "hand", "head", "foot"],
                  0, "translation",
                  "It is the part of your body you see with.",
                  "إنه الجزء من جسمك الذي ترى به.",
                  "«عين» means 'eye' in English.",
                  "«عين» تعني 'eye' بالإنجليزية."),
        concept_q("What does the Arabic word «رأس» mean in English?",
                  "ما معنى الكلمة العربية «رأس» بالإنجليزية؟",
                  ["head", "hand", "eye", "foot"],
                  0, "translation",
                  "It is the top part of your body, with your brain inside.",
                  "إنه الجزء العلوي من جسمك، وفيه دماغك.",
                  "«رأس» means 'head' in English.",
                  "«رأس» تعني 'head' بالإنجليزية."),
        concept_q("What does the Arabic word «قدم» mean in English?",
                  "ما معنى الكلمة العربية «قدم» بالإنجليزية؟",
                  ["foot", "hand", "eye", "head"],
                  0, "translation",
                  "It is the part of your body you walk on.",
                  "إنه الجزء من جسمك الذي تمشي عليه.",
                  "«قدم» means 'foot' in English.",
                  "«قدم» تعني 'foot' بالإنجليزية."),
        concept_q("What does the Arabic word «فيل» mean in English?",
                  "ما معنى الكلمة العربية «فيل» بالإنجليزية؟",
                  ["lion", "elephant", "bird", "fish"],
                  1, "translation",
                  "It is the biggest land animal, with a long trunk.",
                  "إنه أكبر حيوان بري، وله خرطوم طويل.",
                  "«فيل» means 'elephant' in English.",
                  "«فيل» تعني 'elephant' بالإنجليزية."),
        concept_q("What does 'milk' mean in Arabic?",
                  "ما معنى كلمة «milk» بالعربية؟",
                  ["خبز", "حليب", "تفاح", "بيض"],
                  1, "translation",
                  "It is a white drink that comes from cows.",
                  "إنه مشروب أبيض يأتي من الأبقار.",
                  "'milk' means «حليب» in Arabic.",
                  "كلمة «milk» تعني «حليب» بالعربية."),
        concept_q("What does the Arabic word «أزرق» mean in English?",
                  "ما معنى الكلمة العربية «أزرق» بالإنجليزية؟",
                  ["red", "blue", "green", "yellow"],
                  1, "translation",
                  "It is the colour of the sky on a clear day.",
                  "إنه لون السماء في يوم صافٍ.",
                  "«أزرق» means 'blue' in English.",
                  "«أزرق» تعني 'blue' بالإنجليزية."),
    ], ["translation"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    s01 = quiz_stage(r, 1, [
        concept_q("Which word has a silent 'k'?",
                  "أي كلمة فيها حرف «k» صامت؟",
                  ["knight", "kite", "king", "kick"],
                  0, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'knight' has a silent 'k' — we say 'night', but we write 'knight'.",
                  "كلمة «knight» فيها حرف «k» صامت — ننطقها «night» لكننا نكتبها «knight»."),
        concept_q("Which word has a silent 'b'?",
                  "أي كلمة فيها حرف «b» صامت؟",
                  ["lamb", "ball", "book", "big"],
                  0, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'lamb' has a silent 'b' — we say 'lam', but we write 'lamb'.",
                  "كلمة «lamb» فيها حرف «b» صامت — ننطقها «lam» لكننا نكتبها «lamb»."),
        concept_q("Which word has a silent 'b' at the end?",
                  "أي كلمة فيها حرف «b» صامت في النهاية؟",
                  ["tub", "thumb", "tab", "tube"],
                  1, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'thumb' has a silent 'b' at the end — we say 'thum', but we write 'thumb'.",
                  "كلمة «thumb» فيها حرف «b» صامت في النهاية — ننطقها «thum» لكننا نكتبها «thumb»."),
        concept_q("Which word has a silent 'w'?",
                  "أي كلمة فيها حرف «w» صامت؟",
                  ["water", "write", "wind", "white"],
                  1, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'write' has a silent 'w' — we say 'rite', but we write 'write'.",
                  "كلمة «write» فيها حرف «w» صامت — ننطقها «rite» لكننا نكتبها «write»."),
    ], ["spelling"])

    # Vowels: knight 1/6, tree 2/4, lamb 1/4, thumb 1/5.
    s02 = puzzle_stage(r, 2, vowel_pairs(["knight", "tree", "lamb", "thumb"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'knight' has 6 letters and 1 vowel. "
                           "'tree' has 4 letters and 2 vowels. "
                           "'lamb' has 4 letters and 1 vowel. "
                           "'thumb' has 5 letters and 1 vowel. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «knight» فيها 6 حروف وحرف علّة واحد. "
                           "وكلمة «tree» فيها 4 حروف وحرفا علّة. "
                           "وكلمة «lamb» فيها 4 حروف وحرف علّة واحد. "
                           "وكلمة «thumb» فيها 5 حروف وحرف علّة واحد. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Which word has a double 't'?",
                  "أي كلمة فيها حرف «t» مزدوج؟",
                  ["butter", "water", "paper", "river"],
                  0, "spelling",
                  "A double letter is the same letter written twice.",
                  "الحرف المزدوج هو نفس الحرف مكتوباً مرتين.",
                  "'butter' has a double 't' — b-u-t-t-e-r.",
                  "كلمة «butter» فيها حرف «t» مزدوج — b-u-t-t-e-r."),
        concept_q("Which word has a double 'p'?",
                  "أي كلمة فيها حرف «p» مزدوج؟",
                  ["open", "apple", "up", "hope"],
                  1, "spelling",
                  "A double letter is the same letter written twice.",
                  "الحرف المزدوج هو نفس الحرف مكتوباً مرتين.",
                  "'apple' has a double 'p' — a-p-p-l-e.",
                  "كلمة «apple» فيها حرف «p» مزدوج — a-p-p-l-e."),
        concept_q("Which word has a double 'l'?",
                  "أي كلمة فيها حرف «l» مزدوج؟",
                  ["big", "ball", "blue", "bird"],
                  1, "spelling",
                  "A double letter is the same letter written twice.",
                  "الحرف المزدوج هو نفس الحرف مكتوباً مرتين.",
                  "'ball' has a double 'l' — b-a-l-l.",
                  "كلمة «ball» فيها حرف «l» مزدوج — b-a-l-l."),
        concept_q("Which word ends with '-ck'?",
                  "أي كلمة تنتهي بـ «-ck»؟",
                  ["dog", "duck", "dig", "dot"],
                  1, "spelling",
                  "The sound 'ck' at the end of a word is written c-k.",
                  "صوت «ck» في نهاية الكلمة يُكتب c-k.",
                  "'duck' ends with '-ck' — d-u-c-k.",
                  "كلمة «duck» تنتهي بـ «-ck» — d-u-c-k."),
    ], ["spelling"])

    s04 = run_stage(r, 4, "multiple_of_3", "egg", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    5, 330.0,
                    "Catch the multiples of 3! The word 'egg' has 3 letters.",
                    "اجمع مضاعفات العدد 3! كلمة «egg» فيها 3 حروف.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which word has a silent 'k'?",
                  "أي كلمة فيها حرف «k» صامت؟",
                  ["kite", "knight", "king", "kick"],
                  1, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'knight' has a silent 'k' — we say 'night', but we write 'knight'.",
                  "كلمة «knight» فيها حرف «k» صامت — ننطقها «night» لكننا نكتبها «knight»."),
        concept_q("Which word has a silent 'b'?",
                  "أي كلمة فيها حرف «b» صامت؟",
                  ["ball", "lamb", "book", "big"],
                  1, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'lamb' has a silent 'b' — we say 'lam', but we write 'lamb'.",
                  "كلمة «lamb» فيها حرف «b» صامت — ننطقها «lam» لكننا نكتبها «lamb»."),
        concept_q("Which word has a double 't'?",
                  "أي كلمة فيها حرف «t» مزدوج؟",
                  ["water", "butter", "paper", "river"],
                  1, "spelling",
                  "A double letter is the same letter written twice.",
                  "الحرف المزدوج هو نفس الحرف مكتوباً مرتين.",
                  "'butter' has a double 't' — b-u-t-t-e-r.",
                  "كلمة «butter» فيها حرف «t» مزدوج — b-u-t-t-e-r."),
        concept_q("Which word ends with '-ck'?",
                  "أي كلمة تنتهي بـ «-ck»؟",
                  ["dog", "dig", "duck", "dot"],
                  2, "spelling",
                  "The sound 'ck' at the end of a word is written c-k.",
                  "صوت «ck» في نهاية الكلمة يُكتب c-k.",
                  "'duck' ends with '-ck' — d-u-c-k.",
                  "كلمة «duck» تنتهي بـ «-ck» — d-u-c-k."),
        concept_q("Which word has a silent 'w'?",
                  "أي كلمة فيها حرف «w» صامت؟",
                  ["water", "wind", "write", "white"],
                  2, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'write' has a silent 'w' — we say 'rite', but we write 'write'.",
                  "كلمة «write» فيها حرف «w» صامت — ننطقها «rite» لكننا نكتبها «write»."),
    ], ["spelling"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why does 'knight' have a silent 'k'?",
                  "لماذا يوجد في كلمة «knight» حرف «k» صامت؟",
                  ["Old English said the 'k'; the spelling stayed",
                   "Because 'k' is a quiet letter", "Because the word is long",
                   "Because it rhymes with 'night'"],
                  0, "spelling_reasoning",
                  "English spelling keeps old sounds that we no longer say.",
                  "الإملاء الإنجليزي يحتفظ بأصوات قديمة لم نعد ننطقها.",
                  "Long ago, English speakers said the 'k' in 'knight'. We stopped saying it, but the spelling stayed.",
                  "منذ زمن بعيد كان الناطقون بالإنجليزية ينطقون حرف «k» في كلمة «knight». توقفنا عن نطقه، لكن الإملاء بقي."),
        concept_q("Why does 'butter' have a double 't'?",
                  "لماذا يوجد في كلمة «butter» حرف «t» مزدوج؟",
                  ["The double letter shows the first vowel is short",
                   "To make the word longer", "To make it rhyme",
                   "Because it is a food word"],
                  0, "spelling_reasoning",
                  "The double 't' keeps the 'u' short.",
                  "حرف «t» المزدوج يُبقي حرف «u» قصيراً.",
                  "The double 't' in 'butter' shows that the first vowel is short — 'but', not 'boot'.",
                  "حرف «t» المزدوج في كلمة «butter» يدل على أن حرف العلّة الأول قصير — «but» وليس «boot»."),
        concept_q("Why do 'night' and 'light' share '-ight'?",
                  "لماذا تشترك كلمتا «night» و «light» في «-ight»؟",
                  ["They rhyme and share the same spelling pattern",
                   "They mean the same thing", "They start with the same letter",
                   "They are both long words"],
                  0, "spelling_reasoning",
                  "Words that rhyme often share their spelling ending.",
                  "الكلمات المتقافية غالباً ما تشترك في نهاية التهجئة.",
                  "'night' and 'light' rhyme, and both end with the same spelling pattern '-ight'.",
                  "كلمتا «night» و «light» تتقافيان، وكلتاهما تنتهي بنفس نمط التهجئة «-ight»."),
        concept_q("Why do we practise spelling?",
                  "لماذا نتدرب على الإملاء؟",
                  ["So others can read what we write", "To make words longer",
                   "To count letters", "To learn new colours"],
                  0, "spelling_reasoning",
                  "Good spelling helps other people understand us.",
                  "الإملاء الجيد يساعد الآخرين على فهمنا.",
                  "We practise spelling so that others can read what we write.",
                  "نتدرب على الإملاء حتى يستطيع الآخرون قراءة ما نكتب."),
    ], ["spelling_reasoning"])

    # Consonants: knight 5/6, school 4/6, lamb 3/4.
    s07 = puzzle_stage(r, 7, consonant_pairs(["knight", "school", "lamb"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many sixths of the letters in 'knight' are consonants?",
                                 "كم سُدساً من حروف كلمة «knight» حروف ساكنة؟",
                                 ["4", "5", "6", "3"], 1),
                       instruction_override=(
                           "'knight' has 6 letters: 1 vowel (i) and 5 consonants (k, n, g, h, t). "
                           "'school' has 6 letters: 2 vowels (o, o) and 4 consonants (s, c, h, l). "
                           "'lamb' has 4 letters: 1 vowel (a) and 3 consonants (l, m, b). "
                           "Match the fractions, then answer the question.",
                           "كلمة «knight» فيها 6 حروف: حرف علّة واحد (i) و5 حروف ساكنة (k و n و g و h و t). "
                           "وكلمة «school» فيها 6 حروف: حرفا علّة (o و o) و4 حروف ساكنة (s و c و h و l). "
                           "وكلمة «lamb» فيها 4 حروف: حرف علّة واحد (a) و3 حروف ساكنة (l و m و b). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", "light", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    6, 370.0,
                    "Catch the multiples of 5! The word 'light' has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة «light» فيها 5 حروف.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which word has a silent 'k'?",
                  "أي كلمة فيها حرف «k» صامت؟",
                  ["knight", "kite", "king", "kick"],
                  0, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'knight' has a silent 'k' — we say 'night', but we write 'knight'.",
                  "كلمة «knight» فيها حرف «k» صامت — ننطقها «night» لكننا نكتبها «knight»."),
        concept_q("Which word has a double 'p'?",
                  "أي كلمة فيها حرف «p» مزدوج؟",
                  ["apple", "open", "up", "hope"],
                  0, "spelling",
                  "A double letter is the same letter written twice.",
                  "الحرف المزدوج هو نفس الحرف مكتوباً مرتين.",
                  "'apple' has a double 'p' — a-p-p-l-e.",
                  "كلمة «apple» فيها حرف «p» مزدوج — a-p-p-l-e."),
        concept_q("Which word ends with '-sh'?",
                  "أي كلمة تنتهي بـ «-sh»؟",
                  ["fish", "fit", "fog", "fun"],
                  0, "spelling",
                  "The sound 'sh' at the end of a word is written s-h.",
                  "صوت «sh» في نهاية الكلمة يُكتب s-h.",
                  "'fish' ends with '-sh' — f-i-s-h.",
                  "كلمة «fish» تنتهي بـ «-sh» — f-i-s-h."),
        concept_q("Which word ends with '-ch'?",
                  "أي كلمة تنتهي بـ «-ch»؟",
                  ["rich", "ride", "ring", "rip"],
                  0, "spelling",
                  "The sound 'ch' at the end of a word is written c-h.",
                  "صوت «ch» في نهاية الكلمة يُكتب c-h.",
                  "'rich' ends with '-ch' — r-i-c-h.",
                  "كلمة «rich» تنتهي بـ «-ch» — r-i-c-h."),
        concept_q("Which word has a double 'l'?",
                  "أي كلمة فيها حرف «l» مزدوج؟",
                  ["big", "blue", "ball", "bird"],
                  2, "spelling",
                  "A double letter is the same letter written twice.",
                  "الحرف المزدوج هو نفس الحرف مكتوباً مرتين.",
                  "'ball' has a double 'l' — b-a-l-l.",
                  "كلمة «ball» فيها حرف «l» مزدوج — b-a-l-l."),
        concept_q("Which word has a silent 'w'?",
                  "أي كلمة فيها حرف «w» صامت؟",
                  ["write", "water", "wind", "white"],
                  0, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'write' has a silent 'w' — we say 'rite', but we write 'write'.",
                  "كلمة «write» فيها حرف «w» صامت — ننطقها «rite» لكننا نكتبها «write»."),
    ], ["spelling"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which word has a silent 'b' at the end?",
                  "أي كلمة فيها حرف «b» صامت في النهاية؟",
                  ["thumb", "tub", "tab", "tube"],
                  0, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'thumb' has a silent 'b' at the end — we say 'thum', but we write 'thumb'.",
                  "كلمة «thumb» فيها حرف «b» صامت في النهاية — ننطقها «thum» لكننا نكتبها «thumb»."),
        concept_q("Which word has a double 't'?",
                  "أي كلمة فيها حرف «t» مزدوج؟",
                  ["water", "butter", "paper", "river"],
                  1, "spelling",
                  "A double letter is the same letter written twice.",
                  "الحرف المزدوج هو نفس الحرف مكتوباً مرتين.",
                  "'butter' has a double 't' — b-u-t-t-e-r.",
                  "كلمة «butter» فيها حرف «t» مزدوج — b-u-t-t-e-r."),
        concept_q("Which word ends with '-ck'?",
                  "أي كلمة تنتهي بـ «-ck»؟",
                  ["dog", "duck", "dig", "dot"],
                  1, "spelling",
                  "The sound 'ck' at the end of a word is written c-k.",
                  "صوت «ck» في نهاية الكلمة يُكتب c-k.",
                  "'duck' ends with '-ck' — d-u-c-k.",
                  "كلمة «duck» تنتهي بـ «-ck» — d-u-c-k."),
        concept_q("Which word has a silent 'k'?",
                  "أي كلمة فيها حرف «k» صامت؟",
                  ["kite", "king", "knight", "kick"],
                  2, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'knight' has a silent 'k' — we say 'night', but we write 'knight'.",
                  "كلمة «knight» فيها حرف «k» صامت — ننطقها «night» لكننا نكتبها «knight»."),
        concept_q("Why does 'knight' have a silent 'k'?",
                  "لماذا يوجد في كلمة «knight» حرف «k» صامت؟",
                  ["Because 'k' is a quiet letter", "Old English said the 'k'; the spelling stayed",
                   "Because the word is long", "Because it rhymes with 'night'"],
                  1, "spelling_reasoning",
                  "English spelling keeps old sounds that we no longer say.",
                  "الإملاء الإنجليزي يحتفظ بأصوات قديمة لم نعد ننطقها.",
                  "Long ago, English speakers said the 'k' in 'knight'. We stopped saying it, but the spelling stayed.",
                  "منذ زمن بعيد كان الناطقون بالإنجليزية ينطقون حرف «k» في كلمة «knight». توقفنا عن نطقه، لكن الإملاء بقي."),
        concept_q("Which word ends with '-ight'?",
                  "أي كلمة تنتهي بـ «-ight»؟",
                  ["night", "net", "not", "nut"],
                  0, "spelling",
                  "The sound 'ight' is written i-g-h-t.",
                  "صوت «ight» يُكتب i-g-h-t.",
                  "'night' ends with '-ight' — n-i-g-h-t.",
                  "كلمة «night» تنتهي بـ «-ight» — n-i-g-h-t."),
    ], ["spelling", "spelling_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    s01 = quiz_stage(r, 1, [
        concept_q("Sara has a red ball. She plays with it in the garden. What colour is Sara's ball?",
                  "سارة عندها كرة حمراء. تلعب بها في الحديقة. ما لون كرة سارة؟",
                  ["Red", "Blue", "Green", "Yellow"],
                  0, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says Sara has a red ball.",
                  "القصة تقول إن سارة عندها كرة حمراء."),
        concept_q("Omar reads a book about the sea. He likes fish. What does Omar read about?",
                  "عمر يقرأ كتاباً عن البحر. إنه يحب السمك. عمّاذا يقرأ عمر؟",
                  ["The sea", "The sky", "The desert", "The moon"],
                  0, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says Omar reads a book about the sea.",
                  "القصة تقول إن عمر يقرأ كتاباً عن البحر."),
        concept_q("The cat sleeps under the tree. It is a hot day. Where does the cat sleep?",
                  "القطة تنام تحت الشجرة. إنه يوم حار. أين تنام القطة؟",
                  ["Under the tree", "On the roof", "In the river", "On the bed"],
                  0, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says the cat sleeps under the tree.",
                  "القصة تقول إن القطة تنام تحت الشجرة."),
        concept_q("Lina drinks milk for breakfast. Then she goes to school. What does Lina drink?",
                  "لينا تشرب الحليب في الفطور. ثم تذهب إلى المدرسة. ماذا تشرب لينا؟",
                  ["Milk", "Juice", "Water", "Tea"],
                  0, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says Lina drinks milk for breakfast.",
                  "القصة تقول إن لينا تشرب الحليب في الفطور."),
    ], ["reading_comprehension"])

    # Vowels: sea 2/3, read 2/4, milk 1/4, school 2/6.
    s02 = puzzle_stage(r, 2, vowel_pairs(["sea", "read", "milk", "school"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'sea' has 3 letters and 2 vowels. "
                           "'read' has 4 letters and 2 vowels. "
                           "'milk' has 4 letters and 1 vowel. "
                           "'school' has 6 letters and 2 vowels. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «sea» فيها 3 حروف وحرفا علّة. "
                           "وكلمة «read» فيها 4 حروف وحرفا علّة. "
                           "وكلمة «milk» فيها 4 حروف وحرف علّة واحد. "
                           "وكلمة «school» فيها 6 حروف وحرفا علّة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("The sun is ___ in the sky. Which word completes the sentence?",
                  "الشمس ___ في السماء. أي كلمة تكمل الجملة؟",
                  ["hot", "cold", "dark", "wet"],
                  0, "cloze",
                  "The sun makes the day warm and bright.",
                  "الشمس تجعل النهار دافئاً ومضيئاً.",
                  "'hot' completes the sentence: 'The sun is hot in the sky.'",
                  "كلمة «hot» تكمل الجملة: «The sun is hot in the sky.»"),
        concept_q("Sara ___ a book every night. Which word completes the sentence?",
                  "سارة ___ كتاباً كل ليلة. أي كلمة تكمل الجملة؟",
                  ["reads", "read", "reading", "reader"],
                  0, "cloze",
                  "Sara is one person, so the verb ends in -s.",
                  "سارة شخص واحد، لذا ينتهي الفعل بـ -s.",
                  "'reads' completes the sentence: 'Sara reads a book every night.'",
                  "كلمة «reads» تكمل الجملة: «Sara reads a book every night.»"),
        concept_q("The dog ___ after the ball. Which word completes the sentence?",
                  "الكلب ___ خلف الكرة. أي كلمة تكمل الجملة؟",
                  ["runs", "run", "running", "runner"],
                  0, "cloze",
                  "The dog is one animal, so the verb ends in -s.",
                  "الكلب حيوان واحد، لذا ينتهي الفعل بـ -s.",
                  "'runs' completes the sentence: 'The dog runs after the ball.'",
                  "كلمة «runs» تكمل الجملة: «The dog runs after the ball.»"),
        concept_q("We drink ___ when we are thirsty. Which word completes the sentence?",
                  "نحن نشرب ___ عندما نعطش. أي كلمة تكمل الجملة؟",
                  ["water", "bread", "stone", "paper"],
                  0, "cloze",
                  "We drink something liquid when we are thirsty.",
                  "نشرب شيئاً سائلاً عندما نعطش.",
                  "'water' completes the sentence: 'We drink water when we are thirsty.'",
                  "كلمة «water» تكمل الجملة: «We drink water when we are thirsty.»"),
    ], ["cloze"])

    s04 = run_stage(r, 4, "even", "moon", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],
                    5, 340.0,
                    "Catch the even numbers! The word 'moon' has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة «moon» فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("Sara has a red ball. She plays with it in the garden. What colour is Sara's ball?",
                  "سارة عندها كرة حمراء. تلعب بها في الحديقة. ما لون كرة سارة؟",
                  ["Blue", "Red", "Green", "Yellow"],
                  1, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says Sara has a red ball.",
                  "القصة تقول إن سارة عندها كرة حمراء."),
        concept_q("The cat sleeps under the tree. It is a hot day. Where does the cat sleep?",
                  "القطة تنام تحت الشجرة. إنه يوم حار. أين تنام القطة؟",
                  ["On the roof", "Under the tree", "In the river", "On the bed"],
                  1, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says the cat sleeps under the tree.",
                  "القصة تقول إن القطة تنام تحت الشجرة."),
        concept_q("The sun is ___ in the sky. Which word completes the sentence?",
                  "الشمس ___ في السماء. أي كلمة تكمل الجملة؟",
                  ["cold", "hot", "dark", "wet"],
                  1, "cloze",
                  "The sun makes the day warm and bright.",
                  "الشمس تجعل النهار دافئاً ومضيئاً.",
                  "'hot' completes the sentence: 'The sun is hot in the sky.'",
                  "كلمة «hot» تكمل الجملة: «The sun is hot in the sky.»"),
        concept_q("Omar reads a book about the sea. He likes fish. What does Omar read about?",
                  "عمر يقرأ كتاباً عن البحر. إنه يحب السمك. عمّاذا يقرأ عمر؟",
                  ["The sky", "The sea", "The desert", "The moon"],
                  1, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says Omar reads a book about the sea.",
                  "القصة تقول إن عمر يقرأ كتاباً عن البحر."),
        concept_q("Sara ___ a book every night. Which word completes the sentence?",
                  "سارة ___ كتاباً كل ليلة. أي كلمة تكمل الجملة؟",
                  ["read", "reads", "reading", "reader"],
                  1, "cloze",
                  "Sara is one person, so the verb ends in -s.",
                  "سارة شخص واحد، لذا ينتهي الفعل بـ -s.",
                  "'reads' completes the sentence: 'Sara reads a book every night.'",
                  "كلمة «reads» تكمل الجملة: «Sara reads a book every night.»"),
    ], ["reading_comprehension", "cloze"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do we read a passage carefully before answering?",
                  "لماذا نقرأ الفقرة بعناية قبل الإجابة؟",
                  ["The answer is in the details", "To make reading slower",
                   "To count the words", "To find the longest word"],
                  0, "reading_reasoning",
                  "The details tell us the answer.",
                  "التفاصيل تخبرنا بالإجابة.",
                  "The answer is in the details — Sara's ball is red because the story says so.",
                  "الإجابة في التفاصيل — كرة سارة حمراء لأن القصة تقول ذلك."),
        concept_q("Why does the missing word have to fit the sentence?",
                  "لماذا يجب أن تناسب الكلمة المفقودة الجملة؟",
                  ["It must make sense and use the right grammar",
                   "It must be the longest word", "It must start with a capital",
                   "It must rhyme"],
                  0, "reading_reasoning",
                  "A sentence only works when every word fits.",
                  "الجملة لا تعمل إلا عندما تناسبها كل كلمة.",
                  "The missing word must make sense and use the right grammar — 'Sara reads', not 'Sara read'.",
                  "الكلمة المفقودة يجب أن تكون منطقية وأن تستخدم القاعدة الصحيحة — «Sara reads» وليس «Sara read»."),
        concept_q("Why do we ask questions about a story we read?",
                  "لماذا نسأل أسئلة عن قصة قرأناها؟",
                  ["To check we understood it", "To make the story longer",
                   "To change the ending", "To count the pages"],
                  0, "reading_reasoning",
                  "Questions show us what we remember.",
                  "الأسئلة تُظهر لنا ما تذكرناه.",
                  "Asking questions checks that we understood the story.",
                  "طرح الأسئلة يتحقق من أننا فهمنا القصة."),
        concept_q("Why is 'reads' right in 'Sara ___ a book'?",
                  "لماذا كلمة «reads» صحيحة في جملة «Sara ___ a book»؟",
                  ["'Sara' is one person, so the verb ends in -s",
                   "Because 'Sara' is long", "Because 'book' is a noun",
                   "Because the sentence is short"],
                  0, "reading_reasoning",
                  "One person (he, she, it) takes a verb with -s.",
                  "الشخص الواحد (he أو she أو it) يأخذ فعلاً ينتهي بـ -s.",
                  "'Sara' is one person, so the verb takes -s: 'Sara reads a book'.",
                  "«سارة» شخص واحد، لذا يأخذ الفعل -s: «Sara reads a book»."),
    ], ["reading_reasoning"])

    # Consonants: sea 1/3, read 2/4, milk 3/4.
    s07 = puzzle_stage(r, 7, consonant_pairs(["sea", "read", "milk"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many quarters of the letters in 'milk' are consonants?",
                                 "كم ربعاً من حروف كلمة «milk» حروف ساكنة؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "'sea' has 3 letters: 2 vowels (e, a) and 1 consonant (s). "
                           "'read' has 4 letters: 2 vowels (e, a) and 2 consonants (r, d). "
                           "'milk' has 4 letters: 1 vowel (i) and 3 consonants (m, l, k). "
                           "Match the fractions, then answer the question.",
                           "كلمة «sea» فيها 3 حروف: حرفا علّة (e و a) وحرف ساكن واحد (s). "
                           "وكلمة «read» فيها 4 حروف: حرفا علّة (e و a) وحرفان ساكنان (r و d). "
                           "وكلمة «milk» فيها 4 حروف: حرف علّة واحد (i) و3 حروف ساكنة (m و l و k). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", "sun", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 380.0,
                    "Catch the multiples of 3! The word 'sun' has 3 letters.",
                    "اجمع مضاعفات العدد 3! كلمة «sun» فيها 3 حروف.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("Ali has a blue bike. He rides it to school every day. What colour is Ali's bike?",
                  "علي عنده دراجة زرقاء. يركبها إلى المدرسة كل يوم. ما لون دراجة علي؟",
                  ["Blue", "Red", "Green", "Yellow"],
                  0, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says Ali has a blue bike.",
                  "القصة تقول إن علي عنده دراجة زرقاء."),
        concept_q("The dog ___ after the ball. Which word completes the sentence?",
                  "الكلب ___ خلف الكرة. أي كلمة تكمل الجملة؟",
                  ["run", "runs", "running", "runner"],
                  1, "cloze",
                  "The dog is one animal, so the verb ends in -s.",
                  "الكلب حيوان واحد، لذا ينتهي الفعل بـ -s.",
                  "'runs' completes the sentence: 'The dog runs after the ball.'",
                  "كلمة «runs» تكمل الجملة: «The dog runs after the ball.»"),
        concept_q("Lina drinks milk for breakfast. Then she goes to school. What does Lina drink?",
                  "لينا تشرب الحليب في الفطور. ثم تذهب إلى المدرسة. ماذا تشرب لينا؟",
                  ["Juice", "Milk", "Water", "Tea"],
                  1, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says Lina drinks milk for breakfast.",
                  "القصة تقول إن لينا تشرب الحليب في الفطور."),
        concept_q("We drink ___ when we are thirsty. Which word completes the sentence?",
                  "نحن نشرب ___ عندما نعطش. أي كلمة تكمل الجملة؟",
                  ["bread", "water", "stone", "paper"],
                  1, "cloze",
                  "We drink something liquid when we are thirsty.",
                  "نشرب شيئاً سائلاً عندما نعطش.",
                  "'water' completes the sentence: 'We drink water when we are thirsty.'",
                  "كلمة «water» تكمل الجملة: «We drink water when we are thirsty.»"),
        concept_q("Sara has a red ball. She plays with it in the garden. Where does Sara play?",
                  "سارة عندها كرة حمراء. تلعب بها في الحديقة. أين تلعب سارة؟",
                  ["In the garden", "In the sea", "In the school", "In the river"],
                  0, "reading_comprehension",
                  "Look back at the second sentence.",
                  "ارجع إلى الجملة الثانية.",
                  "The story says Sara plays with her ball in the garden.",
                  "القصة تقول إن سارة تلعب بكرتها في الحديقة."),
        concept_q("Why do we read a passage carefully before answering?",
                  "لماذا نقرأ الفقرة بعناية قبل الإجابة؟",
                  ["To make reading slower", "The answer is in the details",
                   "To count the words", "To find the longest word"],
                  1, "reading_reasoning",
                  "The details tell us the answer.",
                  "التفاصيل تخبرنا بالإجابة.",
                  "The answer is in the details — Sara's ball is red because the story says so.",
                  "الإجابة في التفاصيل — كرة سارة حمراء لأن القصة تقول ذلك."),
    ], ["reading_comprehension", "cloze", "reading_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Omar reads a book about the sea. He likes fish. What does Omar like?",
                  "عمر يقرأ كتاباً عن البحر. إنه يحب السمك. ماذا يحب عمر؟",
                  ["Fish", "Birds", "Cats", "Dogs"],
                  0, "reading_comprehension",
                  "Look back at the second sentence.",
                  "ارجع إلى الجملة الثانية.",
                  "The story says Omar likes fish.",
                  "القصة تقول إن عمر يحب السمك."),
        concept_q("The cat sleeps under the tree. It is a hot day. Why does the cat sleep under the tree?",
                  "القطة تنام تحت الشجرة. إنه يوم حار. لماذا تنام القطة تحت الشجرة؟",
                  ["To stay cool in the shade", "To catch a bird",
                   "To drink water", "To play with a ball"],
                  0, "reading_comprehension",
                  "It is a hot day — where is it cool?",
                  "إنه يوم حار — أين يكون الجو بارداً؟",
                  "The cat sleeps under the tree to stay cool in the shade on a hot day.",
                  "القطة تنام تحت الشجرة لتبقى باردة في الظل في يوم حار."),
        concept_q("Lina drinks milk for breakfast. Then she goes to school. When does Lina go to school?",
                  "لينا تشرب الحليب في الفطور. ثم تذهب إلى المدرسة. متى تذهب لينا إلى المدرسة؟",
                  ["After breakfast", "Before breakfast", "At night", "At noon"],
                  0, "reading_comprehension",
                  "Look at the word 'Then'.",
                  "انظر إلى كلمة «Then».",
                  "'Then' means after — Lina goes to school after breakfast.",
                  "كلمة «Then» تعني بعد ذلك — لينا تذهب إلى المدرسة بعد الفطور."),
        concept_q("The sun is ___ in the sky. Which word completes the sentence?",
                  "الشمس ___ في السماء. أي كلمة تكمل الجملة؟",
                  ["hot", "cold", "dark", "wet"],
                  0, "cloze",
                  "The sun makes the day warm and bright.",
                  "الشمس تجعل النهار دافئاً ومضيئاً.",
                  "'hot' completes the sentence: 'The sun is hot in the sky.'",
                  "كلمة «hot» تكمل الجملة: «The sun is hot in the sky.»"),
        concept_q("Sara ___ a book every night. Which word completes the sentence?",
                  "سارة ___ كتاباً كل ليلة. أي كلمة تكمل الجملة؟",
                  ["reads", "read", "reading", "reader"],
                  0, "cloze",
                  "Sara is one person, so the verb ends in -s.",
                  "سارة شخص واحد، لذا ينتهي الفعل بـ -s.",
                  "'reads' completes the sentence: 'Sara reads a book every night.'",
                  "كلمة «reads» تكمل الجملة: «Sara reads a book every night.»"),
        concept_q("Why is 'reads' right in 'Sara ___ a book'?",
                  "لماذا كلمة «reads» صحيحة في جملة «Sara ___ a book»؟",
                  ["Because 'Sara' is long", "'Sara' is one person, so the verb ends in -s",
                   "Because 'book' is a noun", "Because the sentence is short"],
                  1, "reading_reasoning",
                  "One person (he, she, it) takes a verb with -s.",
                  "الشخص الواحد (he أو she أو it) يأخذ فعلاً ينتهي بـ -s.",
                  "'Sara' is one person, so the verb takes -s: 'Sara reads a book'.",
                  "«سارة» شخص واحد، لذا يأخذ الفعل -s: «Sara reads a book»."),
    ], ["reading_comprehension", "cloze", "reading_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    s01 = quiz_stage(r, 1, [
        concept_q("What does 'unhappy' mean?",
                  "ماذا تعني كلمة «unhappy»؟",
                  ["Not happy", "Very happy", "Happy again", "A happy person"],
                  0, "word_formation",
                  "The prefix 'un-' means 'not'.",
                  "البادئة «un-» تعني «ليس».",
                  "'unhappy' means 'not happy' — un- + happy.",
                  "كلمة «unhappy» تعني «غير سعيد» — un- + happy."),
        concept_q("'redo' means to do something ___.",
                  "كلمة «redo» تعني أن تفعل شيئاً ___.",
                  ["again", "never", "badly", "quickly"],
                  0, "word_formation",
                  "The prefix 're-' means 'again'.",
                  "البادئة «re-» تعني «مرة أخرى».",
                  "'redo' means to do something again — re- + do.",
                  "كلمة «redo» تعني أن تفعل شيئاً مرة أخرى — re- + do."),
        concept_q("What does 'dislike' mean?",
                  "ماذا تعني كلمة «dislike»؟",
                  ["Not like", "Like a lot", "Like again", "Like a little"],
                  0, "word_formation",
                  "The prefix 'dis-' means 'not'.",
                  "البادئة «dis-» تعني «ليس».",
                  "'dislike' means 'not like' — dis- + like.",
                  "كلمة «dislike» تعني «لا يحب» — dis- + like."),
        concept_q("Which word means 'not kind'?",
                  "أي كلمة تعني «غير لطيف»؟",
                  ["unkind", "rekind", "kindful", "kindless"],
                  0, "word_formation",
                  "Add 'un-' (not) to 'kind'.",
                  "أضف «un-» (ليس) إلى «kind».",
                  "'unkind' means 'not kind' — un- + kind.",
                  "كلمة «unkind» تعني «غير لطيف» — un- + kind."),
    ], ["word_formation"])

    # Vowels: redo 2/4, happy 1/5, bee 2/3, big 1/3.
    s02 = puzzle_stage(r, 2, vowel_pairs(["redo", "happy", "bee", "big"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'redo' has 4 letters and 2 vowels. "
                           "'happy' has 5 letters and 1 vowel. "
                           "'bee' has 3 letters and 2 vowels. "
                           "'big' has 3 letters and 1 vowel. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «redo» فيها 4 حروف وحرفا علّة. "
                           "وكلمة «happy» فيها 5 حروف وحرف علّة واحد. "
                           "وكلمة «bee» فيها 3 حروف وحرفا علّة. "
                           "وكلمة «big» فيها 3 حروف وحرف علّة واحد. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What does 'careful' mean?",
                  "ماذا تعني كلمة «careful»؟",
                  ["Full of care", "Without care", "A care person", "Care again"],
                  0, "word_formation",
                  "The suffix '-ful' means 'full of'.",
                  "اللاحقة «-ful» تعني «مليء بـ».",
                  "'careful' means 'full of care' — care + -ful.",
                  "كلمة «careful» تعني «حذر / مليء بالعناية» — care + -ful."),
        concept_q("What does 'careless' mean?",
                  "ماذا تعني كلمة «careless»؟",
                  ["Without care", "Full of care", "Care again", "Very careful"],
                  0, "word_formation",
                  "The suffix '-less' means 'without'.",
                  "اللاحقة «-less» تعني «بدون».",
                  "'careless' means 'without care' — care + -less.",
                  "كلمة «careless» تعني «مهمل / بدون عناية» — care + -less."),
        concept_q("Which is the comparative of 'big'?",
                  "أي كلمة هي صيغة المقارنة من «big»؟",
                  ["bigger", "biggest", "bigly", "more big"],
                  0, "word_formation",
                  "The comparative compares two things and adds -er.",
                  "صيغة المقارنة تقارن بين شيئين وتضيف -er.",
                  "The comparative of 'big' is 'bigger' — big + -er.",
                  "صيغة المقارنة من «big» هي «bigger» — big + -er."),
        concept_q("Which is the superlative of 'big'?",
                  "أي كلمة هي صيغة التفضيل من «big»؟",
                  ["biggest", "bigger", "bigly", "most big"],
                  0, "word_formation",
                  "The superlative compares three or more things and adds -est.",
                  "صيغة التفضيل تقارن بين ثلاثة أشياء أو أكثر وتضيف -est.",
                  "The superlative of 'big' is 'biggest' — big + -est.",
                  "صيغة التفضيل من «big» هي «biggest» — big + -est."),
    ], ["word_formation"])

    s04 = run_stage(r, 4, "multiple_of_5", "happy", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    5, 360.0,
                    "Catch the multiples of 5! The word 'happy' has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة «happy» فيها 5 حروف.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("What does 'unhappy' mean?",
                  "ماذا تعني كلمة «unhappy»؟",
                  ["Very happy", "Not happy", "Happy again", "A happy person"],
                  1, "word_formation",
                  "The prefix 'un-' means 'not'.",
                  "البادئة «un-» تعني «ليس».",
                  "'unhappy' means 'not happy' — un- + happy.",
                  "كلمة «unhappy» تعني «غير سعيد» — un- + happy."),
        concept_q("'redo' means to do something ___.",
                  "كلمة «redo» تعني أن تفعل شيئاً ___.",
                  ["never", "again", "badly", "quickly"],
                  1, "word_formation",
                  "The prefix 're-' means 'again'.",
                  "البادئة «re-» تعني «مرة أخرى».",
                  "'redo' means to do something again — re- + do.",
                  "كلمة «redo» تعني أن تفعل شيئاً مرة أخرى — re- + do."),
        concept_q("What does 'careful' mean?",
                  "ماذا تعني كلمة «careful»؟",
                  ["Without care", "Full of care", "A care person", "Care again"],
                  1, "word_formation",
                  "The suffix '-ful' means 'full of'.",
                  "اللاحقة «-ful» تعني «مليء بـ».",
                  "'careful' means 'full of care' — care + -ful.",
                  "كلمة «careful» تعني «حذر / مليء بالعناية» — care + -ful."),
        concept_q("Which is the comparative of 'big'?",
                  "أي كلمة هي صيغة المقارنة من «big»؟",
                  ["biggest", "bigger", "bigly", "more big"],
                  1, "word_formation",
                  "The comparative compares two things and adds -er.",
                  "صيغة المقارنة تقارن بين شيئين وتضيف -er.",
                  "The comparative of 'big' is 'bigger' — big + -er.",
                  "صيغة المقارنة من «big» هي «bigger» — big + -er."),
        concept_q("Which is the superlative of 'big'?",
                  "أي كلمة هي صيغة التفضيل من «big»؟",
                  ["bigger", "biggest", "bigly", "most big"],
                  1, "word_formation",
                  "The superlative compares three or more things and adds -est.",
                  "صيغة التفضيل تقارن بين ثلاثة أشياء أو أكثر وتضيف -est.",
                  "The superlative of 'big' is 'biggest' — big + -est.",
                  "صيغة التفضيل من «big» هي «biggest» — big + -est."),
    ], ["word_formation"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why does 'un-' change a word's meaning?",
                  "لماذا تغيّر البادئة «un-» معنى الكلمة؟",
                  ["It means 'not', so it makes the opposite",
                   "It makes the word longer", "It makes the word a noun",
                   "It changes the first letter"],
                  0, "word_reasoning",
                  "'un-' means 'not'.",
                  "البادئة «un-» تعني «ليس».",
                  "'un-' means 'not', so 'unhappy' is the opposite of 'happy'.",
                  "البادئة «un-» تعني «ليس»، لذا كلمة «unhappy» هي عكس كلمة «happy»."),
        concept_q("Why do we add '-er' and '-est' to short adjectives?",
                  "لماذا نضيف «-er» و «-est» إلى الصفات القصيرة؟",
                  ["To compare things: bigger, biggest", "To make them nouns",
                   "To make them verbs", "To change their spelling"],
                  0, "word_reasoning",
                  "'-er' compares two things, '-est' compares three or more.",
                  "«-er» تقارن بين شيئين، و«-est» تقارن بين ثلاثة أشياء أو أكثر.",
                  "We add '-er' to compare two things (bigger) and '-est' to compare three or more (biggest).",
                  "نضيف «-er» للمقارنة بين شيئين (bigger) و«-est» للمقارنة بين ثلاثة أشياء أو أكثر (biggest)."),
        concept_q("Why does 'careful' mean 'full of care'?",
                  "لماذا تعني كلمة «careful» «مليء بالعناية»؟",
                  ["The suffix '-ful' means 'full of'", "The suffix '-ful' means 'without'",
                   "'care' is a verb", "'care' is a place"],
                  0, "word_reasoning",
                  "The suffix '-ful' means 'full of'.",
                  "اللاحقة «-ful» تعني «مليء بـ».",
                  "'careful' is care + -ful, and '-ful' means 'full of' — full of care.",
                  "كلمة «careful» هي care + -ful، واللاحقة «-ful» تعني «مليء بـ» — مليء بالعناية."),
        concept_q("Why do we say 'walked' for the past of 'walk'?",
                  "لماذا نقول «walked» للماضي من «walk»؟",
                  ["We add '-ed' to show it already happened",
                   "To make the word longer", "Because 'walk' is short",
                   "To make it a noun"],
                  0, "word_reasoning",
                  "The past tense shows that something already happened.",
                  "زمن الماضي يدل على أن شيئاً ما حدث بالفعل.",
                  "We add '-ed' to a regular verb to show the past: walk -> walked.",
                  "نضيف «-ed» إلى الفعل المنتظم للدلالة على الماضي: walk -> walked."),
    ], ["word_reasoning"])

    # Consonants: redo 2/4, school 4/6, sun 2/3.
    s07 = puzzle_stage(r, 7, consonant_pairs(["redo", "school", "sun"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many sixths of the letters in 'school' are consonants?",
                                 "كم سُدساً من حروف كلمة «school» حروف ساكنة؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "'redo' has 4 letters: 2 vowels (e, o) and 2 consonants (r, d). "
                           "'school' has 6 letters: 2 vowels (o, o) and 4 consonants (s, c, h, l). "
                           "'sun' has 3 letters: 1 vowel (u) and 2 consonants (s, n). "
                           "Match the fractions, then answer the question.",
                           "كلمة «redo» فيها 4 حروف: حرفا علّة (e و o) وحرفان ساكنان (r و d). "
                           "وكلمة «school» فيها 6 حروف: حرفا علّة (o و o) و4 حروف ساكنة (s و c و h و l). "
                           "وكلمة «sun» فيها 3 حروف: حرف علّة واحد (u) وحرفان ساكنان (s و n). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", "big", [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6],
                    6, 400.0,
                    "Catch the multiples of 3! The word 'big' has 3 letters.",
                    "اجمع مضاعفات العدد 3! كلمة «big» فيها 3 حروف.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("What is the past tense of 'walk'?",
                  "ما زمن الماضي من الفعل «walk»؟",
                  ["walked", "walks", "walking", "walker"],
                  0, "past_tense",
                  "Regular verbs add -ed for the past.",
                  "الأفعال المنتظمة تضيف -ed للماضي.",
                  "The past tense of 'walk' is 'walked' — walk + -ed.",
                  "زمن الماضي من «walk» هو «walked» — walk + -ed."),
        concept_q("What is the past tense of 'run'?",
                  "ما زمن الماضي من الفعل «run»؟",
                  ["runned", "ran", "running", "runs"],
                  1, "past_tense",
                  "'run' is irregular — its past is a new word.",
                  "الفعل «run» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'run' is 'ran'.",
                  "زمن الماضي من «run» هو «ran»."),
        concept_q("What is the past tense of 'eat'?",
                  "ما زمن الماضي من الفعل «eat»؟",
                  ["eated", "eats", "ate", "eating"],
                  2, "past_tense",
                  "'eat' is irregular — its past is a new word.",
                  "الفعل «eat» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'eat' is 'ate'.",
                  "زمن الماضي من «eat» هو «ate»."),
        concept_q("What is the past tense of 'go'?",
                  "ما زمن الماضي من الفعل «go»؟",
                  ["goed", "goes", "going", "went"],
                  3, "past_tense",
                  "'go' is irregular — its past is a new word.",
                  "الفعل «go» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'go' is 'went'.",
                  "زمن الماضي من «go» هو «went»."),
        concept_q("What is the past tense of 'see'?",
                  "ما زمن الماضي من الفعل «see»؟",
                  ["seed", "saw", "sees", "seeing"],
                  1, "past_tense",
                  "'see' is irregular — its past is a new word.",
                  "الفعل «see» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'see' is 'saw'.",
                  "زمن الماضي من «see» هو «saw»."),
        concept_q("What is the past tense of 'write'?",
                  "ما زمن الماضي من الفعل «write»؟",
                  ["writed", "writes", "writing", "wrote"],
                  3, "past_tense",
                  "'write' is irregular — its past is a new word.",
                  "الفعل «write» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'write' is 'wrote'.",
                  "زمن الماضي من «write» هو «wrote»."),
    ], ["past_tense"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which word means 'not kind'?",
                  "أي كلمة تعني «غير لطيف»؟",
                  ["rekind", "unkind", "kindful", "kindless"],
                  1, "word_formation",
                  "Add 'un-' (not) to 'kind'.",
                  "أضف «un-» (ليس) إلى «kind».",
                  "'unkind' means 'not kind' — un- + kind.",
                  "كلمة «unkind» تعني «غير لطيف» — un- + kind."),
        concept_q("What does 'careless' mean?",
                  "ماذا تعني كلمة «careless»؟",
                  ["Full of care", "Without care", "Care again", "Very careful"],
                  1, "word_formation",
                  "The suffix '-less' means 'without'.",
                  "اللاحقة «-less» تعني «بدون».",
                  "'careless' means 'without care' — care + -less.",
                  "كلمة «careless» تعني «مهمل / بدون عناية» — care + -less."),
        concept_q("Which is the superlative of 'big'?",
                  "أي كلمة هي صيغة التفضيل من «big»؟",
                  ["bigger", "biggest", "bigly", "most big"],
                  1, "word_formation",
                  "The superlative compares three or more things and adds -est.",
                  "صيغة التفضيل تقارن بين ثلاثة أشياء أو أكثر وتضيف -est.",
                  "The superlative of 'big' is 'biggest' — big + -est.",
                  "صيغة التفضيل من «big» هي «biggest» — big + -est."),
        concept_q("What is the past tense of 'eat'?",
                  "ما زمن الماضي من الفعل «eat»؟",
                  ["eated", "ate", "eats", "eating"],
                  1, "past_tense",
                  "'eat' is irregular — its past is a new word.",
                  "الفعل «eat» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'eat' is 'ate'.",
                  "زمن الماضي من «eat» هو «ate»."),
        concept_q("What is the past tense of 'go'?",
                  "ما زمن الماضي من الفعل «go»؟",
                  ["goed", "went", "goes", "going"],
                  1, "past_tense",
                  "'go' is irregular — its past is a new word.",
                  "الفعل «go» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'go' is 'went'.",
                  "زمن الماضي من «go» هو «went»."),
        concept_q("Why does 'un-' change a word's meaning?",
                  "لماذا تغيّر البادئة «un-» معنى الكلمة؟",
                  ["It makes the word longer", "It means 'not', so it makes the opposite",
                   "It makes the word a noun", "It changes the first letter"],
                  1, "word_reasoning",
                  "'un-' means 'not'.",
                  "البادئة «un-» تعني «ليس».",
                  "'un-' means 'not', so 'unhappy' is the opposite of 'happy'.",
                  "البادئة «un-» تعني «ليس»، لذا كلمة «unhappy» هي عكس كلمة «happy»."),
    ], ["word_formation", "past_tense", "word_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    s01 = quiz_stage(r, 1, [
        concept_q("What does the Arabic word «قطة» mean in English?",
                  "ما معنى الكلمة العربية «قطة» بالإنجليزية؟",
                  ["dog", "cat", "bird", "fish"],
                  1, "word_meaning",
                  "It is the animal that says 'meow'.",
                  "إنه الحيوان الذي يقول «مواء».",
                  "«قطة» means 'cat' in English.",
                  "«قطة» تعني 'cat' بالإنجليزية."),
        concept_q("Which word rhymes with 'cat'?",
                  "أي كلمة لها نفس القافية مع كلمة «cat»؟",
                  ["dog", "hat", "sun", "red"],
                  1, "rhymes",
                  "Rhyming words end with the same sound — 'cat' ends with 'at'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «cat» تنتهي بصوت «at».",
                  "'hat' rhymes with 'cat' — both end with 'at'.",
                  "كلمة «hat» لها نفس قافية «cat» — كلتاهما تنتهي بـ «at»."),
        concept_q("Which letter does the word 'sun' start with?",
                  "بأي حرف تبدأ كلمة «sun»؟",
                  ["M", "S", "C", "D"],
                  1, "letter_order",
                  "Look at the first letter of 'sun'.",
                  "انظر إلى الحرف الأول من كلمة «sun».",
                  "'sun' starts with S — s-s-sun!",
                  "كلمة «sun» تبدأ بالحرف S."),
        concept_q("The word 'moon' has 4 letters. How many are vowels?",
                  "كلمة «moon» فيها 4 حروف. كم حرفاً منها حروف علّة؟",
                  ["1", "2", "3", "4"],
                  1, "vowel_counting",
                  "Vowels are a, e, i, o, u — count them in m-o-o-n.",
                  "حروف العلّة هي a و e و i و o و u — عُدّها في كلمة m-o-o-n.",
                  "'moon' has 2 vowels: o and o.",
                  "كلمة «moon» فيها حرفا علّة: o و o."),
    ], ["word_meaning", "rhymes", "letter_order", "vowel_counting"])

    # Vowels: cat 1/3, moon 2/4, story 1/5, school 2/6.
    s02 = puzzle_stage(r, 2, vowel_pairs(["cat", "moon", "story", "school"]),
                       ["vowel_counting", "fraction_recognition"],
                       instruction_override=(
                           "The word 'cat' has 3 letters and 1 vowel. "
                           "'moon' has 4 letters and 2 vowels. "
                           "'story' has 5 letters and 1 vowel. "
                           "'school' has 6 letters and 2 vowels. "
                           "Match each fraction to the pie that shows it.",
                           "كلمة «cat» فيها 3 حروف وحرف علّة واحد. "
                           "وكلمة «moon» فيها 4 حروف وحرفا علّة. "
                           "وكلمة «story» فيها 5 حروف وحرف علّة واحد. "
                           "وكلمة «school» فيها 6 حروف وحرفا علّة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What is the plural of 'box'?",
                  "ما جمع كلمة «box»؟",
                  ["boxs", "boxes", "boxies", "boxen"],
                  1, "plurals",
                  "Words ending in -x add -es in the plural.",
                  "الكلمات المنتهية بـ -x تضيف -es في الجمع.",
                  "The plural of 'box' is 'boxes'.",
                  "جمع كلمة «box» هو «boxes»."),
        concept_q("What does the Arabic word «أحمر» mean in English?",
                  "ما معنى الكلمة العربية «أحمر» بالإنجليزية؟",
                  ["blue", "red", "green", "yellow"],
                  1, "translation",
                  "It is the colour of a ripe tomato.",
                  "إنه لون الطماطم الناضجة.",
                  "«أحمر» means 'red' in English.",
                  "«أحمر» تعني 'red' بالإنجليزية."),
        concept_q("Which is correct: 'an apple' or 'a apple'?",
                  "أيها صحيح: «an apple» أم «a apple»؟",
                  ["a apple", "an apple", "an apples", "a apples"],
                  1, "plurals",
                  "We use 'an' before a word that starts with a vowel sound.",
                  "نستخدم «an» قبل الكلمة التي تبدأ بصوت حرف علّة.",
                  "'an apple' is correct — 'apple' starts with a vowel sound.",
                  "«an apple» صحيحة — كلمة «apple» تبدأ بصوت حرف علّة."),
        concept_q("Which word describes a noun?",
                  "أي كلمة تصف الاسم؟",
                  ["happy", "run", "dog", "quickly"],
                  0, "grammar",
                  "An adjective describes a noun.",
                  "الصفة تصف الاسم.",
                  "'happy' is an adjective — it describes a noun. 'run' is a verb, 'dog' is a noun.",
                  "كلمة «happy» صفة — تصف الاسم. أما «run» ففعل، و«dog» فاسم."),
    ], ["plurals", "translation", "grammar"])

    s04 = run_stage(r, 4, "even", "word", [2, 5, 8, 3, 12, 7, 20, 9, 14, 6],
                    5, 400.0,
                    "Catch the even numbers! The word 'word' has 4 letters, and 4 is even.",
                    "اجمع الأعداد الزوجية! كلمة «word» فيها 4 حروف، والعدد 4 زوجي.",
                    ["number_sense", "word_length"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which word rhymes with 'sun'?",
                  "أي كلمة لها نفس القافية مع كلمة «sun»؟",
                  ["cat", "fun", "dog", "red"],
                  1, "rhymes",
                  "Rhyming words end with the same sound — 'sun' ends with 'un'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «sun» تنتهي بصوت «un».",
                  "'fun' rhymes with 'sun' — both end with 'un'.",
                  "كلمة «fun» لها نفس قافية «sun» — كلتاهما تنتهي بـ «un»."),
        concept_q("What does the Arabic word «أسد» mean in English?",
                  "ما معنى الكلمة العربية «أسد» بالإنجليزية؟",
                  ["elephant", "lion", "bird", "fish"],
                  1, "translation",
                  "It is the king of animals, with a big mane.",
                  "إنه ملك الحيوانات، وله عُرف كبير.",
                  "«أسد» means 'lion' in English.",
                  "«أسد» تعني 'lion' بالإنجليزية."),
        concept_q("Which word has a silent 'k'?",
                  "أي كلمة فيها حرف «k» صامت؟",
                  ["kite", "king", "knight", "kick"],
                  2, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'knight' has a silent 'k' — we say 'night', but we write 'knight'.",
                  "كلمة «knight» فيها حرف «k» صامت — ننطقها «night» لكننا نكتبها «knight»."),
        concept_q("What is the plural of 'baby'?",
                  "ما جمع كلمة «baby»؟",
                  ["babys", "babies", "babyes", "baby"],
                  1, "plurals",
                  "Words ending in -y after a consonant change -y to -ies.",
                  "الكلمات المنتهية بـ -y بعد حرف ساكن تغيّر -y إلى -ies.",
                  "The plural of 'baby' is 'babies'.",
                  "جمع كلمة «baby» هو «babies»."),
        concept_q("The sun is ___ in the sky. Which word completes the sentence?",
                  "الشمس ___ في السماء. أي كلمة تكمل الجملة؟",
                  ["cold", "hot", "dark", "wet"],
                  1, "cloze",
                  "The sun makes the day warm and bright.",
                  "الشمس تجعل النهار دافئاً ومضيئاً.",
                  "'hot' completes the sentence: 'The sun is hot in the sky.'",
                  "كلمة «hot» تكمل الجملة: «The sun is hot in the sky.»"),
    ], ["rhymes", "translation", "spelling", "plurals", "cloze"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do we start a sentence with a capital letter?",
                  "لماذا نبدأ الجملة بحرف كبير؟",
                  ["To make the sentence longer", "To show a new sentence is starting",
                   "To hide the words", "To start a new word"],
                  1, "sentence_reasoning",
                  "A capital letter is a sign that tells the reader something is beginning.",
                  "الحرف الكبير علامة تخبر القارئ أن شيئاً ما يبدأ.",
                  "A capital letter shows the reader that a new sentence is starting.",
                  "الحرف الكبير يُظهر للقارئ أن جملة جديدة تبدأ."),
        concept_q("Why do rhyming words help us learn to read?",
                  "لماذا تساعدنا الكلمات المتقافية على تعلم القراءة؟",
                  ["They are always long words",
                   "They sound alike at the end, so we spot the pattern",
                   "They start with the same letter", "They mean the same thing"],
                  1, "word_reasoning",
                  "Rhymes make a pattern our ears can hear.",
                  "القوافي تصنع نمطاً تسمعه آذاننا.",
                  "Rhyming words sound alike at the end, so we spot the pattern and read new words faster.",
                  "الكلمات المتقافية تتشابه في النهاية، فنلاحظ النمط ونقرأ الكلمات الجديدة أسرع."),
        concept_q("Why do we say 'walked' for the past of 'walk'?",
                  "لماذا نقول «walked» للماضي من «walk»؟",
                  ["To make the word longer", "We add '-ed' to show it already happened",
                   "Because 'walk' is short", "To make it a noun"],
                  1, "word_reasoning",
                  "The past tense shows that something already happened.",
                  "زمن الماضي يدل على أن شيئاً ما حدث بالفعل.",
                  "We add '-ed' to a regular verb to show the past: walk -> walked.",
                  "نضيف «-ed» إلى الفعل المنتظم للدلالة على الماضي: walk -> walked."),
        concept_q("Why do we learn words in two languages?",
                  "لماذا نتعلم الكلمات بلغتين؟",
                  ["To make words longer", "To talk to more people and read more books",
                   "To forget our first language", "To count faster"],
                  1, "translation_reasoning",
                  "Two languages open two worlds of people and books.",
                  "لغتان تفتحان عالمين من الناس والكتب.",
                  "Learning words in two languages lets us talk to more people and read more books.",
                  "تعلّم الكلمات بلغتين يتيح لنا التحدث إلى مزيد من الناس وقراءة مزيد من الكتب."),
    ], ["sentence_reasoning", "word_reasoning", "translation_reasoning"])

    # Consonants: moon 2/4, banana 3/6, school 4/6.
    s07 = puzzle_stage(r, 7, consonant_pairs(["moon", "banana", "school"]),
                       ["vowel_counting", "consonant_counting", "fraction_multi_step"],
                       followup=("How many sixths of the letters in 'school' are consonants?",
                                 "كم سُدساً من حروف كلمة «school» حروف ساكنة؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "'moon' has 4 letters: 2 vowels (o, o) and 2 consonants (m, n). "
                           "'banana' has 6 letters: 3 vowels (a, a, a) and 3 consonants (b, n, n). "
                           "'school' has 6 letters: 2 vowels (o, o) and 4 consonants (s, c, h, l). "
                           "Match the fractions, then answer the question.",
                           "كلمة «moon» فيها 4 حروف: حرفا علّة (o و o) وحرفان ساكنان (m و n). "
                           "وكلمة «banana» فيها 6 حروف: 3 حروف علّة (a و a و a) و3 حروف ساكنة (b و n و n). "
                           "وكلمة «school» فيها 6 حروف: حرفا علّة (o و o) و4 حروف ساكنة (s و c و h و l). "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", "green", [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3],
                    6, 440.0,
                    "Catch the multiples of 5! The word 'green' has 5 letters.",
                    "اجمع مضاعفات العدد 5! كلمة «green» فيها 5 حروف.",
                    ["number_sense", "word_length"])

    s09 = quiz_stage(r, 9, [
        concept_q("What does the Arabic word «قطة» mean in English?",
                  "ما معنى الكلمة العربية «قطة» بالإنجليزية؟",
                  ["cat", "dog", "bird", "fish"],
                  0, "word_meaning",
                  "It is the animal that says 'meow'.",
                  "إنه الحيوان الذي يقول «مواء».",
                  "«قطة» means 'cat' in English.",
                  "«قطة» تعني 'cat' بالإنجليزية."),
        concept_q("Which word rhymes with 'dog'?",
                  "أي كلمة لها نفس القافية مع كلمة «dog»؟",
                  ["cat", "frog", "bird", "fish"],
                  1, "rhymes",
                  "Rhyming words end with the same sound — 'dog' ends with 'og'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «dog» تنتهي بصوت «og».",
                  "'frog' rhymes with 'dog' — both end with 'og'.",
                  "كلمة «frog» لها نفس قافية «dog» — كلتاهما تنتهي بـ «og»."),
        concept_q("What is the plural of 'child'?",
                  "ما جمع كلمة «child»؟",
                  ["childs", "children", "childes", "childrens"],
                  1, "plurals",
                  "Some words have a special plural — 'child' is one of them.",
                  "بعض الكلمات لها جمع خاص — وكلمة «child» منها.",
                  "The plural of 'child' is 'children'.",
                  "جمع كلمة «child» هو «children»."),
        concept_q("What is the past tense of 'run'?",
                  "ما زمن الماضي من الفعل «run»؟",
                  ["runned", "ran", "running", "runs"],
                  1, "past_tense",
                  "'run' is irregular — its past is a new word.",
                  "الفعل «run» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'run' is 'ran'.",
                  "زمن الماضي من «run» هو «ran»."),
        concept_q("Sara has a red ball. She plays with it in the garden. What colour is Sara's ball?",
                  "سارة عندها كرة حمراء. تلعب بها في الحديقة. ما لون كرة سارة؟",
                  ["Red", "Blue", "Green", "Yellow"],
                  0, "reading_comprehension",
                  "Look back at the first sentence.",
                  "ارجع إلى الجملة الأولى.",
                  "The story says Sara has a red ball.",
                  "القصة تقول إن سارة عندها كرة حمراء."),
        concept_q("What does 'careful' mean?",
                  "ماذا تعني كلمة «careful»؟",
                  ["Without care", "Full of care", "A care person", "Care again"],
                  1, "word_formation",
                  "The suffix '-ful' means 'full of'.",
                  "اللاحقة «-ful» تعني «مليء بـ».",
                  "'careful' means 'full of care' — care + -ful.",
                  "كلمة «careful» تعني «حذر / مليء بالعناية» — care + -ful."),
    ], ["word_meaning", "rhymes", "plurals", "past_tense",
        "reading_comprehension", "word_formation"])

    s10 = quiz_stage(r, 10, [
        concept_q("What does the Arabic word «شمس» mean in English?",
                  "ما معنى الكلمة العربية «شمس» بالإنجليزية؟",
                  ["moon", "sun", "star", "sky"],
                  1, "word_meaning",
                  "It shines in the sky during the day.",
                  "إنها تشرق في السماء أثناء النهار.",
                  "«شمس» means 'sun' in English.",
                  "«شمس» تعني 'sun' بالإنجليزية."),
        concept_q("Which word rhymes with 'night'?",
                  "أي كلمة لها نفس القافية مع كلمة «night»؟",
                  ["dark", "light", "day", "cold"],
                  1, "rhymes",
                  "Rhyming words end with the same sound — 'night' ends with 'ight'.",
                  "الكلمات المتقافية تنتهي بنفس الصوت — كلمة «night» تنتهي بصوت «ight».",
                  "'light' rhymes with 'night' — both end with 'ight'.",
                  "كلمة «light» لها نفس قافية «night» — كلتاهما تنتهي بـ «ight»."),
        concept_q("Which sentence is in the right order?",
                  "أي جملة مرتبة ترتيباً صحيحاً؟",
                  ["The cat sat on the mat.", "Cat the sat mat on the.",
                   "Sat cat the mat on.", "The mat cat on sat."],
                  0, "sentence_building",
                  "A sentence starts with who, then what they do.",
                  "الجملة تبدأ بمن، ثم بما يفعله.",
                  "'The cat sat on the mat.' is in the right order: who (the cat), what (sat), where (on the mat).",
                  "جملة «The cat sat on the mat.» مرتبة ترتيباً صحيحاً: من (the cat)، وماذا (sat)، وأين (on the mat)."),
        concept_q("What is the past tense of 'eat'?",
                  "ما زمن الماضي من الفعل «eat»؟",
                  ["eated", "ate", "eats", "eating"],
                  1, "past_tense",
                  "'eat' is irregular — its past is a new word.",
                  "الفعل «eat» غير منتظم — ماضيه كلمة جديدة.",
                  "The past tense of 'eat' is 'ate'.",
                  "زمن الماضي من «eat» هو «ate»."),
        concept_q("Which word has a silent 'b'?",
                  "أي كلمة فيها حرف «b» صامت؟",
                  ["ball", "lamb", "book", "big"],
                  1, "spelling",
                  "A silent letter is written but not said.",
                  "الحرف الصامت يُكتب ولا يُنطق.",
                  "'lamb' has a silent 'b' — we say 'lam', but we write 'lamb'.",
                  "كلمة «lamb» فيها حرف «b» صامت — ننطقها «lam» لكننا نكتبها «lamb»."),
        concept_q("What does the Arabic word «أزرق» mean in English?",
                  "ما معنى الكلمة العربية «أزرق» بالإنجليزية؟",
                  ["blue", "red", "green", "yellow"],
                  0, "translation",
                  "It is the colour of the sky on a clear day.",
                  "إنه لون السماء في يوم صافٍ.",
                  "«أزرق» means 'blue' in English.",
                  "«أزرق» تعني 'blue' بالإنجليزية."),
    ], ["word_meaning", "rhymes", "sentence_building", "past_tense",
        "spelling", "translation"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ emitter
BUILDERS = {2: region2, 3: region3, 4: region4, 5: region5, 6: region6,
            7: region7, 8: region8, 9: region9, 10: region10}


def _fmt_l10n_entry(key, val):
    return '%s: {"ar": %s, "en": %s}' % (
        json.dumps(key, ensure_ascii=False),
        json.dumps(val["ar"], ensure_ascii=False),
        json.dumps(val["en"], ensure_ascii=False))


def main():
    all_stages = []
    existing_l10n = json.load(open(os.path.join(ROOT, "data", "l10n.json"),
                                   encoding="utf-8"))
    for key, (en, ar) in mixed.UI_KEYS.items():
        L(key, en, ar)
    for r in range(2, 11):
        meta = REGIONS[r]
        L("REGION.LANGUAGE.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.LANGUAGE.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        old_stages = BUILDERS[r]()
        assert len(old_stages) == 10, "region %d has %d stages" % (r, len(old_stages))
        # Workstream B: every Language stage is a MIXED stage (template_id
        # "mixed", 2-3 sections). The old builders above stay as the
        # content source; gen_mixed_sections converts them.
        stages = mixed.convert_region(
            r, old_stages, L, existing_l10n, meta["id"], meta["age"],
            lambda seq, r=r: _difficulty(r, seq))
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "language_r%d_s%02d" % (r, i)
            assert st["template_id"] == "mixed"
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.LANGUAGE.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "language", "region%02d.json" % r)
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
    # language kingdom, preserving the file's compact single-line style.
    kingdoms_path = os.path.join(ROOT, "data", "kingdoms.json")
    with open(kingdoms_path, encoding="utf-8") as f:
        kingdoms = json.load(f)
    language = None
    for k in kingdoms["kingdoms"]:
        if k["kingdom_id"] == "language":
            language = k
            break
    assert language is not None, "language kingdom missing from kingdoms.json"
    listed = [reg["region_id"] for reg in language["regions"]]
    full = ["letter_garden"] + [REGIONS[r]["id"] for r in range(2, 11)]
    if listed == full:
        print("kingdoms.json: language already lists %d regions, unchanged" % len(listed))
    else:
        assert listed == ["letter_garden"], \
            "language regions unexpected: %s" % listed
        for r in range(2, 11):
            meta = REGIONS[r]
            language["regions"].append({
                "background": "bg_%s" % meta["id"],
                "desc_key": "REGION.LANGUAGE.R%d.DESC" % r,
                "medallion": "region_%s" % meta["id"],
                "name_key": "REGION.LANGUAGE.R%d.NAME" % r,
                "region_id": meta["id"]})
        assert [reg["region_id"] for reg in language["regions"]] == full, \
            "language region order broken"
        with open(kingdoms_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(kingdoms, ensure_ascii=False, sort_keys=True,
                               separators=(",", ":")) + "\n")
        print("kingdoms.json: language now lists %d regions" % len(language["regions"]))
    # Global sanity: unique stage ids across the whole project, every
    # referenced locale key exists.
    project_ids = []
    for kdir in ("math", "science", "language"):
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
    print("OK: 90 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

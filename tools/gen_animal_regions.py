#!/usr/bin/env python3
"""Generate KNOWVERSE Animal Kingdom Regions 1-10 (data + locales).

Authoritative content source for Animal R1..R10. Run from the project root:
    python3 tools/gen_animal_regions.py
Writes data/kingdoms/animal/region01.json .. region10.json and the locale
fragment data/l10n_fragments/animal.json (flat {KEY: {"ar": ..., "en": ...}}
format, same as data/l10n.json). It does NOT touch data/l10n.json or
data/kingdoms.json -- the coordinator wires the regions in.

GDD GAP (documented): the GDD/TDD v1.0 defines the Animal Kingdom learning
outcomes (animal groups, habitats, adaptations, food webs, biodiversity,
conservation, ecosystems), signature environments (jungle canopy, wetlands,
coral reefs, savanna, polar region, prehistoric valley), the activity set
(Animal Rescue, Habitat Builder, Food Chain, Animal Sounds, Wildlife
Detective, Ocean Life, Dinosaur Adventure, Animal Match, Ecosystem Builder,
Guardian of Nature) and the story (restore ecosystem balance by matching
species to habitats and needs), but it does NOT define per-region themes.
The mapping below is therefore the documented local choice, following the
doc's outcome/activity list in order with rising difficulty, the section
6.2 ten-stage pattern, and section 6.4 (every stage varies >= 2 dimensions:
objective, content set, interaction, narrative context -- never just a
number):

    R1  animal_groups     Animal groups: mammals, birds, fish, reptiles,
                          amphibians, insects. Guardian of Groups.
    R2  jungle_canopy     Jungle animals and canopy layers. Jungle Guardian.
    R3  savanna           Savanna animals, herds, predators. Savanna Guardian.
    R4  ocean_life        Ocean animals and coral reefs. Ocean Guardian.
    R5  wetlands          Wetlands, ponds, frogs, ducks. Wetland Keeper.
    R6  polar_region      Polar animals and cold adaptations. Polar Guardian.
    R7  adaptations       Adaptations: camouflage, hibernation, migration.
                          Guardian of Adaptations.
    R8  food_chains       Food chains and food webs. Guardian of the Web.
    R9  prehistoric_valley Dinosaurs. Guardian of the Past.
    R10 ecosystem         Ecosystems, balance, conservation.
                          Guardian of Nature.

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the
Language/Science generators: quiz options and puzzle pieces are literal
data strings. English animal-name options ask (in the child's own language,
via locale keys) for the animal that fits a group, a habitat or a job, so
an Arabic-mode child can always understand the question even though the
options are English animal names. Puzzle pieces are fractions (the puzzle
template only shows fraction pies): the stages count animals inside a
group -- e.g. "2 of the 3 animals in the group are mammals" -- computed in
Python and asserted (see group_frac). Number Run items are numbers (the
template only knows even / multiple_of_3 / multiple_of_5): the rule is
tied to a count the child just learned -- a spider has 8 legs and 8 is
even; an ant has 6 legs and 6 is a multiple of 3; a starfish has 5 arms
and 5 is a multiple of 5 (see check_rule_count).

FACTS CHECKED during authoring: penguins are birds that cannot fly; bats
are mammals; dolphins and whales are mammals; T. rex lived about 68-66
million years ago; a spider has 8 legs; an insect has 6 legs; a camel's
hump stores fat, not water; a Pterodactyl was a flying reptile, not a
dinosaur; a real Velociraptor was about the size of a turkey; polar bears
live in the Arctic and penguins in Antarctica -- they never meet in the
wild. Approximations are worded "about / نحو".

Modeled on tools/gen_language_regions.py (same L() helper, stage builders,
_PURPOSE tables) and tools/gen_science_regions.py (same multi-region
REGIONS dict, _place/_opts4 helpers). Differences, all deliberate:
- ALL quiz stages have exactly 4 questions (completion 3/4), so the
  checkpoint (s05), review (s09) and guardian (s10) stages reuse earlier
  questions with new option orders instead of adding 5th/6th questions.
- Difficulty is min(5, _DIFF[seq] + region_number - 1), i.e. the base
  pattern {1:1, 2:1, 3:1, 4:2, 5:2, 6:2, 7:2, 8:3, 9:2, 10:3} plus
  (region_number - 1), capped at 5 like the other generators.
- Number-run fall speed rises 280 (R1) to 400 (R10), +40 on s08.
- Locales go to data/l10n_fragments/animal.json, NOT data/l10n.json.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "animal"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="animal_groups", name_en="Animal Groups",
            name_ar="مجموعات الحيوانات", age="7_9", fall=280,
            topic_en="animal groups: mammals, birds, fish, reptiles, amphibians and insects",
            topic_ar="مجموعات الحيوانات: الثدييات والطيور والأسماك والزواحف والبرمائيات والحشرات",
            desc_en="Animal groups: mammals, birds, fish, reptiles, amphibians and insects — 10 stages",
            desc_ar="مجموعات الحيوانات: الثدييات والطيور والأسماك والزواحف والبرمائيات والحشرات — 10 مراحل",
            guardian_en="Guardian of Groups", guardian_ar="حارس المجموعات",
            skill="animal_groups"),
    2: dict(id="jungle_canopy", name_en="Jungle Canopy",
            name_ar="مظلة الغابة", age="7_9", fall=290,
            topic_en="jungle animals and canopy layers",
            topic_ar="حيوانات الغابة وطبقات المظلة",
            desc_en="Jungle animals and canopy layers: toucans, monkeys, sloths and jaguars — 10 stages",
            desc_ar="حيوانات الغابة وطبقات المظلة: الطوقان والقرود والكسلان والجاغوار — 10 مراحل",
            guardian_en="Jungle Guardian", guardian_ar="حارس الغابة",
            skill="jungle_animals"),
    3: dict(id="savanna", name_en="Savanna",
            name_ar="السافانا", age="7_9", fall=300,
            topic_en="savanna animals, herds and predators",
            topic_ar="حيوانات السافانا والقطعان والمفترسات",
            desc_en="Savanna animals, herds and predators: lions, giraffes, zebras and elephants — 10 stages",
            desc_ar="حيوانات السافانا والقطعان والمفترسات: الأسود والزرافات والحمر الوحشية والأفيال — 10 مراحل",
            guardian_en="Savanna Guardian", guardian_ar="حارس السافانا",
            skill="savanna_animals"),
    4: dict(id="ocean_life", name_en="Ocean Life",
            name_ar="حياة المحيط", age="10_12", fall=310,
            topic_en="ocean animals and coral reefs",
            topic_ar="حيوانات المحيط والشعاب المرجانية",
            desc_en="Ocean animals and coral reefs: whales, sharks, octopuses and clownfish — 10 stages",
            desc_ar="حيوانات المحيط والشعاب المرجانية: الحيتان وأسماك القرش والأخطبوطات وأسماك المهرج — 10 مراحل",
            guardian_en="Ocean Guardian", guardian_ar="حارس المحيط",
            skill="ocean_animals"),
    5: dict(id="wetlands", name_en="Wetlands",
            name_ar="الأراضي الرطبة", age="10_12", fall=320,
            topic_en="wetlands, ponds, frogs and ducks",
            topic_ar="الأراضي الرطبة والبرك والضفادع والبط",
            desc_en="Wetlands, ponds, frogs and ducks: tadpoles, herons, beavers and dragonflies — 10 stages",
            desc_ar="الأراضي الرطبة والبرك والضفادع والبط: الشراغيف والبلشون والقنادس واليعاسيب — 10 مراحل",
            guardian_en="Wetland Keeper", guardian_ar="حارس الأراضي الرطبة",
            skill="wetland_animals"),
    6: dict(id="polar_region", name_en="Polar Region",
            name_ar="المنطقة القطبية", age="10_12", fall=330,
            topic_en="polar animals and cold adaptations",
            topic_ar="حيوانات القطب والتكيفات مع البرد",
            desc_en="Polar animals and cold adaptations: polar bears, penguins and Arctic foxes — 10 stages",
            desc_ar="حيوانات القطب والتكيفات مع البرد: الدببة القطبية والبطاريق والثعالب القطبية — 10 مراحل",
            guardian_en="Polar Guardian", guardian_ar="حارس القطب",
            skill="polar_animals"),
    7: dict(id="adaptations", name_en="Adaptations",
            name_ar="التكيفات", age="10_12", fall=340,
            topic_en="adaptations: camouflage, hibernation and migration",
            topic_ar="التكيفات: التمويه والسبات والهجرة",
            desc_en="Adaptations: camouflage, hibernation and migration — 10 stages",
            desc_ar="التكيفات: التمويه والسبات والهجرة — 10 مراحل",
            guardian_en="Guardian of Adaptations", guardian_ar="حارس التكيفات",
            skill="adaptations"),
    8: dict(id="food_chains", name_en="Food Chains",
            name_ar="سلاسل الغذاء", age="10_12", fall=360,
            topic_en="food chains and food webs",
            topic_ar="سلاسل الغذاء والشبكات الغذائية",
            desc_en="Food chains and food webs: producers, consumers and decomposers — 10 stages",
            desc_ar="سلاسل الغذاء والشبكات الغذائية: المنتجون والمستهلكون والمحللات — 10 مراحل",
            guardian_en="Guardian of the Web", guardian_ar="حارس الشبكة",
            skill="food_chains"),
    9: dict(id="prehistoric_valley", name_en="Prehistoric Valley",
            name_ar="وادي ما قبل التاريخ", age="13_14", fall=380,
            topic_en="dinosaurs",
            topic_ar="الديناصورات",
            desc_en="Dinosaurs: T. rex, Triceratops, Stegosaurus and the world 66 million years ago — 10 stages",
            desc_ar="الديناصورات: تي ريكس وتريسيراتوبس وستيغوصور وعالم ما قبل 66 مليون سنة — 10 مراحل",
            guardian_en="Guardian of the Past", guardian_ar="حارس الماضي",
            skill="dinosaurs"),
    10: dict(id="ecosystem", name_en="Ecosystem",
             name_ar="النظام البيئي", age="13_14", fall=400,
             topic_en="ecosystems, balance and conservation",
             topic_ar="النظم البيئية والتوازن والحفاظ على الطبيعة",
             desc_en="Ecosystems, balance and conservation: habitats, pollinators and endangered animals — 10 stages",
             desc_ar="النظم البيئية والتوازن والحفاظ على الطبيعة: المواطن والملقحات والحيوانات المهددة — 10 مراحل",
             guardian_en="Guardian of Nature", guardian_ar="حارس الطبيعة",
             skill="ecosystems"),
}

# Number-run rule per region (s04 rule, s08 rule): only even /
# multiple_of_3 / multiple_of_5, framed per region by a count the child
# just learned (legs, arms, horns, animals in a group -- checked by
# check_rule_count against the framing count).
RUN_RULES = {
    1: ("even", "multiple_of_3"),
    2: ("even", "multiple_of_5"),
    3: ("even", "multiple_of_3"),
    4: ("multiple_of_5", "even"),
    5: ("even", "multiple_of_3"),
    6: ("multiple_of_3", "even"),
    7: ("multiple_of_5", "even"),
    8: ("even", "multiple_of_3"),
    9: ("multiple_of_3", "multiple_of_5"),
    10: ("even", "multiple_of_3"),
}

ALLOWED_PIES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                (2, 3), (2, 4), (2, 6), (3, 4), (3, 6),
                (4, 4), (4, 6), (5, 6)]


# ---------------------------------------------------------------- helpers
def group_frac(n, t):
    """One puzzle pair: n of t animals in a group share a trait.

    The fraction string is the piece; the group fact is stated in the
    stage instruction (EN+AR) so the child can count it. Asserts the pie
    exists (2/5, 3/5, 4/5 have NO pie art and are never used).
    """
    assert (n, t) in ALLOWED_PIES, "no pie for %d/%d" % (n, t)
    assert 0 <= n <= t and t >= 1, "bad fraction %d/%d" % (n, t)
    return ("%d/%d" % (n, t), n, t)


def check_rule_count(rule, count, what):
    """The number-run rule must match the framing count (legs, arms, ...)."""
    if rule == "even":
        assert count % 2 == 0, "rule even but %s is %d" % (what, count)
    elif rule == "multiple_of_3":
        assert count % 3 == 0, "rule multiple_of_3 but %s is %d" % (what, count)
    elif rule == "multiple_of_5":
        assert count % 5 == 0, "rule multiple_of_5 but %s is %d" % (what, count)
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


def QT(text_en, text_ar, correct, d1, d2, d3, skill,
       hint_en, hint_ar, exp_en, exp_ar, seed):
    """Build a QSpec from (correct + 3 distractors) placed by seed."""
    options, ci = _opts4(correct, d1, d2, d3, seed)
    return QSpec(text_en, text_ar, options, ci, skill,
                 hint_en, hint_ar, exp_en, exp_ar)


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Tap the correct answer."),
    2: ("Count animals in a group", "Look at each group of animals and count how many share something. Match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use animals in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer animal puzzles", "Count the animals in each group, match the fractions, then answer the follow-up question."),
    8: ("A fast animal-count challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("عُدّ الحيوانات في المجموعة", "انظر إلى كل مجموعة من الحيوانات وعُدّ كم منها يشترك في شيء واحد. طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدم الحيوانات في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز الحيوانات الأطول", "عُدّ الحيوانات في كل مجموعة، وطابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ سريع في عدّ الحيوانات", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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
    # Base pattern {1:1, 2:1, 3:1, 4:2, 5:2, 6:2, 7:2, 8:3, 9:2, 10:3}
    # plus (region_number - 1), capped at 5 like the other generators.
    return min(5, _DIFF[seq] + r - 1)


def _completion(n_questions):
    # 4-question quiz / 4-action puzzle -> 3 correct of 4.
    return {"minimum_correct": n_questions - 1 if n_questions <= 5 else n_questions - 2,
            "required_actions": n_questions}


def _lk(r, seq, suffix):
    return "STAGE.ANIMAL.R%d.S%02d.%s" % (r, seq, suffix)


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
          "You defeated the %s! The animals of this region are safe again!" % meta["guardian_en"],
          "هزمت %s! حيوانات هذه المنطقة آمنة من جديد!" % meta["guardian_ar"])
    return {"stage_id": "animal_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    return {"stage_id": "animal_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
            "region_id": REGIONS[r]["id"], "sequence_number": seq,
            "template_id": "puzzle_drag_drop", "age_band": REGIONS[r]["age"],
            "difficulty": _difficulty(r, seq), "skills": skills,
            "locale_keys": {"objective": _lk(r, seq, "OBJECTIVE"),
                            "instruction": _lk(r, seq, "INSTRUCTION")},
            "mechanic": {"allow_hint": True, "pieces": len(pairs),
                         "show_visual_model": True},
            "content": content, "completion": _completion(n),
            "reward_policy": "standard_stage", "content_version": 1}


def run_stage(r, seq, rule, count, what, items, need_correct, fall_speed,
              rule_en, rule_ar, skills):
    check_rule_count(rule, count, what)
    assert RUN_RULES[r][0 if seq == 4 else 1] == rule, \
        "run rule r%d s%d should be %s, got %s" % (r, seq, RUN_RULES[r][0 if seq == 4 else 1], rule)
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
    return {"stage_id": "animal_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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


EVEN10 = [2, 5, 8, 3, 12, 7, 20, 9, 14, 6]
MULT3 = [3, 7, 9, 4, 12, 8, 15, 5, 21, 10, 18, 6]
MULT5 = [5, 7, 10, 4, 15, 8, 20, 6, 25, 9, 30, 3]


def build_qs(tuples, seed_base):
    """Turn (text_en, text_ar, correct, d1, d2, d3, skill, hint_en,
    hint_ar, exp_en, exp_ar) tuples into QSpecs with varying seeds."""
    return [QT(*t, seed_base + i) for i, t in enumerate(tuples)]


def mix(pick, seed_base):
    """Re-use earlier questions with fresh option orders (s05/s09/s10)."""
    return [QT(*t, seed_base + i) for i, t in enumerate(pick)]


# ================================================================ REGION 1
def region1():
    r = 1
    intro = [
        ("Which animal is a mammal?",
         "أي حيوان من الثدييات؟",
         "Dog", "Eagle", "Shark", "Frog", "animal_groups",
         "A mammal is an animal that feeds its babies milk.",
         "الثدييات حيوانات تُرضع صغارها الحليب.",
         "A dog is a mammal — it has fur and feeds its babies milk.",
         "الكلب من الثدييات — له فراء ويُرضع صغاره الحليب."),
        ("Which animal is a bird?",
         "أي حيوان من الطيور؟",
         "Penguin", "Bat", "Whale", "Snake", "animal_groups",
         "This animal has feathers but cannot fly.",
         "هذا الحيوان له ريش لكنه لا يستطيع الطيران.",
         "A penguin is a bird — it has feathers and lays eggs, even though it cannot fly.",
         "البطريق من الطيور — له ريش ويبيض، رغم أنه لا يستطيع الطيران."),
        ("Which animal is a fish?",
         "أي حيوان من الأسماك؟",
         "Shark", "Dolphin", "Seal", "Crab", "animal_groups",
         "It breathes under water with gills.",
         "إنه يتنفس تحت الماء بالخياشيم.",
         "A shark is a fish — it breathes with gills. A dolphin is a mammal.",
         "القرش من الأسماك — يتنفس بالخياشيم. أما الدولفين فمن الثدييات."),
        ("Which animal is an insect?",
         "أي حيوان من الحشرات؟",
         "Bee", "Spider", "Worm", "Snail", "animal_groups",
         "An insect has 6 legs.",
         "للحشرة 6 أرجل.",
         "A bee is an insect — it has 6 legs. A spider has 8 legs, so it is not an insect.",
         "النحلة حشرة — لها 6 أرجل. أما العنكبوت فله 8 أرجل، فليس حشرة."),
    ]
    practice = [
        ("Which animal is a reptile?",
         "أي حيوان من الزواحف؟",
         "Snake", "Frog", "Eagle", "Dog", "animal_groups",
         "It has scales and no legs.",
         "له حراشف ولا أرجل له.",
         "A snake is a reptile — it has dry scales.",
         "الثعبان من الزواحف — له حراشف جافة."),
        ("Which animal is an amphibian?",
         "أي حيوان من البرمائيات؟",
         "Frog", "Lizard", "Fish", "Duck", "animal_groups",
         "It lives in water when young and on land when grown.",
         "يعيش في الماء صغيراً وعلى اليابسة كبيراً.",
         "A frog is an amphibian — it starts life as a tadpole in water.",
         "الضفدع من البرمائيات — يبدأ حياته شرغوفاً في الماء."),
        ("Which of these is a mammal that can fly?",
         "أي من هذه الحيوانات ثديي يستطيع الطيران؟",
         "Bat", "Owl", "Bee", "Eagle", "animal_groups",
         "It sleeps upside down in the dark.",
         "ينام رأساً على عقب في الظلام.",
         "A bat is a mammal that can fly — it has fur and feeds its babies milk.",
         "الخفاش ثديي يستطيع الطيران — له فراء ويُرضع صغاره الحليب."),
        ("Which animal lays eggs and has feathers?",
         "أي حيوان يبيض وله ريش؟",
         "Owl", "Bat", "Dog", "Shark", "animal_groups",
         "Birds have feathers.",
         "للطيور ريش.",
         "An owl is a bird — birds have feathers and lay eggs.",
         "البومة من الطيور — الطيور لها ريش وتبيض."),
    ]
    reason = [
        ("Why is a dolphin a mammal and not a fish?",
         "لماذا الدولفين من الثدييات وليس من الأسماك؟",
         "It breathes air and feeds its babies milk", "It is big",
         "It lives in the sea", "It has a tail", "animal_reasoning",
         "Think about how it breathes.",
         "فكّر في طريقة تنفسه.",
         "A dolphin breathes air at the surface and feeds its babies milk, so it is a mammal.",
         "الدولفين يتنفس الهواء على السطح ويُرضع صغاره الحليب، لذا فهو من الثدييات."),
        ("Why is a spider not an insect?",
         "لماذا العنكبوت ليس حشرة؟",
         "It has 8 legs, not 6", "It is small", "It has no wings",
         "It lives in a web", "animal_reasoning",
         "Count its legs.",
         "عُدّ أرجله.",
         "An insect has 6 legs. A spider has 8 legs, so it is an arachnid, not an insect.",
         "للحشرة 6 أرجل. أما العنكبوت فله 8 أرجل، فهو من العنكبيات وليس حشرة."),
        ("Why can a penguin not fly even though it is a bird?",
         "لماذا لا يستطيع البطريق الطيران رغم أنه طائر؟",
         "Its wings are flippers for swimming", "It is too heavy",
         "It has no feathers", "It lives in the cold", "animal_reasoning",
         "Look at what its wings are used for.",
         "انظر إلى ما تُستخدم فيه أجنحته.",
         "A penguin's wings became flippers for swimming — it is a bird that swims instead of flying.",
         "تحولت أجنحة البطريق إلى زعانف للسباحة — إنه طائر يسبح بدلاً من الطيران."),
        ("Why do we group animals?",
         "لماذا نجمّع الحيوانات في مجموعات؟",
         "To learn how they live and what they need", "To make them all the same",
         "To count them faster", "To give them names", "animal_reasoning",
         "Groups help us understand animals.",
         "المجموعات تساعدنا على فهم الحيوانات.",
         "Grouping animals helps us learn how they live, eat and grow.",
         "تجميع الحيوانات يساعدنا على تعلّم كيف تعيش وتأكل وتنمو."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 11), ["animal_groups"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(1, 4),
                              group_frac(3, 6), group_frac(3, 4)],
                       ["animal_groups", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group lion, tiger, eagle — 2 of the 3 animals are mammals. "
                           "In the group frog, duck, fish, snake — 1 of the 4 animals is an amphibian. "
                           "In the group shark, whale, dolphin, penguin, seal, crab — 3 of the 6 animals are mammals. "
                           "In the group spider, ant, bee, butterfly — 3 of the 4 animals are insects. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة lion و tiger و eagle — 2 من الحيوانات الـ 3 من الثدييات. "
                           "وفي مجموعة frog و duck و fish و snake — حيوان واحد من الـ 4 من البرمائيات. "
                           "وفي مجموعة shark و whale و dolphin و penguin و seal و crab — 3 من الحيوانات الـ 6 من الثدييات. "
                           "وفي مجموعة spider و ant و bee و butterfly — 3 من الحيوانات الـ 4 من الحشرات. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 23), ["animal_groups"])
    s04 = run_stage(r, 4, "even", 8, "a spider's legs", EVEN10, 5, 280.0,
                    "Catch the even numbers! A spider has 8 legs, and 8 is even.",
                    "اجمع الأعداد الزوجية! العنكبوت له 8 أرجل، والعدد 8 زوجي.",
                    ["number_sense", "animal_groups"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 31),
                     ["animal_groups"])
    s06 = quiz_stage(r, 6, build_qs(reason, 41), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(3, 4), group_frac(4, 6), group_frac(2, 3)],
                       ["animal_groups", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 animals (lizard, snake, frog, turtle, crocodile, newt), how many are reptiles?",
                                 "في مجموعة الحيوانات الـ 6 (lizard و snake و frog و turtle و crocodile و newt)، كم منها من الزواحف؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "Look at each group. In the group penguin, owl, bat, eagle — 3 of the 4 animals are birds. "
                           "In the group lizard, snake, frog, turtle, crocodile, newt — 4 of the 6 animals are reptiles. "
                           "In the group salmon, shark, whale — 2 of the 3 animals are fish. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة penguin و owl و bat و eagle — 3 من الحيوانات الـ 4 من الطيور. "
                           "وفي مجموعة lizard و snake و frog و turtle و crocodile و newt — 4 من الحيوانات الـ 6 من الزواحف. "
                           "وفي مجموعة salmon و shark و whale — 2 من الحيوانات الـ 3 من الأسماك. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 6, "an ant's legs", MULT3, 6, 320.0,
                    "Catch the multiples of 3! An ant has 6 legs, and 6 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! النملة لها 6 أرجل، والعدد 6 من مضاعفات 3.",
                    ["number_sense", "animal_groups"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 51),
                     ["animal_groups", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 61),
                     ["animal_groups", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
def region2():
    r = 2
    intro = [
        ("Which animal lives in the jungle canopy?",
         "أي حيوان يعيش في مظلة الغابة؟",
         "Toucan", "Polar bear", "Camel", "Penguin", "jungle_animals",
         "It has a big colourful beak.",
         "له منقار كبير ملوّن.",
         "A toucan lives high in the jungle trees — in the canopy.",
         "الطوقان يعيش عالياً في أشجار الغابة — في المظلة."),
        ("Which layer of the jungle is at the very top?",
         "أي طبقة من طبقات الغابة هي الأعلى؟",
         "Emergent layer", "Forest floor", "Understory", "River", "jungle_animals",
         "The tallest trees poke out above the rest.",
         "أطول الأشجار تبرز فوق الباقي.",
         "The emergent layer is the top — the tallest trees rise above the canopy.",
         "الطبقة البارزة هي الأعلى — أطول الأشجار ترتفع فوق المظلة."),
        ("Which animal swings through the trees?",
         "أي حيوان يتأرجح بين الأشجار؟",
         "Monkey", "Jaguar", "Tapir", "Crocodile", "jungle_animals",
         "It has a long tail to hold branches.",
         "له ذيل طويل يمسك به الأغصان.",
         "A monkey lives in the trees and swings from branch to branch.",
         "القرد يعيش في الأشجار ويتأرجح من غصن إلى غصن."),
        ("Which animal is the slowest in the jungle?",
         "أي حيوان هو الأبطأ في الغابة؟",
         "Sloth", "Jaguar", "Monkey", "Parrot", "jungle_animals",
         "It hangs upside down and moves very slowly.",
         "يتعلق رأساً على عقب ويتحرك ببطء شديد.",
         "A sloth moves very slowly and hangs from branches in the canopy.",
         "الكسلان يتحرك ببطء شديد ويتعلق بالأغصان في المظلة."),
    ]
    practice = [
        ("Where does a jaguar hunt?",
         "أين يصطاد الجاغوار؟",
         "On the forest floor", "In the canopy", "In the river", "In the sky", "jungle_animals",
         "It is a big cat that walks on the ground.",
         "إنه قط كبير يمشي على الأرض.",
         "A jaguar hunts on the forest floor, at the bottom of the jungle.",
         "الجاغوار يصطاد على أرض الغابة، في أسفل الغابة."),
        ("Which jungle animal changes colour?",
         "أي حيوان من حيوانات الغابة يغيّر لونه؟",
         "Chameleon", "Toucan", "Sloth", "Parrot", "jungle_animals",
         "It can match the leaves around it.",
         "يستطيع أن يطابق لون الأوراق حوله.",
         "A chameleon changes colour to hide among the leaves.",
         "الحرباء تغيّر لونها لتختبئ بين الأوراق."),
        ("Which bird has bright red, blue and yellow feathers?",
         "أي طائر له ريش أحمر وأزرق وأصفر زاهٍ؟",
         "Macaw", "Owl", "Penguin", "Duck", "jungle_animals",
         "It is a big colourful parrot of the jungle.",
         "إنه ببغاء كبير ملوّن من الغابة.",
         "A macaw is a bright jungle parrot that lives in the canopy.",
         "المكاو ببغاء زاهي الألوان يعيش في مظلة الغابة."),
        ("What do leaf-cutter ants carry?",
         "ماذا تحمل نملات قاطعة الأوراق؟",
         "Pieces of leaves", "Stones", "Water", "Seeds only", "jungle_animals",
         "They cut the leaves and carry them home.",
         "تقطع الأوراق وتحملها إلى بيتها.",
         "Leaf-cutter ants cut pieces of leaves and carry them back to their nest.",
         "نملات قاطعة الأوراق تقطع أجزاء من الأوراق وتحملها إلى عشها."),
    ]
    reason = [
        ("Why do many jungle animals live in the canopy?",
         "لماذا تعيش حيوانات كثيرة من الغابة في المظلة؟",
         "There is food and sunlight up there", "It is colder up there",
         "There is no rain up there", "It is darker up there", "animal_reasoning",
         "Think about leaves and fruit.",
         "فكّر في الأوراق والثمار.",
         "The canopy has leaves, fruit and sunlight — food for many animals.",
         "في المظلة أوراق وثمار وضوء شمس — طعام لحيوانات كثيرة."),
        ("Why does a toucan have such a big beak?",
         "لماذا للطوقان منقار كبير هكذا؟",
         "To reach fruit on thin branches", "To scare lions",
         "To swim faster", "To sleep better", "animal_reasoning",
         "Its beak is long and light.",
         "منقاره طويل وخفيف.",
         "A toucan's long light beak helps it reach fruit far out on thin branches.",
         "منقار الطوقان الطويل الخفيف يساعده على الوصول إلى الثمار البعيدة على الأغصان الرفيعة."),
        ("Why is the forest floor dark?",
         "لماذا أرض الغابة مظلمة؟",
         "The canopy blocks the sunlight", "There are no trees",
         "It always rains", "The ground is black", "animal_reasoning",
         "The leaves above make shade.",
         "الأوراق في الأعلى تصنع ظلاً.",
         "The thick canopy blocks most sunlight, so the forest floor is dark and damp.",
         "المظلة الكثيفة تحجب معظم ضوء الشمس، فتكون أرض الغابة مظلمة ورطبة."),
        ("Why do sloths move so slowly?",
         "لماذا يتحرك الكسلان ببطء شديد؟",
         "To hide from animals that hunt them", "They are lazy",
         "They cannot see", "They have no legs", "animal_reasoning",
         "Slow and still is hard to spot.",
         "البطيء والساكن يصعب رؤيته.",
         "Moving slowly helps a sloth stay hidden from eagles and other hunters.",
         "الحركة البطيئة تساعد الكسلان على الاختباء من النسور وغيرها من الصيادين."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 12), ["jungle_animals"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(2, 4),
                              group_frac(5, 6), group_frac(3, 4)],
                       ["jungle_animals", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group jaguar, toucan, sloth — 2 of the 3 animals live in the trees. "
                           "In the group jaguar, tapir, toucan, sloth — 2 of the 4 animals live on the forest floor. "
                           "In the group monkey, toucan, parrot, sloth, jaguar, frog — 5 of the 6 animals live in the trees. "
                           "In the group chameleon, gecko, snake, toucan — 3 of the 4 animals are reptiles. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة jaguar و toucan و sloth — 2 من الحيوانات الـ 3 تعيش في الأشجار. "
                           "وفي مجموعة jaguar و tapir و toucan و sloth — 2 من الحيوانات الـ 4 تعيش على أرض الغابة. "
                           "وفي مجموعة monkey و toucan و parrot و sloth و jaguar و frog — 5 من الحيوانات الـ 6 تعيش في الأشجار. "
                           "وفي مجموعة chameleon و gecko و snake و toucan — 3 من الحيوانات الـ 4 من الزواحف. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 24), ["jungle_animals"])
    s04 = run_stage(r, 4, "even", 4, "a frog's legs", EVEN10, 5, 290.0,
                    "Catch the even numbers! A frog has 4 legs, and 4 is even.",
                    "اجمع الأعداد الزوجية! الضفدع له 4 أرجل، والعدد 4 زوجي.",
                    ["number_sense", "jungle_animals"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 32),
                     ["jungle_animals"])
    s06 = quiz_stage(r, 6, build_qs(reason, 42), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(3, 4), group_frac(3, 6), group_frac(2, 3)],
                       ["jungle_animals", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 animals (parrot, toucan, macaw, jaguar, sloth, frog), how many are birds?",
                                 "في مجموعة الحيوانات الـ 6 (parrot و toucan و macaw و jaguar و sloth و frog)، كم منها من الطيور؟",
                                 ["2", "3", "4", "5"], 1),
                       instruction_override=(
                           "Look at each group. In the group sloth, jaguar, monkey, toucan — 3 of the 4 animals live in the trees. "
                           "In the group parrot, toucan, macaw, jaguar, sloth, frog — 3 of the 6 animals are birds. "
                           "In the group jaguar, tapir, toucan — 2 of the 3 animals live on the forest floor. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة sloth و jaguar و monkey و toucan — 3 من الحيوانات الـ 4 تعيش في الأشجار. "
                           "وفي مجموعة parrot و toucan و macaw و jaguar و sloth و frog — 3 من الحيوانات الـ 6 من الطيور. "
                           "وفي مجموعة jaguar و tapir و toucan — 2 من الحيوانات الـ 3 تعيش على أرض الغابة. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", 5, "monkeys in one tree", MULT5, 6, 330.0,
                    "Catch the multiples of 5! 5 monkeys sit in one tree, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! 5 قرود تجلس على شجرة واحدة، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "jungle_animals"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 52),
                     ["jungle_animals", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 62),
                     ["jungle_animals", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    intro = [
        ("Which animal is the tallest land animal?",
         "أي حيوان هو أطول حيوان بري؟",
         "Giraffe", "Elephant", "Lion", "Zebra", "savanna_animals",
         "It has a very long neck to reach high leaves.",
         "له رقبة طويلة جداً ليصل إلى الأوراق العالية.",
         "A giraffe is the tallest land animal — its long neck reaches the tops of trees.",
         "الزرافة أطول حيوان بري — رقبتها الطويلة تصل إلى قمم الأشجار."),
        ("Which animal is the fastest land animal?",
         "أي حيوان هو أسرع حيوان بري؟",
         "Cheetah", "Lion", "Horse", "Zebra", "savanna_animals",
         "It can run about 60 kilometres in one hour.",
         "يستطيع الجري نحو 60 كيلومتراً في الساعة.",
         "A cheetah is the fastest land animal — it runs about 60 kilometres per hour.",
         "الفهد أسرع حيوان بري — يجري نحو 60 كيلومتراً في الساعة."),
        ("Which animal lives in a herd and migrates?",
         "أي حيوان يعيش في قطيع ويرحل؟",
         "Wildebeest", "Lion", "Leopard", "Hyena", "savanna_animals",
         "Huge herds travel together to find grass.",
         "قطعان ضخمة تسافر معاً لتجد العشب.",
         "Wildebeest travel in huge herds, migrating to find fresh grass.",
         "النو يسافر في قطعان ضخمة، ويرحل بحثاً عن العشب الطازج."),
        ("Which animal has black and white stripes?",
         "أي حيوان له خطوط سوداء وبيضاء؟",
         "Zebra", "Giraffe", "Lion", "Hippo", "savanna_animals",
         "Its stripes confuse animals that hunt it.",
         "خطوطه تُربك الحيوانات التي تصطاده.",
         "A zebra's stripes help confuse lions — in a herd the stripes blend together.",
         "خطوط الحمار الوحشي تساعد على إرباك الأسود — ففي القطيع تتداخل الخطوط معاً."),
    ]
    practice = [
        ("Which animal is the largest land animal?",
         "أي حيوان هو أكبر حيوان بري؟",
         "Elephant", "Rhino", "Hippo", "Giraffe", "savanna_animals",
         "It has a long trunk and big ears.",
         "له خرطوم طويل وأذنان كبيرتان.",
         "An elephant is the largest land animal — it uses its trunk to eat and drink.",
         "الفيل أكبر حيوان بري — يستخدم خرطومه ليأكل ويشرب."),
        ("Which bird cannot fly but runs fast on the savanna?",
         "أي طائر لا يستطيع الطيران لكنه يجري بسرعة في السافانا؟",
         "Ostrich", "Eagle", "Flamingo", "Vulture", "savanna_animals",
         "It is the biggest bird in the world.",
         "إنه أكبر طائر في العالم.",
         "An ostrich cannot fly, but it is a fast runner — the biggest bird in the world.",
         "النعامة لا تستطيع الطيران، لكنها عدّاءة سريعة — أكبر طائر في العالم."),
        ("Which animal stands on two legs and watches for danger?",
         "أي حيوان يقف على رجلين ويراقب الخطر؟",
         "Meerkat", "Zebra", "Lion", "Rhino", "savanna_animals",
         "It lives in a group and takes turns as lookout.",
         "يعيش في مجموعة ويتناوب أفرادها على المراقبة.",
         "Meerkats take turns standing guard to warn the group about eagles and snakes.",
         "السوركات يتناوب على الوقوف حارساً ليحذر المجموعة من النسور والثعابين."),
        ("What do elephants use their trunks for?",
         "لماذا تستخدم الأفيال خراطيمها؟",
         "To eat, drink and smell", "To fly", "To run faster", "To sleep", "savanna_animals",
         "A trunk is like a nose and a hand.",
         "الخرطوم مثل الأنف واليد معاً.",
         "An elephant's trunk works like a nose and a hand — for eating, drinking and smelling.",
         "خرطوم الفيل يعمل مثل الأنف واليد — للأكل والشرب والشم."),
    ]
    reason = [
        ("Why do zebras live in herds?",
         "لماذا تعيش الحمر الوحشية في قطعان؟",
         "Many eyes spot danger sooner", "They like to sing",
         "They are afraid of grass", "They need shade", "animal_reasoning",
         "A herd is safer than one animal alone.",
         "القطيع أأمن من حيوان واحد وحده.",
         "In a herd, many eyes watch for lions — and the stripes make it hard to pick one zebra out.",
         "في القطيع، عيون كثيرة تراقب الأسود — والخطوط تجعل من الصعب تمييز حمار وحشي واحد."),
        ("Why does a giraffe have a long neck?",
         "لماذا للزرافة رقبة طويلة؟",
         "To eat leaves high in the trees", "To see the sea",
         "To run faster", "To hide in grass", "animal_reasoning",
         "Its food grows high up.",
         "طعامها ينمو عالياً.",
         "A giraffe's long neck lets it eat leaves that other animals cannot reach.",
         "رقبة الزرافة الطويلة تمكّنها من أكل أوراق لا تستطيع الحيوانات الأخرى الوصول إليها."),
        ("Why do lions hunt in a group called a pride?",
         "لماذا تصطاد الأسود في مجموعة تُسمى القطيع؟",
         "Together they can catch bigger animals", "They like to play",
         "They are afraid of the dark", "They need to sleep", "animal_reasoning",
         "Teamwork helps them catch zebras and wildebeest.",
         "العمل الجماعي يساعدهم على صيد الحمر الوحشية والنو.",
         "Lions hunt together in a pride so they can catch big, fast animals.",
         "الأسود تصطاد معاً في قطيع حتى تستطيع صيد حيوانات كبيرة وسريعة."),
        ("Why do wildebeest migrate?",
         "لماذا يرحل النو؟",
         "To find fresh grass and water", "To escape the sun",
         "To find snow", "To sleep", "animal_reasoning",
         "Grass grows after the rains in different places.",
         "العشب ينمو بعد الأمطار في أماكن مختلفة.",
         "Wildebeest follow the rains to find fresh grass and water across the savanna.",
         "النو يتبع الأمطار ليجد العشب الطازج والماء في أنحاء السافانا."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 13), ["savanna_animals"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(2, 4),
                              group_frac(4, 6), group_frac(3, 4)],
                       ["savanna_animals", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group lion, zebra, giraffe — 2 of the 3 animals eat plants. "
                           "In the group elephant, rhino, cheetah, hyena — 2 of the 4 animals are meat-eaters. "
                           "In the group wildebeest, gazelle, zebra, elephant, lion, cheetah — 4 of the 6 animals eat plants. "
                           "In the group lion, leopard, cheetah, hyena — 3 of the 4 animals are big cats. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة lion و zebra و giraffe — 2 من الحيوانات الـ 3 تأكل النباتات. "
                           "وفي مجموعة elephant و rhino و cheetah و hyena — 2 من الحيوانات الـ 4 من آكلات اللحوم. "
                           "وفي مجموعة wildebeest و gazelle و zebra و elephant و lion و cheetah — 4 من الحيوانات الـ 6 تأكل النباتات. "
                           "وفي مجموعة lion و leopard و cheetah و hyena — 3 من الحيوانات الـ 4 من القطط الكبيرة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 25), ["savanna_animals"])
    s04 = run_stage(r, 4, "even", 4, "a zebra's legs", EVEN10, 5, 300.0,
                    "Catch the even numbers! A zebra has 4 legs, and 4 is even.",
                    "اجمع الأعداد الزوجية! الحمار الوحشي له 4 أرجل، والعدد 4 زوجي.",
                    ["number_sense", "savanna_animals"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 33),
                     ["savanna_animals"])
    s06 = quiz_stage(r, 6, build_qs(reason, 43), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(3, 4), group_frac(4, 6), group_frac(1, 3)],
                       ["savanna_animals", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 animals (cheetah, lion, hyena, leopard, elephant, rhino), how many are meat-eaters?",
                                 "في مجموعة الحيوانات الـ 6 (cheetah و lion و hyena و leopard و elephant و rhino)، كم منها من آكلات اللحوم؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "Look at each group. In the group giraffe, zebra, lion, elephant — 3 of the 4 animals eat plants. "
                           "In the group cheetah, lion, hyena, leopard, elephant, rhino — 4 of the 6 animals are meat-eaters. "
                           "In the group eagle, ostrich, meerkat — 1 of the 3 animals can fly. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة giraffe و zebra و lion و elephant — 3 من الحيوانات الـ 4 تأكل النباتات. "
                           "وفي مجموعة cheetah و lion و hyena و leopard و elephant و rhino — 4 من الحيوانات الـ 6 من آكلات اللحوم. "
                           "وفي مجموعة eagle و ostrich و meerkat — حيوان واحد من الـ 3 يستطيع الطيران. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 9, "wildebeest crossing the river", MULT3, 6, 340.0,
                    "Catch the multiples of 3! 9 wildebeest cross the river, and 9 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! 9 من النو تعبر النهر، والعدد 9 من مضاعفات 3.",
                    ["number_sense", "savanna_animals"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 53),
                     ["savanna_animals", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 63),
                     ["savanna_animals", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    intro = [
        ("Which animal is the largest animal in the world?",
         "أي حيوان هو أكبر حيوان في العالم؟",
         "Blue whale", "Great white shark", "Elephant", "Giant squid", "ocean_animals",
         "It is a mammal that lives in the sea.",
         "إنه ثديي يعيش في البحر.",
         "A blue whale is the largest animal ever known — bigger than any dinosaur.",
         "الحوت الأزرق أكبر حيوان معروف على الإطلاق — أكبر من أي ديناصور."),
        ("Which fish lives with a sea anemone?",
         "أي سمكة تعيش مع شقائق النعمان البحرية؟",
         "Clownfish", "Tuna", "Salmon", "Cod", "ocean_animals",
         "It is small and orange with white stripes.",
         "إنها صغيرة وبرتقالية بخطوط بيضاء.",
         "A clownfish lives safely among the stinging arms of a sea anemone.",
         "سمكة المهرج تعيش بأمان بين أذرع شقائق النعمان اللاسعة."),
        ("Which sea animal has 8 arms?",
         "أي حيوان بحري له 8 أذرع؟",
         "Octopus", "Starfish", "Crab", "Seahorse", "ocean_animals",
         "It can change colour and squirt ink.",
         "يستطيع تغيير لونه وقذف الحبر.",
         "An octopus has 8 arms and can change colour to hide.",
         "الأخطبوط له 8 أذرع ويستطيع تغيير لونه ليختبئ."),
        ("What is a coral reef made of?",
         "مِمَّ تتكون الشعاب المرجانية؟",
         "Tiny animals called coral polyps", "Rocks only", "Sand only", "Seaweed", "ocean_animals",
         "Corals are tiny living animals.",
         "المرجان حيوانات صغيرة حية.",
         "A coral reef is built by tiny animals called coral polyps, over many years.",
         "الشعاب المرجانية تبنيها حيوانات صغيرة تُسمى بوليب المرجان، على مدى سنوات كثيرة."),
    ]
    practice = [
        ("Which animal is the largest fish?",
         "أي حيوان هو أكبر سمكة؟",
         "Whale shark", "Great white shark", "Blue whale", "Tuna", "ocean_animals",
         "It is a shark, but it eats tiny plankton.",
         "إنه قرش، لكنه يأكل العوالق الصغيرة.",
         "A whale shark is the largest fish — but it is gentle and eats tiny plankton.",
         "قرش الحوت أكبر سمكة — لكنه لطيف ويأكل العوالق الصغيرة."),
        ("Which animal's father carries the babies?",
         "أي حيوان يحمل الأب فيه الصغار؟",
         "Seahorse", "Shark", "Octopus", "Crab", "ocean_animals",
         "The father has a pouch on his belly.",
         "للأب جيب على بطنه.",
         "A male seahorse carries the babies in a pouch until they are born.",
         "ذكر فرس البحر يحمل الصغار في جيب حتى يولدوا."),
        ("How many arms does a starfish have?",
         "كم ذراعاً لنجم البحر؟",
         "5", "8", "6", "10", "ocean_animals",
         "Count the points of a star.",
         "عُدّ رؤوس النجمة.",
         "A starfish has 5 arms — and it can grow a new arm if one breaks off.",
         "لنجم البحر 5 أذرع — ويمكنه إنماء ذراع جديدة إذا انكسرت إحداها."),
        ("Which sea animal has 3 hearts?",
         "أي حيوان بحري له 3 قلوب؟",
         "Octopus", "Shark", "Dolphin", "Crab", "ocean_animals",
         "It has 8 arms.",
         "له 8 أذرع.",
         "An octopus has 3 hearts — two pump blood to its gills and one to its body.",
         "للأخطبوط 3 قلوب — قلبان يضخان الدم إلى خياشيمه وواحد إلى جسمه."),
    ]
    reason = [
        ("Why is a whale a mammal and not a fish?",
         "لماذا الحوت من الثدييات وليس من الأسماك؟",
         "It breathes air and feeds its babies milk", "It is very big",
         "It lives in the sea", "It has a tail", "animal_reasoning",
         "Think about how it breathes.",
         "فكّر في طريقة تنفسه.",
         "A whale comes to the surface to breathe air and feeds its babies milk, so it is a mammal.",
         "الحوت يصعد إلى السطح ليتنفس الهواء ويُرضع صغاره الحليب، لذا فهو من الثدييات."),
        ("Why do clownfish and anemones help each other?",
         "لماذا تساعد سمكة المهرج وشقائق النعمان بعضهما؟",
         "The fish gets safety and the anemone gets cleaned", "They are the same animal",
         "They both eat coral", "They are both fish", "animal_reasoning",
         "Each one gives the other something.",
         "كل منهما يعطي الآخر شيئاً.",
         "The anemone protects the clownfish, and the clownfish cleans the anemone — both win.",
         "شقائق النعمان تحمي سمكة المهرج، وسمكة المهرج تنظف شقائق النعمان — كلاهما يستفيد."),
        ("Why are coral reefs important?",
         "لماذا الشعاب المرجانية مهمة؟",
         "Many sea animals live and hide there", "They are pretty",
         "They make the sea salty", "They stop the waves", "animal_reasoning",
         "Reefs are like underwater cities.",
         "الشعاب مثل مدن تحت الماء.",
         "Coral reefs are home to about a quarter of all sea animals — many fish live, hide and find food there.",
         "الشعاب المرجانية موطن لنحو ربع حيوانات البحر كلها — أسماك كثيرة تعيش وتختبئ وتجد طعامها هناك."),
        ("Why can an octopus change colour?",
         "لماذا يستطيع الأخطبوط تغيير لونه؟",
         "To hide from hunters and surprise prey", "To look pretty",
         "To stay warm", "To swim faster", "animal_reasoning",
         "Colour helps it disappear.",
         "اللون يساعده على الاختفاء.",
         "An octopus changes colour to blend in with rocks and coral, hiding from hunters.",
         "الأخطبوط يغيّر لونه ليمتزج مع الصخور والمرجان، فيختبئ من الصيادين."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 14), ["ocean_animals"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(1, 4),
                              group_frac(3, 6), group_frac(3, 4)],
                       ["ocean_animals", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group shark, clownfish, dolphin — 2 of the 3 animals are fish. "
                           "In the group octopus, crab, seahorse, starfish — 1 of the 4 animals is a fish. "
                           "In the group whale, dolphin, seal, shark, turtle, penguin — 3 of the 6 animals are mammals. "
                           "In the group whale, shark, dolphin, octopus — 3 of the 4 animals have fins. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة shark و clownfish و dolphin — 2 من الحيوانات الـ 3 من الأسماك. "
                           "وفي مجموعة octopus و crab و seahorse و starfish — حيوان واحد من الـ 4 من الأسماك. "
                           "وفي مجموعة whale و dolphin و seal و shark و turtle و penguin — 3 من الحيوانات الـ 6 من الثدييات. "
                           "وفي مجموعة whale و shark و dolphin و octopus — 3 من الحيوانات الـ 4 لها زعانف. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 26), ["ocean_animals"])
    s04 = run_stage(r, 4, "multiple_of_5", 5, "a starfish's arms", MULT5, 5, 310.0,
                    "Catch the multiples of 5! A starfish has 5 arms, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! نجم البحر له 5 أذرع، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "ocean_animals"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 34),
                     ["ocean_animals"])
    s06 = quiz_stage(r, 6, build_qs(reason, 44), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(3, 4), group_frac(3, 6), group_frac(2, 3)],
                       ["ocean_animals", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 animals (dolphin, whale, seal, shark, penguin, octopus), how many are mammals?",
                                 "في مجموعة الحيوانات الـ 6 (dolphin و whale و seal و shark و penguin و octopus)، كم منها من الثدييات؟",
                                 ["2", "3", "4", "5"], 1),
                       instruction_override=(
                           "Look at each group. In the group clownfish, shark, whale, tuna — 3 of the 4 animals are fish. "
                           "In the group dolphin, whale, seal, shark, penguin, octopus — 3 of the 6 animals are mammals. "
                           "In the group seahorse, starfish, crab — 2 of the 3 animals have no backbone. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة clownfish و shark و whale و tuna — 3 من الحيوانات الـ 4 من الأسماك. "
                           "وفي مجموعة dolphin و whale و seal و shark و penguin و octopus — 3 من الحيوانات الـ 6 من الثدييات. "
                           "وفي مجموعة seahorse و starfish و crab — 2 من الحيوانات الـ 3 ليس لها عمود فقري. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 8, "an octopus's arms", EVEN10, 6, 350.0,
                    "Catch the even numbers! An octopus has 8 arms, and 8 is even.",
                    "اجمع الأعداد الزوجية! الأخطبوط له 8 أذرع، والعدد 8 زوجي.",
                    ["number_sense", "ocean_animals"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 54),
                     ["ocean_animals", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 64),
                     ["ocean_animals", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    intro = [
        ("What does a tadpole grow into?",
         "ماذا يصبح الشرغوف عندما يكبر؟",
         "A frog", "A fish", "A duck", "A snake", "wetland_animals",
         "It grows legs and loses its tail.",
         "تنمو له أرجل ويفقد ذيله.",
         "A tadpole grows into a frog — first legs grow, then the tail disappears.",
         "الشرغوف يكبر فيصبح ضفدعاً — تنمو الأرجل أولاً، ثم يختفي الذيل."),
        ("Which bird has webbed feet for swimming?",
         "أي طائر له قدمان مكففتان للسباحة؟",
         "Duck", "Owl", "Eagle", "Robin", "wetland_animals",
         "Its feet work like paddles.",
         "قدماه تعملان مثل المجاديف.",
         "A duck's webbed feet push against the water like paddles.",
         "قدما البطة المكففتان تدفعان الماء مثل المجاديف."),
        ("Which animal builds dams in streams?",
         "أي حيوان يبني السدود في الجداول؟",
         "Beaver", "Otter", "Frog", "Heron", "wetland_animals",
         "It cuts trees with its strong teeth.",
         "يقطع الأشجار بأسنانه القوية.",
         "A beaver builds dams with branches and mud to make a pond home.",
         "القندس يبني السدود بالأغصان والطين ليصنع بيتاً في بركة."),
        ("Where do frogs lay their eggs?",
         "أين تضع الضفادع بيضها؟",
         "In the water", "In a tree", "In a nest", "Under a rock", "wetland_animals",
         "Frog eggs are jelly balls in a pond.",
         "بيض الضفادع كرات هلامية في البركة.",
         "Frogs lay their eggs in water, where tadpoles can swim and grow.",
         "الضفادع تضع بيضها في الماء، حيث تستطيع الشراغيف السباحة والنمو."),
    ]
    practice = [
        ("Which insect starts life in the water and flies as an adult?",
         "أي حشرة تبدأ حياتها في الماء وتطير عندما تكبر؟",
         "Dragonfly", "Bee", "Ant", "Butterfly", "wetland_animals",
         "Its babies are called nymphs and live underwater.",
         "صغارها تُسمى حوريات وتعيش تحت الماء.",
         "A dragonfly starts life as a nymph in the water, then grows wings and flies.",
         "اليعسوب يبدأ حياته حورية في الماء، ثم تنمو له أجنحة ويطير."),
        ("Which tall bird stands in shallow water to catch fish?",
         "أي طائر طويل يقف في الماء الضحل ليصطاد السمك؟",
         "Heron", "Duck", "Owl", "Penguin", "wetland_animals",
         "It has long legs and a long beak.",
         "له ساقان طويلتان ومنقار طويل.",
         "A heron stands still in shallow water and stabs fish with its long beak.",
         "البلشون يقف ساكناً في الماء الضحل ويطعن السمك بمنقاره الطويل."),
        ("What is a wetland?",
         "ما هي الأراضي الرطبة؟",
         "Land that is covered with shallow water", "A dry desert",
         "A deep ocean", "A tall mountain", "wetland_animals",
         "Ponds, marshes and swamps are wetlands.",
         "البرك والمستنقعات أراضٍ رطبة.",
         "A wetland is land covered with shallow water — ponds, marshes and swamps.",
         "الأراضي الرطبة أرض تغطيها مياه ضحلة — البرك والمستنقعات."),
        ("Which animal slides on its belly and swims in rivers?",
         "أي حيوان ينزلق على بطنه ويسبح في الأنهار؟",
         "Otter", "Beaver", "Frog", "Duck", "wetland_animals",
         "It is playful and eats fish.",
         "إنه مرح ويأكل السمك.",
         "An otter swims and slides in rivers — it is a playful hunter of fish.",
         "ثعلب الماء يسبح وينزلق في الأنهار — إنه صياد سمك مرح."),
    ]
    reason = [
        ("Why do ducks have webbed feet?",
         "لماذا للبط قدمان مكففتان؟",
         "To push water and swim well", "To walk on trees",
         "To keep warm", "To fly", "animal_reasoning",
         "Webbed feet work like paddles.",
         "القدمان المكففتان تعملان مثل المجاديف.",
         "Webbed feet spread out and push the water, so ducks swim fast.",
         "القدمان المكففتان تنفرجان وتدفعان الماء، فيسبح البط بسرعة."),
        ("Why do frogs need to live near water?",
         "لماذا تحتاج الضفادع إلى العيش قرب الماء؟",
         "Their skin must stay wet to breathe", "They drink a lot",
         "They like rain", "They cannot jump far", "animal_reasoning",
         "A frog breathes partly through its skin.",
         "الضفدع يتنفس جزئياً عبر جلده.",
         "A frog breathes partly through its skin, and skin can only breathe when it is wet.",
         "الضفدع يتنفس جزئياً عبر جلده، والجلد لا يتنفس إلا وهو مبلل."),
        ("Why are wetlands important?",
         "لماذا الأراضي الرطبة مهمة؟",
         "They clean water and give animals a home", "They are good for building",
         "They stop rain", "They make deserts", "animal_reasoning",
         "Wetlands filter water like a sponge.",
         "الأراضي الرطبة تصفّي الماء مثل الإسفنجة.",
         "Wetlands clean dirty water and are home to frogs, ducks, herons and many other animals.",
         "الأراضي الرطبة تنظف الماء المتسخ وهي موطن للضفادع والبط والبلشون وحيوانات كثيرة أخرى."),
        ("Why does a tadpole have a tail but a frog does not?",
         "لماذا للشرغوف ذيل وليس للضفدع ذيل؟",
         "The tail helps it swim, then it is no longer needed", "It falls off in the rain",
         "The frog eats it by mistake", "Tails are for fish only", "animal_reasoning",
         "A tadpole swims; a frog jumps.",
         "الشرغوف يسبح؛ والضفدع يقفز.",
         "A tadpole needs its tail to swim. As it grows legs, the tail shrinks away.",
         "الشرغوف يحتاج ذيله للسباحة. وعندما تنمو أرجله، يضمر الذيل ويختفي."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 15), ["wetland_animals"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(3, 4),
                              group_frac(4, 6), group_frac(2, 4)],
                       ["wetland_animals", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group frog, duck, dragonfly — 2 of the 3 animals live in the water when they are babies. "
                           "In the group tadpole, froglet, frog, duck — 3 of the 4 animals are stages of a frog's life. "
                           "In the group heron, duck, swan, goose, otter, beaver — 4 of the 6 animals are birds. "
                           "In the group beaver, otter, duck, frog — 2 of the 4 animals are mammals. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة frog و duck و dragonfly — 2 من الحيوانات الـ 3 تعيش في الماء وهي صغيرة. "
                           "وفي مجموعة tadpole و froglet و frog و duck — 3 من الحيوانات الـ 4 مراحل من حياة الضفدع. "
                           "وفي مجموعة heron و duck و swan و goose و otter و beaver — 4 من الحيوانات الـ 6 من الطيور. "
                           "وفي مجموعة beaver و otter و duck و frog — 2 من الحيوانات الـ 4 من الثدييات. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 27), ["wetland_animals"])
    s04 = run_stage(r, 4, "even", 2, "a duck's legs", EVEN10, 5, 320.0,
                    "Catch the even numbers! A duck has 2 legs, and 2 is even.",
                    "اجمع الأعداد الزوجية! البطة لها رجلان، والعدد 2 زوجي.",
                    ["number_sense", "wetland_animals"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 35),
                     ["wetland_animals"])
    s06 = quiz_stage(r, 6, build_qs(reason, 45), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(3, 4), group_frac(4, 6), group_frac(2, 3)],
                       ["wetland_animals", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 animals (duck, swan, goose, heron, beaver, otter), how many are birds?",
                                 "في مجموعة الحيوانات الـ 6 (duck و swan و goose و heron و beaver و otter)، كم منها من الطيور؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "Look at each group. In the group frog, toad, newt, duck — 3 of the 4 animals are amphibians. "
                           "In the group duck, swan, goose, heron, beaver, otter — 4 of the 6 animals are birds. "
                           "In the group tadpole, frog, dragonfly — 2 of the 3 animals live in the water when they are babies. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة frog و toad و newt و duck — 3 من الحيوانات الـ 4 من البرمائيات. "
                           "وفي مجموعة duck و swan و goose و heron و beaver و otter — 4 من الحيوانات الـ 6 من الطيور. "
                           "وفي مجموعة tadpole و frog و dragonfly — 2 من الحيوانات الـ 3 تعيش في الماء وهي صغيرة. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3, "ducklings swimming in a row", MULT3, 6, 360.0,
                    "Catch the multiples of 3! 3 ducklings swim in a row, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! 3 بطات صغيرة تسبح في صف واحد، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "wetland_animals"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 55),
                     ["wetland_animals", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 65),
                     ["wetland_animals", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    intro = [
        ("Where do penguins live in the wild?",
         "أين تعيش البطاريق في البرية؟",
         "Antarctica (the South Pole)", "The Arctic (the North Pole)",
         "The desert", "The jungle", "polar_animals",
         "They live at the very bottom of the world.",
         "تعيش في أسفل العالم تماماً.",
         "Penguins live in Antarctica, around the South Pole — not in the Arctic.",
         "البطاريق تعيش في أنتاركتيكا، حول القطب الجنوبي — وليس في القطب الشمالي."),
        ("Which animal is the largest land hunter in the Arctic?",
         "أي حيوان هو أكبر صياد بري في القطب الشمالي؟",
         "Polar bear", "Arctic fox", "Seal", "Reindeer", "polar_animals",
         "It is white and hunts seals on the ice.",
         "إنه أبيض ويصطاد الفقمات على الجليد.",
         "A polar bear is the Arctic's largest land hunter — it hunts seals on the sea ice.",
         "الدب القطبي أكبر صياد بري في القطب الشمالي — يصطاد الفقمات على جليد البحر."),
        ("What keeps polar animals warm?",
         "ما الذي يُبقي حيوانات القطب دافئة؟",
         "Thick fur and fat called blubber", "Warm clothes", "Fire", "Feathers only", "polar_animals",
         "A thick layer of fat works like a blanket.",
         "طبقة سميكة من الدهن تعمل مثل البطانية.",
         "Thick fur and a layer of fat called blubber keep polar animals warm in the cold.",
         "الفراء السميك وطبقة من الدهن تُسمى الشحم تُبقي حيوانات القطب دافئة في البرد."),
        ("Which polar animal changes its fur colour in winter?",
         "أي حيوان قطبي يغيّر لون فرائه في الشتاء؟",
         "Arctic fox", "Polar bear", "Walrus", "Narwhal", "polar_animals",
         "White in winter, brown in summer.",
         "أبيض في الشتاء وبني في الصيف.",
         "An Arctic fox is white in winter to hide in snow, and brown in summer.",
         "الثعلب القطبي أبيض في الشتاء ليختبئ في الثلج، وبني في الصيف."),
    ]
    practice = [
        ("Why do penguins huddle together?",
         "لماذا تتجمع البطاريق معاً؟",
         "To share body heat and stay warm", "To sleep",
         "To sing", "To hide from the sun", "polar_animals",
         "Many bodies close together are warmer.",
         "أجساد كثيرة متقاربة أدفأ.",
         "Emperor penguins huddle in a big group to share heat in freezing wind.",
         "بطاريق الإمبراطور تتجمع في مجموعة كبيرة لتتشارك الدفء في الرياح المتجمدة."),
        ("What do walruses use their tusks for?",
         "لماذا تستخدم الفظ أنيابها؟",
         "To climb onto the ice and dig for food", "To fly",
         "To eat trees", "To swim", "polar_animals",
         "Tusks are long teeth that work like tools.",
         "الأنياب أسنان طويلة تعمل مثل الأدوات.",
         "A walrus uses its tusks to pull itself onto the ice and to dig in the sea floor.",
         "الفظ يستخدم أنيابه ليسحب نفسه إلى الجليد وليحفر في قاع البحر."),
        ("Which Arctic animal has a long spiral tusk like a unicorn horn?",
         "أي حيوان قطبي له ناب حلزوني طويل مثل قرن وحيد القرن؟",
         "Narwhal", "Beluga", "Seal", "Walrus", "polar_animals",
         "It is a whale with one long tooth.",
         "إنه حوت له سن واحدة طويلة.",
         "A narwhal is a whale with a long spiral tusk — really one very long tooth.",
         "الناروال حوت له ناب حلزوني طويل — وهو في الحقيقة سن واحدة طويلة جداً."),
        ("Where do polar bears live?",
         "أين تعيش الدببة القطبية؟",
         "The Arctic (the North Pole)", "Antarctica",
         "The desert", "The jungle", "polar_animals",
         "Polar bears and penguins never meet in the wild.",
         "الدببة القطبية والبطاريق لا تلتقي أبداً في البرية.",
         "Polar bears live in the Arctic, in the north. Penguins live in the south — they never meet.",
         "الدببة القطبية تعيش في القطب الشمالي. والبطاريق تعيش في الجنوب — فهي لا تلتقي أبداً."),
    ]
    reason = [
        ("Why are polar bears white?",
         "لماذا الدببة القطبية بيضاء؟",
         "White fur hides them in the snow", "They wash in snow",
         "They eat snow", "They are old", "animal_reasoning",
         "White on white is hard to see.",
         "الأبيض على الأبيض يصعب رؤيته.",
         "White fur camouflages a polar bear in the snow, so seals cannot see it coming.",
         "الفراء الأبيض يموّه الدب القطبي في الثلج، فلا تراه الفقمات قادماً."),
        ("Why do penguins not fly?",
         "لماذا لا تطير البطاريق؟",
         "Their wings became flippers for swimming", "They are too fat",
         "They have no wings", "They are afraid of heights", "animal_reasoning",
         "They swim better than they would fly.",
         "هي تسبح أفضل مما كانت ستطير.",
         "Penguin wings became strong flippers — penguins swim fast underwater instead of flying.",
         "تحولت أجنحة البطريق إلى زعانف قوية — فالبطاريق تسبح بسرعة تحت الماء بدلاً من الطيران."),
        ("Why does the Arctic fox change colour?",
         "لماذا يغيّر الثعلب القطبي لونه؟",
         "To hide in snow in winter and on rocks in summer", "To look pretty",
         "To stay warm", "To find food", "animal_reasoning",
         "Camouflage means matching the place.",
         "التمويه يعني مطابقة المكان.",
         "White fur hides the fox in snow; brown fur hides it among summer rocks.",
         "الفراء الأبيض يخفي الثعلب في الثلج؛ والفراء البني يخفيه بين صخور الصيف."),
        ("Why is sea ice important for polar bears?",
         "لماذا جليد البحر مهم للدببة القطبية؟",
         "They hunt seals from the ice", "They drink it",
         "They build houses", "They sleep on it only", "animal_reasoning",
         "Seals come up through holes in the ice.",
         "الفقمات تصعد من خلال ثقوب في الجليد.",
         "Polar bears wait by holes in the sea ice to catch seals — without ice, hunting is hard.",
         "الدببة القطبية تنتظر قرب ثقوب جليد البحر لتصطاد الفقمات — وبدون الجليد يصعب الصيد."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 16), ["polar_animals"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(5, 6),
                              group_frac(2, 6), group_frac(3, 4)],
                       ["polar_animals", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group polar bear, penguin, seal — 2 of the 3 animals live in the Arctic. "
                           "In the group Arctic fox, snowy owl, reindeer, seal, penguin, walrus — 5 of the 6 animals live in the Arctic. "
                           "In the group emperor penguin, Adelie penguin, polar bear, walrus, seal, Arctic fox — 2 of the 6 animals are penguins. "
                           "In the group walrus, seal, narwhal, polar bear — 3 of the 4 animals live in the sea. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة polar bear و penguin و seal — 2 من الحيوانات الـ 3 تعيش في القطب الشمالي. "
                           "وفي مجموعة Arctic fox و snowy owl و reindeer و seal و penguin و walrus — 5 من الحيوانات الـ 6 تعيش في القطب الشمالي. "
                           "وفي مجموعة emperor penguin و Adelie penguin و polar bear و walrus و seal و Arctic fox — 2 من الحيوانات الـ 6 من البطاريق. "
                           "وفي مجموعة walrus و seal و narwhal و polar bear — 3 من الحيوانات الـ 4 تعيش في البحر. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 28), ["polar_animals"])
    s04 = run_stage(r, 4, "multiple_of_3", 3, "polar bear cubs playing in the snow", MULT3, 5, 330.0,
                    "Catch the multiples of 3! 3 polar bear cubs play in the snow, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! 3 أشبال دب قطبي تلعب في الثلج، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "polar_animals"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 36),
                     ["polar_animals"])
    s06 = quiz_stage(r, 6, build_qs(reason, 46), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(3, 4), group_frac(3, 6), group_frac(2, 3)],
                       ["polar_animals", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 animals (emperor penguin, king penguin, Adelie penguin, snowy owl, Arctic fox, reindeer), how many are penguins?",
                                 "في مجموعة الحيوانات الـ 6 (emperor penguin و king penguin و Adelie penguin و snowy owl و Arctic fox و reindeer)، كم منها من البطاريق؟",
                                 ["2", "3", "4", "5"], 1),
                       instruction_override=(
                           "Look at each group. In the group polar bear, seal, penguin, walrus — 3 of the 4 animals live in the Arctic. "
                           "In the group emperor penguin, king penguin, Adelie penguin, snowy owl, Arctic fox, reindeer — 3 of the 6 animals are penguins. "
                           "In the group narwhal, beluga, polar bear — 2 of the 3 animals live in the sea. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة polar bear و seal و penguin و walrus — 3 من الحيوانات الـ 4 تعيش في القطب الشمالي. "
                           "وفي مجموعة emperor penguin و king penguin و Adelie penguin و snowy owl و Arctic fox و reindeer — 3 من الحيوانات الـ 6 من البطاريق. "
                           "وفي مجموعة narwhal و beluga و polar bear — 2 من الحيوانات الـ 3 تعيش في البحر. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 2, "a walrus's tusks", EVEN10, 6, 370.0,
                    "Catch the even numbers! A walrus has 2 tusks, and 2 is even.",
                    "اجمع الأعداد الزوجية! الفظ له نابان، والعدد 2 زوجي.",
                    ["number_sense", "polar_animals"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 56),
                     ["polar_animals", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 66),
                     ["polar_animals", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    intro = [
        ("What is camouflage?",
         "ما هو التمويه؟",
         "Hiding by matching colours and shapes", "Running very fast",
         "Sleeping all winter", "Flying south", "adaptations",
         "A stick insect looks like a stick.",
         "الحشرة العصوية تبدو مثل العصا.",
         "Camouflage is hiding by matching the colours and shapes around you.",
         "التمويه هو الاختباء بمطابقة الألوان والأشكال من حولك."),
        ("Which animal sleeps all winter?",
         "أي حيوان ينام طوال الشتاء؟",
         "Bear", "Swallow", "Robin", "Deer", "adaptations",
         "It sleeps in a den until spring.",
         "ينام في وكره حتى الربيع.",
         "A bear hibernates — it sleeps through winter in its den.",
         "الدب يسبت — ينام طوال الشتاء في وكره."),
        ("Which animal travels far to find warm weather?",
         "أي حيوان يسافر بعيداً ليجد طقساً دافئاً؟",
         "Swallow", "Bear", "Hedgehog", "Owl", "adaptations",
         "It flies south in autumn and back in spring.",
         "يطير جنوباً في الخريف ويعود في الربيع.",
         "A swallow migrates — it flies far south for winter and returns in spring.",
         "السنونو يهاجر — يطير بعيداً جنوباً في الشتاء ويعود في الربيع."),
        ("Which animal changes colour to hide?",
         "أي حيوان يغيّر لونه ليختبئ؟",
         "Chameleon", "Lion", "Elephant", "Zebra", "adaptations",
         "It can turn green, brown or yellow.",
         "يستطيع أن يتحول إلى الأخضر أو البني أو الأصفر.",
         "A chameleon changes its skin colour to match leaves and branches.",
         "الحرباء تغيّر لون جلدها ليطابق الأوراق والأغصان."),
    ]
    practice = [
        ("What does a camel store in its hump?",
         "ماذا يخزن الجمل في سنامه؟",
         "Fat", "Water", "Food", "Sand", "adaptations",
         "Many people think it is water — it is not!",
         "كثيرون يظنون أنه ماء — لكنه ليس كذلك!",
         "A camel's hump stores fat, which gives it energy in the desert. It does not store water.",
         "سنام الجمل يخزن الدهن، الذي يمنحه الطاقة في الصحراء. وهو لا يخزن الماء."),
        ("Which animal finds its way in the dark using sound?",
         "أي حيوان يجد طريقه في الظلام باستخدام الصوت؟",
         "Bat", "Owl", "Cat", "Dog", "adaptations",
         "It listens to echoes.",
         "إنه يستمع إلى الصدى.",
         "A bat uses echolocation — it makes sounds and listens to the echoes to find insects in the dark.",
         "الخفاش يستخدم تحديد الموقع بالصدى — يصدر أصواتاً ويستمع إلى صداها ليجد الحشرات في الظلام."),
        ("Which butterfly travels thousands of kilometres?",
         "أي فراشة تسافر آلاف الكيلومترات؟",
         "Monarch butterfly", "Cabbage white", "Blue butterfly", "Moth", "adaptations",
         "It flies from Canada to Mexico.",
         "تطير من كندا إلى المكسيك.",
         "A monarch butterfly migrates thousands of kilometres from Canada to Mexico.",
         "فراشة الملك تهاجر آلاف الكيلومترات من كندا إلى المكسيك."),
        ("Why does a fennec fox have very big ears?",
         "لماذا لثعلب الفنك أذنان كبيرتان جداً؟",
         "To lose heat and hear well", "To fly",
         "To look funny", "To dig", "adaptations",
         "Big ears give off heat in the desert.",
         "الأذنان الكبيرتان تُطلقان الحرارة في الصحراء.",
         "A fennec fox's big ears help it lose heat and hear small animals underground.",
         "أذنا ثعلب الفنك الكبيرتان تساعدانه على التخلص من الحرارة وسماع الحيوانات الصغيرة تحت الأرض."),
    ]
    reason = [
        ("Why do animals hibernate?",
         "لماذا تسبت الحيوانات؟",
         "There is little food in winter", "They are lazy",
         "They hate snow", "They need dreams", "animal_reasoning",
         "Sleeping saves energy when food is gone.",
         "النوم يوفّر الطاقة عندما يختفي الطعام.",
         "In winter food is hard to find, so hibernating animals sleep and save energy until spring.",
         "في الشتاء يصعب إيجاد الطعام، لذا تنام الحيوانات السابتة وتوفّر طاقتها حتى الربيع."),
        ("Why do birds migrate?",
         "لماذا تهاجر الطيور؟",
         "To find food and warm weather", "To see the world",
         "To escape hunters only", "To find new friends", "animal_reasoning",
         "Winter has little food for them.",
         "الشتاء فيه طعام قليل لها.",
         "Birds migrate to places with food and warm weather, then return when spring comes.",
         "الطيور تهاجر إلى أماكن فيها طعام وطقس دافئ، ثم تعود عندما يأتي الربيع."),
        ("Why does a stick insect look like a stick?",
         "لماذا تبدو الحشرة العصوية مثل العصا؟",
         "So hunters cannot see it", "It likes sticks",
         "It is made of wood", "It cannot walk", "animal_reasoning",
         "Looking like a stick is camouflage.",
         "الشبه بالعصا تمويه.",
         "A stick insect's shape hides it — hunters look right past it.",
         "شكل الحشرة العصوية يخفيها — الصيادون ينظرون إليها دون أن يروها."),
        ("Why do desert animals come out at night?",
         "لماذا تخرج حيوانات الصحراء ليلاً؟",
         "It is cooler at night", "They like the dark",
         "They sleep in the day for fun", "There is more food at night only", "animal_reasoning",
         "The desert sun is very hot in the day.",
         "شمس الصحراء حارة جداً في النهار.",
         "Desert days are very hot, so many desert animals rest by day and hunt at night.",
         "أيام الصحراء حارة جداً، لذا تستريح حيوانات صحراوية كثيرة نهاراً وتصطاد ليلاً."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 17), ["adaptations"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(3, 4),
                              group_frac(4, 6), group_frac(3, 6)],
                       ["adaptations", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group chameleon, stick insect, lion — 2 of the 3 animals use camouflage. "
                           "In the group bear, hedgehog, dormouse, swallow — 3 of the 4 animals hibernate. "
                           "In the group swallow, monarch butterfly, wildebeest, Arctic tern, bear, hedgehog — 4 of the 6 animals migrate. "
                           "In the group owl, bat, hedgehog, eagle, robin, deer — 3 of the 6 animals are active at night. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة chameleon و stick insect و lion — 2 من الحيوانات الـ 3 تستخدم التمويه. "
                           "وفي مجموعة bear و hedgehog و dormouse و swallow — 3 من الحيوانات الـ 4 تسبت. "
                           "وفي مجموعة swallow و monarch butterfly و wildebeest و Arctic tern و bear و hedgehog — 4 من الحيوانات الـ 6 تهاجر. "
                           "وفي مجموعة owl و bat و hedgehog و eagle و robin و deer — 3 من الحيوانات الـ 6 تنشط ليلاً. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 29), ["adaptations"])
    s04 = run_stage(r, 4, "multiple_of_5", 5, "swallows flying south together", MULT5, 5, 340.0,
                    "Catch the multiples of 5! 5 swallows fly south together, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! 5 سنونو تطير جنوباً معاً، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "adaptations"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 37),
                     ["adaptations"])
    s06 = quiz_stage(r, 6, build_qs(reason, 47), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(3, 4), group_frac(3, 6), group_frac(2, 3)],
                       ["adaptations", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 animals (bear, hedgehog, dormouse, swallow, squirrel, robin), how many hibernate?",
                                 "في مجموعة الحيوانات الـ 6 (bear و hedgehog و dormouse و swallow و squirrel و robin)، كم منها يسبت؟",
                                 ["2", "3", "4", "5"], 1),
                       instruction_override=(
                           "Look at each group. In the group chameleon, stick insect, Arctic fox, lion — 3 of the 4 animals use camouflage. "
                           "In the group bear, hedgehog, dormouse, swallow, squirrel, robin — 3 of the 6 animals hibernate. "
                           "In the group swallow, Arctic tern, bee — 2 of the 3 animals migrate. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة chameleon و stick insect و Arctic fox و lion — 3 من الحيوانات الـ 4 تستخدم التمويه. "
                           "وفي مجموعة bear و hedgehog و dormouse و swallow و squirrel و robin — 3 من الحيوانات الـ 6 تسبت. "
                           "وفي مجموعة swallow و Arctic tern و bee — 2 من الحيوانات الـ 3 تهاجر. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "even", 2, "a bat's wings", EVEN10, 6, 380.0,
                    "Catch the even numbers! A bat has 2 wings, and 2 is even.",
                    "اجمع الأعداد الزوجية! الخفاش له جناحان، والعدد 2 زوجي.",
                    ["number_sense", "adaptations"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 57),
                     ["adaptations", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 67),
                     ["adaptations", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    intro = [
        ("What starts every food chain?",
         "ما الذي يبدأ كل سلسلة غذائية؟",
         "The Sun", "A lion", "A rabbit", "A fox", "food_chains",
         "Plants need its light to grow.",
         "النباتات تحتاج ضوءها لتنمو.",
         "The Sun starts every food chain — plants use sunlight to grow, and animals eat the plants.",
         "الشمس تبدأ كل سلسلة غذائية — النباتات تستخدم ضوء الشمس لتنمو، والحيوانات تأكل النباتات."),
        ("What is a producer?",
         "ما هو المنتج؟",
         "A plant that makes its own food", "An animal that eats plants",
         "An animal that eats meat", "A rock", "food_chains",
         "Grass is a producer.",
         "العشب منتج.",
         "A producer is a plant that makes its own food from sunlight — like grass.",
         "المنتج نبات يصنع طعامه بنفسه من ضوء الشمس — مثل العشب."),
        ("In the chain grass → rabbit → fox, what eats the rabbit?",
         "في السلسلة grass → rabbit → fox، ماذا يأكل الأرنب؟",
         "Fox", "Grass", "Sun", "Rabbit", "food_chains",
         "Follow the arrows: who eats whom?",
         "اتبع الأسهم: من يأكل من؟",
         "In this chain the fox eats the rabbit, and the rabbit eats the grass.",
         "في هذه السلسلة الثعلب يأكل الأرنب، والأرنب يأكل العشب."),
        ("What is a consumer?",
         "ما هو المستهلك؟",
         "An animal that eats plants or other animals", "A plant",
         "The Sun", "A rock", "food_chains",
         "Rabbits and foxes are consumers.",
         "الأرانب والثعالب مستهلكون.",
         "A consumer is an animal that eats — a rabbit eats grass, a fox eats rabbits.",
         "المستهلك حيوان يأكل — الأرنب يأكل العشب، والثعلب يأكل الأرانب."),
    ]
    practice = [
        ("Which animal is a herbivore?",
         "أي حيوان من آكلات الأعشاب؟",
         "Rabbit", "Fox", "Lion", "Eagle", "food_chains",
         "It eats only plants.",
         "يأكل النباتات فقط.",
         "A rabbit is a herbivore — it eats only plants.",
         "الأرنب من آكلات الأعشاب — يأكل النباتات فقط."),
        ("Which animal is a carnivore?",
         "أي حيوان من آكلات اللحوم؟",
         "Lion", "Deer", "Rabbit", "Cow", "food_chains",
         "It eats only meat.",
         "يأكل اللحم فقط.",
         "A lion is a carnivore — it eats meat.",
         "الأسد من آكلات اللحوم — يأكل اللحم."),
        ("Which animal is an omnivore?",
         "أي حيوان من آكلات كل شيء؟",
         "Bear", "Cow", "Eagle", "Rabbit", "food_chains",
         "It eats both plants and animals.",
         "يأكل النباتات والحيوانات معاً.",
         "A bear is an omnivore — it eats berries, fish, insects and more.",
         "الدب من آكلات كل شيء — يأكل التوت والسمك والحشرات وأكثر."),
        ("What do decomposers do?",
         "ماذا تفعل المحللات؟",
         "They break down dead plants and animals", "They eat the Sun",
         "They hunt lions", "They make flowers", "food_chains",
         "Worms and fungi are decomposers.",
         "الديدان والفطريات محللات.",
         "Decomposers like worms and fungi break down dead things and return food to the soil.",
         "المحللات مثل الديدان والفطريات تحلل الأشياء الميتة وتعيد الغذاء إلى التربة."),
    ]
    reason = [
        ("Why do plants need the Sun?",
         "لماذا تحتاج النباتات إلى الشمس؟",
         "To make their own food", "To stay warm",
         "To grow tall only", "To make flowers", "animal_reasoning",
         "Plants use sunlight to grow.",
         "النباتات تستخدم ضوء الشمس لتنمو.",
         "Plants use sunlight to make food — without the Sun, the whole food chain would stop.",
         "النباتات تستخدم ضوء الشمس لصنع الغذاء — وبدون الشمس تتوقف السلسلة الغذائية كلها."),
        ("What happens if rabbits disappear from grass → rabbit → fox?",
         "ماذا يحدث إذا اختفت الأرانب من السلسلة grass → rabbit → fox؟",
         "Foxes go hungry and grass grows a lot", "Nothing changes",
         "Foxes eat more grass", "Grass disappears", "animal_reasoning",
         "Each link needs the one before it.",
         "كل حلقة تحتاج التي قبلها.",
         "Without rabbits, foxes lose their food and grass grows wild — every link matters.",
         "بدون الأرانب، تفقد الثعالب طعامها وينمو العشب بكثرة — كل حلقة مهمة."),
        ("Why is a hawk called an apex predator?",
         "لماذا يُسمى الصقر مفترس القمة؟",
         "Nothing hunts it", "It is the biggest bird",
         "It eats grass", "It flies highest", "animal_reasoning",
         "Apex means at the top.",
         "القمة تعني الأعلى.",
         "An apex predator is at the top of its food chain — nothing hunts it.",
         "مفترس القمة في أعلى سلسلته الغذائية — لا يصطاده أحد."),
        ("Why is a food web better than one food chain?",
         "لماذا الشبكة الغذائية أفضل من سلسلة غذائية واحدة؟",
         "Animals eat many different things", "It is longer",
         "It has more suns", "It is prettier", "animal_reasoning",
         "A fox eats rabbits, mice and birds — not just one thing.",
         "الثعلب يأكل الأرانب والفئران والطيور — وليس شيئاً واحداً فقط.",
         "Real animals eat many things, so food webs show all the links — a web is stronger than one chain.",
         "الحيوانات الحقيقية تأكل أشياء كثيرة، لذا تُظهر الشبكات الغذائية كل الروابط — والشبكة أقوى من سلسلة واحدة."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 18), ["food_chains"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(3, 4),
                              group_frac(4, 6), group_frac(1, 4)],
                       ["food_chains", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group grass, rabbit, fox — 2 of the 3 things are animals. "
                           "In the group grasshopper, frog, snake, hawk — 3 of the 4 animals eat other animals. "
                           "In the group rabbit, fox, frog, snake, hawk, grass — 4 of the 6 things eat other animals. "
                           "In the group sun, grass, rabbit, fox — 1 of the 4 things is a producer. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة grass و rabbit و fox — 2 من الأشياء الـ 3 حيوانات. "
                           "وفي مجموعة grasshopper و frog و snake و hawk — 3 من الحيوانات الـ 4 تأكل حيوانات أخرى. "
                           "وفي مجموعة rabbit و fox و frog و snake و hawk و grass — 4 من الأشياء الـ 6 تأكل حيوانات أخرى. "
                           "وفي مجموعة sun و grass و rabbit و fox — شيء واحد من الـ 4 منتج. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 30), ["food_chains"])
    s04 = run_stage(r, 4, "even", 4, "links in a food chain", EVEN10, 5, 360.0,
                    "Catch the even numbers! A food chain has 4 links: grass, grasshopper, frog, snake — and 4 is even.",
                    "اجمع الأعداد الزوجية! السلسلة الغذائية لها 4 حلقات: grass و grasshopper و frog و snake — والعدد 4 زوجي.",
                    ["number_sense", "food_chains"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 38),
                     ["food_chains"])
    s06 = quiz_stage(r, 6, build_qs(reason, 48), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(2, 4), group_frac(4, 6), group_frac(2, 3)],
                       ["food_chains", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 living things (algae, small fish, big fish, shark, seaweed, seal), how many eat other animals?",
                                 "في مجموعة الكائنات الحية الـ 6 (algae و small fish و big fish و shark و seaweed و seal)، كم منها يأكل حيوانات أخرى؟",
                                 ["3", "4", "5", "2"], 1),
                       instruction_override=(
                           "Look at each group. In the group grass, rabbit, fox, wolf — 2 of the 4 animals eat other animals. "
                           "In the group algae, small fish, big fish, shark, seaweed, seal — 4 of the 6 living things eat other animals. "
                           "In the group plant, caterpillar, bird — 2 of the 3 things are animals. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة grass و rabbit و fox و wolf — 2 من الحيوانات الـ 4 تأكل حيوانات أخرى. "
                           "وفي مجموعة algae و small fish و big fish و shark و seaweed و seal — 4 من الكائنات الحية الـ 6 تأكل حيوانات أخرى. "
                           "وفي مجموعة plant و caterpillar و bird — 2 من الأشياء الـ 3 حيوانات. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3, "links in a food chain", MULT3, 6, 400.0,
                    "Catch the multiples of 3! A food chain has 3 links: grass, rabbit, fox — and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! السلسلة الغذائية لها 3 حلقات: grass و rabbit و fox — والعدد 3 من مضاعفات 3.",
                    ["number_sense", "food_chains"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 58),
                     ["food_chains", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 68),
                     ["food_chains", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    intro = [
        ("When did T. rex live?",
         "متى عاش تي ريكس؟",
         "About 68 to 66 million years ago", "About 1000 years ago",
         "About 1 million years ago", "About 200 million years ago", "dinosaurs",
         "It lived near the end of the dinosaurs' time.",
         "عاش قرب نهاية زمن الديناصورات.",
         "T. rex lived about 68 to 66 million years ago, in the Late Cretaceous.",
         "تي ريكس عاش منذ نحو 68 إلى 66 مليون سنة، في العصر الطباشيري المتأخر."),
        ("Which dinosaur had 3 horns on its head?",
         "أي ديناصور كان له 3 قرون على رأسه؟",
         "Triceratops", "Stegosaurus", "T. rex", "Brachiosaurus", "dinosaurs",
         "Tri means 3.",
         "كلمة Tri تعني 3.",
         "A Triceratops had 3 horns and a big frill to protect its neck.",
         "تريسيراتوبس كان له 3 قرون وطوق كبير يحمي رقبته."),
        ("Which dinosaur had plates on its back?",
         "أي ديناصور كان له صفائح على ظهره؟",
         "Stegosaurus", "Velociraptor", "Triceratops", "Diplodocus", "dinosaurs",
         "Its plates stood up like a row of kites.",
         "صفائحه وقفت مثل صف من الطائرات الورقية.",
         "A Stegosaurus had big plates along its back.",
         "ستيغوصور كان له صفائح كبيرة على طول ظهره."),
        ("Which dinosaur had a very long neck and ate plants?",
         "أي ديناصور كان له رقبة طويلة جداً ويأكل النباتات؟",
         "Brachiosaurus", "T. rex", "Velociraptor", "Ankylosaurus", "dinosaurs",
         "It reached the tops of trees.",
         "كان يصل إلى قمم الأشجار.",
         "A Brachiosaurus had a very long neck to eat leaves high in the trees.",
         "براكيوصور كان له رقبة طويلة جداً ليأكل الأوراق العالية في الأشجار."),
    ]
    practice = [
        ("What did T. rex eat?",
         "ماذا كان يأكل تي ريكس؟",
         "Meat", "Leaves", "Seeds", "Fish only", "dinosaurs",
         "It had huge sharp teeth.",
         "كانت له أسنان ضخمة حادة.",
         "T. rex was a meat-eater with huge sharp teeth for biting prey.",
         "تي ريكس كان آكل لحوم بأسنان ضخمة حادة لعض الفريسة."),
        ("How big was a Velociraptor?",
         "ما حجم فيلوسيرابتور؟",
         "About the size of a turkey", "As big as a bus",
         "As big as a horse", "As big as a dog", "dinosaurs",
         "Movies made it much bigger than it was.",
         "الأفلام جعلته أكبر بكثير مما كان.",
         "A real Velociraptor was about the size of a turkey — much smaller than in movies.",
         "فيلوسيرابتور الحقيقي كان بحجم الديك الرومي تقريباً — أصغر بكثير مما في الأفلام."),
        ("Was a Pterodactyl a dinosaur?",
         "هل كان التيروصور ديناصوراً؟",
         "No, it was a flying reptile", "Yes, it was a dinosaur",
         "No, it was a bird", "Yes, it was a fish", "dinosaurs",
         "It flew, but dinosaurs walked on land.",
         "كان يطير، لكن الديناصورات مشت على اليابسة.",
         "A Pterodactyl was a flying reptile, not a dinosaur — but it lived at the same time.",
         "التيروصور كان زاحفاً طائراً وليس ديناصوراً — لكنه عاش في نفس الزمن."),
        ("What happened to the dinosaurs about 66 million years ago?",
         "ماذا حدث للديناصورات منذ نحو 66 مليون سنة؟",
         "They died out after a giant asteroid hit Earth", "They flew away",
         "They turned into birds only", "They went to live in the sea", "dinosaurs",
         "A rock from space changed the whole world.",
         "صخرة من الفضاء غيّرت العالم كله.",
         "About 66 million years ago a giant asteroid hit Earth, and the dinosaurs died out.",
         "منذ نحو 66 مليون سنة ضرب كويكب عملاق الأرض، وانقرضت الديناصورات."),
    ]
    reason = [
        ("Why did T. rex have such big teeth?",
         "لماذا كانت لتي ريكس أسنان كبيرة هكذا؟",
         "To bite through meat and bone", "To eat leaves",
         "To look scary", "To dig holes", "animal_reasoning",
         "Its teeth were huge and sharp.",
         "أسنانه كانت ضخمة وحادة.",
         "T. rex used its huge sharp teeth to bite meat and crush bone.",
         "تي ريكس استخدم أسنانه الضخمة الحادة لعض اللحم وسحق العظام."),
        ("Why do we know about dinosaurs?",
         "كيف نعرف عن الديناصورات؟",
         "From fossils in rocks", "From photos",
         "From living dinosaurs", "From stories only", "animal_reasoning",
         "Bones turned to stone over millions of years.",
         "العظام تحولت إلى حجر على مدى ملايين السنين.",
         "We know dinosaurs from fossils — bones and footprints that turned to stone in rocks.",
         "نعرف الديناصورات من الحفريات — عظام وآثار أقدام تحولت إلى حجر في الصخور."),
        ("Why did Triceratops have a big frill?",
         "لماذا كان لتريسيراتوبس طوق كبير؟",
         "To protect its neck from hunters", "To fly",
         "To eat leaves", "To keep warm", "animal_reasoning",
         "The frill is like a shield.",
         "الطوق مثل الدرع.",
         "A Triceratops' frill protected its neck from T. rex bites.",
         "طوق تريسيراتوبس كان يحمي رقبته من عضات تي ريكس."),
        ("Why did long-necked dinosaurs eat leaves from trees?",
         "لماذا أكلت الديناصورات طويلة الرقبة أوراق الأشجار؟",
         "Their long necks could reach high leaves", "They could not walk",
         "They hated grass", "They were afraid of the ground", "animal_reasoning",
         "A long neck reaches food others cannot.",
         "الرقبة الطويلة تصل إلى طعام لا يستطيع غيرها الوصول إليه.",
         "Long necks let Brachiosaurus and Diplodocus eat leaves high in the trees, where other animals could not reach.",
         "الرقاب الطويلة مكّنت براكيوصور وديبلودوكس من أكل الأوراق العالية في الأشجار، حيث لا تستطيع الحيوانات الأخرى الوصول."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 19), ["dinosaurs"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 4), group_frac(3, 4),
                              group_frac(4, 6), group_frac(1, 3)],
                       ["dinosaurs", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group T. rex, Triceratops, Stegosaurus, Velociraptor — 2 of the 4 dinosaurs eat plants. "
                           "In the group Brachiosaurus, Velociraptor, Diplodocus, Ankylosaurus — 3 of the 4 dinosaurs eat plants. "
                           "In the group T. rex, Velociraptor, Triceratops, Stegosaurus, Brachiosaurus, Ankylosaurus — 4 of the 6 dinosaurs eat plants. "
                           "In the group T. rex, Triceratops, Pterodactyl — 1 of the 3 animals is a meat-eater. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة T. rex و Triceratops و Stegosaurus و Velociraptor — 2 من الديناصورات الـ 4 تأكل النباتات. "
                           "وفي مجموعة Brachiosaurus و Velociraptor و Diplodocus و Ankylosaurus — 3 من الديناصورات الـ 4 تأكل النباتات. "
                           "وفي مجموعة T. rex و Velociraptor و Triceratops و Stegosaurus و Brachiosaurus و Ankylosaurus — 4 من الديناصورات الـ 6 تأكل النباتات. "
                           "وفي مجموعة T. rex و Triceratops و Pterodactyl — حيوان واحد من الـ 3 من آكلات اللحوم. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 31), ["dinosaurs"])
    s04 = run_stage(r, 4, "multiple_of_3", 3, "a Triceratops's horns", MULT3, 5, 380.0,
                    "Catch the multiples of 3! A Triceratops has 3 horns, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! تريسيراتوبس له 3 قرون، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "dinosaurs"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 39),
                     ["dinosaurs"])
    s06 = quiz_stage(r, 6, build_qs(reason, 49), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(3, 4), group_frac(2, 6), group_frac(2, 3)],
                       ["dinosaurs", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 dinosaurs (T. rex, Velociraptor, Triceratops, Stegosaurus, Brachiosaurus, Diplodocus), how many eat meat?",
                                 "في مجموعة الديناصورات الـ 6 (T. rex و Velociraptor و Triceratops و Stegosaurus و Brachiosaurus و Diplodocus)، كم منها يأكل اللحم؟",
                                 ["1", "2", "3", "4"], 1),
                       instruction_override=(
                           "Look at each group. In the group Triceratops, Stegosaurus, Brachiosaurus, T. rex — 3 of the 4 dinosaurs eat plants. "
                           "In the group T. rex, Velociraptor, Triceratops, Stegosaurus, Brachiosaurus, Diplodocus — 2 of the 6 dinosaurs are meat-eaters. "
                           "In the group Ankylosaurus, Stegosaurus, T. rex — 2 of the 3 dinosaurs eat plants. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة Triceratops و Stegosaurus و Brachiosaurus و T. rex — 3 من الديناصورات الـ 4 تأكل النباتات. "
                           "وفي مجموعة T. rex و Velociraptor و Triceratops و Stegosaurus و Brachiosaurus و Diplodocus — 2 من الديناصورات الـ 6 من آكلات اللحوم. "
                           "وفي مجموعة Ankylosaurus و Stegosaurus و T. rex — 2 من الديناصورات الـ 3 تأكل النباتات. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_5", 5, "baby dinosaurs hatching from eggs", MULT5, 6, 420.0,
                    "Catch the multiples of 5! 5 baby dinosaurs hatch from eggs, and 5 is a multiple of 5.",
                    "اجمع مضاعفات العدد 5! 5 ديناصورات صغيرة تفقس من البيض، والعدد 5 من مضاعفات 5.",
                    ["number_sense", "dinosaurs"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 59),
                     ["dinosaurs", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 69),
                     ["dinosaurs", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    intro = [
        ("What is an ecosystem?",
         "ما هو النظام البيئي؟",
         "Living things and their home, all together", "One animal alone",
         "A zoo cage", "A single tree", "ecosystems",
         "It is plants, animals, water, air and soil working together.",
         "إنه النباتات والحيوانات والماء والهواء والتربة تعمل معاً.",
         "An ecosystem is all the living things in a place, plus their water, air and soil, working together.",
         "النظام البيئي هو كل الكائنات الحية في مكان ما، مع مائها وهوائها وتربتها، تعمل معاً."),
        ("What does 'endangered' mean?",
         "ماذا تعني كلمة «مهدد بالانقراض»؟",
         "An animal that may disappear forever", "An animal that is dangerous",
         "An animal that is angry", "An animal that is fast", "ecosystems",
         "It means very few are left.",
         "هذا يعني أن القليل جداً بقي منها.",
         "An endangered animal has very few left in the wild — it may disappear forever.",
         "الحيوان المهدد بالانقراض بقي منه القليل جداً في البرية — وقد يختفي للأبد."),
        ("Which insect helps flowers make seeds?",
         "أي حشرة تساعد الأزهار على صنع البذور؟",
         "Bee", "Ant", "Spider", "Mosquito", "ecosystems",
         "It carries pollen from flower to flower.",
         "إنها تحمل حبوب اللقاح من زهرة إلى زهرة.",
         "Bees carry pollen between flowers — this pollination lets plants make seeds.",
         "النحل يحمل حبوب اللقاح بين الأزهار — وهذا التلقيح يمكّن النباتات من صنع البذور."),
        ("What do trees give us?",
         "ماذا تعطينا الأشجار؟",
         "Clean air to breathe", "Rain only", "Rocks", "Sand", "ecosystems",
         "Trees take in carbon dioxide and give out oxygen.",
         "الأشجار تمتص ثاني أكسيد الكربون وتطلق الأكسجين.",
         "Trees clean the air — they take in carbon dioxide and give out oxygen.",
         "الأشجار تنظف الهواء — تمتص ثاني أكسيد الكربون وتطلق الأكسجين."),
    ]
    practice = [
        ("What is a habitat?",
         "ما هو الموطن؟",
         "The home where an animal lives", "An animal's food",
         "An animal's name", "An animal's colour", "ecosystems",
         "A frog's habitat is a pond.",
         "موطن الضفدع بركة.",
         "A habitat is the place where an animal lives — a pond, a forest, a reef.",
         "الموطن هو المكان الذي يعيش فيه الحيوان — بركة أو غابة أو شعاب مرجانية."),
        ("Why do sea turtles need clean beaches?",
         "لماذا تحتاج السلاحف البحرية إلى شواطئ نظيفة؟",
         "To lay their eggs safely", "To sunbathe",
         "To find fish", "To sleep", "ecosystems",
         "Baby turtles hatch from eggs in the sand.",
         "صغار السلاحف تفقس من بيض في الرمل.",
         "Sea turtles lay their eggs in beach sand — dirty beaches can hurt the eggs.",
         "السلاحف البحرية تضع بيضها في رمل الشاطئ — والشواطئ المتسخة قد تضر بالبيض."),
        ("What can we do to help nature?",
         "ماذا نستطيع أن نفعل لمساعدة الطبيعة؟",
         "Plant trees and protect habitats", "Take animals home",
         "Cut down forests", "Leave rubbish in rivers", "ecosystems",
         "Giving animals a safe home helps them.",
         "منح الحيوانات بيتاً آمناً يساعدها.",
         "Planting trees, saving water and protecting habitats helps nature stay balanced.",
         "زراعة الأشجار وتوفير الماء وحماية المواطن تساعد الطبيعة على البقاء متوازنة."),
        ("Which of these is a habitat?",
         "أي من هذه موطن؟",
         "A coral reef", "A shopping mall", "A classroom", "A car park", "ecosystems",
         "Many sea animals live there.",
         "حيوانات بحرية كثيرة تعيش هناك.",
         "A coral reef is a habitat — many sea animals live there.",
         "الشعاب المرجانية موطن — حيوانات بحرية كثيرة تعيش هناك."),
    ]
    reason = [
        ("Why are bees important for farms?",
         "لماذا النحل مهم للمزارع؟",
         "They pollinate the plants that grow our food", "They make honey only",
         "They eat pests", "They are pretty", "animal_reasoning",
         "No bees, no apples.",
         "بدون نحل، لا تفاح.",
         "Bees pollinate fruit and vegetables — without bees, farms would grow much less food.",
         "النحل يلقّح الفواكه والخضروات — وبدون النحل تنتج المزارع طعاماً أقل بكثير."),
        ("Why should we not throw rubbish in rivers?",
         "لماذا لا يجب أن نرمي القمامة في الأنهار؟",
         "It poisons the water and hurts animals", "It makes the river pretty",
         "Fish like it", "It feeds the ducks", "animal_reasoning",
         "Animals drink and live in that water.",
         "الحيوانات تشرب وتعيش في ذلك الماء.",
         "Rubbish poisons rivers — fish, frogs and ducks drink and live in that water.",
         "القمامة تسمم الأنهار — الأسماك والضفادع والبط تشرب وتعيش في ذلك الماء."),
        ("Why do national parks protect animals?",
         "لماذا تحمي المتنزهات الوطنية الحيوانات؟",
         "They keep habitats safe from harm", "They are fun places",
         "They keep animals in cages", "They make money", "animal_reasoning",
         "A park protects the whole home, not just one animal.",
         "المتنزه يحمي البيت كله، وليس حيواناً واحداً فقط.",
         "National parks protect whole habitats, so animals have safe homes and food.",
         "المتنزهات الوطنية تحمي المواطن كلها، فيكون للحيوانات بيوت آمنة وطعام."),
        ("Why does balance matter in an ecosystem?",
         "لماذا التوازن مهم في النظام البيئي؟",
         "Every living thing depends on the others", "It looks nice",
         "Animals like it", "It is a rule", "animal_reasoning",
         "If one part breaks, the rest feel it.",
         "إذا انكسر جزء واحد، شعر به الباقي.",
         "In an ecosystem everything is linked — if one animal disappears, many others are affected.",
         "في النظام البيئي كل شيء مترابط — إذا اختفى حيوان واحد، تأثرت حيوانات كثيرة أخرى."),
    ]
    s01 = quiz_stage(r, 1, build_qs(intro, 20), ["ecosystems"])
    s02 = puzzle_stage(r, 2, [group_frac(2, 3), group_frac(1, 3),
                              group_frac(3, 6), group_frac(2, 4)],
                       ["ecosystems", "fraction_recognition"],
                       instruction_override=(
                           "Look at each group. In the group bee, flower, butterfly — 2 of the 3 things are pollinators. "
                           "In the group tree, grass, deer — 1 of the 3 things eats plants. "
                           "In the group wolf, deer, rabbit, fox, eagle, grass — 3 of the 6 things are meat-eaters. "
                           "In the group worm, fungus, leaf, rabbit — 2 of the 4 things are decomposers. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى كل مجموعة. في مجموعة bee و flower و butterfly — 2 من الأشياء الـ 3 من الملقحات. "
                           "وفي مجموعة tree و grass و deer — شيء واحد من الـ 3 يأكل النباتات. "
                           "وفي مجموعة wolf و deer و rabbit و fox و eagle و grass — 3 من الأشياء الـ 6 من آكلات اللحوم. "
                           "وفي مجموعة worm و fungus و leaf و rabbit — 2 من الأشياء الـ 4 من المحللات. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))
    s03 = quiz_stage(r, 3, build_qs(practice, 32), ["ecosystems"])
    s04 = run_stage(r, 4, "even", 4, "a bee's wings", EVEN10, 5, 400.0,
                    "Catch the even numbers! A bee has 4 wings, and 4 is even.",
                    "اجمع الأعداد الزوجية! النحلة لها 4 أجنحة، والعدد 4 زوجي.",
                    ["number_sense", "ecosystems"])
    s05 = quiz_stage(r, 5, mix([intro[0], intro[2], practice[1], practice[3]], 40),
                     ["ecosystems"])
    s06 = quiz_stage(r, 6, build_qs(reason, 50), ["animal_reasoning"])
    s07 = puzzle_stage(r, 7, [group_frac(2, 4), group_frac(3, 6), group_frac(2, 3)],
                       ["ecosystems", "fraction_recognition", "fraction_multi_step"],
                       followup=("In the group of 6 living things (wolf, fox, eagle, deer, rabbit, grass), how many eat meat?",
                                 "في مجموعة الكائنات الحية الـ 6 (wolf و fox و eagle و deer و rabbit و grass)، كم منها يأكل اللحم؟",
                                 ["2", "3", "4", "5"], 1),
                       instruction_override=(
                           "Look at each group. In the group bee, butterfly, flower, tree — 2 of the 4 things are pollinators. "
                           "In the group wolf, fox, eagle, deer, rabbit, grass — 3 of the 6 living things are meat-eaters. "
                           "In the group worm, fungus, rabbit — 2 of the 3 things are decomposers. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى كل مجموعة. في مجموعة bee و butterfly و flower و tree — 2 من الأشياء الـ 4 من الملقحات. "
                           "وفي مجموعة wolf و fox و eagle و deer و rabbit و grass — 3 من الكائنات الحية الـ 6 من آكلات اللحوم. "
                           "وفي مجموعة worm و fungus و rabbit — 2 من الأشياء الـ 3 من المحللات. "
                           "طابق الكسور، ثم أجب عن السؤال."))
    s08 = run_stage(r, 8, "multiple_of_3", 3, "flowers growing in the meadow", MULT3, 6, 440.0,
                    "Catch the multiples of 3! 3 flowers grow in the meadow, and 3 is a multiple of 3.",
                    "اجمع مضاعفات العدد 3! 3 زهور تنمو في المرج، والعدد 3 من مضاعفات 3.",
                    ["number_sense", "ecosystems"])
    s09 = quiz_stage(r, 9, mix([intro[1], practice[0], reason[1], reason[3]], 60),
                     ["ecosystems", "animal_reasoning"])
    s10 = quiz_stage(r, 10, mix([intro[3], practice[2], reason[0], reason[2]], 70),
                     ["ecosystems", "animal_reasoning"])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ main
BUILDERS = {1: region1, 2: region2, 3: region3, 4: region4, 5: region5,
            6: region6, 7: region7, 8: region8, 9: region9, 10: region10}


def main():
    all_stages = []
    for r in range(1, 11):
        meta = REGIONS[r]
        L("REGION.ANIMAL.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.ANIMAL.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "animal_r%d_s%02d" % (r, i)
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.ANIMAL.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "animal", "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # Locale fragment only (never touches data/l10n.json or kingdoms.json).
    frag_dir = os.path.join(ROOT, "data", "l10n_fragments")
    os.makedirs(frag_dir, exist_ok=True)
    frag_path = os.path.join(frag_dir, "animal.json")
    with open(frag_path, "w", encoding="utf-8") as f:
        json.dump(L10N, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    print("l10n fragment: %s (%d keys)" % (frag_path, len(L10N)))
    print("total stages: %d" % len(all_stages))


if __name__ == "__main__":
    main()

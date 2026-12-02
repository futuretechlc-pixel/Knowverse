#!/usr/bin/env python3
"""Generate KNOWVERSE Art Kingdom regions 1-10 (data + locale fragment).

Authoritative content source for Art R1..R10. Run from the project root:
    python3 tools/gen_art_regions.py
Writes data/kingdoms/art/region01.json .. region10.json and
data/l10n_fragments/art.json (new keys only, both languages). It does NOT
touch data/l10n.json or data/kingdoms.json -- the coordinator wires the
regions and merges the fragment in.

GDD GAP (documented): the GDD/TDD v1.0 defines the Art Kingdom learning
outcomes (color, shape, composition, drawing, rhythm, music, patterns,
design, creative expression), signature environments (painted valleys,
rhythm stages, sculpture gardens, a creative studio), the activity set
(Color Master, Drawing Quest, Music Composer, Rhythm Challenge, Shape
Artist, Design Studio, Pattern Creator, Sound Detective, Art Puzzle,
Master Artist) and the story (bring the kingdom festival back to life
through creative challenges), but it does NOT define per-region themes.
The mapping below is therefore the documented local choice, following
the doc's outcome/activity list in order with rising difficulty, the
section 6.2 ten-stage pattern, and section 6.4 (every stage varies >= 2
dimensions: objective, content set, interaction, narrative context --
never just a number):

    R1  color_valley      Colors: primary/secondary, mixing (Color Master).
                          Guardian: Color Master. Ages 7-9.
    R2  shape_studio      Shapes in art: sides, round vs straight
                          (Shape Artist). Guardian: Shape Artist. 7-9.
    R3  patterns          Patterns and repetition: ABAB, AAB, ABC
                          (Pattern Creator). Guardian: Pattern Creator. 7-9.
    R4  drawing_quest     Drawing: lines, sketching, shading
                          (Drawing Master). Guardian: Drawing Master. 10-12.
    R5  music_garden      Music: instruments and sounds, families
                          (Music Composer). Guardian: Music Composer. 10-12.
    R6  rhythm_stage      Rhythm and beat: beats in a bar, tempo
                          (Rhythm Keeper). Guardian: Rhythm Keeper. 10-12.
    R7  sculpture_garden  Sculpture and 3D forms: sphere, cube, cylinder,
                          cone, pyramid; clay, stone, marble (Sculptor).
                          Guardian: Sculptor. 10-12.
    R8  design_studio     Design and composition: symmetry, balance,
                          contrast, focal point (Design Master).
                          Guardian: Design Master. 10-12.
    R9  art_history       Famous artists and artworks, factual only
                          (Art Historian). Guardian: Art Historian. 13-14.
    R10 festival          Master Artist: the festival finale, mixed
                          mastery of the whole kingdom. Guardian:
                          Master Artist. 13-14.

DESIGN CONSTRAINT (options are data, not locale keys) -- same as the
Language/Science generators: quiz options and puzzle pieces are literal
data strings. Color words, shape names, instrument names and numbers of
beats are the learning content, so they appear as options; the question,
hint and explanation (locale keys, AR+EN) make the task clear in both
language modes. Puzzle pieces are fractions (the puzzle template only
shows fraction pies): the stages count things inside an art picture --
paints, shapes, beads, lines, instruments, beats, blocks, artworks --
computed in Python and asserted (see frac_pairs). Number Run items are
numbers (the template only knows even / multiple_of_3 / multiple_of_5):
the rule is tied to a count the child just met in the art topic -- "a
triangle has 3 sides", "a music staff has 5 lines", "a cube has 6
faces" -- checked by check_rule_count.

FACTS CHECKED (no invented facts): color mixing (red+yellow=orange,
blue+yellow=green, red+blue=purple, red+white=pink); primary colors
red/blue/yellow; secondary orange/green/purple; warm red/orange/yellow,
cool blue/green/purple; shape sides (triangle 3, square 4, rectangle 4,
pentagon 5, hexagon 6, octagon 8, circle 0 straight sides, star 5
points); waltz 3 beats in a bar, march/common time 4 beats in a bar;
music staff 5 lines; cube 6 faces, square pyramid 5 faces; instrument
families (violin/guitar/cello/harp = strings, flute/clarinet =
woodwind, trumpet/trombone = brass, drum/tambourine/xylophone =
percussion, piano = keyboard); famous works (Van Gogh -- The Starry
Night, 1889; Leonardo da Vinci -- Mona Lisa, in the Louvre, Paris;
Picasso -- Guernica, 1937; Monet -- Water Lilies; Michelangelo --
Sistine Chapel ceiling; ancient Egyptian tomb paintings on tomb walls).

Modeled on tools/gen_language_regions.py (same L() helper, stage
builders, _place/_opts4 helpers) and tools/gen_science_regions.py
(same multi-region REGIONS dict). Quiz options are literal data strings,
not locale keys (pre-existing slice pattern).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

KINGDOM = "art"

L10N = {}  # new keys only: key -> {"ar": ..., "en": ...}


def L(key, en, ar):
    assert key not in L10N, "duplicate locale key: %s" % key
    assert en and ar, "empty locale string: %s" % key
    L10N[key] = {"ar": ar, "en": en}


# ---------------------------------------------------------------- regions
REGIONS = {
    1: dict(id="color_valley", name_en="Color Valley",
            name_ar="وادي الألوان", age="7_9", base=1, fall=280,
            topic_en="colors and color mixing",
            topic_ar="الألوان وخلط الألوان",
            desc_en="Colors: primary and secondary colors and mixing — 10 stages",
            desc_ar="الألوان: الألوان الأساسية والثانوية والخلط — 10 مراحل",
            guardian_en="Color Master", guardian_ar="سيد الألوان",
            skill="color_mixing"),
    2: dict(id="shape_studio", name_en="Shape Studio",
            name_ar="استوديو الأشكال", age="7_9", base=2, fall=293,
            topic_en="shapes in art",
            topic_ar="الأشكال في الفن",
            desc_en="Shapes in art: sides, round and straight shapes — 10 stages",
            desc_ar="الأشكال في الفن: الأضلاع والأشكال المستديرة والمستقيمة — 10 مراحل",
            guardian_en="Shape Artist", guardian_ar="فنان الأشكال",
            skill="shape_recognition"),
    3: dict(id="patterns", name_en="Patterns",
            name_ar="الأنماط", age="7_9", base=3, fall=306,
            topic_en="patterns and repetition",
            topic_ar="الأنماط والتكرار",
            desc_en="Patterns and repetition: ABAB, AAB and ABC patterns — 10 stages",
            desc_ar="الأنماط والتكرار: أنماط ABAB و AAB و ABC — 10 مراحل",
            guardian_en="Pattern Creator", guardian_ar="صانع الأنماط",
            skill="pattern_recognition"),
    4: dict(id="drawing_quest", name_en="Drawing Quest",
            name_ar="مغامرة الرسم", age="10_12", base=4, fall=319,
            topic_en="drawing: lines, sketching and shading",
            topic_ar="الرسم: الخطوط والتخطيط والتظليل",
            desc_en="Drawing: lines, sketching, shading and the horizon — 10 stages",
            desc_ar="الرسم: الخطوط والتخطيط والتظليل وخط الأفق — 10 مراحل",
            guardian_en="Drawing Master", guardian_ar="سيد الرسم",
            skill="drawing"),
    5: dict(id="music_garden", name_en="Music Garden",
            name_ar="حديقة الموسيقى", age="10_12", base=5, fall=332,
            topic_en="music: instruments and sounds",
            topic_ar="الموسيقى: الآلات والأصوات",
            desc_en="Music: instruments, sounds and instrument families — 10 stages",
            desc_ar="الموسيقى: الآلات والأصوات وعائلات الآلات — 10 مراحل",
            guardian_en="Music Composer", guardian_ar="ملحن الموسيقى",
            skill="music_instruments"),
    6: dict(id="rhythm_stage", name_en="Rhythm Stage",
            name_ar="مسرح الإيقاع", age="10_12", base=6, fall=345,
            topic_en="rhythm and beat",
            topic_ar="الإيقاع والنبض",
            desc_en="Rhythm and beat: beats in a bar, tempo, loud and soft — 10 stages",
            desc_ar="الإيقاع والنبض: النبضات في المازورة والسرعة والقوة والهدوء — 10 مراحل",
            guardian_en="Rhythm Keeper", guardian_ar="حارس الإيقاع",
            skill="rhythm"),
    7: dict(id="sculpture_garden", name_en="Sculpture Garden",
            name_ar="حديقة النحت", age="10_12", base=7, fall=358,
            topic_en="sculpture and 3D forms",
            topic_ar="النحت والأشكال ثلاثية الأبعاد",
            desc_en="Sculpture and 3D forms: spheres, cubes, cylinders and clay — 10 stages",
            desc_ar="النحت والأشكال ثلاثية الأبعاد: الكرات والمكعبات والأسطوانات والطين — 10 مراحل",
            guardian_en="Sculptor", guardian_ar="النحات",
            skill="sculpture"),
    8: dict(id="design_studio", name_en="Design Studio",
            name_ar="استوديو التصميم", age="10_12", base=8, fall=371,
            topic_en="design and composition",
            topic_ar="التصميم والتكوين",
            desc_en="Design and composition: symmetry, balance, contrast — 10 stages",
            desc_ar="التصميم والتكوين: التناظر والتوازن والتباين — 10 مراحل",
            guardian_en="Design Master", guardian_ar="سيد التصميم",
            skill="design_composition"),
    9: dict(id="art_history", name_en="Art History",
            name_ar="تاريخ الفن", age="13_14", base=9, fall=384,
            topic_en="famous artists and artworks",
            topic_ar="الفنانون المشهورون والأعمال الفنية",
            desc_en="Famous artists and artworks: Van Gogh, da Vinci, Picasso — 10 stages",
            desc_ar="الفنانون المشهورون والأعمال الفنية: فان جوخ ودافنشي وبيكاسو — 10 مراحل",
            guardian_en="Art Historian", guardian_ar="مؤرخ الفن",
            skill="art_history"),
    10: dict(id="festival", name_en="Festival",
             name_ar="المهرجان", age="13_14", base=10, fall=397,
             topic_en="the whole Art Kingdom",
             topic_ar="مملكة الفن كلها",
             desc_en="Master Artist: the festival finale, mixed mastery — 10 stages",
             desc_ar="سيد الفنانين: ختام المهرجان، مراجعة شاملة — 10 مراحل",
             guardian_en="Master Artist", guardian_ar="سيد الفنانين",
             skill="art_mastery"),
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
digital_safety digital_observatory football_field basketball_court olympics
swimming_pool athletics_track team_games fair_play fitness champions
champion_arena clue_cottage mystery_museum pattern_lane memory_house
code_cottage logic_workshop mystery_observatory puzzle_mansion evidence_lab
final_case sense_garden skeleton muscles heart_mission lungs digestion brain
microbes wellness_machine health_guardian memory_garden pattern_garden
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
    """The number-run rule must match the framing count from the art topic."""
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


# Stage objective / instruction templates (section 6.2 purposes), per region topic.
_PURPOSE = {
    1: ("Meet {t}", "Meet {t} with a guided example. Tap the correct answer."),
    2: ("Match the art fractions", "Count the things in each picture, then match each fraction to the pie that shows it."),
    3: ("Practise {t}", "Try {t} on your own — take your time and choose the answer that fits."),
    4: ("Use art in a new game", "Play Number Run and catch only the numbers that fit the rule."),
    5: ("Check what you learned", "A mix of everything so far about {t}."),
    6: ("Explain why", "Think and explain: why is this answer right?"),
    7: ("Solve longer art puzzles", "Count carefully in each picture. Match the fractions, then answer the follow-up question."),
    8: ("A fast art challenge", "Number Run again — faster now. Catch the right numbers!"),
    9: ("Review {t}", "A mixed review of the whole region. You know this!"),
    10: ("Face the {g}", "The {g} is waiting! Answer well to win the region."),
}
_PURPOSE_AR = {
    1: ("تعرّف على {t}", "تعرّف على {t} بمثال موجَّه. اضغط على الإجابة الصحيحة."),
    2: ("طابق كسور الفن", "عُدّ الأشياء في كل صورة، ثم طابق كل كسر مع الفطيرة التي تمثله."),
    3: ("تدرّب على {t}", "جرّب {t} بنفسك — خذ وقتك واختر الإجابة المناسبة."),
    4: ("استخدم الفن في لعبة جديدة", "العب «جري الأعداد» واجمع الأعداد التي تناسب القاعدة فقط."),
    5: ("تحقّق مما تعلّمته", "مزيج من كل ما سبق عن {t}."),
    6: ("فسّر لماذا", "فكّر وفسّر: لماذا هذه الإجابة صحيحة؟"),
    7: ("حلّ ألغاز الفن الأطول", "عُدّ بعناية في كل صورة. طابق الكسور، ثم أجب عن السؤال التالي."),
    8: ("تحدٍّ فني سريع", "«جري الأعداد» مرة أخرى — أسرع الآن. اجمع الأعداد الصحيحة!"),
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
    # Base pattern + (region_number - 1), capped at 5 (mirrors the model).
    return min(5, _DIFF[seq] + r - 1)


def _lk(r, seq, suffix):
    return "STAGE.ART.R%d.S%02d.%s" % (r, seq, suffix)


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
          "You defeated the %s! The festival shines again!" % meta["guardian_en"],
          "هزمت %s! المهرجان يضيء من جديد!" % meta["guardian_ar"])
    return {"stage_id": "art_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    return {"stage_id": "art_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    fall = float(fall_speed + (40 if seq == 8 else 0))
    return {"stage_id": "art_r%d_s%02d" % (r, seq), "kingdom_id": KINGDOM,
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
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("What color do you get when you mix red and yellow?",
                  "ما اللون الذي تحصل عليه عند خلط الأحمر والأصفر؟",
                  *_opts4("Orange", "Green", "Purple", "Blue", 0),
                  sk,
                  "Red and yellow make the color of an orange.",
                  "الأحمر والأصفر يصنعان لون البرتقالة.",
                  "Red + yellow = orange.",
                  "الأحمر + الأصفر = البرتقالي."),
        concept_q("Which of these is a primary color?",
                  "أيٌّ من هذه الألوان لون أساسي؟",
                  *_opts4("Red", "Orange", "Green", "Purple", 1),
                  sk,
                  "Primary colors cannot be made by mixing other colors.",
                  "الألوان الأساسية لا يمكن صنعها بخلط ألوان أخرى.",
                  "Red, blue and yellow are the primary colors.",
                  "الألوان الأساسية هي الأحمر والأزرق والأصفر."),
        concept_q("What color do you get when you mix blue and yellow?",
                  "ما اللون الذي تحصل عليه عند خلط الأزرق والأصفر؟",
                  *_opts4("Green", "Orange", "Purple", "Pink", 2),
                  sk,
                  "Blue and yellow make the color of grass.",
                  "الأزرق والأصفر يصنعان لون العشب.",
                  "Blue + yellow = green.",
                  "الأزرق + الأصفر = الأخضر."),
        concept_q("What color do you get when you mix red and blue?",
                  "ما اللون الذي تحصل عليه عند خلط الأحمر والأزرق؟",
                  *_opts4("Purple", "Orange", "Green", "Yellow", 3),
                  sk,
                  "Red and blue make the color of grapes.",
                  "الأحمر والأزرق يصنعان لون العنب.",
                  "Red + blue = purple.",
                  "الأحمر + الأزرق = البنفسجي."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 3), (2, 3), (1, 4), (3, 4)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the paints: 3 paints, 1 is red. "
                           "3 paints, 2 are warm colors. "
                           "4 crayons, 1 is blue. "
                           "4 crayons, 3 are not green. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الألوان: 3 ألوان، 1 أحمر. "
                           "3 ألوان، 2 دافئة. "
                           "4 أقلام تلوين، 1 أزرق. "
                           "4 أقلام تلوين، 3 ليست خضراء. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What do you get when you mix red and white?",
                  "ماذا تحصل عليه عند خلط الأحمر والأبيض؟",
                  *_opts4("Pink", "Orange", "Green", "Purple", 0),
                  sk,
                  "White makes red lighter and softer.",
                  "الأبيض يجعل الأحمر أفتح وأنعم.",
                  "Red + white = pink.",
                  "الأحمر + الأبيض = الوردي."),
        concept_q("Which colors are warm colors?",
                  "أي الألوان ألوان دافئة؟",
                  *_opts4("Red, orange and yellow", "Blue, green and purple",
                          "Black and white", "Pink and brown", 1),
                  sk,
                  "Warm colors feel like sunshine and fire.",
                  "الألوان الدافئة تشبه الشمس والنار.",
                  "Red, orange and yellow are warm colors.",
                  "الألوان الدافئة هي الأحمر والبرتقالي والأصفر."),
        concept_q("Which of these is a secondary color?",
                  "أيٌّ من هذه الألوان لون ثانوي؟",
                  *_opts4("Green", "Red", "Blue", "Yellow", 2),
                  sk,
                  "Secondary colors are made by mixing two primary colors.",
                  "الألوان الثانوية تُصنع بخلط لونين أساسيين.",
                  "Green is a secondary color: blue + yellow = green.",
                  "الأخضر لون ثانوي: الأزرق + الأصفر = الأخضر."),
        concept_q("What color do you get when you mix yellow and blue?",
                  "ما اللون الذي تحصل عليه عند خلط الأصفر والأزرق؟",
                  *_opts4("Green", "Purple", "Orange", "Pink", 3),
                  sk,
                  "Think of leaves in spring.",
                  "فكّر في أوراق الشجر في الربيع.",
                  "Yellow + blue = green.",
                  "الأصفر + الأزرق = الأخضر."),
    ], [sk])

    s04 = run_stage(r, 4, "even", 6, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! The color wheel in the picture has 6 colors, and 6 is even.",
                    "اجمع الأعداد الزوجية! عجلة الألوان في الصورة فيها 6 ألوان، والعدد 6 زوجي.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("What color do you get when you mix red and blue?",
                  "ما اللون الذي تحصل عليه عند خلط الأحمر والأزرق؟",
                  *_opts4("Purple", "Green", "Orange", "Yellow", 0),
                  sk,
                  "Red and blue make the color of grapes.",
                  "الأحمر والأزرق يصنعان لون العنب.",
                  "Red + blue = purple.",
                  "الأحمر + الأزرق = البنفسجي."),
        concept_q("Which of these is a primary color?",
                  "أيٌّ من هذه الألوان لون أساسي؟",
                  *_opts4("Blue", "Orange", "Green", "Purple", 1),
                  sk,
                  "Primary colors cannot be made by mixing other colors.",
                  "الألوان الأساسية لا يمكن صنعها بخلط ألوان أخرى.",
                  "Blue is a primary color.",
                  "الأزرق لون أساسي."),
        concept_q("Which colors are cool colors?",
                  "أي الألوان ألوان باردة؟",
                  *_opts4("Blue, green and purple", "Red, orange and yellow",
                          "Black and white", "Pink and brown", 2),
                  sk,
                  "Cool colors feel like water and shade.",
                  "الألوان الباردة تشبه الماء والظل.",
                  "Blue, green and purple are cool colors.",
                  "الألوان الباردة هي الأزرق والأخضر والبنفسجي."),
        concept_q("What color do you get when you mix red and yellow?",
                  "ما اللون الذي تحصل عليه عند خلط الأحمر والأصفر؟",
                  *_opts4("Orange", "Green", "Purple", "Blue", 3),
                  sk,
                  "Red and yellow make the color of an orange.",
                  "الأحمر والأصفر يصنعان لون البرتقالة.",
                  "Red + yellow = orange.",
                  "الأحمر + الأصفر = البرتقالي."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why is red a primary color?",
                  "لماذا الأحمر لون أساسي؟",
                  *_opts4("It cannot be made by mixing other colors",
                          "It is the brightest color",
                          "It is the color of apples",
                          "It has the longest name", 0),
                  "art_reasoning",
                  "Think about how we make new colors.",
                  "فكّر في كيفية صنع الألوان الجديدة.",
                  "Red is a primary color because it cannot be made by mixing other colors.",
                  "الأحمر لون أساسي لأنه لا يمكن صنعه بخلط ألوان أخرى."),
        concept_q("Why do we call orange a secondary color?",
                  "لماذا نسمي البرتقالي لوناً ثانوياً؟",
                  *_opts4("It is made by mixing two primary colors",
                          "It is the color of oranges",
                          "It is a warm color",
                          "It is easy to paint", 1),
                  "art_reasoning",
                  "How do we make orange?",
                  "كيف نصنع اللون البرتقالي؟",
                  "Orange is a secondary color because it is made by mixing red and yellow.",
                  "البرتقالي لون ثانوي لأنه يُصنع بخلط الأحمر والأصفر."),
        concept_q("Why do artists mix colors?",
                  "لماذا يخلط الفنانون الألوان؟",
                  *_opts4("To make new colors", "To make paint dry faster",
                          "To hide the canvas", "To count the colors", 2),
                  "art_reasoning",
                  "A painter needs more colors than the ones in the tubes.",
                  "الرسام يحتاج ألواناً أكثر من الموجودة في الأنابيب.",
                  "Artists mix colors to make new colors for their paintings.",
                  "الفنانون يخلطون الألوان لصنع ألوان جديدة للوحاتهم."),
        concept_q("Why are blue and green called cool colors?",
                  "لماذا نسمي الأزرق والأخضر ألواناً باردة؟",
                  *_opts4("They remind us of water and leaves",
                          "They are dark colors",
                          "They are hard to mix",
                          "They are new colors", 3),
                  "art_reasoning",
                  "Think of the sea and the trees.",
                  "فكّر في البحر والأشجار.",
                  "Blue and green are cool colors because they remind us of water and leaves.",
                  "الأزرق والأخضر لونان باردان لأنهما يذكّراننا بالماء والأوراق."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(3, 6), (2, 6), (1, 6)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the paints are primary colors?",
                                 "كم سُدساً من الألوان ألوان أساسية؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "Look at the 6 paints: 3 are primary colors "
                           "(red, blue, yellow), 2 are secondary colors "
                           "(orange, green), and 1 is white. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الألوان الستة: 3 ألوان أساسية "
                           "(أحمر وأزرق وأصفر)، و2 لونان ثانويان "
                           "(برتقالي وأخضر)، و1 أبيض. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 3, MULT3_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 3! There are 3 primary colors.",
                    "اجمع مضاعفات العدد 3! هناك 3 ألوان أساسية.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What color do you get when you mix blue and yellow?",
                  "ما اللون الذي تحصل عليه عند خلط الأزرق والأصفر؟",
                  *_opts4("Green", "Orange", "Purple", "Pink", 0),
                  sk,
                  "Blue and yellow make the color of grass.",
                  "الأزرق والأصفر يصنعان لون العشب.",
                  "Blue + yellow = green.",
                  "الأزرق + الأصفر = الأخضر."),
        concept_q("What do you get when you mix red and white?",
                  "ماذا تحصل عليه عند خلط الأحمر والأبيض؟",
                  *_opts4("Pink", "Orange", "Green", "Purple", 1),
                  sk,
                  "White makes red lighter and softer.",
                  "الأبيض يجعل الأحمر أفتح وأنعم.",
                  "Red + white = pink.",
                  "الأحمر + الأبيض = الوردي."),
        concept_q("Which of these is a primary color?",
                  "أيٌّ من هذه الألوان لون أساسي؟",
                  *_opts4("Yellow", "Orange", "Green", "Purple", 2),
                  sk,
                  "Primary colors cannot be made by mixing other colors.",
                  "الألوان الأساسية لا يمكن صنعها بخلط ألوان أخرى.",
                  "Yellow is a primary color.",
                  "الأصفر لون أساسي."),
        concept_q("Why is red a primary color?",
                  "لماذا الأحمر لون أساسي؟",
                  *_opts4("It is the color of apples",
                          "It cannot be made by mixing other colors",
                          "It is the brightest color",
                          "It has the longest name", 3),
                  "art_reasoning",
                  "Think about how we make new colors.",
                  "فكّر في كيفية صنع الألوان الجديدة.",
                  "Red is a primary color because it cannot be made by mixing other colors.",
                  "الأحمر لون أساسي لأنه لا يمكن صنعه بخلط ألوان أخرى."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("What do you get when you mix red and white?",
                  "ماذا تحصل عليه عند خلط الأحمر والأبيض؟",
                  *_opts4("Pink", "Orange", "Green", "Purple", 0),
                  sk,
                  "White makes red lighter and softer.",
                  "الأبيض يجعل الأحمر أفتح وأنعم.",
                  "Red + white = pink.",
                  "الأحمر + الأبيض = الوردي."),
        concept_q("Which of these is a secondary color?",
                  "أيٌّ من هذه الألوان لون ثانوي؟",
                  *_opts4("Green", "Red", "Blue", "Yellow", 1),
                  sk,
                  "Secondary colors are made by mixing two primary colors.",
                  "الألوان الثانوية تُصنع بخلط لونين أساسيين.",
                  "Green is a secondary color: blue + yellow = green.",
                  "الأخضر لون ثانوي: الأزرق + الأصفر = الأخضر."),
        concept_q("Which colors are cool colors?",
                  "أي الألوان ألوان باردة؟",
                  *_opts4("Blue, green and purple", "Red, orange and yellow",
                          "Black and white", "Pink and brown", 2),
                  sk,
                  "Cool colors feel like water and shade.",
                  "الألوان الباردة تشبه الماء والظل.",
                  "Blue, green and purple are cool colors.",
                  "الألوان الباردة هي الأزرق والأخضر والبنفسجي."),
        concept_q("Which colors are the primary colors?",
                  "ما الألوان الأساسية؟",
                  *_opts4("Red, blue and yellow", "Orange, green and purple",
                          "Pink, brown and black", "White, grey and black", 3),
                  sk,
                  "Primary colors cannot be made by mixing other colors.",
                  "الألوان الأساسية لا يمكن صنعها بخلط ألوان أخرى.",
                  "The primary colors are red, blue and yellow.",
                  "الألوان الأساسية هي الأحمر والأزرق والأصفر."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 2
def region2():
    r = 2
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("How many sides does a triangle have?",
                  "كم ضلعاً للمثلث؟",
                  *_opts4("3", "4", "5", "6", 0),
                  sk,
                  "Count the straight edges of a triangle.",
                  "عُدّ الأضلاع المستقيمة للمثلث.",
                  "A triangle has 3 sides.",
                  "المثلث له 3 أضلاع."),
        concept_q("Which shape is round like a ball?",
                  "أي شكل مستدير مثل الكرة؟",
                  *_opts4("Circle", "Square", "Triangle", "Rectangle", 1),
                  sk,
                  "A ball has no corners at all.",
                  "الكرة ليس لها زوايا إطلاقاً.",
                  "A circle is round like a ball.",
                  "الدائرة مستديرة مثل الكرة."),
        concept_q("How many sides does a square have?",
                  "كم ضلعاً للمربع؟",
                  *_opts4("4", "3", "5", "6", 2),
                  sk,
                  "A square has 4 sides, all the same length.",
                  "المربع له 4 أضلاع، كلها بنفس الطول.",
                  "A square has 4 sides.",
                  "المربع له 4 أضلاع."),
        concept_q("Which shape has 4 sides that are all the same length?",
                  "أي شكل له 4 أضلاع كلها بنفس الطول؟",
                  *_opts4("Square", "Triangle", "Circle", "Star", 3),
                  sk,
                  "Look for 4 equal sides and 4 corners.",
                  "ابحث عن 4 أضلاع متساوية و4 زوايا.",
                  "A square has 4 sides that are all the same length.",
                  "المربع له 4 أضلاع كلها بنفس الطول."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (2, 4), (1, 3), (5, 6)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the pictures: 4 shapes, 1 is a circle. "
                           "4 shapes, 2 are triangles. "
                           "3 shapes, 1 is a square. "
                           "6 shapes, 5 have straight sides and 1 is a circle. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الصور: 4 أشكال، 1 دائرة. "
                           "4 أشكال، 2 مثلثان. "
                           "3 أشكال، 1 مربع. "
                           "6 أشكال، 5 لها أضلاع مستقيمة و1 دائرة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("How is a rectangle different from a square?",
                  "كيف يختلف المستطيل عن المربع؟",
                  *_opts4("A rectangle can have longer sides and shorter sides",
                          "A rectangle has 3 sides",
                          "A rectangle is round",
                          "A rectangle has 5 sides", 0),
                  sk,
                  "A square has 4 equal sides; a rectangle does not have to.",
                  "المربع له 4 أضلاع متساوية؛ أما المستطيل فليس بالضرورة.",
                  "A rectangle has 4 sides, but they do not all have to be the same length.",
                  "المستطيل له 4 أضلاع، لكنها ليست كلها بنفس الطول بالضرورة."),
        concept_q("How many points does a star have?",
                  "كم رأساً للنجمة؟",
                  *_opts4("5", "4", "3", "6", 1),
                  sk,
                  "Count the pointy ends of a star.",
                  "عُدّ النهايات المدببة للنجمة.",
                  "A star has 5 points.",
                  "النجمة لها 5 رؤوس."),
        concept_q("How many sides does a hexagon have?",
                  "كم ضلعاً للشكل السداسي؟",
                  *_opts4("6", "5", "7", "8", 2),
                  sk,
                  "Hexa- means 6, like a honeycomb cell.",
                  "«هيكسا» تعني 6، مثل خلية النحل.",
                  "A hexagon has 6 sides.",
                  "الشكل السداسي له 6 أضلاع."),
        concept_q("What is an oval?",
                  "ما الشكل البيضاوي؟",
                  *_opts4("A circle stretched longer", "A square with round corners",
                          "A triangle with no corners", "A star with 4 points", 3),
                  sk,
                  "Think of an egg shape.",
                  "فكّر في شكل البيضة.",
                  "An oval is a circle stretched longer, like an egg.",
                  "الشكل البيضاوي دائرة ممتدة، مثل البيضة."),
    ], [sk])

    s04 = run_stage(r, 4, "multiple_of_3", 3, MULT3_10, 5, REGIONS[r]["fall"],
                    "Catch the multiples of 3! A triangle has 3 sides.",
                    "اجمع مضاعفات العدد 3! المثلث له 3 أضلاع.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("How many sides does a triangle have?",
                  "كم ضلعاً للمثلث؟",
                  *_opts4("3", "4", "5", "6", 0),
                  sk,
                  "Count the straight edges of a triangle.",
                  "عُدّ الأضلاع المستقيمة للمثلث.",
                  "A triangle has 3 sides.",
                  "المثلث له 3 أضلاع."),
        concept_q("Which shape is round like a ball?",
                  "أي شكل مستدير مثل الكرة؟",
                  *_opts4("Square", "Circle", "Triangle", "Rectangle", 1),
                  sk,
                  "A ball has no corners at all.",
                  "الكرة ليس لها زوايا إطلاقاً.",
                  "A circle is round like a ball.",
                  "الدائرة مستديرة مثل الكرة."),
        concept_q("How many sides does a hexagon have?",
                  "كم ضلعاً للشكل السداسي؟",
                  *_opts4("5", "6", "7", "8", 2),
                  sk,
                  "Hexa- means 6, like a honeycomb cell.",
                  "«هيكسا» تعني 6، مثل خلية النحل.",
                  "A hexagon has 6 sides.",
                  "الشكل السداسي له 6 أضلاع."),
        concept_q("How many points does a star have?",
                  "كم رأساً للنجمة؟",
                  *_opts4("4", "3", "5", "6", 3),
                  sk,
                  "Count the pointy ends of a star.",
                  "عُدّ النهايات المدببة للنجمة.",
                  "A star has 5 points.",
                  "النجمة لها 5 رؤوس."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why is a wheel a circle?",
                  "لماذا العجلة دائرة؟",
                  *_opts4("A circle rolls smoothly with no corners",
                          "A circle is the biggest shape",
                          "A circle has 4 sides",
                          "A circle is easy to draw", 0),
                  "art_reasoning",
                  "What happens when a square tries to roll?",
                  "ماذا يحدث عندما يحاول المربع أن يتدحرج؟",
                  "A wheel is a circle because a circle rolls smoothly with no corners.",
                  "العجلة دائرة لأن الدائرة تتدحرج بسلاسة دون زوايا."),
        concept_q("Why is a triangle a strong shape for building?",
                  "لماذا المثلث شكل قوي للبناء؟",
                  *_opts4("Its 3 sides hold their shape and do not bend",
                          "It has the most sides",
                          "It is round",
                          "It is the tallest shape", 1),
                  "art_reasoning",
                  "Push the corners of a triangle — it keeps its shape.",
                  "ادفع زوايا المثلث — سيحافظ على شكله.",
                  "A triangle is strong because its 3 sides hold their shape and do not bend.",
                  "المثلث قوي لأن أضلاعه الثلاثة تحافظ على شكلها ولا تنثني."),
        concept_q("Why do squares stack so well?",
                  "لماذا تتكدس المربعات جيداً؟",
                  *_opts4("Their straight sides fit together with no gaps",
                          "They are round",
                          "They have 3 sides",
                          "They are the biggest shape", 2),
                  "art_reasoning",
                  "Look at tiles on a floor — they fit edge to edge.",
                  "انظر إلى بلاط الأرضية — يلتصق حافة بحافة.",
                  "Squares stack well because their straight sides fit together with no gaps.",
                  "المربعات تتكدس جيداً لأن أضلاعها المستقيمة تلتصق دون فراغات."),
        concept_q("Why does a circle have no corners?",
                  "لماذا الدائرة ليس لها زوايا؟",
                  *_opts4("It is one smooth curved line all the way round",
                          "It has 4 hidden corners",
                          "It is made of straight lines",
                          "It is the smallest shape", 3),
                  "art_reasoning",
                  "Trace a circle with your finger — it never turns sharply.",
                  "تتبع دائرة بإصبعك — لن تنعطف بحدة أبداً.",
                  "A circle has no corners because it is one smooth curved line all the way round.",
                  "الدائرة ليس لها زوايا لأنها خط منحني واحد أملس طوال الطريق."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(1, 2), (2, 3), (4, 6)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many thirds of the shapes are circles?",
                                 "كم ثُلثاً من الأشكال دوائر؟",
                                 ["1", "2", "3", "4"], 1),
                       instruction_override=(
                           "Look at the pictures: 2 shapes, 1 is a triangle. "
                           "3 shapes, 2 are circles. "
                           "6 shapes, 4 are squares. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الصور: شكلان، 1 مثلث. "
                           "3 أشكال، 2 دائرتان. "
                           "6 أشكال، 4 مربعات. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 4, EVEN12, 6, REGIONS[r]["fall"],
                    "Catch the even numbers! A square has 4 sides, and 4 is even.",
                    "اجمع الأعداد الزوجية! المربع له 4 أضلاع، والعدد 4 زوجي.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("How many sides does a square have?",
                  "كم ضلعاً للمربع؟",
                  *_opts4("4", "3", "5", "6", 0),
                  sk,
                  "A square has 4 sides, all the same length.",
                  "المربع له 4 أضلاع، كلها بنفس الطول.",
                  "A square has 4 sides.",
                  "المربع له 4 أضلاع."),
        concept_q("What is an oval?",
                  "ما الشكل البيضاوي؟",
                  *_opts4("A circle stretched longer", "A square with round corners",
                          "A triangle with no corners", "A star with 4 points", 1),
                  sk,
                  "Think of an egg shape.",
                  "فكّر في شكل البيضة.",
                  "An oval is a circle stretched longer, like an egg.",
                  "الشكل البيضاوي دائرة ممتدة، مثل البيضة."),
        concept_q("How is a rectangle different from a square?",
                  "كيف يختلف المستطيل عن المربع؟",
                  *_opts4("A rectangle has 3 sides",
                          "A rectangle can have longer sides and shorter sides",
                          "A rectangle is round",
                          "A rectangle has 5 sides", 2),
                  sk,
                  "A square has 4 equal sides; a rectangle does not have to.",
                  "المربع له 4 أضلاع متساوية؛ أما المستطيل فليس بالضرورة.",
                  "A rectangle has 4 sides, but they do not all have to be the same length.",
                  "المستطيل له 4 أضلاع، لكنها ليست كلها بنفس الطول بالضرورة."),
        concept_q("Why is a wheel a circle?",
                  "لماذا العجلة دائرة؟",
                  *_opts4("A circle is the biggest shape",
                          "A circle rolls smoothly with no corners",
                          "A circle has 4 sides",
                          "A circle is easy to draw", 3),
                  "art_reasoning",
                  "What happens when a square tries to roll?",
                  "ماذا يحدث عندما يحاول المربع أن يتدحرج؟",
                  "A wheel is a circle because a circle rolls smoothly with no corners.",
                  "العجلة دائرة لأن الدائرة تتدحرج بسلاسة دون زوايا."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("How many sides does a pentagon have?",
                  "كم ضلعاً للشكل الخماسي؟",
                  *_opts4("5", "4", "6", "8", 0),
                  sk,
                  "Penta- means 5.",
                  "«بنتا» تعني 5.",
                  "A pentagon has 5 sides.",
                  "الشكل الخماسي له 5 أضلاع."),
        concept_q("How many sides does an octagon have?",
                  "كم ضلعاً للشكل الثماني؟",
                  *_opts4("8", "6", "5", "7", 1),
                  sk,
                  "Octa- means 8, like a stop sign.",
                  "«أوكتا» تعني 8، مثل علامة التوقف.",
                  "An octagon has 8 sides.",
                  "الشكل الثماني له 8 أضلاع."),
        concept_q("How many sides does a diamond have?",
                  "كم ضلعاً للمعيّن؟",
                  *_opts4("4", "3", "5", "6", 2),
                  sk,
                  "A diamond is a square tilted on its corner.",
                  "المعيّن مربع مائل على زاويته.",
                  "A diamond has 4 sides.",
                  "المعيّن له 4 أضلاع."),
        concept_q("Which shape has 3 sides?",
                  "أي شكل له 3 أضلاع؟",
                  *_opts4("Square", "Circle", "Triangle", "Star", 3),
                  sk,
                  "Count the straight edges.",
                  "عُدّ الأضلاع المستقيمة.",
                  "A triangle has 3 sides.",
                  "المثلث له 3 أضلاع."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 3
def region3():
    r = 3
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("What comes next in this pattern: red, blue, red, blue, ...?",
                  "ما الذي يأتي بعد ذلك في هذا النمط: أحمر، أزرق، أحمر، أزرق، ...؟",
                  *_opts4("Red", "Yellow", "Green", "Purple", 0),
                  sk,
                  "The pattern repeats red, blue, red, blue.",
                  "النمط يتكرر: أحمر، أزرق، أحمر، أزرق.",
                  "Red comes next: red, blue, red, blue, red.",
                  "الأحمر يأتي بعد ذلك: أحمر، أزرق، أحمر، أزرق، أحمر."),
        concept_q("What comes next: circle, square, circle, square, ...?",
                  "ما الذي يأتي بعد ذلك: دائرة، مربع، دائرة، مربع، ...؟",
                  *_opts4("Circle", "Triangle", "Star", "Heart", 1),
                  sk,
                  "The pattern repeats circle, square, circle, square.",
                  "النمط يتكرر: دائرة، مربع، دائرة، مربع.",
                  "Circle comes next: circle, square, circle, square, circle.",
                  "الدائرة تأتي بعد ذلك: دائرة، مربع، دائرة، مربع، دائرة."),
        concept_q("What comes next: red, red, blue, red, red, ...?",
                  "ما الذي يأتي بعد ذلك: أحمر، أحمر، أزرق، أحمر، أحمر، ...؟",
                  *_opts4("Blue", "Red", "Yellow", "Green", 2),
                  sk,
                  "The pattern is two reds, then one blue, again and again.",
                  "النمط هو أحمران ثم أزرق واحد، مراراً وتكراراً.",
                  "Blue comes next: red, red, blue, red, red, blue.",
                  "الأزرق يأتي بعد ذلك: أحمر، أحمر، أزرق، أحمر، أحمر، أزرق."),
        concept_q("What comes next: yellow, green, yellow, green, ...?",
                  "ما الذي يأتي بعد ذلك: أصفر، أخضر، أصفر، أخضر، ...؟",
                  *_opts4("Yellow", "Blue", "Red", "Purple", 3),
                  sk,
                  "The pattern repeats yellow, green, yellow, green.",
                  "النمط يتكرر: أصفر، أخضر، أصفر، أخضر.",
                  "Yellow comes next: yellow, green, yellow, green, yellow.",
                  "الأصفر يأتي بعد ذلك: أصفر، أخضر، أصفر، أخضر، أصفر."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (2, 4), (1, 3), (2, 3)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the bead patterns: 4 beads, 1 is red. "
                           "4 beads, 2 are blue. "
                           "3 beads, 1 is yellow. "
                           "3 beads, 2 are green. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى أنماط الخرز: 4 خرزات، 1 حمراء. "
                           "4 خرزات، 2 زرقاوان. "
                           "3 خرزات، 1 صفراء. "
                           "3 خرزات، 2 خضراوان. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What comes next: triangle, circle, star, triangle, circle, ...?",
                  "ما الذي يأتي بعد ذلك: مثلث، دائرة، نجمة، مثلث، دائرة، ...؟",
                  *_opts4("Star", "Triangle", "Circle", "Square", 0),
                  sk,
                  "The pattern repeats triangle, circle, star.",
                  "النمط يتكرر: مثلث، دائرة، نجمة.",
                  "Star comes next: triangle, circle, star, triangle, circle, star.",
                  "النجمة تأتي بعد ذلك: مثلث، دائرة، نجمة، مثلث، دائرة، نجمة."),
        concept_q("What comes next: clap, tap, clap, tap, ...?",
                  "ما الذي يأتي بعد ذلك: تصفيق، نقر، تصفيق، نقر، ...؟",
                  *_opts4("Clap", "Stomp", "Snap", "Hum", 1),
                  sk,
                  "The sound pattern repeats clap, tap, clap, tap.",
                  "نمط الصوت يتكرر: تصفيق، نقر، تصفيق، نقر.",
                  "Clap comes next: clap, tap, clap, tap, clap.",
                  "التصفيق يأتي بعد ذلك: تصفيق، نقر، تصفيق، نقر، تصفيق."),
        concept_q("Which set is a pattern?",
                  "أي مجموعة نمط؟",
                  *_opts4("Red, blue, red, blue", "Red, yellow, green, purple",
                          "Circle, star, heart, moon", "Blue, red, yellow, green", 2),
                  sk,
                  "A pattern repeats the same order again and again.",
                  "النمط يكرر نفس الترتيب مراراً وتكراراً.",
                  "Red, blue, red, blue is a pattern — it repeats.",
                  "أحمر، أزرق، أحمر، أزرق نمط — لأنه يتكرر."),
        concept_q("What comes next: small, big, small, big, ...?",
                  "ما الذي يأتي بعد ذلك: صغير، كبير، صغير، كبير، ...؟",
                  *_opts4("Small", "Tiny", "Huge", "Medium", 3),
                  sk,
                  "The pattern repeats small, big, small, big.",
                  "النمط يتكرر: صغير، كبير، صغير، كبير.",
                  "Small comes next: small, big, small, big, small.",
                  "الصغير يأتي بعد ذلك: صغير، كبير، صغير، كبير، صغير."),
    ], [sk])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! The pattern has 4 shapes, and 4 is even.",
                    "اجمع الأعداد الزوجية! النمط فيه 4 أشكال، والعدد 4 زوجي.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("What comes next in this pattern: red, blue, red, blue, ...?",
                  "ما الذي يأتي بعد ذلك في هذا النمط: أحمر، أزرق، أحمر، أزرق، ...؟",
                  *_opts4("Red", "Yellow", "Green", "Purple", 0),
                  sk,
                  "The pattern repeats red, blue, red, blue.",
                  "النمط يتكرر: أحمر، أزرق، أحمر، أزرق.",
                  "Red comes next: red, blue, red, blue, red.",
                  "الأحمر يأتي بعد ذلك: أحمر، أزرق، أحمر، أزرق، أحمر."),
        concept_q("What comes next: triangle, circle, star, triangle, circle, ...?",
                  "ما الذي يأتي بعد ذلك: مثلث، دائرة، نجمة، مثلث، دائرة، ...؟",
                  *_opts4("Triangle", "Star", "Circle", "Square", 1),
                  sk,
                  "The pattern repeats triangle, circle, star.",
                  "النمط يتكرر: مثلث، دائرة، نجمة.",
                  "Star comes next: triangle, circle, star, triangle, circle, star.",
                  "النجمة تأتي بعد ذلك: مثلث، دائرة، نجمة، مثلث، دائرة، نجمة."),
        concept_q("Which set is a pattern?",
                  "أي مجموعة نمط؟",
                  *_opts4("Red, yellow, green, purple",
                          "Red, blue, red, blue",
                          "Circle, star, heart, moon",
                          "Blue, red, yellow, green", 2),
                  sk,
                  "A pattern repeats the same order again and again.",
                  "النمط يكرر نفس الترتيب مراراً وتكراراً.",
                  "Red, blue, red, blue is a pattern — it repeats.",
                  "أحمر، أزرق، أحمر، أزرق نمط — لأنه يتكرر."),
        concept_q("What comes next: clap, tap, clap, tap, ...?",
                  "ما الذي يأتي بعد ذلك: تصفيق، نقر، تصفيق، نقر، ...؟",
                  *_opts4("Stomp", "Snap", "Clap", "Hum", 3),
                  sk,
                  "The sound pattern repeats clap, tap, clap, tap.",
                  "نمط الصوت يتكرر: تصفيق، نقر، تصفيق، نقر.",
                  "Clap comes next: clap, tap, clap, tap, clap.",
                  "التصفيق يأتي بعد ذلك: تصفيق، نقر، تصفيق، نقر، تصفيق."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do patterns help us guess what comes next?",
                  "لماذا تساعدنا الأنماط على تخمين ما يأتي بعد ذلك؟",
                  *_opts4("Because the same order repeats again and again",
                          "Because patterns are colorful",
                          "Because patterns are long",
                          "Because patterns are new every time", 0),
                  "art_reasoning",
                  "A pattern is a rule that keeps repeating.",
                  "النمط قاعدة تتكرر باستمرار.",
                  "Patterns help us guess because the same order repeats again and again.",
                  "الأنماط تساعدنا على التخمين لأن نفس الترتيب يتكرر مراراً وتكراراً."),
        concept_q("Why do artists use patterns in their work?",
                  "لماذا يستخدم الفنانون الأنماط في أعمالهم؟",
                  *_opts4("Patterns make art beautiful and balanced",
                          "Patterns make art dry faster",
                          "Patterns hide mistakes",
                          "Patterns use less paint", 1),
                  "art_reasoning",
                  "Look at tiles and cloth — patterns make them pretty.",
                  "انظر إلى البلاط والقماش — الأنماط تجعلها جميلة.",
                  "Artists use patterns because they make art beautiful and balanced.",
                  "الفنانون يستخدمون الأنماط لأنها تجعل الفن جميلاً ومتوازناً."),
        concept_q("Why is music full of patterns?",
                  "لماذا الموسيقى مليئة بالأنماط؟",
                  *_opts4("Repeating beats and notes make songs easy to follow",
                          "Patterns make songs quieter",
                          "Patterns make songs shorter",
                          "Patterns hide the notes", 2),
                  "art_reasoning",
                  "A song repeats its chorus again and again.",
                  "الأغنية تكرر لازمتها مراراً وتكراراً.",
                  "Music is full of patterns because repeating beats and notes make songs easy to follow.",
                  "الموسيقى مليئة بالأنماط لأن تكرار النبضات والنوتات يجعل الأغاني سهلة المتابعة."),
        concept_q("Why do we look for the part that repeats?",
                  "لماذا نبحث عن الجزء الذي يتكرر؟",
                  *_opts4("Finding the repeating part tells us the rule of the pattern",
                          "It makes the pattern longer",
                          "It makes the pattern colorful",
                          "It hides the pattern", 3),
                  "art_reasoning",
                  "Once you know what repeats, you know what comes next.",
                  "بمجرد أن تعرف ما يتكرر، تعرف ما يأتي بعد ذلك.",
                  "Finding the repeating part tells us the rule of the pattern.",
                  "إيجاد الجزء المتكرر يخبرنا بقاعدة النمط."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(1, 6), (5, 6), (3, 6)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the beads are red?",
                                 "كم سُدساً من الخرزات حمراء؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "Look at the 6 beads: 1 is gold, 3 are red, "
                           "and 5 are round. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الخرزات الست: 1 ذهبية، و3 حمراء، "
                           "و5 مستديرة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, MULT5_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 5! The pattern repeats every 5 shapes.",
                    "اجمع مضاعفات العدد 5! النمط يتكرر كل 5 أشكال.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What comes next: circle, square, circle, square, ...?",
                  "ما الذي يأتي بعد ذلك: دائرة، مربع، دائرة، مربع، ...؟",
                  *_opts4("Circle", "Triangle", "Star", "Heart", 0),
                  sk,
                  "The pattern repeats circle, square, circle, square.",
                  "النمط يتكرر: دائرة، مربع، دائرة، مربع.",
                  "Circle comes next: circle, square, circle, square, circle.",
                  "الدائرة تأتي بعد ذلك: دائرة، مربع، دائرة، مربع، دائرة."),
        concept_q("What comes next: red, red, blue, red, red, ...?",
                  "ما الذي يأتي بعد ذلك: أحمر، أحمر، أزرق، أحمر، أحمر، ...؟",
                  *_opts4("Red", "Blue", "Yellow", "Green", 1),
                  sk,
                  "The pattern is two reds, then one blue, again and again.",
                  "النمط هو أحمران ثم أزرق واحد، مراراً وتكراراً.",
                  "Blue comes next: red, red, blue, red, red, blue.",
                  "الأزرق يأتي بعد ذلك: أحمر، أحمر، أزرق، أحمر، أحمر، أزرق."),
        concept_q("What comes next: small, big, small, big, ...?",
                  "ما الذي يأتي بعد ذلك: صغير، كبير، صغير، كبير، ...؟",
                  *_opts4("Tiny", "Small", "Huge", "Medium", 2),
                  sk,
                  "The pattern repeats small, big, small, big.",
                  "النمط يتكرر: صغير، كبير، صغير، كبير.",
                  "Small comes next: small, big, small, big, small.",
                  "الصغير يأتي بعد ذلك: صغير، كبير، صغير، كبير، صغير."),
        concept_q("Why do patterns help us guess what comes next?",
                  "لماذا تساعدنا الأنماط على تخمين ما يأتي بعد ذلك؟",
                  *_opts4("Because patterns are colorful",
                          "Because the same order repeats again and again",
                          "Because patterns are long",
                          "Because patterns are new every time", 3),
                  "art_reasoning",
                  "A pattern is a rule that keeps repeating.",
                  "النمط قاعدة تتكرر باستمرار.",
                  "Patterns help us guess because the same order repeats again and again.",
                  "الأنماط تساعدنا على التخمين لأن نفس الترتيب يتكرر مراراً وتكراراً."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("What comes next: red, blue, red, blue, red, ...?",
                  "ما الذي يأتي بعد ذلك في هذا النمط: أحمر، أزرق، أحمر، أزرق، أحمر، ...؟",
                  *_opts4("Blue", "Yellow", "Green", "Purple", 0),
                  sk,
                  "The pattern repeats red, blue, red, blue.",
                  "النمط يتكرر: أحمر، أزرق، أحمر، أزرق.",
                  "Blue comes next: red, blue, red, blue, red, blue.",
                  "الأزرق يأتي بعد ذلك: أحمر، أزرق، أحمر، أزرق، أحمر، أزرق."),
        concept_q("What comes next: triangle, circle, star, triangle, circle, star, ...?",
                  "ما الذي يأتي بعد ذلك: مثلث، دائرة، نجمة، مثلث، دائرة، نجمة، ...؟",
                  *_opts4("Triangle", "Circle", "Star", "Square", 1),
                  sk,
                  "The pattern repeats triangle, circle, star.",
                  "النمط يتكرر: مثلث، دائرة، نجمة.",
                  "Triangle comes next: triangle, circle, star, triangle, circle, star, triangle.",
                  "المثلث يأتي بعد ذلك: مثلث، دائرة، نجمة، مثلث، دائرة، نجمة، مثلث."),
        concept_q("Which set is a pattern?",
                  "أي مجموعة نمط؟",
                  *_opts4("Red, blue, red, blue", "Red, yellow, green, purple",
                          "Circle, star, heart, moon", "Blue, red, yellow, green", 2),
                  sk,
                  "A pattern repeats the same order again and again.",
                  "النمط يكرر نفس الترتيب مراراً وتكراراً.",
                  "Red, blue, red, blue is a pattern — it repeats.",
                  "أحمر، أزرق، أحمر، أزرق نمط — لأنه يتكرر."),
        concept_q("What comes next: clap, clap, tap, clap, clap, ...?",
                  "ما الذي يأتي بعد ذلك: تصفيق، تصفيق، نقر، تصفيق، تصفيق، ...؟",
                  *_opts4("Clap", "Tap", "Stomp", "Snap", 3),
                  sk,
                  "The pattern is two claps, then one tap, again and again.",
                  "النمط هو تصفيقتان ثم نقرة واحدة، مراراً وتكراراً.",
                  "Tap comes next: clap, clap, tap, clap, clap, tap.",
                  "النقر يأتي بعد ذلك: تصفيق، تصفيق، نقر، تصفيق، تصفيق، نقر."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 4
def region4():
    r = 4
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("Which line is straight?",
                  "أي خط مستقيم؟",
                  *_opts4("A line that goes straight like a ruler",
                          "A line that bends like a rainbow",
                          "A line that goes up and down like a mountain",
                          "A line that waves like the sea", 0),
                  sk,
                  "A straight line never bends or curves.",
                  "الخط المستقيم لا ينحني أبداً.",
                  "A straight line goes straight like a ruler.",
                  "الخط المستقيم يمضي مستقيماً مثل المسطرة."),
        concept_q("Which line is curved?",
                  "أي خط منحني؟",
                  *_opts4("A line that bends like a rainbow",
                          "A line that goes straight like a ruler",
                          "A line that goes up and down like a mountain",
                          "A line that is a perfect square", 1),
                  sk,
                  "A curved line bends gently.",
                  "الخط المنحني ينثني بلطف.",
                  "A curved line bends like a rainbow.",
                  "الخط المنحني ينثني مثل قوس قزح."),
        concept_q("Which line is zigzag?",
                  "أي خط متعرج؟",
                  *_opts4("A line that goes up and down like a mountain",
                          "A line that goes straight like a ruler",
                          "A line that bends like a rainbow",
                          "A line that waves like the sea", 2),
                  sk,
                  "A zigzag line has sharp up-and-down points.",
                  "الخط المتعرج له نقاط حادة صعوداً وهبوطاً.",
                  "A zigzag line goes up and down like a mountain.",
                  "الخط المتعرج يصعد ويهبط مثل الجبل."),
        concept_q("What is the horizon line in a drawing?",
                  "ما خط الأفق في الرسم؟",
                  *_opts4("The line where the sky meets the land",
                          "The line around a circle",
                          "The darkest line in the picture",
                          "The line under a table", 3),
                  sk,
                  "Look far away — where does the sky touch the ground?",
                  "انظر بعيداً — أين تلمس السماء الأرض؟",
                  "The horizon line is where the sky meets the land.",
                  "خط الأفق هو المكان الذي تلتقي فيه السماء بالأرض."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (3, 4), (2, 3), (1, 2)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the drawings: 4 lines, 1 is straight. "
                           "4 lines, 3 are wavy. "
                           "3 lines, 2 are curved. "
                           "2 lines, 1 is zigzag. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الرسوم: 4 خطوط، 1 مستقيم. "
                           "4 خطوط، 3 متموجة. "
                           "3 خطوط، 2 منحنية. "
                           "خطان، 1 متعرج. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What is a sketch?",
                  "ما التخطيط؟",
                  *_opts4("A quick, simple drawing", "A finished painting",
                          "A drawing made of clay", "A photograph", 0),
                  sk,
                  "A sketch is a fast drawing that plans an idea.",
                  "التخطيط رسم سريع يخطط لفكرة.",
                  "A sketch is a quick, simple drawing.",
                  "التخطيط رسم سريع وبسيط."),
        concept_q("What does shading do in a drawing?",
                  "ماذا يفعل التظليل في الرسم؟",
                  *_opts4("It makes parts darker to show light and shadow",
                          "It erases the drawing",
                          "It makes the paper wet",
                          "It changes the size of the paper", 1),
                  sk,
                  "Shading adds dark areas where the light does not reach.",
                  "التظليل يضيف مناطق داكنة حيث لا يصل الضوء.",
                  "Shading makes parts darker to show light and shadow.",
                  "التظليل يجعل أجزاءً داكنة ليُظهر الضوء والظل."),
        concept_q("What is an outline?",
                  "ما المخطط الخارجي؟",
                  *_opts4("The line around the edge of a shape",
                          "The color inside a shape",
                          "The shadow under a shape",
                          "The name of a shape", 2),
                  sk,
                  "Draw around the outside of a shape — that is its outline.",
                  "ارسم حول خارج الشكل — هذا هو مخططه الخارجي.",
                  "An outline is the line around the edge of a shape.",
                  "المخطط الخارجي هو الخط حول حافة الشكل."),
        concept_q("Which tool do artists use to sketch?",
                  "أي أداة يستخدمها الفنانون للتخطيط؟",
                  *_opts4("A pencil", "A drum", "A spoon", "A ball", 3),
                  sk,
                  "A pencil makes thin lines that are easy to erase.",
                  "القلم الرصاص يصنع خطوطاً رفيعة سهلة المسح.",
                  "Artists sketch with a pencil.",
                  "الفنانون يخططون بقلم رصاص."),
    ], [sk])

    s04 = run_stage(r, 4, "multiple_of_5", 5, MULT5_10, 5, REGIONS[r]["fall"],
                    "Catch the multiples of 5! A hand has 5 fingers — a drawing of a hand has 5 fingers.",
                    "اجمع مضاعفات العدد 5! اليد لها 5 أصابع — ورسم اليد فيه 5 أصابع.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which line is curved?",
                  "أي خط منحني؟",
                  *_opts4("A line that bends like a rainbow",
                          "A line that goes straight like a ruler",
                          "A line that goes up and down like a mountain",
                          "A line that is a perfect square", 0),
                  sk,
                  "A curved line bends gently.",
                  "الخط المنحني ينثني بلطف.",
                  "A curved line bends like a rainbow.",
                  "الخط المنحني ينثني مثل قوس قزح."),
        concept_q("What is a sketch?",
                  "ما التخطيط؟",
                  *_opts4("A finished painting", "A quick, simple drawing",
                          "A drawing made of clay", "A photograph", 1),
                  sk,
                  "A sketch is a fast drawing that plans an idea.",
                  "التخطيط رسم سريع يخطط لفكرة.",
                  "A sketch is a quick, simple drawing.",
                  "التخطيط رسم سريع وبسيط."),
        concept_q("What is the horizon line in a drawing?",
                  "ما خط الأفق في الرسم؟",
                  *_opts4("The line around a circle",
                          "The line where the sky meets the land",
                          "The darkest line in the picture",
                          "The line under a table", 2),
                  sk,
                  "Look far away — where does the sky touch the ground?",
                  "انظر بعيداً — أين تلمس السماء الأرض؟",
                  "The horizon line is where the sky meets the land.",
                  "خط الأفق هو المكان الذي تلتقي فيه السماء بالأرض."),
        concept_q("What does shading do in a drawing?",
                  "ماذا يفعل التظليل في الرسم؟",
                  *_opts4("It erases the drawing",
                          "It makes the paper wet",
                          "It makes parts darker to show light and shadow",
                          "It changes the size of the paper", 3),
                  sk,
                  "Shading adds dark areas where the light does not reach.",
                  "التظليل يضيف مناطق داكنة حيث لا يصل الضوء.",
                  "Shading makes parts darker to show light and shadow.",
                  "التظليل يجعل أجزاءً داكنة ليُظهر الضوء والظل."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do artists sketch first before painting?",
                  "لماذا يخطط الفنانون أولاً قبل الرسم بالألوان؟",
                  *_opts4("A sketch plans the idea before the paint goes on",
                          "A sketch makes paint dry faster",
                          "A sketch hides the paper",
                          "A sketch uses more colors", 0),
                  "art_reasoning",
                  "A plan helps you fix mistakes early.",
                  "الخطة تساعدك على إصلاح الأخطاء مبكراً.",
                  "Artists sketch first because a sketch plans the idea before the paint goes on.",
                  "الفنانون يخططون أولاً لأن التخطيط يخطط للفكرة قبل وضع الألوان."),
        concept_q("Why does shading make a drawing look real?",
                  "لماذا يجعل التظليل الرسم يبدو حقيقياً؟",
                  *_opts4("Shadows show where the light falls and where it does not",
                          "Shading makes the paper thicker",
                          "Shading makes lines longer",
                          "Shading hides the shapes", 1),
                  "art_reasoning",
                  "Real things have light parts and dark parts.",
                  "الأشياء الحقيقية لها أجزاء مضيئة وأجزاء داكنة.",
                  "Shading makes a drawing look real because shadows show where the light falls.",
                  "التظليل يجعل الرسم يبدو حقيقياً لأن الظلال تُظهر أين يقع الضوء."),
        concept_q("Why do we draw a horizon line in a landscape?",
                  "لماذا نرسم خط أفق في المنظر الطبيعي؟",
                  *_opts4("It shows where the sky ends and the land begins",
                          "It makes the picture darker",
                          "It hides the sun",
                          "It makes the paper bigger", 2),
                  "art_reasoning",
                  "Without a horizon, the sky and the land mix together.",
                  "بدون أفق، تختلط السماء بالأرض.",
                  "We draw a horizon line because it shows where the sky ends and the land begins.",
                  "نرسم خط أفق لأنه يُظهر أين تنتهي السماء وتبدأ الأرض."),
        concept_q("Why do artists practise drawing lines?",
                  "لماذا يتدرب الفنانون على رسم الخطوط؟",
                  *_opts4("Good lines are the base of every drawing",
                          "Lines make paint dry faster",
                          "Lines hide mistakes",
                          "Lines use less paper", 3),
                  "art_reasoning",
                  "Every picture is made of lines.",
                  "كل صورة مصنوعة من الخطوط.",
                  "Artists practise lines because good lines are the base of every drawing.",
                  "الفنانون يتدربون على الخطوط لأن الخطوط الجيدة أساس كل رسم."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(1, 5), (2, 6), (3, 4)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many fifths of the pencils are red?",
                                 "كم خُمساً من أقلام الرصاص حمراء؟",
                                 ["2", "3", "4", "1"], 3),
                       instruction_override=(
                           "Look at the art tools: 5 pencils, 1 is red. "
                           "6 crayons, 2 are blue. "
                           "4 brushes, 3 are big. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى أدوات الفن: 5 أقلام رصاص، 1 أحمر. "
                           "6 أقلام تلوين، 2 زرقاوان. "
                           "4 فرش، 3 كبيرة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 3, MULT3_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 3! A triangle has 3 sides.",
                    "اجمع مضاعفات العدد 3! المثلث له 3 أضلاع.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which line is straight?",
                  "أي خط مستقيم؟",
                  *_opts4("A line that goes straight like a ruler",
                          "A line that bends like a rainbow",
                          "A line that goes up and down like a mountain",
                          "A line that waves like the sea", 0),
                  sk,
                  "A straight line never bends or curves.",
                  "الخط المستقيم لا ينحني أبداً.",
                  "A straight line goes straight like a ruler.",
                  "الخط المستقيم يمضي مستقيماً مثل المسطرة."),
        concept_q("What is an outline?",
                  "ما المخطط الخارجي؟",
                  *_opts4("The color inside a shape",
                          "The line around the edge of a shape",
                          "The shadow under a shape",
                          "The name of a shape", 1),
                  sk,
                  "Draw around the outside of a shape — that is its outline.",
                  "ارسم حول خارج الشكل — هذا هو مخططه الخارجي.",
                  "An outline is the line around the edge of a shape.",
                  "المخطط الخارجي هو الخط حول حافة الشكل."),
        concept_q("Which tool do artists use to sketch?",
                  "أي أداة يستخدمها الفنانون للتخطيط؟",
                  *_opts4("A drum", "A spoon", "A pencil", "A ball", 2),
                  sk,
                  "A pencil makes thin lines that are easy to erase.",
                  "القلم الرصاص يصنع خطوطاً رفيعة سهلة المسح.",
                  "Artists sketch with a pencil.",
                  "الفنانون يخططون بقلم رصاص."),
        concept_q("Why do artists sketch first before painting?",
                  "لماذا يخطط الفنانون أولاً قبل الرسم بالألوان؟",
                  *_opts4("A sketch makes paint dry faster",
                          "A sketch hides the paper",
                          "A sketch plans the idea before the paint goes on",
                          "A sketch uses more colors", 3),
                  "art_reasoning",
                  "A plan helps you fix mistakes early.",
                  "الخطة تساعدك على إصلاح الأخطاء مبكراً.",
                  "Artists sketch first because a sketch plans the idea before the paint goes on.",
                  "الفنانون يخططون أولاً لأن التخطيط يخطط للفكرة قبل وضع الألوان."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which line is zigzag?",
                  "أي خط متعرج؟",
                  *_opts4("A line that goes up and down like a mountain",
                          "A line that goes straight like a ruler",
                          "A line that bends like a rainbow",
                          "A line that waves like the sea", 0),
                  sk,
                  "A zigzag line has sharp up-and-down points.",
                  "الخط المتعرج له نقاط حادة صعوداً وهبوطاً.",
                  "A zigzag line goes up and down like a mountain.",
                  "الخط المتعرج يصعد ويهبط مثل الجبل."),
        concept_q("What does shading do in a drawing?",
                  "ماذا يفعل التظليل في الرسم؟",
                  *_opts4("It makes parts darker to show light and shadow",
                          "It erases the drawing",
                          "It makes the paper wet",
                          "It changes the size of the paper", 1),
                  sk,
                  "Shading adds dark areas where the light does not reach.",
                  "التظليل يضيف مناطق داكنة حيث لا يصل الضوء.",
                  "Shading makes parts darker to show light and shadow.",
                  "التظليل يجعل أجزاءً داكنة ليُظهر الضوء والظل."),
        concept_q("What is the horizon line in a drawing?",
                  "ما خط الأفق في الرسم؟",
                  *_opts4("The line where the sky meets the land",
                          "The line around a circle",
                          "The darkest line in the picture",
                          "The line under a table", 2),
                  sk,
                  "Look far away — where does the sky touch the ground?",
                  "انظر بعيداً — أين تلمس السماء الأرض؟",
                  "The horizon line is where the sky meets the land.",
                  "خط الأفق هو المكان الذي تلتقي فيه السماء بالأرض."),
        concept_q("What is a sketch?",
                  "ما التخطيط؟",
                  *_opts4("A quick, simple drawing", "A finished painting",
                          "A drawing made of clay", "A photograph", 3),
                  sk,
                  "A sketch is a fast drawing that plans an idea.",
                  "التخطيط رسم سريع يخطط لفكرة.",
                  "A sketch is a quick, simple drawing.",
                  "التخطيط رسم سريع وبسيط."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 5
def region5():
    r = 5
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("Which instrument has strings that you play with a bow?",
                  "أي آلة لها أوتار تعزف عليها بقوس؟",
                  *_opts4("Violin", "Drum", "Flute", "Piano", 0),
                  sk,
                  "A bow is a stick with hair that rubs the strings.",
                  "القوس عصا ذات شعر تفرك الأوتار.",
                  "A violin has strings that you play with a bow.",
                  "الكمان له أوتار تعزف عليها بقوس."),
        concept_q("Which instrument do you hit to make a sound?",
                  "أي آلة تضربها لتصدر صوتاً؟",
                  *_opts4("Drum", "Violin", "Flute", "Guitar", 1),
                  sk,
                  "You hit its skin with your hands or sticks.",
                  "تضرب جلدها بيديك أو بالعصي.",
                  "A drum is hit to make a sound.",
                  "الطبلة تُضرب لتصدر صوتاً."),
        concept_q("Which instrument do you blow into to make a sound?",
                  "أي آلة تنفخ فيها لتصدر صوتاً؟",
                  *_opts4("Flute", "Drum", "Piano", "Guitar", 2),
                  sk,
                  "You blow air across a hole to make its sound.",
                  "تنفخ الهواء عبر فتحة لتصدر صوتها.",
                  "A flute is blown into to make a sound.",
                  "الناي يُنفخ فيه لتصدر صوته."),
        concept_q("Which instrument has black and white keys?",
                  "أي آلة لها مفاتيح سوداء وبيضاء؟",
                  *_opts4("Piano", "Drum", "Violin", "Trumpet", 3),
                  sk,
                  "You press its keys to play notes.",
                  "تضغط على مفاتيحها لتعزف النوتات.",
                  "A piano has black and white keys.",
                  "البيانو له مفاتيح سوداء وبيضاء."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (2, 4), (1, 3), (2, 6)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the instruments: 4 instruments, 1 is a drum. "
                           "4 instruments, 2 are string instruments. "
                           "3 notes, 1 is high. "
                           "6 notes, 2 are loud. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الآلات: 4 آلات، 1 طبلة. "
                           "4 آلات، 2 وتريتان. "
                           "3 نوتات، 1 عالية. "
                           "6 نوتات، 2 قويتان. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Which family does the guitar belong to?",
                  "إلى أي عائلة ينتمي الجيتار؟",
                  *_opts4("Strings", "Brass", "Percussion", "Woodwind", 0),
                  sk,
                  "A guitar makes sound with strings you pluck.",
                  "الجيتار يصدر صوتاً بأوتار تنقرها.",
                  "A guitar belongs to the string family.",
                  "الجيتار ينتمي إلى عائلة الأوتار."),
        concept_q("Which family does the trumpet belong to?",
                  "إلى أي عائلة ينتمي البوق؟",
                  *_opts4("Brass", "Strings", "Percussion", "Woodwind", 1),
                  sk,
                  "A trumpet is made of shiny metal and you blow into it.",
                  "البوق مصنوع من معدن لامع وتنفخ فيه.",
                  "A trumpet belongs to the brass family.",
                  "البوق ينتمي إلى عائلة النحاس."),
        concept_q("Which family does the tambourine belong to?",
                  "إلى أي عائلة ينتمي الدف؟",
                  *_opts4("Percussion", "Strings", "Brass", "Woodwind", 2),
                  sk,
                  "You shake it and hit it to make a sound.",
                  "تهزه وتضربه لتصدر صوتاً.",
                  "A tambourine belongs to the percussion family.",
                  "الدف ينتمي إلى عائلة الإيقاع."),
        concept_q("Which instrument do you blow into?",
                  "أي آلة تنفخ فيها؟",
                  *_opts4("Flute", "Drum", "Piano", "Guitar", 3),
                  sk,
                  "You blow air across a hole to make its sound.",
                  "تنفخ الهواء عبر فتحة لتصدر صوتها.",
                  "A flute is blown into to make a sound.",
                  "الناي يُنفخ فيه لتصدر صوته."),
    ], [sk])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! The song has 4 beats in each bar, and 4 is even.",
                    "اجمع الأعداد الزوجية! الأغنية فيها 4 نبضات في كل مازورة، والعدد 4 زوجي.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which instrument has strings that you play with a bow?",
                  "أي آلة لها أوتار تعزف عليها بقوس؟",
                  *_opts4("Violin", "Drum", "Flute", "Piano", 0),
                  sk,
                  "A bow is a stick with hair that rubs the strings.",
                  "القوس عصا ذات شعر تفرك الأوتار.",
                  "A violin has strings that you play with a bow.",
                  "الكمان له أوتار تعزف عليها بقوس."),
        concept_q("Which family does the trumpet belong to?",
                  "إلى أي عائلة ينتمي البوق؟",
                  *_opts4("Strings", "Brass", "Percussion", "Woodwind", 1),
                  sk,
                  "A trumpet is made of shiny metal and you blow into it.",
                  "البوق مصنوع من معدن لامع وتنفخ فيه.",
                  "A trumpet belongs to the brass family.",
                  "البوق ينتمي إلى عائلة النحاس."),
        concept_q("Which instrument has black and white keys?",
                  "أي آلة لها مفاتيح سوداء وبيضاء؟",
                  *_opts4("Drum", "Violin", "Piano", "Trumpet", 2),
                  sk,
                  "You press its keys to play notes.",
                  "تضغط على مفاتيحها لتعزف النوتات.",
                  "A piano has black and white keys.",
                  "البيانو له مفاتيح سوداء وبيضاء."),
        concept_q("Which family does the guitar belong to?",
                  "إلى أي عائلة ينتمي الجيتار؟",
                  *_opts4("Brass", "Percussion", "Strings", "Woodwind", 3),
                  sk,
                  "A guitar makes sound with strings you pluck.",
                  "الجيتار يصدر صوتاً بأوتار تنقرها.",
                  "A guitar belongs to the string family.",
                  "الجيتار ينتمي إلى عائلة الأوتار."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why does a violin need a bow?",
                  "لماذا يحتاج الكمان إلى قوس؟",
                  *_opts4("The bow rubs the strings to make them sing",
                          "The bow keeps the violin clean",
                          "The bow holds the violin up",
                          "The bow makes the violin louder by hitting it", 0),
                  "art_reasoning",
                  "Rubbing the strings makes them vibrate.",
                  "فرك الأوتار يجعلها تهتز.",
                  "A violin needs a bow because the bow rubs the strings to make them sing.",
                  "الكمان يحتاج قوساً لأن القوس يفرك الأوتار فيجعلها تغني."),
        concept_q("Why is a drum a percussion instrument?",
                  "لماذا الطبلة آلة إيقاعية؟",
                  *_opts4("Because you hit it to make a sound",
                          "Because it has strings",
                          "Because you blow into it",
                          "Because it has keys", 1),
                  "art_reasoning",
                  "Percussion means hitting or shaking.",
                  "الإيقاع يعني الضرب أو الهز.",
                  "A drum is a percussion instrument because you hit it to make a sound.",
                  "الطبلة آلة إيقاعية لأنك تضربها لتصدر صوتاً."),
        concept_q("Why do we group instruments into families?",
                  "لماذا نجمع الآلات في عائلات؟",
                  *_opts4("Instruments in one family make sound the same way",
                          "Instruments in one family are the same color",
                          "Instruments in one family are the same size",
                          "Instruments in one family are all new", 2),
                  "art_reasoning",
                  "Strings all use strings, brass all use blown metal.",
                  "كل الأوتار تستخدم أوتاراً، وكل النحاس يستخدم معدناً منفوخاً.",
                  "We group instruments into families because instruments in one family make sound the same way.",
                  "نجمع الآلات في عائلات لأن آلات العائلة الواحدة تصدر الصوت بنفس الطريقة."),
        concept_q("Why does a big drum sound lower than a small drum?",
                  "لماذا صوت الطبلة الكبيرة أخفض من صوت الطبلة الصغيرة؟",
                  *_opts4("Bigger things vibrate more slowly and make lower sounds",
                          "Bigger drums are older",
                          "Bigger drums are painted darker",
                          "Bigger drums have more keys", 3),
                  "art_reasoning",
                  "Think of a big bell and a small bell.",
                  "فكّر في جرس كبير وجرس صغير.",
                  "A big drum sounds lower because bigger things vibrate more slowly and make lower sounds.",
                  "صوت الطبلة الكبيرة أخفض لأن الأشياء الأكبر تهتز ببطء أكثر فتصدر أصواتاً أخفض."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(3, 6), (2, 6), (1, 6)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the instruments are string instruments?",
                                 "كم سُدساً من الآلات آلات وترية؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "Look at the 6 instruments: 3 are string "
                           "instruments (violin, guitar, cello), 2 are brass "
                           "(trumpet, trombone), and 1 is a drum. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الآلات الست: 3 آلات وترية "
                           "(كمان وجيتار وتشيلو)، و2 نحاسيتان "
                           "(بوق وترومبون)، و1 طبلة. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, MULT5_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 5! A music staff has 5 lines.",
                    "اجمع مضاعفات العدد 5! المدرج الموسيقي فيه 5 خطوط.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which instrument do you hit to make a sound?",
                  "أي آلة تضربها لتصدر صوتاً؟",
                  *_opts4("Drum", "Violin", "Flute", "Guitar", 0),
                  sk,
                  "You hit its skin with your hands or sticks.",
                  "تضرب جلدها بيديك أو بالعصي.",
                  "A drum is hit to make a sound.",
                  "الطبلة تُضرب لتصدر صوتاً."),
        concept_q("Which family does the tambourine belong to?",
                  "إلى أي عائلة ينتمي الدف؟",
                  *_opts4("Strings", "Percussion", "Brass", "Woodwind", 1),
                  sk,
                  "You shake it and hit it to make a sound.",
                  "تهزه وتضربه لتصدر صوتاً.",
                  "A tambourine belongs to the percussion family.",
                  "الدف ينتمي إلى عائلة الإيقاع."),
        concept_q("Which instrument has black and white keys?",
                  "أي آلة لها مفاتيح سوداء وبيضاء؟",
                  *_opts4("Piano", "Drum", "Violin", "Trumpet", 2),
                  sk,
                  "You press its keys to play notes.",
                  "تضغط على مفاتيحها لتعزف النوتات.",
                  "A piano has black and white keys.",
                  "البيانو له مفاتيح سوداء وبيضاء."),
        concept_q("Why is a drum a percussion instrument?",
                  "لماذا الطبلة آلة إيقاعية؟",
                  *_opts4("Because it has strings",
                          "Because you hit it to make a sound",
                          "Because you blow into it",
                          "Because it has keys", 3),
                  "art_reasoning",
                  "Percussion means hitting or shaking.",
                  "الإيقاع يعني الضرب أو الهز.",
                  "A drum is a percussion instrument because you hit it to make a sound.",
                  "الطبلة آلة إيقاعية لأنك تضربها لتصدر صوتاً."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Which family does the cello belong to?",
                  "إلى أي عائلة ينتمي التشيلو؟",
                  *_opts4("Strings", "Brass", "Percussion", "Woodwind", 0),
                  sk,
                  "A cello is a big violin you play sitting down.",
                  "التشيلو كمان كبير تعزف عليه وأنت جالس.",
                  "A cello belongs to the string family.",
                  "التشيلو ينتمي إلى عائلة الأوتار."),
        concept_q("Which family does the clarinet belong to?",
                  "إلى أي عائلة ينتمي الكلارينيت؟",
                  *_opts4("Woodwind", "Strings", "Brass", "Percussion", 1),
                  sk,
                  "A clarinet is made of wood and you blow into it.",
                  "الكلارينيت مصنوع من الخشب وتنفخ فيه.",
                  "A clarinet belongs to the woodwind family.",
                  "الكلارينيت ينتمي إلى عائلة آلات النفخ الخشبية."),
        concept_q("Which family does the xylophone belong to?",
                  "إلى أي عائلة ينتمي الإكسيليفون؟",
                  *_opts4("Percussion", "Strings", "Brass", "Woodwind", 2),
                  sk,
                  "You hit its colorful bars with small sticks.",
                  "تضرب قضبانه الملونة بعصي صغيرة.",
                  "A xylophone belongs to the percussion family.",
                  "الإكسيليفون ينتمي إلى عائلة الإيقاع."),
        concept_q("Which family does the harp belong to?",
                  "إلى أي عائلة ينتمي الهارب؟",
                  *_opts4("Strings", "Brass", "Percussion", "Woodwind", 3),
                  sk,
                  "A harp has many strings you pluck with your fingers.",
                  "الهارب له أوتار كثيرة تنقرها بأصابعك.",
                  "A harp belongs to the string family.",
                  "الهارب ينتمي إلى عائلة الأوتار."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 6
def region6():
    r = 6
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("How many beats are in one bar of most songs?",
                  "كم نبضة في المازورة الواحدة في معظم الأغاني؟",
                  *_opts4("4", "2", "3", "6", 0),
                  sk,
                  "Most songs count 1, 2, 3, 4 again and again.",
                  "معظم الأغاني تعد 1، 2، 3، 4 مراراً وتكراراً.",
                  "Most songs have 4 beats in one bar.",
                  "معظم الأغاني فيها 4 نبضات في المازورة الواحدة."),
        concept_q("What do we call the steady pulse you clap along to?",
                  "ماذا نسمي النبض الثابت الذي تصفق معه؟",
                  *_opts4("The beat", "The melody", "The picture", "The color", 1),
                  sk,
                  "It is the tick-tock that keeps the music together.",
                  "إنه التكتكة التي تجمع الموسيقى معاً.",
                  "The steady pulse is called the beat.",
                  "النبض الثابت يسمى النبض أو الإيقاع."),
        concept_q("Which is louder: a whisper or a drum?",
                  "أيهما أعلى صوتاً: الهمس أم الطبلة؟",
                  *_opts4("A drum", "A whisper", "They are the same", "Neither makes a sound", 2),
                  sk,
                  "A drum can be heard from far away.",
                  "الطبلة تُسمع من بعيد.",
                  "A drum is louder than a whisper.",
                  "الطبلة أعلى صوتاً من الهمس."),
        concept_q("What does fast tempo mean in music?",
                  "ماذا تعني السرعة العالية في الموسيقى؟",
                  *_opts4("The music goes quickly", "The music goes slowly",
                          "The music is quiet", "The music stops", 3),
                  sk,
                  "Tempo is how fast or slow the music goes.",
                  "السرعة هي مدى سرعة الموسيقى أو بطئها.",
                  "Fast tempo means the music goes quickly.",
                  "السرعة العالية تعني أن الموسيقى تسير بسرعة."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (3, 4), (1, 3), (1, 2)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Listen to the beats: in a bar of 4 beats, 1 is loud. "
                           "In a bar of 4 beats, 3 are soft. "
                           "In a waltz bar of 3 beats, 1 is loud. "
                           "In 2 beats, 1 is a clap. "
                           "Match each fraction to the pie that shows it.",
                           "استمع إلى النبضات: في مازورة من 4 نبضات، 1 قوية. "
                           "وفي مازورة من 4 نبضات، 3 هادئة. "
                           "وفي مازورة فالس من 3 نبضات، 1 قوية. "
                           "وفي نبضتين، 1 تصفيق. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("How many beats are in one bar of a waltz?",
                  "كم نبضة في مازورة الفالس الواحدة؟",
                  *_opts4("3", "2", "4", "5", 0),
                  sk,
                  "A waltz counts 1, 2, 3, 1, 2, 3.",
                  "الفالس يعد 1، 2، 3، 1، 2، 3.",
                  "A waltz has 3 beats in one bar.",
                  "الفالس فيه 3 نبضات في المازورة الواحدة."),
        concept_q("How many beats are in one bar of a march?",
                  "كم نبضة في مازورة المسيرة الواحدة؟",
                  *_opts4("4", "2", "3", "5", 1),
                  sk,
                  "A march counts 1, 2, 3, 4 like soldiers walking.",
                  "المسيرة تعد 1، 2، 3، 4 مثل الجنود وهم يمشون.",
                  "A march has 4 beats in one bar.",
                  "المسيرة فيها 4 نبضات في المازورة الواحدة."),
        concept_q("What is a rest in music?",
                  "ما السكتة في الموسيقى؟",
                  *_opts4("A quiet moment with no sound", "A very loud note",
                          "A fast note", "A broken instrument", 2),
                  sk,
                  "A rest is a silence in the music.",
                  "السكتة صمت في الموسيقى.",
                  "A rest is a quiet moment with no sound.",
                  "السكتة لحظة هادئة بلا صوت."),
        concept_q("What comes next: clap, clap, tap, clap, clap, ...?",
                  "ما الذي يأتي بعد ذلك: تصفيق، تصفيق، نقر، تصفيق، تصفيق، ...؟",
                  *_opts4("Tap", "Clap", "Stomp", "Snap", 3),
                  sk,
                  "The rhythm is two claps, then one tap, again and again.",
                  "الإيقاع هو تصفيقتان ثم نقرة واحدة، مراراً وتكراراً.",
                  "Tap comes next: clap, clap, tap, clap, clap, tap.",
                  "النقر يأتي بعد ذلك: تصفيق، تصفيق، نقر، تصفيق، تصفيق، نقر."),
    ], [sk])

    s04 = run_stage(r, 4, "multiple_of_3", 3, MULT3_10, 5, REGIONS[r]["fall"],
                    "Catch the multiples of 3! A waltz has 3 beats in a bar.",
                    "اجمع مضاعفات العدد 3! الفالس فيه 3 نبضات في المازورة.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("How many beats are in one bar of most songs?",
                  "كم نبضة في المازورة الواحدة في معظم الأغاني؟",
                  *_opts4("4", "2", "3", "6", 0),
                  sk,
                  "Most songs count 1, 2, 3, 4 again and again.",
                  "معظم الأغاني تعد 1، 2، 3، 4 مراراً وتكراراً.",
                  "Most songs have 4 beats in one bar.",
                  "معظم الأغاني فيها 4 نبضات في المازورة الواحدة."),
        concept_q("How many beats are in one bar of a waltz?",
                  "كم نبضة في مازورة الفالس الواحدة؟",
                  *_opts4("2", "3", "4", "5", 1),
                  sk,
                  "A waltz counts 1, 2, 3, 1, 2, 3.",
                  "الفالس يعد 1، 2، 3، 1، 2، 3.",
                  "A waltz has 3 beats in one bar.",
                  "الفالس فيه 3 نبضات في المازورة الواحدة."),
        concept_q("What is a rest in music?",
                  "ما السكتة في الموسيقى؟",
                  *_opts4("A very loud note", "A quiet moment with no sound",
                          "A fast note", "A broken instrument", 2),
                  sk,
                  "A rest is a silence in the music.",
                  "السكتة صمت في الموسيقى.",
                  "A rest is a quiet moment with no sound.",
                  "السكتة لحظة هادئة بلا صوت."),
        concept_q("What does fast tempo mean in music?",
                  "ماذا تعني السرعة العالية في الموسيقى؟",
                  *_opts4("The music goes slowly", "The music is quiet",
                          "The music goes quickly", "The music stops", 3),
                  sk,
                  "Tempo is how fast or slow the music goes.",
                  "السرعة هي مدى سرعة الموسيقى أو بطئها.",
                  "Fast tempo means the music goes quickly.",
                  "السرعة العالية تعني أن الموسيقى تسير بسرعة."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why do musicians count beats?",
                  "لماذا يعد الموسيقيون النبضات؟",
                  *_opts4("Counting keeps everyone playing together in time",
                          "Counting makes the music louder",
                          "Counting makes the music quieter",
                          "Counting makes songs shorter", 0),
                  "art_reasoning",
                  "Without counting, players would drift apart.",
                  "بدون العد، سيتفرق العازفون.",
                  "Musicians count beats because counting keeps everyone playing together in time.",
                  "الموسيقيون يعدون النبضات لأن العد يجعل الجميع يعزفون معاً في الوقت الصحيح."),
        concept_q("Why does rhythm help us dance?",
                  "لماذا يساعدنا الإيقاع على الرقص؟",
                  *_opts4("The steady beat tells our feet when to move",
                          "Rhythm makes the floor softer",
                          "Rhythm makes the music quieter",
                          "Rhythm hides the melody", 1),
                  "art_reasoning",
                  "Dancers step on the beat.",
                  "الراقصون يخطون على النبض.",
                  "Rhythm helps us dance because the steady beat tells our feet when to move.",
                  "الإيقاع يساعدنا على الرقص لأن النبض الثابت يخبر أقدامنا متى تتحرك."),
        concept_q("Why do songs need rests?",
                  "لماذا تحتاج الأغاني إلى سكتات؟",
                  *_opts4("Quiet moments make the music more interesting",
                          "Rests make the music louder",
                          "Rests make songs longer",
                          "Rests hide mistakes", 2),
                  "art_reasoning",
                  "Silence makes the next sound stand out.",
                  "الصمت يجعل الصوت التالي بارزاً.",
                  "Songs need rests because quiet moments make the music more interesting.",
                  "الأغاني تحتاج سكتات لأن اللحظات الهادئة تجعل الموسيقى أكثر إثارة."),
        concept_q("Why do fast songs feel exciting?",
                  "لماذا تبدو الأغاني السريعة مثيرة؟",
                  *_opts4("Fast beats make our hearts and feet want to move quickly",
                          "Fast songs are quieter",
                          "Fast songs have no melody",
                          "Fast songs are always short", 3),
                  "art_reasoning",
                  "A quick beat feels like running and playing.",
                  "النبض السريع يشبه الجري واللعب.",
                  "Fast songs feel exciting because fast beats make our hearts and feet want to move quickly.",
                  "الأغاني السريعة تبدو مثيرة لأن النبضات السريعة تجعل قلوبنا وأقدامنا تريد التحرك بسرعة."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(4, 6), (2, 6), (1, 5)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the beats are claps?",
                                 "كم سُدساً من النبضات تصفيق؟",
                                 ["2", "3", "4", "1"], 2),
                       instruction_override=(
                           "Listen to the 6 beats: 4 are claps and 2 are taps. "
                           "And in 5 sounds, 1 is a bell. "
                           "Match the fractions, then answer the question.",
                           "استمع إلى النبضات الست: 4 تصفيق و2 نقر. "
                           "وفي 5 أصوات، 1 جرس. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 4, EVEN12, 6, REGIONS[r]["fall"],
                    "Catch the even numbers! A march has 4 beats in a bar, and 4 is even.",
                    "اجمع الأعداد الزوجية! المسيرة فيها 4 نبضات في المازورة، والعدد 4 زوجي.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("How many beats are in one bar of a march?",
                  "كم نبضة في مازورة المسيرة الواحدة؟",
                  *_opts4("4", "2", "3", "5", 0),
                  sk,
                  "A march counts 1, 2, 3, 4 like soldiers walking.",
                  "المسيرة تعد 1، 2، 3، 4 مثل الجنود وهم يمشون.",
                  "A march has 4 beats in one bar.",
                  "المسيرة فيها 4 نبضات في المازورة الواحدة."),
        concept_q("What do we call the steady pulse you clap along to?",
                  "ماذا نسمي النبض الثابت الذي تصفق معه؟",
                  *_opts4("The melody", "The beat", "The picture", "The color", 1),
                  sk,
                  "It is the tick-tock that keeps the music together.",
                  "إنه التكتكة التي تجمع الموسيقى معاً.",
                  "The steady pulse is called the beat.",
                  "النبض الثابت يسمى النبض أو الإيقاع."),
        concept_q("Which is louder: a whisper or a drum?",
                  "أيهما أعلى صوتاً: الهمس أم الطبلة؟",
                  *_opts4("A whisper", "A drum", "They are the same", "Neither makes a sound", 2),
                  sk,
                  "A drum can be heard from far away.",
                  "الطبلة تُسمع من بعيد.",
                  "A drum is louder than a whisper.",
                  "الطبلة أعلى صوتاً من الهمس."),
        concept_q("Why do musicians count beats?",
                  "لماذا يعد الموسيقيون النبضات؟",
                  *_opts4("Counting makes the music louder",
                          "Counting keeps everyone playing together in time",
                          "Counting makes the music quieter",
                          "Counting makes songs shorter", 3),
                  "art_reasoning",
                  "Without counting, players would drift apart.",
                  "بدون العد، سيتفرق العازفون.",
                  "Musicians count beats because counting keeps everyone playing together in time.",
                  "الموسيقيون يعدون النبضات لأن العد يجعل الجميع يعزفون معاً في الوقت الصحيح."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("How many beats are in one bar of a waltz?",
                  "كم نبضة في مازورة الفالس الواحدة؟",
                  *_opts4("3", "2", "4", "5", 0),
                  sk,
                  "A waltz counts 1, 2, 3, 1, 2, 3.",
                  "الفالس يعد 1، 2، 3، 1، 2، 3.",
                  "A waltz has 3 beats in one bar.",
                  "الفالس فيه 3 نبضات في المازورة الواحدة."),
        concept_q("How many beats are in one bar of most songs?",
                  "كم نبضة في المازورة الواحدة في معظم الأغاني؟",
                  *_opts4("2", "4", "3", "6", 1),
                  sk,
                  "Most songs count 1, 2, 3, 4 again and again.",
                  "معظم الأغاني تعد 1، 2، 3، 4 مراراً وتكراراً.",
                  "Most songs have 4 beats in one bar.",
                  "معظم الأغاني فيها 4 نبضات في المازورة الواحدة."),
        concept_q("What is a rest in music?",
                  "ما السكتة في الموسيقى؟",
                  *_opts4("A very loud note", "A fast note",
                          "A quiet moment with no sound", "A broken instrument", 2),
                  sk,
                  "A rest is a silence in the music.",
                  "السكتة صمت في الموسيقى.",
                  "A rest is a quiet moment with no sound.",
                  "السكتة لحظة هادئة بلا صوت."),
        concept_q("What comes next: clap, clap, tap, clap, clap, ...?",
                  "ما الذي يأتي بعد ذلك: تصفيق، تصفيق، نقر، تصفيق، تصفيق، ...؟",
                  *_opts4("Clap", "Stomp", "Tap", "Snap", 3),
                  sk,
                  "The rhythm is two claps, then one tap, again and again.",
                  "الإيقاع هو تصفيقتان ثم نقرة واحدة، مراراً وتكراراً.",
                  "Tap comes next: clap, clap, tap, clap, clap, tap.",
                  "النقر يأتي بعد ذلك: تصفيق، تصفيق، نقر، تصفيق، تصفيق، نقر."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 7
def region7():
    r = 7
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("Which 3D shape is round like a ball?",
                  "أي شكل ثلاثي الأبعاد مستدير مثل الكرة؟",
                  *_opts4("Sphere", "Cube", "Cylinder", "Cone", 0),
                  sk,
                  "A sphere is round in every direction.",
                  "الكرة مستديرة في كل الاتجاهات.",
                  "A sphere is round like a ball.",
                  "الكرة مستديرة مثل الكرة."),
        concept_q("How many faces does a cube have?",
                  "كم وجهاً للمكعب؟",
                  *_opts4("6", "4", "5", "8", 1),
                  sk,
                  "A cube is a box: top, bottom and 4 sides.",
                  "المكعب صندوق: أعلى وأسفل و4 جوانب.",
                  "A cube has 6 faces.",
                  "المكعب له 6 أوجه."),
        concept_q("Which 3D shape looks like a can?",
                  "أي شكل ثلاثي الأبعاد يشبه العلبة؟",
                  *_opts4("Cylinder", "Sphere", "Cube", "Pyramid", 2),
                  sk,
                  "A cylinder has two round ends and a curved side.",
                  "الأسطوانة لها نهايتان مستديرتان وجانب منحني.",
                  "A cylinder looks like a can.",
                  "الأسطوانة تشبه العلبة."),
        concept_q("Which 3D shape has a pointy top?",
                  "أي شكل ثلاثي الأبعاد له قمة مدببة؟",
                  *_opts4("Cone", "Cube", "Sphere", "Cylinder", 3),
                  sk,
                  "Think of an ice cream cone.",
                  "فكّر في مخروط الآيس كريم.",
                  "A cone has a pointy top.",
                  "المخروط له قمة مدببة."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (3, 4), (2, 3), (1, 2)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the statues: 4 statues, 1 is made of stone. "
                           "4 statues, 3 are made of clay. "
                           "3 shapes, 2 are cubes. "
                           "2 shapes, 1 is a sphere. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى التماثيل: 4 تماثيل، 1 مصنوع من الحجر. "
                           "4 تماثيل، 3 مصنوعة من الطين. "
                           "3 أشكال، 2 مكعبان. "
                           "شكلان، 1 كرة. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What material is soft and easy to shape with your hands?",
                  "ما المادة اللينة السهلة التشكيل بيديك؟",
                  *_opts4("Clay", "Stone", "Metal", "Glass", 0),
                  sk,
                  "Clay is soft like dough before it dries.",
                  "الطين لين مثل العجين قبل أن يجف.",
                  "Clay is soft and easy to shape with your hands.",
                  "الطين لين وسهل التشكيل بيديك."),
        concept_q("What is a statue?",
                  "ما التمثال؟",
                  *_opts4("A sculpture of a person or an animal",
                          "A painting on a wall",
                          "A song about a hero",
                          "A pattern on cloth", 1),
                  sk,
                  "A statue stands in 3D — you can walk around it.",
                  "التمثال يقف ثلاثي الأبعاد — يمكنك المشي حوله.",
                  "A statue is a sculpture of a person or an animal.",
                  "التمثال نحت لشخص أو حيوان."),
        concept_q("What material is marble?",
                  "ما مادة الرخام؟",
                  *_opts4("A hard, smooth stone", "A soft clay",
                          "A colorful paint", "A kind of wood", 2),
                  sk,
                  "Marble is a stone that sculptors carve and polish.",
                  "الرخام حجر ينحته النحاتون ويصقلونه.",
                  "Marble is a hard, smooth stone.",
                  "الرخام حجر صلب وأملس."),
        concept_q("How many faces does a square pyramid have?",
                  "كم وجهاً للهرم ذي القاعدة المربعة؟",
                  *_opts4("5", "4", "6", "3", 3),
                  sk,
                  "A square pyramid has 4 triangle sides and 1 square base.",
                  "الهرم ذو القاعدة المربعة له 4 جوانب مثلثة وقاعدة مربعة واحدة.",
                  "A square pyramid has 5 faces.",
                  "الهرم ذو القاعدة المربعة له 5 أوجه."),
    ], [sk])

    s04 = run_stage(r, 4, "even", 6, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! A cube has 6 faces, and 6 is even.",
                    "اجمع الأعداد الزوجية! المكعب له 6 أوجه، والعدد 6 زوجي.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Which 3D shape is round like a ball?",
                  "أي شكل ثلاثي الأبعاد مستدير مثل الكرة؟",
                  *_opts4("Sphere", "Cube", "Cylinder", "Cone", 0),
                  sk,
                  "A sphere is round in every direction.",
                  "الكرة مستديرة في كل الاتجاهات.",
                  "A sphere is round like a ball.",
                  "الكرة مستديرة مثل الكرة."),
        concept_q("What material is soft and easy to shape with your hands?",
                  "ما المادة اللينة السهلة التشكيل بيديك؟",
                  *_opts4("Stone", "Clay", "Metal", "Glass", 1),
                  sk,
                  "Clay is soft like dough before it dries.",
                  "الطين لين مثل العجين قبل أن يجف.",
                  "Clay is soft and easy to shape with your hands.",
                  "الطين لين وسهل التشكيل بيديك."),
        concept_q("How many faces does a cube have?",
                  "كم وجهاً للمكعب؟",
                  *_opts4("4", "5", "6", "8", 2),
                  sk,
                  "A cube is a box: top, bottom and 4 sides.",
                  "المكعب صندوق: أعلى وأسفل و4 جوانب.",
                  "A cube has 6 faces.",
                  "المكعب له 6 أوجه."),
        concept_q("Which 3D shape has a pointy top?",
                  "أي شكل ثلاثي الأبعاد له قمة مدببة؟",
                  *_opts4("Cube", "Sphere", "Cylinder", "Cone", 3),
                  sk,
                  "Think of an ice cream cone.",
                  "فكّر في مخروط الآيس كريم.",
                  "A cone has a pointy top.",
                  "المخروط له قمة مدببة."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why is clay a good material for young sculptors?",
                  "لماذا الطين مادة جيدة للنحاتين الصغار؟",
                  *_opts4("Clay is soft and easy to shape and fix",
                          "Clay is very heavy",
                          "Clay never dries",
                          "Clay is the most expensive material", 0),
                  "art_reasoning",
                  "You can squish clay and start again.",
                  "يمكنك عصر الطين والبدء من جديد.",
                  "Clay is good for young sculptors because it is soft and easy to shape and fix.",
                  "الطين جيد للنحاتين الصغار لأنه لين وسهل التشكيل والإصلاح."),
        concept_q("Why are sculptures 3D and not flat like paintings?",
                  "لماذا التماثيل ثلاثية الأبعاد وليست مسطحة مثل اللوحات؟",
                  *_opts4("You can walk around a sculpture and see every side",
                          "Sculptures are always bigger",
                          "Sculptures use more colors",
                          "Sculptures are always made of gold", 1),
                  "art_reasoning",
                  "A sculpture takes up real space.",
                  "النحت يشغل مساحة حقيقية.",
                  "Sculptures are 3D because you can walk around them and see every side.",
                  "التماثيل ثلاثية الأبعاد لأنك تستطيع المشي حولها ورؤية كل جانب."),
        concept_q("Why do stone statues last for thousands of years?",
                  "لماذا تدوم تماثيل الحجر آلاف السنين؟",
                  *_opts4("Stone is very hard and strong",
                          "Stone is painted every year",
                          "Stone is kept in water",
                          "Stone never gets old", 2),
                  "art_reasoning",
                  "Hard stone does not break or rot easily.",
                  "الحجر الصلب لا ينكسر ولا يتعفن بسهولة.",
                  "Stone statues last for thousands of years because stone is very hard and strong.",
                  "تماثيل الحجر تدوم آلاف السنين لأن الحجر صلب وقوي جداً."),
        concept_q("Why do sculptors make small models first?",
                  "لماذا يصنع النحاتون نماذج صغيرة أولاً؟",
                  *_opts4("A small model lets them plan before carving the big stone",
                          "Small models are easier to sell",
                          "Small models are always prettier",
                          "Small models never break", 3),
                  "art_reasoning",
                  "A plan helps you fix mistakes before the hard work.",
                  "الخطة تساعدك على إصلاح الأخطاء قبل العمل الصعب.",
                  "Sculptors make small models first because a small model lets them plan before carving the big stone.",
                  "النحاتون يصنعون نماذج صغيرة أولاً لأن النموذج الصغير يتيح لهم التخطيط قبل نحت الحجر الكبير."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(1, 6), (5, 6), (3, 6)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the blocks are cubes?",
                                 "كم سُدساً من المكعبات مكعبات؟",
                                 ["2", "3", "4", "5"], 3),
                       instruction_override=(
                           "Look at the 6 blocks: 1 is a pyramid, 5 are cubes, "
                           "and 3 of them are red. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى المكعبات الست: 1 هرم، و5 مكعبات، "
                           "و3 منها حمراء. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, MULT5_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 5! A square pyramid has 5 faces.",
                    "اجمع مضاعفات العدد 5! الهرم ذو القاعدة المربعة له 5 أوجه.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("Which 3D shape looks like a can?",
                  "أي شكل ثلاثي الأبعاد يشبه العلبة؟",
                  *_opts4("Cylinder", "Sphere", "Cube", "Pyramid", 0),
                  sk,
                  "A cylinder has two round ends and a curved side.",
                  "الأسطوانة لها نهايتان مستديرتان وجانب منحني.",
                  "A cylinder looks like a can.",
                  "الأسطوانة تشبه العلبة."),
        concept_q("What is a statue?",
                  "ما التمثال؟",
                  *_opts4("A painting on a wall",
                          "A sculpture of a person or an animal",
                          "A song about a hero",
                          "A pattern on cloth", 1),
                  sk,
                  "A statue stands in 3D — you can walk around it.",
                  "التمثال يقف ثلاثي الأبعاد — يمكنك المشي حوله.",
                  "A statue is a sculpture of a person or an animal.",
                  "التمثال نحت لشخص أو حيوان."),
        concept_q("What material is marble?",
                  "ما مادة الرخام؟",
                  *_opts4("A soft clay", "A hard, smooth stone",
                          "A colorful paint", "A kind of wood", 2),
                  sk,
                  "Marble is a stone that sculptors carve and polish.",
                  "الرخام حجر ينحته النحاتون ويصقلونه.",
                  "Marble is a hard, smooth stone.",
                  "الرخام حجر صلب وأملس."),
        concept_q("Why do stone statues last for thousands of years?",
                  "لماذا تدوم تماثيل الحجر آلاف السنين؟",
                  *_opts4("Stone is painted every year",
                          "Stone is kept in water",
                          "Stone is very hard and strong",
                          "Stone never gets old", 3),
                  "art_reasoning",
                  "Hard stone does not break or rot easily.",
                  "الحجر الصلب لا ينكسر ولا يتعفن بسهولة.",
                  "Stone statues last for thousands of years because stone is very hard and strong.",
                  "تماثيل الحجر تدوم آلاف السنين لأن الحجر صلب وقوي جداً."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("How many faces does a cube have?",
                  "كم وجهاً للمكعب؟",
                  *_opts4("6", "4", "5", "8", 0),
                  sk,
                  "A cube is a box: top, bottom and 4 sides.",
                  "المكعب صندوق: أعلى وأسفل و4 جوانب.",
                  "A cube has 6 faces.",
                  "المكعب له 6 أوجه."),
        concept_q("Which 3D shape is round like a ball?",
                  "أي شكل ثلاثي الأبعاد مستدير مثل الكرة؟",
                  *_opts4("Cube", "Sphere", "Cylinder", "Cone", 1),
                  sk,
                  "A sphere is round in every direction.",
                  "الكرة مستديرة في كل الاتجاهات.",
                  "A sphere is round like a ball.",
                  "الكرة مستديرة مثل الكرة."),
        concept_q("How many faces does a square pyramid have?",
                  "كم وجهاً للهرم ذي القاعدة المربعة؟",
                  *_opts4("4", "6", "5", "3", 2),
                  sk,
                  "A square pyramid has 4 triangle sides and 1 square base.",
                  "الهرم ذو القاعدة المربعة له 4 جوانب مثلثة وقاعدة مربعة واحدة.",
                  "A square pyramid has 5 faces.",
                  "الهرم ذو القاعدة المربعة له 5 أوجه."),
        concept_q("What material is soft and easy to shape with your hands?",
                  "ما المادة اللينة السهلة التشكيل بيديك؟",
                  *_opts4("Stone", "Metal", "Glass", "Clay", 3),
                  sk,
                  "Clay is soft like dough before it dries.",
                  "الطين لين مثل العجين قبل أن يجف.",
                  "Clay is soft and easy to shape with your hands.",
                  "الطين لين وسهل التشكيل بيديك."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 8
def region8():
    r = 8
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("What is symmetry?",
                  "ما التناظر؟",
                  *_opts4("Both sides of a picture look the same",
                          "A picture with many colors",
                          "A picture with no shapes",
                          "A picture that is very dark", 0),
                  sk,
                  "Fold a symmetric picture in half — the sides match.",
                  "اطوِ صورة متناظرة إلى نصفين — سيتطابق الجانبان.",
                  "Symmetry means both sides of a picture look the same.",
                  "التناظر يعني أن جانبي الصورة يبدوان متشابهين."),
        concept_q("What is balance in a design?",
                  "ما التوازن في التصميم؟",
                  *_opts4("No side feels heavier than the other",
                          "Using only one color",
                          "Making everything the same size",
                          "Drawing only straight lines", 1),
                  sk,
                  "A balanced picture feels steady, not tipped over.",
                  "الصورة المتوازنة تبدو ثابتة، لا مائلة.",
                  "Balance means no side feels heavier than the other.",
                  "التوازن يعني أن أي جانب لا يبدو أثقل من الآخر."),
        concept_q("What is the focal point of a picture?",
                  "ما نقطة التركيز في الصورة؟",
                  *_opts4("The first thing your eyes look at",
                          "The darkest corner",
                          "The edge of the paper",
                          "The smallest shape", 2),
                  sk,
                  "Your eyes land on the most important part first.",
                  "عيناك تقعان على أهم جزء أولاً.",
                  "The focal point is the first thing your eyes look at.",
                  "نقطة التركيز هي أول شيء تنظر إليه عيناك."),
        concept_q("What is contrast in a design?",
                  "ما التباين في التصميم؟",
                  *_opts4("Light and dark, or big and small, next to each other",
                          "Using only warm colors",
                          "Making everything the same",
                          "Drawing with one line", 3),
                  sk,
                  "Contrast makes things stand out from each other.",
                  "التباين يجعل الأشياء تبرز عن بعضها.",
                  "Contrast is light and dark, or big and small, next to each other.",
                  "التباين هو الفاتح والداكن، أو الكبير والصغير، جنباً إلى جنب."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (3, 4), (1, 3), (1, 2)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the posters: 4 posters, 1 is symmetric. "
                           "4 posters, 3 use warm colors. "
                           "3 designs, 1 has a circle in the middle. "
                           "2 designs, 1 is balanced. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الملصقات: 4 ملصقات، 1 متناظر. "
                           "4 ملصقات، 3 تستخدم ألواناً دافئة. "
                           "3 تصاميم، 1 فيه دائرة في المنتصف. "
                           "تصميمان، 1 متوازن. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("What does repetition do in a design?",
                  "ماذا يفعل التكرار في التصميم؟",
                  *_opts4("It makes the design feel together and tidy",
                          "It makes the design messy",
                          "It hides the design",
                          "It makes the design smaller", 0),
                  sk,
                  "Repeating a shape or color ties a design together.",
                  "تكرار شكل أو لون يربط التصميم معاً.",
                  "Repetition makes the design feel together and tidy.",
                  "التكرار يجعل التصميم متماسكاً ومرتباً."),
        concept_q("Which colors make a poster easy to read from far away?",
                  "أي ألوان تجعل الملصق سهل القراءة من بعيد؟",
                  *_opts4("Colors with strong contrast, like dark on light",
                          "Colors that are almost the same",
                          "Only pale colors",
                          "Only black colors", 1),
                  sk,
                  "Dark letters on a light poster stand out.",
                  "الحروف الداكنة على ملصق فاتح تبرز.",
                  "Colors with strong contrast, like dark on light, make a poster easy to read.",
                  "الألوان ذات التباين القوي، مثل الداكن على الفاتح، تجعل الملصق سهل القراءة."),
        concept_q("What is a border in a design?",
                  "ما الإطار في التصميم؟",
                  *_opts4("A frame around the edge of a picture",
                          "The darkest color in a picture",
                          "The middle of a picture",
                          "A broken line", 2),
                  sk,
                  "A border goes all around the outside edge.",
                  "الإطار يمتد حول الحافة الخارجية كلها.",
                  "A border is a frame around the edge of a picture.",
                  "الإطار هو إطار حول حافة الصورة."),
        concept_q("Which design is symmetric?",
                  "أي تصميم متناظر؟",
                  *_opts4("A butterfly with the same wings on both sides",
                          "A tree leaning to one side",
                          "A mountain on the left only",
                          "A sun in one corner only", 3),
                  sk,
                  "Fold the butterfly in half — the wings match.",
                  "اطوِ الفراشة إلى نصفين — سيتطابق الجناحان.",
                  "A butterfly with the same wings on both sides is symmetric.",
                  "الفراشة ذات الجناحين المتشابهين على الجانبين متناظرة."),
    ], [sk])

    s04 = run_stage(r, 4, "multiple_of_3", 3, MULT3_10, 5, REGIONS[r]["fall"],
                    "Catch the multiples of 3! The design uses 3 colors.",
                    "اجمع مضاعفات العدد 3! التصميم يستخدم 3 ألوان.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("What is symmetry?",
                  "ما التناظر؟",
                  *_opts4("Both sides of a picture look the same",
                          "A picture with many colors",
                          "A picture with no shapes",
                          "A picture that is very dark", 0),
                  sk,
                  "Fold a symmetric picture in half — the sides match.",
                  "اطوِ صورة متناظرة إلى نصفين — سيتطابق الجانبان.",
                  "Symmetry means both sides of a picture look the same.",
                  "التناظر يعني أن جانبي الصورة يبدوان متشابهين."),
        concept_q("What is the focal point of a picture?",
                  "ما نقطة التركيز في الصورة؟",
                  *_opts4("The darkest corner", "The first thing your eyes look at",
                          "The edge of the paper", "The smallest shape", 1),
                  sk,
                  "Your eyes land on the most important part first.",
                  "عيناك تقعان على أهم جزء أولاً.",
                  "The focal point is the first thing your eyes look at.",
                  "نقطة التركيز هي أول شيء تنظر إليه عيناك."),
        concept_q("What is contrast in a design?",
                  "ما التباين في التصميم؟",
                  *_opts4("Using only warm colors",
                          "Light and dark, or big and small, next to each other",
                          "Making everything the same",
                          "Drawing with one line", 2),
                  sk,
                  "Contrast makes things stand out from each other.",
                  "التباين يجعل الأشياء تبرز عن بعضها.",
                  "Contrast is light and dark, or big and small, next to each other.",
                  "التباين هو الفاتح والداكن، أو الكبير والصغير، جنباً إلى جنب."),
        concept_q("Which design is symmetric?",
                  "أي تصميم متناظر؟",
                  *_opts4("A tree leaning to one side",
                          "A mountain on the left only",
                          "A butterfly with the same wings on both sides",
                          "A sun in one corner only", 3),
                  sk,
                  "Fold the butterfly in half — the wings match.",
                  "اطوِ الفراشة إلى نصفين — سيتطابق الجناحان.",
                  "A butterfly with the same wings on both sides is symmetric.",
                  "الفراشة ذات الجناحين المتشابهين على الجانبين متناظرة."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why does symmetry look nice?",
                  "لماذا يبدو التناظر جميلاً؟",
                  *_opts4("Our eyes like things that are even and balanced",
                          "Symmetry uses more paint",
                          "Symmetry hides mistakes",
                          "Symmetry makes pictures bigger", 0),
                  "art_reasoning",
                  "Faces and butterflies are symmetric, and we find them pretty.",
                  "الوجوه والفراشات متناظرة، ونجدها جميلة.",
                  "Symmetry looks nice because our eyes like things that are even and balanced.",
                  "التناظر يبدو جميلاً لأن أعيننا تحب الأشياء المتساوية والمتوازنة."),
        concept_q("Why does contrast help a design?",
                  "لماذا يساعد التباين التصميم؟",
                  *_opts4("Contrast makes the important parts stand out",
                          "Contrast makes everything the same",
                          "Contrast hides the picture",
                          "Contrast makes the design smaller", 1),
                  "art_reasoning",
                  "Dark on light is easy to see.",
                  "الداكن على الفاتح سهل الرؤية.",
                  "Contrast helps a design because it makes the important parts stand out.",
                  "التباين يساعد التصميم لأنه يجعل الأجزاء المهمة تبرز."),
        concept_q("Why does a picture need a focal point?",
                  "لماذا تحتاج الصورة إلى نقطة تركيز؟",
                  *_opts4("It tells our eyes where to look first",
                          "It makes the picture darker",
                          "It hides the other parts",
                          "It makes the picture smaller", 2),
                  "art_reasoning",
                  "Without a focal point, our eyes wander everywhere.",
                  "بدون نقطة تركيز، تتجول أعيننا في كل مكان.",
                  "A picture needs a focal point because it tells our eyes where to look first.",
                  "الصورة تحتاج نقطة تركيز لأنها تخبر أعيننا أين تنظر أولاً."),
        concept_q("Why do designers repeat colors and shapes?",
                  "لماذا يكرر المصممون الألوان والأشكال؟",
                  *_opts4("Repetition makes a design feel together",
                          "Repetition makes a design messy",
                          "Repetition hides the design",
                          "Repetition uses less paper", 3),
                  "art_reasoning",
                  "Repeating a color ties all the parts together.",
                  "تكرار لون يربط كل الأجزاء معاً.",
                  "Designers repeat colors and shapes because repetition makes a design feel together.",
                  "المصممون يكررون الألوان والأشكال لأن التكرار يجعل التصميم متماسكاً."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(2, 6), (4, 6), (1, 5)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the tiles are blue?",
                                 "كم سُدساً من البلاطات زرقاء؟",
                                 ["3", "2", "4", "1"], 1),
                       instruction_override=(
                           "Look at the tiles: 6 tiles, 2 are blue and 4 are square. "
                           "And in 5 stars, 1 is gold. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى البلاطات: 6 بلاطات، 2 زرقاوان و4 مربعة. "
                           "وفي 5 نجوم، 1 ذهبية. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_5", 5, MULT5_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 5! The poster has 5 shapes.",
                    "اجمع مضاعفات العدد 5! الملصق فيه 5 أشكال.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("What is balance in a design?",
                  "ما التوازن في التصميم؟",
                  *_opts4("No side feels heavier than the other",
                          "Using only one color",
                          "Making everything the same size",
                          "Drawing only straight lines", 0),
                  sk,
                  "A balanced picture feels steady, not tipped over.",
                  "الصورة المتوازنة تبدو ثابتة، لا مائلة.",
                  "Balance means no side feels heavier than the other.",
                  "التوازن يعني أن أي جانب لا يبدو أثقل من الآخر."),
        concept_q("What does repetition do in a design?",
                  "ماذا يفعل التكرار في التصميم؟",
                  *_opts4("It makes the design messy",
                          "It makes the design feel together and tidy",
                          "It hides the design",
                          "It makes the design smaller", 1),
                  sk,
                  "Repeating a shape or color ties a design together.",
                  "تكرار شكل أو لون يربط التصميم معاً.",
                  "Repetition makes the design feel together and tidy.",
                  "التكرار يجعل التصميم متماسكاً ومرتباً."),
        concept_q("What is a border in a design?",
                  "ما الإطار في التصميم؟",
                  *_opts4("The darkest color in a picture",
                          "A frame around the edge of a picture",
                          "The middle of a picture",
                          "A broken line", 2),
                  sk,
                  "A border goes all around the outside edge.",
                  "الإطار يمتد حول الحافة الخارجية كلها.",
                  "A border is a frame around the edge of a picture.",
                  "الإطار هو إطار حول حافة الصورة."),
        concept_q("Why does symmetry look nice?",
                  "لماذا يبدو التناظر جميلاً؟",
                  *_opts4("Symmetry uses more paint",
                          "Symmetry hides mistakes",
                          "Our eyes like things that are even and balanced",
                          "Symmetry makes pictures bigger", 3),
                  "art_reasoning",
                  "Faces and butterflies are symmetric, and we find them pretty.",
                  "الوجوه والفراشات متناظرة، ونجدها جميلة.",
                  "Symmetry looks nice because our eyes like things that are even and balanced.",
                  "التناظر يبدو جميلاً لأن أعيننا تحب الأشياء المتساوية والمتوازنة."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("What is symmetry?",
                  "ما التناظر؟",
                  *_opts4("Both sides of a picture look the same",
                          "A picture with many colors",
                          "A picture with no shapes",
                          "A picture that is very dark", 0),
                  sk,
                  "Fold a symmetric picture in half — the sides match.",
                  "اطوِ صورة متناظرة إلى نصفين — سيتطابق الجانبان.",
                  "Symmetry means both sides of a picture look the same.",
                  "التناظر يعني أن جانبي الصورة يبدوان متشابهين."),
        concept_q("What is the focal point of a picture?",
                  "ما نقطة التركيز في الصورة؟",
                  *_opts4("The darkest corner", "The first thing your eyes look at",
                          "The edge of the paper", "The smallest shape", 1),
                  sk,
                  "Your eyes land on the most important part first.",
                  "عيناك تقعان على أهم جزء أولاً.",
                  "The focal point is the first thing your eyes look at.",
                  "نقطة التركيز هي أول شيء تنظر إليه عيناك."),
        concept_q("Which colors make a poster easy to read from far away?",
                  "أي ألوان تجعل الملصق سهل القراءة من بعيد؟",
                  *_opts4("Colors that are almost the same",
                          "Colors with strong contrast, like dark on light",
                          "Only pale colors",
                          "Only black colors", 2),
                  sk,
                  "Dark letters on a light poster stand out.",
                  "الحروف الداكنة على ملصق فاتح تبرز.",
                  "Colors with strong contrast, like dark on light, make a poster easy to read.",
                  "الألوان ذات التباين القوي، مثل الداكن على الفاتح، تجعل الملصق سهل القراءة."),
        concept_q("What does repetition do in a design?",
                  "ماذا يفعل التكرار في التصميم؟",
                  *_opts4("It makes the design messy",
                          "It hides the design",
                          "It makes the design feel together and tidy",
                          "It makes the design smaller", 3),
                  sk,
                  "Repeating a shape or color ties a design together.",
                  "تكرار شكل أو لون يربط التصميم معاً.",
                  "Repetition makes the design feel together and tidy.",
                  "التكرار يجعل التصميم متماسكاً ومرتباً."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 9
def region9():
    r = 9
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("Who painted The Starry Night?",
                  "من رسم لوحة «ليلة النجوم»؟",
                  *_opts4("Vincent van Gogh", "Leonardo da Vinci",
                          "Pablo Picasso", "Claude Monet", 0),
                  sk,
                  "He was a Dutch painter with a swirly night sky.",
                  "كان رساماً هولندياً ذا سماء ليلية دوّارة.",
                  "Vincent van Gogh painted The Starry Night.",
                  "فنسنت فان جوخ رسم لوحة «ليلة النجوم»."),
        concept_q("Who painted the Mona Lisa?",
                  "من رسم لوحة الموناليزا؟",
                  *_opts4("Leonardo da Vinci", "Vincent van Gogh",
                          "Pablo Picasso", "Michelangelo", 1),
                  sk,
                  "He was an Italian artist and inventor.",
                  "كان فناناً ومخترعاً إيطالياً.",
                  "Leonardo da Vinci painted the Mona Lisa.",
                  "ليوناردو دافنشي رسم لوحة الموناليزا."),
        concept_q("Who painted Guernica?",
                  "من رسم لوحة «غيرنيكا»؟",
                  *_opts4("Pablo Picasso", "Vincent van Gogh",
                          "Leonardo da Vinci", "Claude Monet", 2),
                  sk,
                  "He was a Spanish artist who painted it in 1937.",
                  "كان فناناً إسبانياً رسمها عام 1937.",
                  "Pablo Picasso painted Guernica.",
                  "بابلو بيكاسو رسم لوحة «غيرنيكا»."),
        concept_q("Where did ancient Egyptians paint their tomb paintings?",
                  "أين رسم المصريون القدماء لوحات المقابر؟",
                  *_opts4("On the walls of tombs", "On paper only",
                          "On the sails of boats", "On the roofs of houses", 3),
                  sk,
                  "Tomb paintings covered the walls where people were buried.",
                  "لوحات المقابر غطت جدران الأماكن التي دُفن فيها الناس.",
                  "Ancient Egyptians painted their tomb paintings on the walls of tombs.",
                  "المصريون القدماء رسموا لوحات المقابر على جدران المقابر."),
    ], [sk])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (3, 4), (2, 3), (1, 2)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the artworks: 4 paintings, 1 shows stars. "
                           "4 paintings, 3 show people. "
                           "3 artworks, 2 are paintings. "
                           "2 artworks, 1 is a statue. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى الأعمال الفنية: 4 لوحات، 1 تُظهر نجوماً. "
                           "4 لوحات، 3 تُظهر أشخاصاً. "
                           "3 أعمال فنية، 2 لوحات. "
                           "عملان فنيان، 1 تمثال. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("In which year did Van Gogh paint The Starry Night?",
                  "في أي عام رسم فان جوخ لوحة «ليلة النجوم»؟",
                  *_opts4("1889", "1801", "1937", "1503", 0),
                  sk,
                  "It was painted in the late 1800s.",
                  "رُسمت في أواخر القرن التاسع عشر.",
                  "Van Gogh painted The Starry Night in 1889.",
                  "رسم فان جوخ لوحة «ليلة النجوم» عام 1889."),
        concept_q("Where can you see the Mona Lisa today?",
                  "أين يمكنك رؤية الموناليزا اليوم؟",
                  *_opts4("In the Louvre in Paris", "In a pyramid in Egypt",
                          "In a castle in London", "In a museum in Rome", 1),
                  sk,
                  "The Mona Lisa hangs in a famous museum in Paris.",
                  "الموناليزا معلقة في متحف مشهور في باريس.",
                  "You can see the Mona Lisa in the Louvre in Paris.",
                  "يمكنك رؤية الموناليزا في متحف اللوفر في باريس."),
        concept_q("Who painted the Water Lilies?",
                  "من رسم لوحات «زنابق الماء»؟",
                  *_opts4("Claude Monet", "Vincent van Gogh",
                          "Pablo Picasso", "Leonardo da Vinci", 2),
                  sk,
                  "He painted the pond in his own garden again and again.",
                  "رسم البركة في حديقته مراراً وتكراراً.",
                  "Claude Monet painted the Water Lilies.",
                  "كلود مونيه رسم لوحات «زنابق الماء»."),
        concept_q("Who painted the ceiling of the Sistine Chapel?",
                  "من رسم سقف كنيسة سيستينا؟",
                  *_opts4("Michelangelo", "Leonardo da Vinci",
                          "Vincent van Gogh", "Pablo Picasso", 3),
                  sk,
                  "He painted the ceiling while lying on his back.",
                  "رسم السقف وهو مستلقٍ على ظهره.",
                  "Michelangelo painted the ceiling of the Sistine Chapel.",
                  "مايكل أنجلو رسم سقف كنيسة سيستينا."),
    ], [sk])

    s04 = run_stage(r, 4, "even", 4, EVEN10, 5, REGIONS[r]["fall"],
                    "Catch the even numbers! A picture frame has 4 sides, and 4 is even.",
                    "اجمع الأعداد الزوجية! إطار الصورة له 4 جوانب، والعدد 4 زوجي.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Who painted The Starry Night?",
                  "من رسم لوحة «ليلة النجوم»؟",
                  *_opts4("Vincent van Gogh", "Leonardo da Vinci",
                          "Pablo Picasso", "Claude Monet", 0),
                  sk,
                  "He was a Dutch painter with a swirly night sky.",
                  "كان رساماً هولندياً ذا سماء ليلية دوّارة.",
                  "Vincent van Gogh painted The Starry Night.",
                  "فنسنت فان جوخ رسم لوحة «ليلة النجوم»."),
        concept_q("In which year did Van Gogh paint The Starry Night?",
                  "في أي عام رسم فان جوخ لوحة «ليلة النجوم»؟",
                  *_opts4("1801", "1889", "1937", "1503", 1),
                  sk,
                  "It was painted in the late 1800s.",
                  "رُسمت في أواخر القرن التاسع عشر.",
                  "Van Gogh painted The Starry Night in 1889.",
                  "رسم فان جوخ لوحة «ليلة النجوم» عام 1889."),
        concept_q("Who painted Guernica?",
                  "من رسم لوحة «غيرنيكا»؟",
                  *_opts4("Vincent van Gogh", "Leonardo da Vinci",
                          "Pablo Picasso", "Claude Monet", 2),
                  sk,
                  "He was a Spanish artist who painted it in 1937.",
                  "كان فناناً إسبانياً رسمها عام 1937.",
                  "Pablo Picasso painted Guernica.",
                  "بابلو بيكاسو رسم لوحة «غيرنيكا»."),
        concept_q("Where can you see the Mona Lisa today?",
                  "أين يمكنك رؤية الموناليزا اليوم؟",
                  *_opts4("In a pyramid in Egypt",
                          "In a castle in London",
                          "In the Louvre in Paris",
                          "In a museum in Rome", 3),
                  sk,
                  "The Mona Lisa hangs in a famous museum in Paris.",
                  "الموناليزا معلقة في متحف مشهور في باريس.",
                  "You can see the Mona Lisa in the Louvre in Paris.",
                  "يمكنك رؤية الموناليزا في متحف اللوفر في باريس."),
    ], [sk])

    s06 = quiz_stage(r, 6, [
        concept_q("Why is The Starry Night so famous?",
                  "لماذا لوحة «ليلة النجوم» مشهورة جداً؟",
                  *_opts4("Its swirly sky makes the night feel alive",
                          "It is the biggest painting in the world",
                          "It was painted with gold",
                          "It has no colors at all", 0),
                  "art_reasoning",
                  "Look at the swirls — the sky seems to move.",
                  "انظر إلى الدوامات — السماء تبدو وكأنها تتحرك.",
                  "The Starry Night is famous because its swirly sky makes the night feel alive.",
                  "لوحة «ليلة النجوم» مشهورة لأن سماءها الدوّارة تجعل الليل يبدو حياً."),
        concept_q("Why do people still look at old paintings?",
                  "لماذا ما زال الناس ينظرون إلى اللوحات القديمة؟",
                  *_opts4("Old paintings tell us how people lived and felt long ago",
                          "Old paintings are always bigger",
                          "Old paintings never fade",
                          "Old paintings are always funny", 1),
                  "art_reasoning",
                  "A painting is a window into the past.",
                  "اللوحة نافذة على الماضي.",
                  "People still look at old paintings because they tell us how people lived and felt long ago.",
                  "ما زال الناس ينظرون إلى اللوحات القديمة لأنها تخبرنا كيف عاش الناس وشعروا منذ زمن بعيد."),
        concept_q("Why did ancient Egyptians paint on tomb walls?",
                  "لماذا رسم المصريون القدماء على جدران المقابر؟",
                  *_opts4("To tell stories and help the person in the next life",
                          "To make the walls stronger",
                          "To keep the tombs cool",
                          "To hide the doors", 2),
                  "art_reasoning",
                  "Tomb paintings showed food, boats and daily life.",
                  "لوحات المقابر أظهرت الطعام والقوارب والحياة اليومية.",
                  "Ancient Egyptians painted on tomb walls to tell stories and help the person in the next life.",
                  "المصريون القدماء رسموا على جدران المقابر ليحكوا القصص ويساعدوا الشخص في الحياة الآخرة."),
        concept_q("Why did Picasso paint Guernica in black and white?",
                  "لماذا رسم بيكاسو «غيرنيكا» بالأبيض والأسود؟",
                  *_opts4("The dark colors show the sadness of war",
                          "He had no other paints",
                          "He forgot the colors",
                          "Black and white dries faster", 3),
                  "art_reasoning",
                  "Guernica is about a sad, terrible event in war.",
                  "«غيرنيكا» عن حدث حزين وفظيع في الحرب.",
                  "Picasso painted Guernica in black and white because the dark colors show the sadness of war.",
                  "رسم بيكاسو «غيرنيكا» بالأبيض والأسود لأن الألوان الداكنة تُظهر حزن الحرب."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(2, 6), (4, 6), (1, 6)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the artworks are paintings?",
                                 "كم سُدساً من الأعمال الفنية لوحات؟",
                                 ["2", "3", "4", "1"], 2),
                       instruction_override=(
                           "Look at the 6 artworks in the gallery: 2 are from "
                           "Egypt, 4 are paintings, and 1 is very old. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى الأعمال الفنية الستة في المعرض: 2 من مصر، "
                           "و4 لوحات، و1 قديم جداً. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "multiple_of_3", 3, MULT3_12, 6, REGIONS[r]["fall"],
                    "Catch the multiples of 3! There are 3 primary colors.",
                    "اجمع مضاعفات العدد 3! هناك 3 ألوان أساسية.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("Who painted the Water Lilies?",
                  "من رسم لوحات «زنابق الماء»؟",
                  *_opts4("Claude Monet", "Vincent van Gogh",
                          "Pablo Picasso", "Leonardo da Vinci", 0),
                  sk,
                  "He painted the pond in his own garden again and again.",
                  "رسم البركة في حديقته مراراً وتكراراً.",
                  "Claude Monet painted the Water Lilies.",
                  "كلود مونيه رسم لوحات «زنابق الماء»."),
        concept_q("Who painted the ceiling of the Sistine Chapel?",
                  "من رسم سقف كنيسة سيستينا؟",
                  *_opts4("Leonardo da Vinci", "Michelangelo",
                          "Vincent van Gogh", "Pablo Picasso", 1),
                  sk,
                  "He painted the ceiling while lying on his back.",
                  "رسم السقف وهو مستلقٍ على ظهره.",
                  "Michelangelo painted the ceiling of the Sistine Chapel.",
                  "مايكل أنجلو رسم سقف كنيسة سيستينا."),
        concept_q("Where did ancient Egyptians paint their tomb paintings?",
                  "أين رسم المصريون القدماء لوحات المقابر؟",
                  *_opts4("On paper only", "On the walls of tombs",
                          "On the sails of boats", "On the roofs of houses", 2),
                  sk,
                  "Tomb paintings covered the walls where people were buried.",
                  "لوحات المقابر غطت جدران الأماكن التي دُفن فيها الناس.",
                  "Ancient Egyptians painted their tomb paintings on the walls of tombs.",
                  "المصريون القدماء رسموا لوحات المقابر على جدران المقابر."),
        concept_q("Why is The Starry Night so famous?",
                  "لماذا لوحة «ليلة النجوم» مشهورة جداً؟",
                  *_opts4("It is the biggest painting in the world",
                          "It was painted with gold",
                          "Its swirly sky makes the night feel alive",
                          "It has no colors at all", 3),
                  "art_reasoning",
                  "Look at the swirls — the sky seems to move.",
                  "انظر إلى الدوامات — السماء تبدو وكأنها تتحرك.",
                  "The Starry Night is famous because its swirly sky makes the night feel alive.",
                  "لوحة «ليلة النجوم» مشهورة لأن سماءها الدوّارة تجعل الليل يبدو حياً."),
    ], [sk, "art_reasoning"])

    s10 = quiz_stage(r, 10, [
        concept_q("Who painted the Mona Lisa?",
                  "من رسم لوحة الموناليزا؟",
                  *_opts4("Leonardo da Vinci", "Vincent van Gogh",
                          "Pablo Picasso", "Michelangelo", 0),
                  sk,
                  "He was an Italian artist and inventor.",
                  "كان فناناً ومخترعاً إيطالياً.",
                  "Leonardo da Vinci painted the Mona Lisa.",
                  "ليوناردو دافنشي رسم لوحة الموناليزا."),
        concept_q("In which year was Guernica painted?",
                  "في أي عام رُسمت لوحة «غيرنيكا»؟",
                  *_opts4("1889", "1937", "1503", "1801", 1),
                  sk,
                  "Guernica was painted in the 1930s.",
                  "رُسمت «غيرنيكا» في ثلاثينيات القرن العشرين.",
                  "Guernica was painted in 1937.",
                  "رُسمت لوحة «غيرنيكا» عام 1937."),
        concept_q("Who painted The Starry Night?",
                  "من رسم لوحة «ليلة النجوم»؟",
                  *_opts4("Leonardo da Vinci", "Pablo Picasso",
                          "Vincent van Gogh", "Claude Monet", 2),
                  sk,
                  "He was a Dutch painter with a swirly night sky.",
                  "كان رساماً هولندياً ذا سماء ليلية دوّارة.",
                  "Vincent van Gogh painted The Starry Night.",
                  "فنسنت فان جوخ رسم لوحة «ليلة النجوم»."),
        concept_q("Where can you see the Mona Lisa today?",
                  "أين يمكنك رؤية الموناليزا اليوم؟",
                  *_opts4("In a pyramid in Egypt",
                          "In a castle in London",
                          "In a museum in Rome",
                          "In the Louvre in Paris", 3),
                  sk,
                  "The Mona Lisa hangs in a famous museum in Paris.",
                  "الموناليزا معلقة في متحف مشهور في باريس.",
                  "You can see the Mona Lisa in the Louvre in Paris.",
                  "يمكنك رؤية الموناليزا في متحف اللوفر في باريس."),
    ], [sk])
    return [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10]


# ================================================================ REGION 10
def region10():
    r = 10
    sk = REGIONS[r]["skill"]
    s01 = quiz_stage(r, 1, [
        concept_q("What color do you get when you mix red and yellow?",
                  "ما اللون الذي تحصل عليه عند خلط الأحمر والأصفر؟",
                  *_opts4("Orange", "Green", "Purple", "Blue", 0),
                  "color_mixing",
                  "Red and yellow make the color of an orange.",
                  "الأحمر والأصفر يصنعان لون البرتقالة.",
                  "Red + yellow = orange.",
                  "الأحمر + الأصفر = البرتقالي."),
        concept_q("How many sides does a triangle have?",
                  "كم ضلعاً للمثلث؟",
                  *_opts4("3", "4", "5", "6", 1),
                  "shape_recognition",
                  "Count the straight edges of a triangle.",
                  "عُدّ الأضلاع المستقيمة للمثلث.",
                  "A triangle has 3 sides.",
                  "المثلث له 3 أضلاع."),
        concept_q("What comes next: red, blue, red, blue, ...?",
                  "ما الذي يأتي بعد ذلك في هذا النمط: أحمر، أزرق، أحمر، أزرق، ...؟",
                  *_opts4("Red", "Yellow", "Green", "Purple", 2),
                  "pattern_recognition",
                  "The pattern repeats red, blue, red, blue.",
                  "النمط يتكرر: أحمر، أزرق، أحمر، أزرق.",
                  "Red comes next: red, blue, red, blue, red.",
                  "الأحمر يأتي بعد ذلك: أحمر، أزرق، أحمر، أزرق، أحمر."),
        concept_q("Which line is straight?",
                  "أي خط مستقيم؟",
                  *_opts4("A line that goes straight like a ruler",
                          "A line that bends like a rainbow",
                          "A line that goes up and down like a mountain",
                          "A line that waves like the sea", 3),
                  "drawing",
                  "A straight line never bends or curves.",
                  "الخط المستقيم لا ينحني أبداً.",
                  "A straight line goes straight like a ruler.",
                  "الخط المستقيم يمضي مستقيماً مثل المسطرة."),
    ], ["color_mixing", "shape_recognition", "pattern_recognition", "drawing"])

    s02 = puzzle_stage(r, 2, frac_pairs([(1, 4), (3, 4), (2, 3), (1, 6)]),
                       ["fraction_recognition", sk],
                       instruction_override=(
                           "Look at the festival: 4 flags, 1 is red. "
                           "4 flags, 3 have stars. "
                           "3 balloons, 2 are blue. "
                           "6 lanterns, 1 is gold. "
                           "Match each fraction to the pie that shows it.",
                           "انظر إلى المهرجان: 4 أعلام، 1 أحمر. "
                           "4 أعلام، 3 عليها نجوم. "
                           "3 بالونات، 2 زرقاوان. "
                           "6 فوانيس، 1 ذهبي. "
                           "طابق كل كسر مع الفطيرة التي تمثله."))

    s03 = quiz_stage(r, 3, [
        concept_q("Which instrument has strings that you play with a bow?",
                  "أي آلة لها أوتار تعزف عليها بقوس؟",
                  *_opts4("Violin", "Drum", "Flute", "Piano", 0),
                  "music_instruments",
                  "A bow is a stick with hair that rubs the strings.",
                  "القوس عصا ذات شعر تفرك الأوتار.",
                  "A violin has strings that you play with a bow.",
                  "الكمان له أوتار تعزف عليها بقوس."),
        concept_q("How many beats are in one bar of a waltz?",
                  "كم نبضة في مازورة الفالس الواحدة؟",
                  *_opts4("3", "2", "4", "5", 1),
                  "rhythm",
                  "A waltz counts 1, 2, 3, 1, 2, 3.",
                  "الفالس يعد 1، 2، 3، 1، 2، 3.",
                  "A waltz has 3 beats in one bar.",
                  "الفالس فيه 3 نبضات في المازورة الواحدة."),
        concept_q("Which 3D shape is round like a ball?",
                  "أي شكل ثلاثي الأبعاد مستدير مثل الكرة؟",
                  *_opts4("Sphere", "Cube", "Cylinder", "Cone", 2),
                  "sculpture",
                  "A sphere is round in every direction.",
                  "الكرة مستديرة في كل الاتجاهات.",
                  "A sphere is round like a ball.",
                  "الكرة مستديرة مثل الكرة."),
        concept_q("What is symmetry?",
                  "ما التناظر؟",
                  *_opts4("Both sides of a picture look the same",
                          "A picture with many colors",
                          "A picture with no shapes",
                          "A picture that is very dark", 3),
                  "design_composition",
                  "Fold a symmetric picture in half — the sides match.",
                  "اطوِ صورة متناظرة إلى نصفين — سيتطابق الجانبان.",
                  "Symmetry means both sides of a picture look the same.",
                  "التناظر يعني أن جانبي الصورة يبدوان متشابهين."),
    ], ["music_instruments", "rhythm", "sculpture", "design_composition"])

    s04 = run_stage(r, 4, "multiple_of_5", 5, MULT5_10, 5, REGIONS[r]["fall"],
                    "Catch the multiples of 5! The festival band has 5 instruments.",
                    "اجمع مضاعفات العدد 5! فرقة المهرجان فيها 5 آلات.",
                    ["number_sense"])

    s05 = quiz_stage(r, 5, [
        concept_q("Who painted The Starry Night?",
                  "من رسم لوحة «ليلة النجوم»؟",
                  *_opts4("Vincent van Gogh", "Leonardo da Vinci",
                          "Pablo Picasso", "Claude Monet", 0),
                  "art_history",
                  "He was a Dutch painter with a swirly night sky.",
                  "كان رساماً هولندياً ذا سماء ليلية دوّارة.",
                  "Vincent van Gogh painted The Starry Night.",
                  "فنسنت فان جوخ رسم لوحة «ليلة النجوم»."),
        concept_q("What color do you get when you mix blue and yellow?",
                  "ما اللون الذي تحصل عليه عند خلط الأزرق والأصفر؟",
                  *_opts4("Green", "Orange", "Purple", "Pink", 1),
                  "color_mixing",
                  "Blue and yellow make the color of grass.",
                  "الأزرق والأصفر يصنعان لون العشب.",
                  "Blue + yellow = green.",
                  "الأزرق + الأصفر = الأخضر."),
        concept_q("How many faces does a cube have?",
                  "كم وجهاً للمكعب؟",
                  *_opts4("4", "5", "6", "8", 2),
                  "sculpture",
                  "A cube is a box: top, bottom and 4 sides.",
                  "المكعب صندوق: أعلى وأسفل و4 جوانب.",
                  "A cube has 6 faces.",
                  "المكعب له 6 أوجه."),
        concept_q("What is the focal point of a picture?",
                  "ما نقطة التركيز في الصورة؟",
                  *_opts4("The darkest corner", "The first thing your eyes look at",
                          "The edge of the paper", "The smallest shape", 3),
                  "design_composition",
                  "Your eyes land on the most important part first.",
                  "عيناك تقعان على أهم جزء أولاً.",
                  "The focal point is the first thing your eyes look at.",
                  "نقطة التركيز هي أول شيء تنظر إليه عيناك."),
    ], ["art_history", "color_mixing", "sculpture", "design_composition"])

    s06 = quiz_stage(r, 6, [
        concept_q("Why is red a primary color?",
                  "لماذا الأحمر لون أساسي؟",
                  *_opts4("It cannot be made by mixing other colors",
                          "It is the brightest color",
                          "It is the color of apples",
                          "It has the longest name", 0),
                  "art_reasoning",
                  "Think about how we make new colors.",
                  "فكّر في كيفية صنع الألوان الجديدة.",
                  "Red is a primary color because it cannot be made by mixing other colors.",
                  "الأحمر لون أساسي لأنه لا يمكن صنعه بخلط ألوان أخرى."),
        concept_q("Why do musicians count beats?",
                  "لماذا يعد الموسيقيون النبضات؟",
                  *_opts4("Counting keeps everyone playing together in time",
                          "Counting makes the music louder",
                          "Counting makes the music quieter",
                          "Counting makes songs shorter", 1),
                  "art_reasoning",
                  "Without counting, players would drift apart.",
                  "بدون العد، سيتفرق العازفون.",
                  "Musicians count beats because counting keeps everyone playing together in time.",
                  "الموسيقيون يعدون النبضات لأن العد يجعل الجميع يعزفون معاً في الوقت الصحيح."),
        concept_q("Why does symmetry look nice?",
                  "لماذا يبدو التناظر جميلاً؟",
                  *_opts4("Our eyes like things that are even and balanced",
                          "Symmetry uses more paint",
                          "Symmetry hides mistakes",
                          "Symmetry makes pictures bigger", 2),
                  "art_reasoning",
                  "Faces and butterflies are symmetric, and we find them pretty.",
                  "الوجوه والفراشات متناظرة، ونجدها جميلة.",
                  "Symmetry looks nice because our eyes like things that are even and balanced.",
                  "التناظر يبدو جميلاً لأن أعيننا تحب الأشياء المتساوية والمتوازنة."),
        concept_q("Why do stone statues last for thousands of years?",
                  "لماذا تدوم تماثيل الحجر آلاف السنين؟",
                  *_opts4("Stone is very hard and strong",
                          "Stone is painted every year",
                          "Stone is kept in water",
                          "Stone never gets old", 3),
                  "art_reasoning",
                  "Hard stone does not break or rot easily.",
                  "الحجر الصلب لا ينكسر ولا يتعفن بسهولة.",
                  "Stone statues last for thousands of years because stone is very hard and strong.",
                  "تماثيل الحجر تدوم آلاف السنين لأن الحجر صلب وقوي جداً."),
    ], ["art_reasoning"])

    s07 = puzzle_stage(r, 7, frac_pairs([(3, 6), (2, 6), (1, 6)]),
                       ["fraction_recognition", "fraction_multi_step"],
                       followup=("How many sixths of the pictures show music?",
                                 "كم سُدساً من الصور تُظهر الموسيقى؟",
                                 ["2", "3", "4", "1"], 1),
                       instruction_override=(
                           "Look at the 6 festival pictures: 3 show music, "
                           "2 show dancing, and 1 shows a sculpture. "
                           "Match the fractions, then answer the question.",
                           "انظر إلى صور المهرجان الست: 3 تُظهر الموسيقى، "
                           "و2 تُظهر الرقص، و1 تُظهر تمثالاً. "
                           "طابق الكسور، ثم أجب عن السؤال."))

    s08 = run_stage(r, 8, "even", 6, EVEN12, 6, REGIONS[r]["fall"],
                    "Catch the even numbers! The festival banner has 6 colors, and 6 is even.",
                    "اجمع الأعداد الزوجية! لافتة المهرجان فيها 6 ألوان، والعدد 6 زوجي.",
                    ["number_sense"])

    s09 = quiz_stage(r, 9, [
        concept_q("Who painted the Mona Lisa?",
                  "من رسم لوحة الموناليزا؟",
                  *_opts4("Leonardo da Vinci", "Vincent van Gogh",
                          "Pablo Picasso", "Michelangelo", 0),
                  "art_history",
                  "He was an Italian artist and inventor.",
                  "كان فناناً ومخترعاً إيطالياً.",
                  "Leonardo da Vinci painted the Mona Lisa.",
                  "ليوناردو دافنشي رسم لوحة الموناليزا."),
        concept_q("What comes next: triangle, circle, star, triangle, circle, ...?",
                  "ما الذي يأتي بعد ذلك: مثلث، دائرة، نجمة، مثلث، دائرة، ...؟",
                  *_opts4("Star", "Triangle", "Circle", "Square", 1),
                  "pattern_recognition",
                  "The pattern repeats triangle, circle, star.",
                  "النمط يتكرر: مثلث، دائرة، نجمة.",
                  "Star comes next: triangle, circle, star, triangle, circle, star.",
                  "النجمة تأتي بعد ذلك: مثلث، دائرة، نجمة، مثلث، دائرة، نجمة."),
        concept_q("Which family does the trumpet belong to?",
                  "إلى أي عائلة ينتمي البوق؟",
                  *_opts4("Brass", "Strings", "Percussion", "Woodwind", 2),
                  "music_instruments",
                  "A trumpet is made of shiny metal and you blow into it.",
                  "البوق مصنوع من معدن لامع وتنفخ فيه.",
                  "A trumpet belongs to the brass family.",
                  "البوق ينتمي إلى عائلة النحاس."),
        concept_q("What is a sketch?",
                  "ما التخطيط؟",
                  *_opts4("A quick, simple drawing", "A finished painting",
                          "A drawing made of clay", "A photograph", 3),
                  "drawing",
                  "A sketch is a fast drawing that plans an idea.",
                  "التخطيط رسم سريع يخطط لفكرة.",
                  "A sketch is a quick, simple drawing.",
                  "التخطيط رسم سريع وبسيط."),
    ], ["art_history", "pattern_recognition", "music_instruments", "drawing"])

    s10 = quiz_stage(r, 10, [
        concept_q("What color do you get when you mix red and blue?",
                  "ما اللون الذي تحصل عليه عند خلط الأحمر والأزرق؟",
                  *_opts4("Purple", "Orange", "Green", "Yellow", 0),
                  "color_mixing",
                  "Red and blue make the color of grapes.",
                  "الأحمر والأزرق يصنعان لون العنب.",
                  "Red + blue = purple.",
                  "الأحمر + الأزرق = البنفسجي."),
        concept_q("How many sides does a hexagon have?",
                  "كم ضلعاً للشكل السداسي؟",
                  *_opts4("6", "5", "7", "8", 1),
                  "shape_recognition",
                  "Hexa- means 6, like a honeycomb cell.",
                  "«هيكسا» تعني 6، مثل خلية النحل.",
                  "A hexagon has 6 sides.",
                  "الشكل السداسي له 6 أضلاع."),
        concept_q("Who painted Guernica?",
                  "من رسم لوحة «غيرنيكا»؟",
                  *_opts4("Pablo Picasso", "Vincent van Gogh",
                          "Leonardo da Vinci", "Claude Monet", 2),
                  "art_history",
                  "He was a Spanish artist who painted it in 1937.",
                  "كان فناناً إسبانياً رسمها عام 1937.",
                  "Pablo Picasso painted Guernica.",
                  "بابلو بيكاسو رسم لوحة «غيرنيكا»."),
        concept_q("What is symmetry?",
                  "ما التناظر؟",
                  *_opts4("Both sides of a picture look the same",
                          "A picture with many colors",
                          "A picture with no shapes",
                          "A picture that is very dark", 3),
                  "design_composition",
                  "Fold a symmetric picture in half — the sides match.",
                  "اطوِ صورة متناظرة إلى نصفين — سيتطابق الجانبان.",
                  "Symmetry means both sides of a picture look the same.",
                  "التناظر يعني أن جانبي الصورة يبدوان متشابهين."),
    ], ["color_mixing", "shape_recognition", "art_history", "design_composition"])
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
        L("REGION.ART.R%d.NAME" % r, meta["name_en"], meta["name_ar"])
        L("REGION.ART.R%d.DESC" % r, meta["desc_en"], meta["desc_ar"])
        stages = BUILDERS[r]()
        assert len(stages) == 10, "region %d has %d stages" % (r, len(stages))
        for i, st in enumerate(stages, start=1):
            assert st["sequence_number"] == i
            assert st["stage_id"] == "art_r%d_s%02d" % (r, i)
            all_stages.append(st)
        doc = {"content_version": 1, "kingdom_id": KINGDOM,
               "name_key": "REGION.ART.R%d.NAME" % r, "region_id": meta["id"],
               "stages": stages}
        out = os.path.join(ROOT, "data", "kingdoms", "art", "region%02d.json" % r)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("wrote %s (%d stages)" % (out, len(stages)))
    # Locale fragment only -- data/l10n.json and data/kingdoms.json untouched.
    frag_dir = os.path.join(ROOT, "data", "l10n_fragments")
    os.makedirs(frag_dir, exist_ok=True)
    frag_path = os.path.join(frag_dir, "art.json")
    lines = ["{"]
    for i, k in enumerate(sorted(L10N.keys())):
        comma = "," if i < len(L10N) - 1 else ""
        lines.append(_fmt_l10n_entry(k, L10N[k]) + comma)
    lines.append("}")
    with open(frag_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("fragment: %s (%d keys)" % (frag_path, len(L10N)))
    # Self-checks.
    ids = [st["stage_id"] for st in all_stages]
    assert len(set(ids)) == len(ids) == 100, "stage id problem"
    for st in all_stages:
        for lk in st["locale_keys"].values():
            assert lk in L10N, "missing locale key %s" % lk
        content = st.get("content", {})
        for q in content.get("questions", []):
            for kk in ("text_key", "hint_key", "explanation_key"):
                assert q[kk] in L10N, "missing key %s" % q[kk]
            assert len(q["options"]) >= 2
            assert len(set(q["options"])) == len(q["options"])
            assert 0 <= q["correct_index"] < len(q["options"])
        if "rule_key" in content:
            assert content["rule_key"] in L10N
        fu = content.get("followup", {})
        if fu:
            assert fu["text_key"] in L10N
        for pair in content.get("pairs", []):
            f_, t_ = pair["target"]["filled"], pair["target"]["total"]
            assert (f_, t_) in ALLOWED_PIES, "bad pie %d/%d" % (f_, t_)
    for v in L10N.values():
        assert v["ar"] and v["en"], "empty locale string"
        assert "TODO" not in v["ar"] and "TODO" not in v["en"], "placeholder text"
    print("OK: 100 stages, %d new locale keys, all keys resolve" % len(L10N))


if __name__ == "__main__":
    main()

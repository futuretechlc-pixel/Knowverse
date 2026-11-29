# KNOWVERSE — Contract (Mini-game + Content Format)

Source: GDD/TDD v1.0 §5.3 (shared lifecycle), §12.5 (result object),
§6.3 (stage fields), Appendix A (sample stage), Appendix B (locale keys).

## 1. Mini-game lifecycle (every template)

Every activity extends `BaseActivity` (`scripts/minigames/base_activity.gd`)
and implements this interface. The host (`activity_host.tscn`) only talks to
this interface — it never knows which template is running.

```
initialize(config)  # config = {"stage": <stage dict>, "template_id": str}
start_game()        # -> state RUNNING
pause_game()        # -> state PAUSED (only from RUNNING)
resume_game()       # -> state RUNNING (only from PAUSED)
finish_game(result) # -> state FINISHED, emits activity_finished(result) once
reset_game()        # -> state IDLE, rebuilds UI, fresh result
cleanup()           # queue_free()
```

States: `idle → running ⇄ paused → finished`. `finish_game()` is idempotent
(second call is a no-op) and the signal fires exactly once per run.

## 2. Activity result object (§12.5)

`ActivityResult` (`scripts/minigames/activity_result.gd`, RefCounted):

| Field | Type | Meaning |
|---|---|---|
| `activity_id` | String | template id, e.g. `quiz` |
| `stage_id` | String | e.g. `math_r1_s01` |
| `started_at` / `completed_at` | int | unix timestamps |
| `score` / `max_score` | int | first-try correct / total scorable actions |
| `skill_events` | Array | `[{"skill_id": str, "correct": bool}]` — one per judged action |
| `hints_used` | int | NOVA hints requested this run |
| `attempts` | int | total submitted answers/drops/collects |
| `mistakes` | int | wrong attempts (retry is always allowed) |
| `completion_state` | String | `completed` \| `abandoned` (exit button) |
| `content_version` | int | stage content version (must be ≥ 1) |

`accuracy() = score / max_score` (0.0 when `max_score` is 0).
Only `completed` results are awarded; `abandoned` returns to the region
screen with nothing recorded.

## 3. Progression rules (KNV-06)

- Stars: **3** = accuracy 1.0 with 0 hints and 0 mistakes; **2** = accuracy
  ≥ 0.7; **1** = completed. Best stars per stage are kept (never decrease).
- Coins: `5 + 10 × stars` on first completion; replays pay only the
  improvement (`10 × (new_best − old_best)`, min 0) — no farming.
- Unlock: stage N+1 unlocks only when stage N is in `completed_stages`.
  Stage 1 of a region is always unlocked.
- Save: `user://knowverse_save.json`, schema `{"version": 1, ...}`, atomic
  write (tmp file + rename). Unknown/corrupt schema → defaults, never crash.

## 4. Stage definition format (Appendix A + §6.3)

JSON under `data/kingdoms/<kingdom>/regionNN.json`:

```json
{
  "content_version": 1,
  "kingdom_id": "math",
  "region_id": "number_forest",
  "name_key": "REGION.MATH.R1.NAME",
  "stages": [
    {
      "stage_id": "math_r1_s01",
      "kingdom_id": "math",
      "region_id": "number_forest",
      "sequence_number": 1,
      "template_id": "quiz",
      "age_band": "7_9",
      "difficulty": 1,
      "skills": ["fraction_recognition"],
      "locale_keys": {
        "objective": "STAGE.MATH.R1.S01.OBJECTIVE",
        "instruction": "STAGE.MATH.R1.S01.INSTRUCTION"
      },
      "mechanic": {"allow_hint": true, "show_visual_model": true},
      "content": { "...template-specific, see below..." },
      "completion": {"required_actions": 4, "minimum_correct": 3},
      "reward_policy": "standard_stage",
      "content_version": 1
    }
  ]
}
```

### Template content payloads

**quiz** — `content.questions[]`:
```json
{"id": "q1", "text_key": "STAGE...Q1.TEXT", "hint_key": "STAGE...Q1.HINT",
 "explanation_key": "STAGE...Q1.EXPLANATION",
 "options": ["1/2", "1/3", "1/4", "2/2"], "correct_index": 0,
 "skill": "fraction_recognition"}
```
Rules: ≥ 2 options, options unique, `correct_index` in range, exactly one
defensible answer. Wrong answers allow retry; score counts first-try only.

**puzzle_drag_drop** — `content.pairs[]` (+ optional `followup`):
```json
{"pairs": [{"piece": "1/2", "target": {"filled": 1, "total": 2}}],
 "followup": {"text_key": "STAGE...FOLLOWUP.TEXT",
              "options": ["2", "3", "4", "1"], "correct_index": 1}}
```
Rules: ≥ 2 pairs, piece labels unique, `0 ≤ filled ≤ total`, `total ≥ 1`.
Interaction: drag chip onto pie, or tap chip then tap pie.

**number_run** — `content`:
```json
{"rule": "even", "rule_key": "STAGE...RULE",
 "items": [2, 5, 8, 3, 12, 7, 20, 9, 14, 6], "need_correct": 5}
```
Rules: `rule` ∈ `even | multiple_of_3 | multiple_of_5`; ≥ 6 items;
good items (matching the rule) ≥ `need_correct`. Items spawn in the listed
order (deterministic). `mechanic.fall_speed_base` sets base fall speed;
age band scales it (7–9 ×1.0, 10–12 ×1.15, 13–14 ×1.3).

## 5. Localization (KNV-08, §9)

- **All player-facing text uses locale keys** (`data/l10n.json`,
  `{key: {"ar": "...", "en": "..."}}`). Never hard-code a string in a scene.
- Key format: `UI.MENU.PLAY`, `HUB.PORTAL.MATH`, `STAGE.MATH.FRACTIONS.OBJECTIVE`,
  `FEEDBACK.ANSWER.CORRECT` (doc §9.3).
- Fallback: missing key in the current language → English → Arabic → the
  key itself (never a blank label).
- Arabic: NotoSansArabic font (project default), `layout_direction = RTL`
  on scene roots, Western digits (0–9) in both locales for maths.
- Numbers, formulas and option values (`"1/2"`, `"74"`) are data, not
  locale strings — they are identical in both languages by design.

## 6. Validation

`ContentService.validate_all()` (run at boot as warnings, and by
`tools/verify_slice.gd` as a hard check) rejects:

- missing/invalid JSON files; kingdom count ≠ 12; math not playable
- duplicate `kingdom_id` / `stage_id` / question `id`; missing locale keys
- sequence chain breaks (stages must be 1..10 in order)
- unknown `template_id`; missing `content_version`, skills, or completion rules
- quiz: < 2 options, duplicate options, `correct_index` out of range,
  missing text/hint/explanation keys
- puzzle: < 2 pairs, duplicate/empty pieces, bad pie targets, bad follow-up
- number_run: unknown rule, < 6 items, fewer good items than `need_correct`

## 7. What is deliberately NOT in this contract yet

Backend/API, accounts/sync, multiplayer, subscriptions, ads, chat,
analytics (Phases E/F). The result object already carries
`content_version` and timestamps so a future sync queue can consume it
unchanged.

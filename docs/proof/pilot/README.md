# Pilot proof — Knowverse pilot flow (2026-12-03, ~01:53 EET)

Captured locally with Godot 4.7.1 (`~/godot-bin/Godot_v4.7.1-stable_linux.x86_64`,
`--fixed-fps 30` under Xvfb 720x1280) from the integrated pilot tree
(branch `ai/knowverse-pilot`: theme + six types + mixed stages + Language
data + VFX). Verify: **1848/1848 PASS, 0 FAIL** (`/tmp/kv-verify-after.log`,
re-run after the font + stats fixes below). Every frame was viewed;
question cards were pixel-checked (opaque white card, readable text, no
text over art, no separator lines).

Each file here is the base64 of the original (`*.b64` — decode with
`base64 -d`) because the connector is text-only. Originals live in
`~/workspace/knowverse-proof-pilot/` (with SHA-256 below, of the ORIGINAL).

## Files

| file | original bytes | sha256 of original | shows |
| --- | --- | --- | --- |
| `pilot_splash.png.b64` | 60,198 | `799b4a22…57b89a57` | Boot/splash: NOVA art, KNOWVERSE, EN+AR tagline on flat BASE |
| `pilot_home.png.b64` | 167,303 | `56d846a3…82c440` | Main menu: KNOWVERSE, NOVA + Explorer, العب / الإعدادات / منطقة الأهل, 35 coins / 3 stars on one line |
| `pilot_map.png.b64` | 1,070,781 | `a1a76835…2160e7c2` | Living hub map: citadel, sun, NOVA, Explorer, chest, 4 kingdom portals, 3★ / 35 coins |
| `pilot_type_picture_choice.png.b64` | 109,257 | `5cc69d9d…2866072c` | Language R1 S01 (`language_r1_s01`), section 1/2, picture_choice: "أي صورة تُظهر بومة؟" — owl/fox/cat art |
| `pilot_type_true_false.png.b64` | 102,918 | `5657b3ee…9ac968d8` | Language R1 S01, section 2/2, true_false: "كلمة «moon» تبدأ بالحرف «S»." — صحيح / خطأ |
| `pilot_type_match_pairs.png.b64` | 95,609 | `4784523b…d52807` | Language R2 S05 (`language_r2_s05`), section 2/2, match_pairs: "طابق كل كلمة مع شريكتها." — hot / cold / day / night / small + صغير |
| `pilot_type_order_sequence.png.b64` | 81,554 | `e5d78b01…aa155be3` | Language R1 S08 (`language_r1_s08`), section 2/2, order_sequence: "رتّب الحروف بالترتيب الأبجدي." — A / B / C / D |
| `pilot_type_fill_gap.png.b64` | 125,557 | `b9ea7e18…997cff` | Language R1 S06 (`language_r1_s06`), section 2/2, fill_gap: "الحرف الذي يأتي بعد «B» هو __." — Z / A / D / C |
| `pilot_type_timed_round.png.b64` | 155,865 | `9c16c033…f82b445a` | Language R1 S10 (`language_r1_s10`), section 1/3, timed_round guardian: "لماذا نضع حرفاً كبيراً في بداية الجملة؟" — four English sentence options, 12 s timer |
| `pilot_flow_10s.mp4.b64` | 1,265,037 | `d750984e…caaa5c2f` | 10 s cut, 720x1280, 30 fps (see below) |

Full SHA-256 values are in the capture report; the prefixes above are the
first/last 8 hex chars.

## The 10 s cut

`pilot_flow_10s.mp4` is seconds **30.0–40.0** of the full 43.6 s recording
`pilot_flow.mp4` (same folder in `~/workspace/knowverse-proof-pilot/`,
**not** staged here — too big for a text push). The full recording is the
real pilot flow: boot → home → map → Language stage `language_r1_s01`
(picture_choice ×2, then true_false ×2, driven through the REAL option
buttons so the QuestionCard burst + pop fire) → result overlay.
Cut contents, second by second: true/false Q1 unanswered → **correct-answer
star burst + green ✓ button + card pop** → "أحسنت!" → Q2 → **result overlay
with star/gem/coin reward bursts + stage-complete celebration**
("أكملت المرحلة!", 3 stars, 100%) → settled overlay. First frame is the
true/false question card — the game, no black/splash lead-in. The recording
was made with `ffmpeg x11grab -draw_mouse 0`, so no capture cursor is visible.

## Measured contrast (fresh, this tree)

Recomputed with `PilotTheme.contrast_ratio()` in a headless Godot run
(`tools/measure_contrast.gd`, local only). Question card: INK `#2e3440`
on CARD_BG `#ffffff` = **12.4896:1** (AA ≥ 4.5 PASS). Also measured:
INK on BASE `#f7f5f0` 11.4631:1; MUTED `#4a5568` on white 7.5256:1;
white on ACCENT_LANGUAGE `#3f6d7a` 5.7068:1; SUCCESS `#2e7d32` on white
5.1274:1; ERROR `#c62828` on white 5.6220:1 — all AA PASS.

## Fixed 2026-12-03 — Latin button text + home stats wrap (was BLOCKED)

The four type shots above were re-captured after the fix and are now
staged; all six type shots are clean. Root cause was the one diagnosed
earlier: both shipped fonts (`NotoSansArabic-Regular/Bold.ttf`) contain
zero Latin A–z glyphs (fontTools cmap: 0/58), and
`ArtFactory._add_button_label` set an explicit `NotoSansArabic-Bold`
override on every button label, so Latin rendered as tofu while prompt
labels (default theme font, system fallback) rendered fine.

Fix (no new binary font files, no gameplay/data changes):
`ArtFactory.ui_font_bold()` returns one cached `FontVariation` whose
base is `NotoSansArabic-Bold` (Arabic shaping/rendering identical —
the fallback only supplies glyphs the base font lacks) with a
`SystemFont` fallback (`Noto Sans` / `DejaVu Sans` / `Liberation Sans` /
`sans-serif`, weight 700) for Latin. Every label that can carry Latin
now uses it: `ArtFactory._add_button_label` (all `texture_button`
labels), `ArtFactory.chip_ghost`, `number_run_activity` falling-number
labels, `puzzle_activity` placed-piece labels. The mechanism was proven
first with a throwaway diagnostic (`/tmp/kv-diag-fix.gd`, deleted):
raw Bold = tofu on Latin, default font = Latin fine, the FontVariation
= Latin bold + Arabic bold, both clean. The timed_round sentences that
used to overflow now fit on one line inside their buttons — the
overflow was the tofu glyphs, not the text length. Files changed:
`scripts/ui/art_factory.gd`, `scripts/minigames/number_run_activity.gd`,
`scripts/minigames/puzzle_activity.gd`.

Home stats wrap, also fixed: the stats-row count labels in
`scripts/ui/main_menu.gd` now set `autowrap_mode = AUTOWRAP_OFF`
(`UiKit.label` sets autowrap on every label, and the HBox allocated the
count a one-digit-wide slot, so "35" wrapped as "3" over "5"). Verified
with 35 coins / 3 stars (staged shot) and with 125 coins / 12 stars
(one line as well, capture `29b8f580…da8478d`, not staged).

## How it was captured

Local-only driver `tools/capture_pilot.gd` (never pushed): flow mode boots
the real `boot.tscn`, routes through the real `SceneRouter`
(boot → main menu → living hub → `goto_activity("language_r1_s01")`),
and presses the real option/next `TextureButton`s (`pressed.emit`).
Type mode opens each stage through the real `ActivityHost` and drives the
real `MixedStageActivity` to the target section (prior sections answered
perfectly, same driver logic as `tools/verify_slice.gd` §6e).
Type targets: picture_choice `language_r1_s01` §0; match_pairs
`language_r2_s05` §1; order_sequence `language_r1_s08` §1; true_false
`language_r1_s01` §1; fill_gap `language_r1_s06` §1; timed_round
`language_r1_s10` §0 (Region 1 guardian).

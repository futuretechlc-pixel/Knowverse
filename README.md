# KNOWVERSE — Vertical Slice (Milestone 1)

Multilingual 2D educational adventure for ages 7–14. Godot **4.7.1**, Android
first, portrait 720×1280. Based on `KNOWVERSE GDD/TDD v1.0`
(`~/workspace/user/files/KNOWVERSE_Full_GDD_TDD_v1.0_0_ad5h.pdf`).

Per the document (§14.4): **build a high-quality vertical slice first, then
scale**. This repo is that slice — it is NOT the full 1,200-stage game.

## What's in the slice (KNV-01 … KNV-09)

| Epic | What exists |
|---|---|
| KNV-01 Foundation | Godot 4.7.1 project, mobile renderer, ETC2/ASTC export flags, Android export preset (debug APK, unsigned), `.github/workflows/build-apk.yml` (manual trigger), folder structure per doc §12.2 |
| KNV-02 App flow | Boot → language select (AR/EN) → age band (7–9 / 10–12 / 13–14) → profile/avatar (Explorer + NOVA) → main menu → hub. `SceneRouter` autoload, double-transition guard |
| KNV-03 Hub | Knowledge Citadel with **12 kingdom portals**. Only **Math Kingdom** is playable; the other 11 are visible but locked with "coming soon" (AR+EN) |
| KNV-04 Content data | `data/kingdoms.json` + `data/kingdoms/math/region01.json` (JSON, Appendix A format). `ContentService.validate_all()` fails loudly on duplicate IDs, missing locale keys, invalid answers, broken unlock chains |
| KNV-05 Mini-game contract | Shared lifecycle in `scripts/minigames/base_activity.gd` (§5.3) + `ActivityResult` (§12.5). **3 templates**: Quiz, Puzzle drag-drop, Number Run platformer-lite |
| KNV-06 Progression | Stars 1–3 per stage, Knowledge Coins, unlock chain (N+1 opens on completing N), versioned local save with atomic writes (`SaveService`), no server |
| KNV-08 Localization | **219 locale keys**, AR+EN, fallback to English. Arabic renders with NotoSansArabic (HarfBuzz shaping) + RTL layout direction. No hard-coded player-facing strings |
| KNV-09 Slice content | **Math Kingdom, Region 1 "Number Forest" — exactly 10 stages** following doc §6.2: 1 Introduce, 2 Recognize, 3 Practice, 4 Transfer, 5 Checkpoint, 6 Reason, 7 Multi-step, 8 Challenge, 9 Review, 10 Mastery (Number Guardian) |

### The 10 stages (all real, checked maths)

| # | Purpose | Template | Content |
|---|---|---|---|
| 1 | Introduce | Quiz | What a fraction is (halves, quarters, whole) |
| 2 | Recognize | Puzzle | Match 1/2, 1/3, 1/4, 2/3 to pie pictures |
| 3 | Practice | Quiz | Number sense: bigger/smaller, tens, counting by 2s |
| 4 | Transfer | Number Run | Collect even numbers, avoid odds |
| 5 | Checkpoint | Quiz | Fractions + number sense mixed |
| 6 | Reason | Quiz | "Why?" — fraction comparison reasoning, incl. a common misconception (1/3 > 1/2?) |
| 7 | Multi-step | Puzzle | Build the quarters family 1/4→4/4, then answer how many quarters make 3/4 |
| 8 | Challenge | Number Run | Multiples of 3, faster falls |
| 9 | Review | Quiz | Mixed review of the whole region |
| 10 | Mastery | Quiz + Guardian | Mixed challenge vs the Number Guardian (HP bar, one hit per correct answer) |

Each stage varies at least two dimensions (objective, layout, interaction,
content set) — never just a different number (doc §6.4).

### Characters & art (v1.1 — all drawn, no code art)

Explorer (customizable: 6 outfit colours + cat/owl/fox pet), NOVA guide
(explains, hints, celebrates), Professor Quill (intro), Number Guardian
(stage 10). All art is **drawn PNG images** under `art/` (59 files):
`art/ui/` (drawn buttons with normal + pressed states, lock icon, card
panel), `art/characters/` (Explorer, NOVA, Quill, Guardian, 3 pets),
`art/kingdoms/` (12 distinct portal medallions), `art/items/` (coin,
stars, hearts, gem, fraction pies), `art/backgrounds/` (menu, hub,
Number Forest). Every button is a `TextureButton` via `ArtFactory`
(`scripts/ui/art_factory.gd`); text is rendered on top of the drawn
buttons in AR/EN (never baked into the images). No `Button` nodes and no
code-drawn shapes remain — `tools/verify_slice.gd` asserts both.

### Audio & accessibility

Procedural SFX only (correct / wrong-gentle / hint / unlock / reward /
click) synthesized in `AudioService` — no audio files. Music toggle (soft
generated loop), sound toggle, reduced-motion option, larger-text option,
large touch targets. No punishment: wrong answers get gentle feedback +
retry; hints cost stars, never progress.

### Parent gate

PIN-gated placeholder screen (default PIN **1234** — change this before any
real release): daily time-limit slider, quiet-hours toggle. Local only; no
backend, no purchases.

## How to run

```sh
# Needs Godot 4.7.1 (~/godot-bin/Godot_v4.7.1-stable_linux.x86_64)
godot --headless --editor --path . --import   # import, exit 0
godot --headless --path . -s tools/verify_slice.gd   # verification suite
godot --path .                                # play (editor or exported)
```

Android debug APK: push to GitHub and run the manual
`.github/workflows/build-apk.yml` workflow (Godot 4.7.1 + export templates +
ETC2/ASTC). No keystore/secrets in this repo — AAB signing comes later.

## Verification (2026-11-30, this machine)

- Headless import: **exit 0, no script errors**
- `tools/verify_slice.gd`: **175 passed, 0 failed** — everything from
  v1.0 (content validation, locale completeness AR+EN 219 keys, save/load
  round-trip, star/coin/unlock logic, contract methods on all 3 templates,
  scripted playthroughs: quiz perfect 4/4, quiz retry path, puzzle 4/4 +
  wrong-drop rejection, number run 6/6 evens, all 10 scenes instantiate,
  hub shows 12 portals, all 5 characters draw, audio SFX calls clean)
  PLUS v1.1: all 59 drawn PNGs exist on disk, ArtFactory loads character /
  portal / pie textures, hub shows 12 drawn portal medallions, every
  character has a drawn texture, and a source scan proves no plain
  `Button`, no `_draw()` vector art and no `StyleBoxFlat` (outside the
  documented ArtFactory card fallback) remain in game code.
- Headless boot smoke: stages s01 (quiz), s02 (puzzle), s04 (number run),
  s10 (guardian) all boot to `state=running`, exit 0, no script errors.

## Project layout

```
project.godot  export_presets.cfg  icon.svg
data/  l10n.json  kingdoms.json  kingdoms/math/region01.json
fonts/  NotoSansArabic-Regular.ttf  NotoSansArabic-Bold.ttf
scenes/  boot/  menus/  hub/  kingdoms/  minigames/  parent/
scripts/  core/ (Save/Locale/Audio/Content/Progress/SceneRouter/AppState)
          minigames/ (base + quiz + puzzle + number_run + result)
          ui/ (UiKit, CharacterArt, ArtFactory, screens)
art/  ui/ (drawn buttons, lock, card)  characters/  kingdoms/ (12 portals)
      items/ (coin, stars, hearts, gem, pies)  backgrounds/
tools/  verify_slice.gd  smoke_stage.gd
.github/workflows/build-apk.yml
CONTRACT.md  README.md
```

## What's next (NOT in this slice)

- **Phase E — content**: regions 2–10 of Math, then the other 11 kingdoms
  (1,200 stages total), more templates (Racing, Simulation, Detective,
  Builder…), skill graph / adaptive learning (KNV-07)
- **Phase F — online & family**: backend, accounts/sync, safe multiplayer,
  subscriptions/payments, real parent dashboard, analytics — all
  adult-gated and store-compliant
- Store work: signed AAB (needs a keystore — create after the repo exists),
  Play listing, privacy policy, closed testing

## What Meso still needs to do

1. The repo already exists: **`futuretechlc-pixel/Knowverse`**, branch
   **`muse/knowverse-slice-1`** — the slice + v1.1 drawn art are pushed
   there (code via the API; the 59 PNGs are uploaded via the browser, like
   Flappy/Rady, because the API rejects binary files).
2. Confirm the default parent PIN (1234) is acceptable as a placeholder,
   and the age-7–9 default difficulty for Region 1.

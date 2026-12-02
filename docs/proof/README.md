# Slice 1 proof — clean captures (2026-12-02 19:09 EET)

Living-hub captures after the sprite-sheet line fix: `01_idle.png`,
`02_run.png`, `03_chest.png` (720x1280) + `living_hub_10s.mp4`
(10 s cut of the 59.2 s recording, starting on the hub — the first
hub frame is at 10.8 s, so the black + Godot splash boot is cut off;
the full recording was too big for one text push). Each file here is
the base64 of the original (`*.b64` — decode with `base64 -d`)
because the connector is text-only.

Verified clean: pure-white kingdom cards (no checkerboard), title clear
of the sun, no outlines around NOVA / the Explorer, no 1px separator
lines (the sheet slices now use the measured strip bounds — the old
uniform grid rendered the sheets' row separators as lines at y=263
and y=432 in 02_run), all 12 portals reachable (scroll fits 2 rows).
02_run now shows the true run pose (the capture taps empty strip).
Verify 1,765/1,765, 0 failed.

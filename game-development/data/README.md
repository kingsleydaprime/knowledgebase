---
lesson: false
---

# Game development data

Files the game-building subjects download. They're made by `scripts/diagrams/gamedev.py`, so the level the lessons draw and the level you play are the same.

| File | What's in it | First used in |
|---|---|---|
| `level1.txt` | Rooftop Runner's level: 40 columns × 11 rows of 32 px tiles. `#` rooftop, `.` empty, `P` Ada's start, `*` puff-puff, `G` goat, `F` flag. | [[game-development/libraries/canvas-threejs/06-the-level-as-a-grid/index\|The Level as a Grid]] |
| `ada-sheet.svg` | Ada's sprite sheet: 6 columns × 4 rows of 32 × 32 frames. Rows: idle (2 frames), run (6), jump (1), fall (1). | [[game-development/libraries/canvas-threejs/11-sprites-and-animation/index\|Sprites and Animation]] |

Download one with, for example:

```bash
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/level1.txt
```

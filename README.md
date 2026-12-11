# AI Music Video — "Photo Lantern"

**Artist:** Garayev Mekan

A vertical (9:16) music video made entirely with generative AI: **ChatGPT** for keyframe images, **Google Flow (Veo)** for video, and **Claude Code** as the project architect and editor (prompt system, pipeline, ffmpeg montage). The clip is assembled from 8‑second generated segments with one consistent main character, two backing dancers and a tecktonik / electro‑dance choreography, plus a night‑city motorcycle sequence.

| Dance (tecktonik) | Motorcycle scene |
|:---:|:---:|
| ![dance preview](docs/preview_dance.gif) | ![moto preview](docs/preview_moto.gif) |

**Latest version:** [`renders/final/clip_v12.mp4`](renders/final/clip_v12.mp4) (0:50 — moto intro + first chorus dance) · All renders: [`renders/final/`](renders/final/) · Track: [`audio/photo-lantern.mp3`](audio/photo-lantern.mp3)

## What this project shows

- **Character consistency across generations.** The model has no memory between segments, so every prompt carries the full character "bible": face reference, age, hair, outfit, position in frame. The same face reference (`references/face.jpg`) is attached to every generation.
- **Continuity between 8‑second segments.** Each new segment starts from the last frame of the previous one (Extend / Frames to Video), so cuts are seamless.
- **Choreography by timestamp.** Dance prompts describe a new move for every second (`0-1s`, `1-2s`, ...) to avoid the typical AI‑video failure modes: slow motion, idle poses, arms glued to the body.
- **Keyframe pipeline for the motorcycle scenes.** Start / end frames are generated as images first, then interpolated with Frames to Video.
- **A shared negative prompt** against text, watermarks, extra people, broken hands and static poses.

## Pipeline

```
character refs ──► keyframe images ──► Flow (Veo) 8s segments ──► last frame ──► next segment
                                                    │
                                                    ▼
                                  ffmpeg: trim ► concat ► 1080x1920 ► + audio
```

1. Write the segment prompt in `prompts/` (full character description + per‑second choreography + negative prompt).
2. Generate in Google Flow with `references/face.jpg` as an ingredient.
3. Pick the best take, extract its last frame: `scripts/last_frame.sh`.
4. Generate the next segment from that frame.
5. Trim and join segments, put the track on top: `scripts/trim.sh`, `scripts/concat.sh`.

## Repository layout

```
prompts/
  dance/        dance segment prompts (segments_01-02.md, ...)
  moto/         motorcycle scene prompts (scene_01.md, scenes_02-06.md)
references/     character references: hero face & full body, two dancers
audio/          the track "Photo Lantern"
frames/         start / end / last frames used for Frames to Video and Extend
renders/final/  finished versions of the clip
scripts/        ffmpeg helpers (last frame, trim, concat, preview GIF)
docs/           README previews
CLAUDE.md       project brief: characters, style, rules for every prompt
```

Not in the repo (kept locally, see `.gitignore`): raw Flow generations, intermediate edits and old versions.

## Tools

| Tool | Role |
|---|---|
| ChatGPT | character references and keyframe images |
| Google Flow (Veo) | video generation, 8‑second segments |
| Claude Code | project architecture, prompt system, editing via ffmpeg |
| ffmpeg | trimming, joining, encoding to 1080x1920 |

## Notes

The track "Photo Lantern" and the main character's face belong to the artist **Garayev Mekan**, who gave permission to use both in this video and to share them publicly. All other people in the video are AI‑generated.

# AI Music Video — "Kimdir"

**Artist:** Maksat Garaýew · **Song:** Kimdir · **Video, AI production & editing:** Anvar Sharipov

A vertical (9:16) music video made entirely with generative AI: **ChatGPT** for keyframe images, **Google Flow (Veo)** for video, and **Claude Code** as the project architect and editor (prompt system, pipeline, ffmpeg montage). The full 3:29 track is built from short generated segments around one idea — "one day from dawn to the party": a sunrise sport montage, daytime motorcycle rides through the city, desert, mountains and seaside, a sunset, neon night rides, and dances with two girls at a party.

**Status:** the full clip is in production — see the scenario in [`prompts/scenario.md`](prompts/scenario.md). Finished so far, **1:49 of 3:29**: [watch the clip](renders/clean/kimdir_0000-0149_NO_ADS_web.mp4).

**MG5 drink ad (separate videos):** [1:11 version](renders/ad_mg5/ad_mg5_long_v12_web.mp4) with ten different spots over the clip (Alabai, treasure of Nisa, dragon, meteor, Akhal-Teke horse, ocean, Darvaza, city lights, New Year fireworks, transformer) and a [19 s version](renders/ad_mg5/ad_mg5_final_v5.mp4).

| Warm‑up: dance | Warm‑up: motorcycle |
|:---:|:---:|
| ![dance preview](docs/preview_dance.gif) | ![moto preview](docs/preview_moto.gif) |

Warm‑up renders (v1–v12, a test run before the real scenario): [`renders/final/`](renders/final/) · Track: [`audio/photo-lantern.mp3`](audio/photo-lantern.mp3)

## What this project shows

- **Character consistency across generations.** The model has no memory between segments, so every prompt carries the full character "bible": face reference, age, hair, outfit, location. The same face reference (`references/face.jpg`) is used for every keyframe.
- **Continuity between 8‑second segments.** Each new shot inside a scene starts from the last frame of the previous one (Frames to Video), so cuts are seamless.
- **Editing to the beat.** Short 1–3 s shots cut on the beat (~83 BPM), whip transitions and flashes on strong beats, real‑time motion (no slow motion).
- **Keyframe pipeline.** Start / end frames are generated as images first, then animated with Frames to Video.
- **Inline negative prompts** (Flow has no negative field) against text, watermarks, extra people, broken hands and static poses.

## Pipeline

```
scenario ──► keyframe images (ChatGPT) ──► Flow (Veo) 8s segments ──► last frame ──► next segment
                                                    │
                                                    ▼
                                  ffmpeg: trim ► concat ► 1080x1920 ► + audio ► title card
```

## Repository layout

```
prompts/
  scenario.md   the artist's scenario mapped to the track timeline
  scenes/       prompts for each scene of the clip
  warmup/       prompts from the warm-up test run
references/     character references
audio/          the track
frames/         start / end / last frames used for Frames to Video
renders/final/  finished versions of the clip
renders/clean/  the current clip without ads
renders/ad_mg5/ finished versions of the MG5 ad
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

## Credits

- **Artist / song / scenario:** Maksat Garaýew — "Kimdir"
- **Video, AI production & editing:** Anvar Sharipov — +993 61 30 43 56

The track "Kimdir" and the main character's face belong to the artist **Maksat Garaýew**, who gave permission to use both in this video and to share them publicly. All other people in the video are AI‑generated.

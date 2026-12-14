# Танец v2: сегменты 1–4 (по 8 сек), формат 9:16

Почему v2: старый танец (`clip_v1.mp4`) — это один кусок ~18 сек, повторённый по кругу, и студия светлая, без неона. Новый танец идёт сразу после сцены 6 (герой входит в дверь в свет и дым), поэтому студия тёмная, с неоном и дымом, а в каждом сегменте СВОИ движения — ни одно не повторяется.

Порядок:
1. Стартовый кадр сегмента 1 — в ChatGPT. Референсы: `references/face.jpg`, `references/hero_fullbody.png`, `references/girl_dark.png`, `references/girl_blonde.png`.
2. Сегмент 1 — Flow, Frames to Video, start = этот кадр.
3. Сегменты 2–4 — Extend от предыдущего (или Frames to Video от последнего кадра: `scripts/last_frame.sh`).
4. Во Flow нет поля для негатива — он внутри каждого промпта строкой `Avoid:`.

---

## Стартовый кадр (ChatGPT) → `frames/dance-v2-start.png`

```
Vertical 9:16 cinematic photo. A dark dance studio at night: black walls, a warm wooden floor, soft overhead light, glowing blue and purple neon light strips on the walls, thick haze in the air lit by the neon. In the center foreground an Asian man around 30 with short dark hair and light stubble, serious intense look (use the face from the first reference image), wearing a black leather jacket over a black t-shirt, straight blue jeans and black sneakers. Slightly behind him on the left a young woman with dark hair in a high bun, on the right a young woman with blonde hair in a high bun (use the two women reference images), both wearing black leather biker jackets, loose blue jeans and white sneakers. All three stand in a sharp, low, wide starting dance pose, knees bent, arms extended diagonally, ready to explode into movement. Static camera at chest height, full bodies of all three in frame. Cinematic lighting, high detail, sharp faces, realistic photo.
Avoid: daylight, bright grey studio, crop tops, text, letters, logo, watermark, mirrors with reflections, extra people, extra fingers, deformed faces.
```

---

## Сегмент 1 — взрыв (вход в бит)

```
Vertical 9:16 music video. Dark dance studio at night, black walls, wooden floor, glowing blue and purple neon strips, thick haze lit by the neon, neon flashes on the beat.
In the center foreground the same Asian man around 30 with short dark hair and light stubble (same face as the start frame), black leather jacket over a black t-shirt, straight blue jeans, black sneakers. Slightly behind him on the left the dark-haired woman and on the right the blonde woman, both with hair in high buns, black leather biker jackets, loose blue jeans, white sneakers.
All three explode into a FAST hard-hitting tecktonik / electro dance in perfect sync, like a viral TikTok trend, a new move on every beat:
0-1s: both arms shoot up above the head and snap down into a wide horizontal line.
1-2s: fast rotating wrists at shoulder height while the torso tilts left and right.
2-3s: big jump to the side landing in a deep wide stance, one arm cutting diagonally down.
3-4s: rapid chest pops with elbows flaring out sharply.
4-5s: arms cross in front of the face and burst out wide, quick hop forward.
5-6s: alternating arm windmills over the head while stepping side to side.
6-7s: sharp shoulder isolations with hands framing the face.
7-8s: quick spin and freeze in a low diagonal pose, one arm stretched high.
The women move as big and as fast as the man, flexible and powerful. Serious focused faces. Static camera at chest height, full bodies of all three in frame. Cinematic, high detail, real-time speed.
Avoid: daylight, bright grey studio, crop tops, repeating the same move, standing still, stiff movements, slow motion, static pose, text, subtitles, watermark, logo, extra people, distorted hands, extra fingers, deformed faces.
```

---

## Сегмент 2 — волны и вращения

Старт: Extend от дубля `80408c6b` во Flow, или Frames to Video со start = `frames/dance-v2-seg01-last.png` (все трое в низкой стойке, герой на колене).

```
Vertical 9:16 music video, continuation of the same shot. Dark dance studio at night, black walls, wooden floor, blue and purple neon strips, haze, neon flashes on the beat.
The same Asian man around 30 with short dark hair and light stubble (same face as the start frame), black leather jacket over a black t-shirt, straight blue jeans, black sneakers, in the center; behind him on the left the same dark-haired woman and on the right the same blonde woman, both with high buns, black leather biker jackets, loose blue jeans, white sneakers. All three keep dancing in sync with completely NEW moves:
0-1s: all three explode up from the low kneeling stance with a jump, arms flung wide.
1-3s: full-body waves rolling from the fingertips of one arm through the chest to the other arm, twice, fast.
3-4s: fast wrist twirls traveling down from above the head to the knees while bouncing.
4-6s: all three spin 360 degrees and land facing the camera with a sharp arm snap, then spin again the other way.
6-8s: fast running man footwork in place with arms pumping hard, ending in a sharp pose with both arms pointing diagonally up.
The women add flexible body rolls and a backbend. All three stay in frame the whole time, the women never leave. Serious focused faces. Static camera at chest height, full bodies in frame. Cinematic, high detail, real-time speed.
Avoid: repeating previous moves, people leaving the frame, standing still, stiff movements, slow motion, static pose, daylight, text, subtitles, watermark, logo, extra people, distorted hands, extra fingers, deformed faces.
```

---

## Сегмент 3 — герой выходит вперёд (Extend)

```
Vertical 9:16 music video, continuation of the same shot. Dark dance studio at night, black walls, wooden floor, blue and purple neon strips, haze, strobe flashes on the beat.
The same Asian man around 30 (same face), black leather jacket, black t-shirt, straight blue jeans, black sneakers, steps forward toward the camera and dances a solo: sharp angular arm hits, elbows snapping at 90 degrees, fast hand rolls in front of his chest, a quick knee drop and bounce back up. Behind him the same dark-haired and blonde women with high buns, black leather biker jackets, loose blue jeans, white sneakers, dance in mirror symmetry to each other: big arm sweeps, hip sways, fluid body waves. At 6-8s he steps back into the line and all three hit a sharp synchronized pose. The camera slowly pushes in from full body to knees-up and back out. Cinematic, high detail, real-time speed.
Avoid: repeating previous moves, standing still, stiff movements, slow motion, static pose, daylight, text, subtitles, watermark, logo, extra people, distorted hands, extra fingers, deformed faces.
```

---

## Сегмент 4 — финал трио (Extend)

```
Vertical 9:16 music video, continuation of the same shot. Dark dance studio at night, black walls, wooden floor, blue and purple neon strips, haze, neon flashes on every beat.
The same Asian man around 30 (same face), black leather jacket, black t-shirt, straight blue jeans, black sneakers, in the center; the same dark-haired and blonde women with high buns, black leather biker jackets, loose blue jeans, white sneakers, on both sides. All three dance the most energetic part, NEW moves:
0-2s: jumping jacks with arms slicing in sharp X shapes.
2-4s: canon wave: the left woman, then the man, then the right woman hit the same arm move one after another.
4-6s: fast low squats with arms whipping around the body.
6-8s: all three slide together into a tight line, hit three sharp poses on three beats and freeze, breathing hard, looking into the camera.
Static camera at chest height, full bodies in frame. Cinematic, high detail, real-time speed.
Avoid: repeating previous moves, standing still, stiff movements, slow motion, static pose, daylight, text, subtitles, watermark, logo, extra people, distorted hands, extra fingers, deformed faces.
```

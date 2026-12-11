# Мотоцикл: сцены 2–6 (по 8 сек), формат 9:16

Общий порядок для каждой сцены:
1. Сгенерировать **стартовый кадр** (картинка). Референсы: `references/face.jpg` (лицо) + `frames/moto-start.png` (тот же мотоцикл, куртка, стиль).
2. **Frames to Video**: стартовый кадр → промпт видео (конечный кадр не обязателен).
3. Во Flow нет поля для негатива — добавлять в конец промпта видео строкой `Avoid: ...` (список ниже). Для картинок в ChatGPT — так же, последней строкой.
   Список для всех сцен:
```
text, subtitles, watermark, logo, extra people, distorted hands, extra fingers, deformed face, deformed motorcycle, extra wheels, helmet
```

Общее описание героя (уже вписано в каждый промпт):
Asian man around 30, short dark hair, light stubble, black leather biker jacket, black t-shirt, straight blue jeans, black boots, black sport motorcycle with gold front forks.

---

## Сцена 2 — вид сбоку, скорость

**Кадр:**
```
Vertical 9:16 cinematic photo. Night city street in the rain, wet asphalt reflecting blue and purple neon. Side view, low camera at wheel height: an Asian man around 30 with short dark hair and light stubble (use the reference face) rides a black sport motorcycle with gold front forks, leaning slightly forward, face in profile turned a little toward the camera. Black leather biker jacket, black t-shirt, blue jeans, black boots. Strong motion blur in the background, water spraying from the wheels. Cinematic lighting, high detail, realistic photo.
```

**Видео:**
```
Vertical 9:16 cinematic music video shot. The camera tracks alongside the motorcycle from the side at wheel height, moving at the same speed. The rider speeds down the rainy neon street, water sprays from the wheels, neon signs streak past in the background with motion blur. At the end he turns his head and looks into the camera. Smooth tracking shot, realistic motion, no slow motion.
```

---

## Сцена 3 — тоннель со светом

Статус: следующая к генерации (после clip_v4_moto = сцены 1–2).
Референсы для кадра: `references/face.jpg` + `frames/moto-start.png` (тот же мотоцикл с золотой вилкой и та же куртка).
Склейка: в клипе брать ~4–5 сек, лучший момент — пролёт мимо камеры, на нём резкий переход в сцену 4.

**Кадр:**
```
Vertical 9:16 cinematic photo. A long modern city tunnel at night, rows of bright blue and purple LED light strips running along the walls and ceiling toward a vanishing point, wet glossy road reflecting the lights. Front view, camera low at headlight height: an Asian man around 30 with short dark hair and light stubble, serious focused look straight into the camera (use the reference face), no helmet, rides a black sport motorcycle with gold front forks straight toward the camera, headlight on. He wears a black leather biker jacket with rain drops on it, black t-shirt, straight blue jeans, black boots. Blue and purple light streaks reflect on the motorcycle fairing and the leather jacket. Cinematic lighting, high detail, sharp face, realistic photo. No signs, no text anywhere.
```

**Видео (Frames to Video, стартовый кадр = картинка выше; негатив уже внутри промпта — во Flow нет отдельного поля):**
```
Vertical 9:16 cinematic music video shot. Inside a long night tunnel lined with blue and purple LED light strips on clean bare walls, an Asian man around 30 with short dark hair and light stubble (same face as the start frame), bare head with no helmet, in a black leather biker jacket, black t-shirt, blue jeans and black boots, rides a black sport motorcycle with gold front forks and exactly two wheels fast toward the camera. He is the only person in the tunnel. The camera moves backward in front of him at the same speed, keeping his serious face sharp, natural and clearly visible while the light strips rush past and flicker over his face and the motorcycle in a fast rhythm. His hands grip the handlebars naturally. In the last two seconds he twists the throttle, the motorcycle surges forward and roars past very close to the camera, filling the frame with light streaks and motion blur. Fast, energetic, real-time speed, realistic motion.
Avoid: text, letters, signs, subtitles, watermark, logo, helmet, extra people, extra wheels, deformed motorcycle, distorted hands, extra fingers, deformed face, slow motion.
```

---

## Сцена 4 — крупный план: руки и лицо

Кадр готов: `frames/scene-4.png` (правая рука на газу, вид сбоку-сзади, спидометр, золотая вилка).

**End frame (ChatGPT, референсы: `references/face.jpg` + `frames/scene-4.png`) → `frames/scene-4-end.png`:**
```
Vertical 9:16 cinematic close-up photo, same night rain scene and same lighting as the second reference image. Three-quarter front view close-up of the rider on a black sport motorcycle: an Asian man around 30 with short dark hair and light stubble (use the face from the first reference image exactly), bare head with no helmet, wet hair moving in the wind, serious intense look straight ahead past the camera. He wears a wet black leather biker jacket with a silver zipper over a black t-shirt. His right hand in the jacket sleeve is on the throttle at the bottom edge of the frame, the wet windscreen and mirror of the motorcycle partly visible in the foreground. Rain drops on his face and jacket, blue and purple neon reflections sliding across his face, neon city lights blurred into bokeh in the background. Shallow depth of field, cinematic lighting, high detail, sharp face, realistic photo.
Avoid: text, letters, logo, watermark, helmet, gloves, extra people, extra fingers, deformed face.
```

**Видео (Frames to Video: start = `frames/scene-4.png`, end = `frames/scene-4-end.png`):**
```
Vertical 9:16 cinematic music video shot. Night, rain. Close-up from the side: a man's right hand in a wet black leather jacket sleeve grips the throttle of a black sport motorcycle and twists it hard, the blue speedometer needle jumps up, rain drops tremble on the handlebar and the mirror. Then the camera smoothly rises and arcs forward around the handlebar to the rider's face in a three-quarter front view: an Asian man around 30 with short dark hair and light stubble, bare head with no helmet, black leather biker jacket over a black t-shirt, serious intense look straight ahead, rain drops and blue and purple neon lights sliding across his face, wind moving his wet hair. The motorcycle is moving fast, neon lights blur in the background. He is the only person in the shot. Natural hand with five fingers. Shallow depth of field, cinematic lighting, real-time speed, one continuous smooth camera move, realistic motion.
Avoid: text, letters, logo, watermark, subtitles, helmet, gloves, extra people, distorted hands, extra fingers, deformed face, slow motion, cut, morphing.
```

---

## Сцена 5 — сверху, перекрёсток

**Кадр:**
```
Vertical 9:16 cinematic aerial photo. Top-down drone view of a wet night city intersection glowing with blue and purple neon reflections, a single black sport motorcycle with its headlight on leaning into a sharp turn, the rider in a black leather jacket. Light trails from the headlight, rain on the asphalt. Cinematic, high detail, realistic photo.
```

**Видео:**
```
Vertical 9:16 cinematic music video shot. Drone shot from above: the motorcycle leans into a fast turn at a neon-lit wet intersection, leaving a light trail. The drone follows it, then slowly rises higher revealing the glowing night city with rain. Smooth drone movement, realistic motion, no slow motion.
```

---

## Сцена 6 — остановка у студии (переход к танцу)

**Кадр:**
```
Vertical 9:16 cinematic photo. Night street in the rain in front of a dance studio entrance with a glowing purple neon sign "DANCE" above the door. An Asian man around 30 with short dark hair and light stubble (use the reference face) has just stopped a black sport motorcycle with gold front forks at the curb, sitting on it, looking at the door. Black leather biker jacket, black t-shirt, blue jeans, black boots. Wet asphalt with neon reflections, light haze. Cinematic, high detail, realistic photo.
```

**Видео:**
```
Vertical 9:16 cinematic music video shot. The rider turns off the engine, the headlight goes out. He gets off the motorcycle, fixes his leather jacket, looks into the camera with a slight confident smile and walks to the dance studio door under the purple neon sign. He opens the door, bright light and haze pour out. The camera follows him from behind. Cinematic lighting, realistic motion.
```

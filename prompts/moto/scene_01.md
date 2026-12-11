# Сцена: герой на мотоцикле (8 сек), формат 9:16

Порядок во Flow:
1. Сгенерировать **Кадр 1** и **Кадр 2** как картинки (в ChatGPT), в обоих загрузить `references/face.jpg` как референс лица.
2. Выбрать лучшие варианты, скачать.
3. Режим **Frames to Video**: Кадр 1 = start frame, Кадр 2 = end frame, вставить промпт видео.

---

## Кадр 1 (start frame): стоит на мотоцикле

```
Vertical 9:16 cinematic photo. Night city street with wet asphalt reflecting blue and purple neon signs, light haze.
A confident Asian man around 30, short dark hair, light stubble, serious intense look (use the reference face), sits on a black sport motorcycle, engine running, both hands on the handlebars, looking straight into the camera.
He wears a black leather biker jacket, black t-shirt, straight blue jeans and black boots.
Low camera angle from the front, three-quarter view of the motorcycle, headlight on. Cinematic lighting, high detail, sharp face, realistic photo.
```

## Кадр 2 (end frame): едет по улице

```
Vertical 9:16 cinematic photo. The same night city street with wet asphalt reflecting blue and purple neon signs, light motion blur in the background.
The same Asian man around 30, short dark hair, light stubble (use the reference face), rides a black sport motorcycle fast down the street, leaning slightly forward, hair and leather jacket moving in the wind, confident focused look.
He wears a black leather biker jacket, black t-shirt, straight blue jeans and black boots.
Camera tracking alongside him from the side-front at handlebar height, face clearly visible. Cinematic lighting, high detail, sharp face, realistic photo.
```

---

## Видео (Frames to Video, 8 сек)

```
Vertical 9:16 cinematic music video shot. Night city street in the rain, wet asphalt with blue and purple neon reflections, raindrops sparkling in the headlight.
The man in the black leather biker jacket sits on a black sport motorcycle with the headlight on, looks into the camera with a serious look, then twists the throttle and pulls away straight toward the camera. The motorcycle accelerates down the street, the camera moves backward in front of him at the same speed (leading shot), keeping his face clearly visible. Neon lights and city lights streak past with motion blur, rain spray from the wheels, his jacket flutters in the wind.
Smooth camera movement, realistic motion, cinematic lighting, high detail, no slow motion.
```

**Negative:**
```
text, subtitles, watermark, logo, extra people, distorted hands, extra fingers, deformed face, deformed motorcycle, extra wheels
```

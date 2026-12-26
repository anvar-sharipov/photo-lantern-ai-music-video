"""Long MG5 ad (1:11.1): the 0:00-1:03 cut of the music video with MG5 spots, fireworks on the last phrase of the song,
then, after the music, the "Transformer" spot with its own real sound (scripts/make_transformer_mg5.py).
The clean video without ads (renders/clean/, renders/edits/) is only read, never written.
Usage: python scripts/build_ad_mg5_long.py [OUT.mp4]    (first run scripts/build_ad_mg5.sh once: it makes tmp/1, 3, 5.mp4)
All numbers are frames at 24 fps on the song timeline; the picture replaces the clip, so the song and the lip sync never move."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

OUT = sys.argv[1] if len(sys.argv) > 1 else "renders/ad_mg5/ad_mg5_long_v13.mp4"
T, L, RAW = "renders/ad_mg5/tmp/", "renders/ad_mg5/tmp_long/", "renders/raw/ad_mg5/"
EDITS = [f"renders/edits/{p}.mp4" for p in ("part01_dawn_sport_v7", "part02_city", "part03_chorus1", "part04_sunset")]
ROT = RAW + "AD2m_take1_9d0eac69.mp4"
ALABAY = L + "alabay.mp4"   # scripts/make_alabay_mg5.py; up to v11 the first shot was ad 1, New Year, two tastes: (0, 104, T + "1.mp4")
NISA = L + "nisa.mp4"       # scripts/make_nisa_mg5.py; up to v10 this place had ad 2, bottle rotation: (180, 276, T + "3.mp4")
DARVAZA = L + "darvaza.mp4" # scripts/make_darvaza_mg5.py
METEOR = L + "meteor.mp4"   # scripts/make_meteor_mg5.py
CITY = L + "city.mp4"       # scripts/make_city_mg5.py
HORSE = L + "horse.mp4"     # scripts/make_horse_mg5.py
DRAGON = L + "dragon.mp4"   # scripts/make_dragon_mg5.py; spots inside the clip are silent, only the song is heard
OCEAN = L + "ocean.mp4"     # scripts/make_ocean_mg5.py
OUTRO, OUTRO_N, OUTRO_SOUND = L + "transformer.mp4", 104, RAW + "TR_take1_45bc472a.mp4"
CREDIT, CARD, CARD_N = L + "credit.png", L + "endcard.mp4", 48   # scripts/make_credit_mg5.py; v12 is the same ad without the credit
ENC = "-c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p -r 24".split()
os.makedirs(L, exist_ok=True)

def ff(*a):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], check=True)

def clip(a, b, out):
    """Clip frames a..b of the song timeline (the joined parts run one frame early, hence -1)."""
    ff("-i", L + "base.mp4", "-i", CREDIT, "-an", "-filter_complex",
       f"[0]trim=start_frame={a-1}:end_frame={b-1},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos[c];[c][1]overlay=0:0,setsar=1,format=yuv420p",
       "-frames:v", b - a, *ENC, out)

def spot(src, a, b, n, at, nick_y, out, punch=.05, flash=True):
    """Source frames a..b fitted into n frames, zoom punch on every beat of the song (at = song frame), white flash in, nick."""
    z = f"1.02+{punch}*exp(-0.25*mod(on+{at}\\,17.28))"
    ff("-i", src, "-i", T + "nick.png", "-an", "-filter_complex",
       f"[0]trim=start_frame={a}:end_frame={b},setpts=(PTS-STARTPTS)*{n/(b-a):.5f},fps=24,tpad=stop=6:stop_mode=clone,"
       f"scale=2160:3840:flags=lanczos,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=24,unsharp=5:5:0.5[m];"
       f"[m][1]overlay=0:{nick_y}" + (",fade=t=in:st=0:d=0.2:color=white" if flash else "") + ",setsar=1,format=yuv420p",
       "-frames:v", n, *ENC, out)

# start | end | what
S = [(0, 104, ALABAY),                                             # the bark on the third beat
     (104, 180, clip),                                             # fists, "Gayt" kick
     (180, 265, NISA),                                             # the doors of the treasure chamber
     (265, 387, clip),                                             # bag, push-up, second kick
     (387, 481, DRAGON),                                           # the kick wakes the dragon up
     (481, 657, clip),                                             # sunglasses, ride, side ride
     (657, 728, METEOR),                                           # the same avenue: the bottle lands
     (728, 864, clip),                                             # past the camera, desert
     (864, 946, HORSE)]                                            # the desert -> Akhal-Teke
S += [(946, 1024, clip),                                       # sea wave
      (1024, 1098, OCEAN),                                        # the wave -> hand of the ocean
      (1098, 1148, clip),                                          # bridge from above
      (1148, 1232, DARVAZA),                                       # night, the burning crater
      (1232, 1302, clip),                                          # sunset, glasses off
      (1302, 1388, CITY),                                          # he looks at the city -> the lights go on
      (1388, 1506, clip),                                          # both singing shots
      (1506, 1603, T + "5.mp4")]                                   # ad 3 fireworks, untouched, the song ends here

# the parts joined frame by frame: timestamps are renumbered, otherwise every joint shifts the picture by a frame
with open(L + "base.txt", "w") as f: f.writelines(f"file '{os.path.abspath(p).replace(os.sep, '/')}'\n" for p in EDITS)
ff("-f", "concat", "-safe", 0, "-i", L + "base.txt", "-an", "-vf", "fps=24,setpts=N/24/TB", *ENC[:3], 10, *ENC[4:], L + "base.mp4")

files, jobs = [], []
for i, (a, b, w) in enumerate(S):
    assert i == 0 or a == S[i-1][1], "gap in the timeline"
    p = w if isinstance(w, str) else f"{L}{i:02d}.mp4"
    files.append(p)
    if w is clip: jobs.append((clip, (a, b, p)))
    elif isinstance(w, tuple): jobs.append((spot, (w[0], w[1], w[2], b - a, a, w[3], p)))
with ThreadPoolExecutor(3) as ex:
    for f in [ex.submit(f, *a) for f, a in jobs]: f.result()

files += [OUTRO, CARD]
k = len(files); end = S[-1][1] / 24; n = S[-1][1] + OUTRO_N + CARD_N
ff(*[x for p in files for x in ("-i", p)], "-i", "audio/photo-lantern.mp3", "-i", OUTRO_SOUND, "-filter_complex",
   "".join(f"[{i}:v]" for i in range(k)) + f"concat=n={k}:v=1:a=0[v];"
   f"[{k}:a]atrim=0:{end:.4f},afade=t=out:st={end-.2:.4f}:d=0.2,aformat=sample_rates=48000:channel_layouts=stereo[song];"
   f"[{k+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=4.5dB,alimiter=limit=0.9:level=0,afade=t=out:st=3.3:d=0.7,"
   f"apad,atrim=0:{(OUTRO_N+CARD_N)/24:.4f}[real];[song][real]concat=n=2:v=0:a=1[a]",
   "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", 19, "-maxrate", "11M", "-bufsize", "22M", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", 24,
   "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,nb_frames,duration", "-of", "compact", OUT],
                     capture_output=True, text=True).stdout, "expected frames:", n)

#!/usr/bin/env python3
"""Rohschnitt Harun 15 (DE) – Vorschau. Ton = geprüfte Dateien, Bild = abgenommene Clips.
Fehlende Einstellungen werden als Platzhalter-Karte gezeigt (klar markiert)."""
import os, subprocess, json

R = "/home/claude/boa-render/assets"
DE = f"{R}/de_nullfehler/folge15_harun"
HU = f"{R}/ar_nullfehler/folge15_harun/husary"
CL = "/mnt/user-data/uploads/15_Harun/clips"
FA = "/mnt/user-data/uploads/00_Familie_Bibliothek"
W = "/home/claude/cut/work"
os.makedirs(W, exist_ok=True)
GAP = 0.6
W_, H_, FPS = 1280, 720, 24

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())

def run(cmd):
    subprocess.run(cmd, check=True)

# Clips
C = {k: f"{CL}/harun15_{k}.mp4" for k in ["s1b_laternen", "s1d_zwei_wege", "s1f_zwei_laternen", "s2a_laternen_wind",
                                         "s2c_mond_waechst", "s3a_lager_schmuck", "s3c_laterne_ruhig", "s3d_lager_berg",
                                         "s4a_sturm_ruhe", "s4c_olivenbaeume", "s4d_tal_morgen", "s5c_tauben", "s6b_buch_stern"]}
F = {k: f"{FA}/{k}.mp4" for k in ["F02_ilyas_notizbuch", "F03_oma_zuhoeren_brille", "F04_brueder_decke",
                                  "F05_oma_haende_buch_funken", "F08_noah_gaehnt", "F10_ilyas_dua_hinten",
                                  "F12_noah_haende_mund", "F12_noah_pause_laecheln", "F13_zimmer_ruhig", "noah_zuhoeren_4s5"]}
KIDS = [F["noah_zuhoeren_4s5"], F["F04_brueder_decke"], F["F02_ilyas_notizbuch"]]

# s5g bauen: arabischer Teil aus ilyas.mp3 18.70–21.63 s + DE
s5g = f"{W}/s5g_final.wav"
run(["ffmpeg", "-v", "error", "-y", "-ss", "18.70", "-to", "21.63", "-i", f"{R}/ar_nullfehler/folge15_harun/ilyas.mp3",
     "-i", f"{DE}/s5g_de.mp3", "-filter_complex",
     "[0:a]aresample=44100,aformat=channel_layouts=mono[a];[1:a]aresample=44100,aformat=channel_layouts=mono[b];"
     "anullsrc=r=44100:cl=mono,atrim=0:0.4[s];[a][s][b]concat=n=3:v=0:a=1", s5g])

def a(name):
    return f"{DE}/{name}.mp3"
def h(*nums):
    return [f"{HU}/{n}.mp3" for n in nums]

# Segmente: (Bezeichnung, [Audio-Elemente], [Clips der Reihe nach], platzhalter-text oder None)
SEG = [
    ("s0", [a("s0a"), a("s0b"), a("s0c")], [F["F04_brueder_decke"]], "Eröffnung «Team» (Noah springt zum Regal) – fehlt"),
    ("s1a", [a("s1a")], [F["F05_oma_haende_buch_funken"], F["F04_brueder_decke"], F["F05_oma_haende_buch_funken"]], None),
    ("s1b", [f"{DE}/s1bA_final.mp3"] + h("019053") + [a("s1bB")], [C["s1b_laternen"]], None),
    ("s1c", [a("s1c")], [F["noah_zuhoeren_4s5"]], None),
    ("s1d", [a("s1dA")] + h("020029", "020030", "020031", "020032") + [a("s1dB")], [C["s1d_zwei_wege"]], None),
    ("s1e", [a("s1e")], [F["F02_ilyas_notizbuch"]], None),
    ("s1f", [a("s1fA")] + h("028034") + [a("s1fB"), a("s1g")], [C["s1f_zwei_laternen"]], None),
    ("s2a", [a("s2aA")] + h("020045", "020046") + [a("s2aB")], [C["s2a_laternen_wind"]], None),
    ("s2b", [a("s2b")], [F["F03_oma_zuhoeren_brille"]], None),
    ("s2c", [a("s2cA")] + h("007142") + [a("s2cB")], [C["s2c_mond_waechst"]], None),
    ("s2d", [a("s2d")], [F["F02_ilyas_notizbuch"]], None),
    ("s3a", [a("s3a")], [C["s3a_lager_schmuck"]], None),
    ("s3b", [a("s3b")], [F["F03_oma_zuhoeren_brille"]], None),
    ("s3c", [a("s3cA")] + h("020090") + [a("s3cB")], [C["s3c_laterne_ruhig"]], None),
    ("s3d", [a("s3d")], [C["s3d_lager_berg"]], None),
    ("s4a", [a("s4a")], [C["s4a_sturm_ruhe"]], None),
    ("s4b", [a("s4b")], [F["noah_zuhoeren_4s5"]], None),
    ("s4c", [a("s4c")], [C["s4c_olivenbaeume"]], None),
    ("s4d", [a("s4dA")] + h("007151") + [a("s4dB")], [C["s4d_tal_morgen"]], None),
    ("s5a", [a("s5a"), "PAUSE3"], [F["F12_noah_haende_mund"], F["F12_noah_pause_laecheln"]], None),
    ("s5b", [a("s5b")], [F["F03_oma_zuhoeren_brille"]], None),
    ("s5c", [a("s5cA")] + h("037120") + [a("s5cB")], [C["s5c_tauben"]], None),
    ("s5d", [a("s5d_hadith")], [], "s5d – Wüstenweg bei Morgengrauen (2× fehlgeschlagen) – fehlt"),
    ("s5e", [a("s5e"), a("s5f"), s5g], [F["F10_ilyas_dua_hinten"], F["F08_noah_gaehnt"]], None),
    ("s6a", [a("s6a")], [F["F13_zimmer_ruhig"]], "s6a – Kinder schlafen (F09) – fehlt, Ersatz: ruhiges Zimmer"),
    ("s6b", [a("s6b"), "END5"], [C["s6b_buch_stern"]], None),
]

# 1) Tonspur bauen
inputs, filt, labels = [], [], []
def add_sil(sec):
    i = len(labels)
    filt.append(f"anullsrc=r=44100:cl=mono,atrim=0:{sec}[z{i}]")
    labels.append(f"[z{i}]")
seg_times = []
t = 0.0
for name, auds, clips, ph in SEG:
    start = t
    for k, it in enumerate(auds):
        if it == "PAUSE3":
            add_sil(3.0); t += 3.0; continue
        if it == "END5":
            add_sil(5.0); t += 5.0; continue
        idx = len(inputs) // 2; inputs += ["-i", it]
        lab = f"[m{idx}]"
        filt.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=mono{lab}")
        labels.append(lab); t += dur(it)
        add_sil(GAP); t += GAP
    seg_times.append((name, start, t))
filt.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
audio = f"{W}/audio_de.wav"
run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "48000", audio])
total = dur(audio)

# 2) Bildspur: pro Segment Clips der Reihe nach, bei Bedarf Kinder-Zwischenschnitte, nie Standbild
pieces = []
def piece(src, ss, d, out, label=None):
    vf = f"scale={W_}:{H_}:force_original_aspect_ratio=decrease,pad={W_}:{H_}:(ow-iw)/2:(oh-ih)/2,fps={FPS},format=yuv420p"
    if label:
        vf += (f",drawbox=x=0:y=ih-70:w=iw:h=70:color=black@0.6:t=fill,"
               f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='{label}':fontcolor=yellow:fontsize=28:x=(w-tw)/2:y=h-50")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{d:.3f}", "-i", src, "-an", "-vf", vf,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", out])
    pieces.append(out)

def card(d, text, out):
    vf = (f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='{text}':fontcolor=yellow:fontsize=34:"
          f"x=(w-tw)/2:y=(h-th)/2")
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", f"{d:.3f}", "-i", f"color=c=0x1d2433:s={W_}x{H_}:r={FPS}",
         "-vf", vf + ",format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", out])
    pieces.append(out)

n = 0
log = []
for (name, st, en), (_, _, clips, ph) in zip(seg_times, SEG):
    need = en - st
    if not clips:
        card(need, ph.replace("–", "-"), f"{W}/p{n:03d}.mp4"); n += 1
        log.append((name, round(st, 1), "PLATZHALTER")); continue
    seq = list(clips)
    # lange Segmente: Story-Clip, Kinder-Zwischenschnitt, Story-Clip ...
    order, k = [], 0
    nokids = name in ("s6a", "s6b")
    while sum(min(dur(c), 8.0) for c in order) < need:
        order.append(seq[k % len(seq)] if (nokids or len(order) % 2 == 0 or len(seq) > 1) else KIDS[(len(order) // 2) % len(KIDS)])
        k += 1
    rem = need
    for c in order:
        d = min(dur(c) - 0.05, rem)
        if d <= 0.04: break
        piece(c, 0.0, d, f"{W}/p{n:03d}.mp4", ph.replace("–", "-") if ph else None); n += 1
        log.append((name, round(st + need - rem, 1), os.path.basename(c)))
        rem -= d
lst = f"{W}/list.txt"
open(lst, "w").write("".join(f"file '{p}'\n" for p in pieces))
video = f"{W}/video.mp4"
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])

# 3) Mux + Ausblenden am Ende
out = "/home/claude/cut/Harun15_DE_Rohschnitt_v1.mp4"
run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
     "-vf", f"fade=t=out:st={total-1.2:.2f}:d=1.2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
     "-c:a", "aac", "-b:a", "160k", "-shortest", out])
json.dump({"segments": seg_times, "shots": log, "total": total}, open(f"{W}/timeline.json", "w"), indent=1)
print("TOTAL", round(total, 1), "s ->", out)
for s in log: print(s)

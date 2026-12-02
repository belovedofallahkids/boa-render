#!/usr/bin/env python3
"""Harun 15 – Opening v2 (DE): echte Lippensynchronisation + eine Handlungs-Einstellung pro Satz.
Keine Einstellung doppelt, keine Einblendungen/Texte.
Aufruf: build_opening_v2.py <clipdir> <out.mp4>
clipdir enthält L1.mp4 L2.mp4 L3.mp4 L4.mp4 (OmniHuman) ."""
import subprocess, sys, json, os

REPO = os.path.dirname(os.path.abspath(__file__)) + "/../../.."
A = REPO + "/assets/de_nullfehler/folge15_harun/"
FAM = "/mnt/user-data/uploads/00_Familie_Bibliothek/"
H15 = "/mnt/user-data/uploads/15_Harun/clips/"
clipdir, out = sys.argv[1], sys.argv[2]
W, H, FPS = 1920, 1080, 24
GAP = 0.25  # Pause zwischen den Kindersätzen

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())

# --- Audio-Zeitachse ---
lines = [("s0a", A + "s0a.mp3", clipdir + "/L1.mp4"),
         ("s0b", A + "s0b.mp3", clipdir + "/L2.mp4"),
         ("s0c", A + "s0c.mp3", clipdir + "/L3.mp4")]
t = 0.3
shots = []   # (start, end, src, src_in)
audio = []   # (start, file)
for name, af, vf in lines:
    d = dur(af)
    audio.append((t, af))
    shots.append([t, t + d + GAP, vf, 0.0])
    t += d + GAP
shots[0][0] = 0.0
# s1a: Oma, durchgehend
s1a0 = t
audio.append((s1a0, A + "s1a.mp3"))
S = lambda x: s1a0 + x  # Zeit in s1a -> Gesamtzeit
s1a_end = S(dur(A + "s1a.mp3"))
TAIL = 1.6
plan = [
    (S(0.0),  S(2.80),  clipdir + "/L4.mp4", 0.0),            # Oma spricht: „Gut gemacht, ihr beiden.“
    (S(2.80), S(6.00),  FAM + "F04_brueder_decke.mp4", 0.0),  # Brüder lächeln sich an: „Zwei Brüder, die einander helfen.“
    (S(6.00), S(9.75),  FAM + "F05_oma_haende_buch_funken.mp4", 0.0),  # Buch in Omas Händen: „Das ist die Geschichte von heute Abend.“
    (S(9.75), S(12.55), FAM + "F04_brueder_decke.mp4", 4.3),  # ziehen die Decke hoch: „Kuschelt euch ein.“
    (S(12.55), S(17.60), H15 + "harun15_h10_tablets_sunrise_flow_2911.mp4", 0.0),  # Geschichte beginnt
    (S(17.60), s1a_end + TAIL, H15 + "harun15_s1b_laternen.mp4", 0.0),  # zwei Laternen = zwei Brüder
]
shots += [list(p) for p in plan]
total = s1a_end + TAIL

# --- Video bauen ---
segs = []
for i, (a, b, src, sin) in enumerate(shots):
    d = b - a
    o = f"/tmp/op2_seg{i}.mp4"
    sd = dur(src) - sin
    pad = max(0.0, d - sd + 0.05)
    lead = 0.3 if i == 0 else 0.0  # erster Satz beginnt bei 0.3 s -> erstes Bild 0.3 s halten (Lippensync!)
    pad = max(0.0, d - lead - sd + 0.05)
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
          f"tpad=start_mode=clone:start_duration={lead}:stop_mode=clone:stop_duration={pad:.3f},setsar=1,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sin}", "-i", src, "-t", f"{d:.3f}", "-vf", vf,
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", o], check=True)
    segs.append(o)
with open("/tmp/op2_list.txt", "w") as f:
    f.writelines(f"file '{s}'\n" for s in segs)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/op2_list.txt",
                "-c", "copy", "/tmp/op2_video.mp4"], check=True)

# --- Audio mischen ---
inp, flt = [], []
for k, (st, af) in enumerate(audio):
    inp += ["-i", af]
    ms = int(st * 1000)
    flt.append(f"[{k+1}:a]aresample=48000,adelay={ms}|{ms}[a{k}]")
mix = "".join(f"[a{k}]" for k in range(len(audio)))
flt.append(f"{mix}amix=inputs={len(audio)}:normalize=0,apad,atrim=0:{total:.3f},"
           f"afade=t=out:st={total-1.0:.3f}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
vf = f"[0:v]fade=t=in:st=0:d=0.4,fade=t=out:st={total-1.0:.3f}:d=1.0[vout]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/op2_video.mp4", *inp,
                "-filter_complex", ";".join(flt) + ";" + vf, "-map", "[vout]", "-map", "[aout]",
                "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out], check=True)
json.dump({"shots": shots, "audio": audio, "total": total}, open(out.replace(".mp4", "_timeline.json"), "w"), indent=1)
print("ok", total)

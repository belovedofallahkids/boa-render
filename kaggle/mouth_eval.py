#!/usr/bin/env python3
"""Lip-sync check for a talking clip (runs on Kaggle).
Usage: python mouth_eval.py clip.mp4 out_prefix
Prints: detection rate, mouth-open vs audio-energy correlation at best lag (frames, 25 fps),
and writes <out_prefix>_frames.jpg (6 frames) + <out_prefix>_mouth.jpg (mouth crops every 2 frames)."""
import sys, os, subprocess, urllib.request, numpy as np

clip, pre = sys.argv[1], sys.argv[2]
try:
    import mediapipe as mp
except ImportError:
    subprocess.run("pip install -q mediapipe", shell=True)
    import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

M = "/tmp/face_landmarker.task"
if not os.path.exists(M):
    urllib.request.urlretrieve("https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task", M)

W, H = 832, 480
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", clip, "-vf", f"scale={W}:{H}", "-r", "25", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=mpt.BaseOptions(model_asset_path=M), running_mode=vision.RunningMode.IMAGE,
    num_faces=1, min_face_detection_confidence=0.2, min_face_presence_confidence=0.2))
ap, boxes = [], []
for f in F:
    r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f)))
    if not r.face_landmarks:
        ap.append(np.nan); boxes.append(None); continue
    lm = r.face_landmarks[0]
    up, lo, t, b = lm[13], lm[14], lm[10], lm[152]
    face = np.hypot(t.x - b.x, (t.y - b.y) * H / W)
    ap.append(np.hypot(up.x - lo.x, (up.y - lo.y) * H / W) / face)
    xs = [lm[i].x for i in (61, 291, 0, 17)]; ys = [lm[i].y for i in (61, 291, 0, 17)]
    boxes.append((min(xs) * W, max(xs) * W, min(ys) * H, max(ys) * H))
a = np.array(ap)

# audio energy envelope at 25 fps
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", clip, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
s = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
hop = 640
env = np.array([np.sqrt(np.mean(s[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= len(s) else 0 for i in range(len(a))])

ok = np.isfinite(a)
print(f"frames {len(a)}  face detected {ok.sum()} ({100*ok.mean():.0f}%)")
if ok.sum() > 10:
    best = None
    for lag in range(-6, 7):  # positive lag = mouth after audio
        x = a[max(0, lag):len(a) + min(0, lag)]
        y = env[max(0, -lag):len(env) - max(0, lag)]
        m = np.isfinite(x)
        if m.sum() > 10:
            c = np.corrcoef(x[m], y[m])[0, 1]
            if best is None or c > best[1]:
                best = (lag, c)
    print(f"mouth-vs-audio correlation: best lag {best[0]} frames ({best[0]*40} ms), r={best[1]:.2f}")
    print(f"mouth opening: min {np.nanmin(a):.3f} max {np.nanmax(a):.3f} mean {np.nanmean(a):.3f}")
    silent = env < 0.2 * env.max()
    if silent.sum() > 3:
        print(f"mouth during silence (should be small): mean {np.nanmean(a[silent]):.3f} vs speech {np.nanmean(a[~silent]):.3f}")

# 6 frames sheet
idx = np.linspace(0, len(F) - 1, 6).astype(int)
row1 = np.concatenate([F[i] for i in idx[:3]], 1); row2 = np.concatenate([F[i] for i in idx[3:]], 1)
from PIL import Image
Image.fromarray(np.concatenate([row1, row2], 0)).save(f"{pre}_frames.jpg", quality=90)
# mouth crops every 2 frames
crops = []
for i in range(0, len(F), 2):
    bx = boxes[i]
    if bx is None:
        continue
    cx, cy = (bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2
    half = max(40, int((bx[1] - bx[0]) * 0.9))
    x0, y0 = int(max(0, cx - half)), int(max(0, cy - half * 0.7))
    c = F[i][y0:y0 + int(half * 1.4), x0:x0 + 2 * half]
    crops.append(np.array(Image.fromarray(c).resize((160, 112))))
if crops:
    while len(crops) % 8:
        crops.append(np.zeros_like(crops[0]))
    rows = [np.concatenate(crops[k:k + 8], 1) for k in range(0, len(crops), 8)]
    Image.fromarray(np.concatenate(rows, 0)).save(f"{pre}_mouth.jpg", quality=90)
print("saved", f"{pre}_frames.jpg", f"{pre}_mouth.jpg")

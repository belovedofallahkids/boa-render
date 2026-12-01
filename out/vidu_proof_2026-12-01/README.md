# Vidu Q4 Preview – Proof shots 01.12.2026 (Off-Peak, 0 credits)
| Shot | Reference | Result | Reason |
|---|---|---|---|
| 1 family (Oma + 2 boys) | master_A_buch_full | ⛔ not produced | task vanished from list, no video |
| 2 Noah talks | noah_full | ✅ | face, curls, green star pyjama identical |
| 3 Ilyas talks | ilyas_full | ❌ | face rounder/younger, rocket not visible |
| 4 boys sleeping | kinder_schlafen_full | ❌ | Noah's curls lost, camera zooms in |
| 5 Oma at window | oma_window_night_full | ❌ | face realistic/thin, different glasses, no white under-scarf |
Note: Vidu Q4 adds its own English voice track -> all clips muted (_mute.mp4). Lips move but are not synced to our audio.

## Retry with multi-reference (scene image + face crop of each character), Off-Peak, 0 credits
| Shot | References | Result | Note |
|---|---|---|---|
| r1 family | master + oma_face + ilyas_master + noah_full | ✅ characters | all 3 identical to reference; but Oma keeps finger on lips the whole clip (no reading) -> usable only as a "shh" moment |
| r3 Ilyas talks | ilyas_full + ilyas_master | ✅ | same hair, eyes, pyjama with rockets; frontal view |
| r4 boys sleeping | kinder_schlafen + noah_full + ilyas_master | ❌ | Noah's curls still weak |
| r5 Oma window | oma_window_night + oma_face | ✅ | cartoon face, round glasses, white under-scarf band |
Lesson: Reference-to-Video needs a clear face crop per character. For a scene we already have as an image (sleeping), Image-to-Video (first frame = reference) is the next test.

## i4 boys sleeping – Image-to-Video (first frame = kinder_schlafen), 30 credits spent BY MISTAKE (click landed on Create)
❌ camera pushes in despite "static", Noah's curls get weaker. Root cause: in kinder_schlafen itself Noah's curls are already weaker than in noah_full -> make a new sleep still with strong curls first.

## Lip sync research
- Vidu "Audio" in Reference-to-Video = voice timbre only (Vidu generates its own speech) -> NOT usable (text must be our verified audio).
- ElevenLabs lipsync (minimax-h3-max-lipsync / omnihuman): works with our audio, but ~5,800 credits per 5 s at 1080p; Vidu clip upload was blocked by ElevenLabs filter.
- Vidu AI Lip Sync (vidu.com/create/lip-sync): video + our MP3 -> 20 Vidu credits for the 8 s Noah clip. Prepared, NOT run (needs owner's OK).

## Vidu AI Lip Sync test (20 credits, approved by owner)
Input: p2_noah_mute.mp4 + de02_s2a (Noah, German, Scribe-verified). Output 5.12 s 1080p.
Identity unchanged (hair, face, pyjama), only the mouth is re-rendered. Final file uses our ORIGINAL audio track (ls_noah_final.mp4). Waiting for owner's eye check of the sync.

## Zero-error review of the lip sync (01.12.2026)
- Text: Whisper word timestamps = approved s2a text word for word ✅ ("empor gehoben" spelling only).
- Audio in final file = our original verified MP3 ✅.
- Changed area (aligned diff map ls_diffmap2.png): only mouth/lower face ✅; hair, face, pyjama, room unchanged ✅.
- Sync (ls_words.jpg + MediaPipe mouth opening, tools/mouth_sync_check.py):
  - ❌ "Oma" (0.0–0.7 s): mouth almost closed; mouth opens in the pause after it (0.85 s) -> start out of sync.
  - ✅ wohin / Allah / empor / Höher / die / Wolken: mouth open on the words.
  - ⚠️ pause 3.5–4.0 s: mouth half open (smile) instead of closed.
- ⚠️ clip ends exactly on the last word (no hold) -> needs extra frames in the montage.
VERDICT: ❌ not zero-error yet. Cause: source clip already had its own "talking" mouth (Vidu speech) that fights the new audio.
FIX for next test: source clip with mouth CLOSED (listening, small nods) + 0.4 s silence before the first word, then lip sync, then trim.

## Audio-driven generation test 02.12.2026 (image noah_full + our s2a audio, ElevenLabs, owner approved, 3,160 credits)
- LTX audio-to-video (1,342 cr): ❌ 960x512 only, mouth almost does not move (opening std 0.006).
- HeyGen Avatar 6 turbo (1,818 cr): best so far. 1080p, face and mouth SHARP (no blur like Vidu Lip Sync), audio = our verified text word for word, mouth/speech correlation 0.28–0.35 (Vidu lip sync: -0.06), mouth leads sound by ~80 ms. ⚠️ identity drift: eyes slightly smaller, eyebrows thicker/lower than noah_full; mouth half open ("o") in pause 3.5–4.0 s (anticipating "Höher"). Waiting for owner's eye.
- Wan2.2-S2V (free HF space): queue 32 people / ~80 min, not finished.

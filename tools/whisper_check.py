"""Unabhängige Zweitprüfung (whisper large-v3) für geprüfte arabische Takes.

Transkribiert jede .mp3 in assets/ar_nullfehler/<ep>/ (ohne husary/) und
schreibt reviews/whisper/<ep>/<datei>.txt + summary.json.
Kein Vergleich hier: der Abgleich mit dem freigegebenen Text erfolgt danach.
"""
import json
import os
import pathlib

from faster_whisper import WhisperModel

ep = os.environ["WC_EP"]
model_name = os.environ.get("WC_MODEL", "large-v3")
src = pathlib.Path(os.environ.get("WC_ROOT", "assets/ar_nullfehler")) / ep
out = pathlib.Path("reviews/whisper") / ep
out.mkdir(parents=True, exist_ok=True)

model = WhisperModel(model_name, device="cpu", compute_type="int8")
summary = {"ep": ep, "model": model_name, "files": {}}
for f in sorted(src.glob("*.mp3")):
    segs, info = model.transcribe(
        str(f), language="ar", beam_size=5, vad_filter=False,
        condition_on_previous_text=False, temperature=0.0,
    )
    lines = [f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}" for s in segs]
    text = "\n".join(lines)
    (out / f"{f.stem}.txt").write_text(text + "\n", encoding="utf-8")
    summary["files"][f.name] = {"duration": round(info.duration, 2), "segments": len(lines)}
    print(f"== {f.name} ({info.duration:.1f}s)\n{text}\n", flush=True)

(out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

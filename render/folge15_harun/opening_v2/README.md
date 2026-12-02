# Harun 15 – Opening v2 (DE) · 02.12.2026
Neuer Weg nach Ablehnung des Rohschnitts v1: echte Lippenbewegung + eigene Handlungs-Einstellung pro Satz, keine Wiederholung, keine Texte im Bild.
Flow ElevenLabs: vGk0GWCf6XSSUydXNrOd

| Einstellung | Satz | Werkzeug | Knoten / Generation |
|---|---|---|---|
| L1 Noah springt zum Regal | s0a | OmniHuman 1.5 (720p) | H9DWq6bROaEI8rJqZl98 / wzew6QvDwu1z43I6fEvR |
| L2 Ilyas hält den Stuhl | s0b | OmniHuman 1.5 | 0xpiCQ8as3tZCQRAbjVF / unKj79bTFWNyDDkT6lw3 |
| L3 Noah zeigt das Buch | s0c | OmniHuman 1.5 | GYa8eFUdI53xlH9LlwAf / mkJPfIWOEpE0g2Lv5wWJ (1. Versuch uOdve3wCEZkxfT6Gy5lP verworfen: Noah ohne Locken) |
| L4 Oma lobt | s1a 0–2.8 s | Creatify Aurora 2 | jSrdKYiu1ZrUM6AZ8IoA / zncJsTtuJPHObJd1GovH (OmniHuman 2× vom Anbieter blockiert) |
| Brüder lächeln / Decke hoch | s1a | F04 (2 verschiedene Teile) | – |
| Omas Hände mit Buch | s1a | F05 | – |
| Lager bei Sonnenaufgang | s1a | h10 | – |
| Zwei Laternen (zwei Brüder) | s1a | s1b_laternen | – |

Standbilder: gemini-3.1-flash-image (stills/). Buchtitel «Once Upon a Time» aus Bild c von Hand entfernt; danach c2 neu erzeugt.
Bau: `build_opening_v2.py <clipdir> <out.mp4>` → 32.0 s, −15 LUFS. Whisper-Kontrolle des fertigen Tons: alle Sätze vollständig.

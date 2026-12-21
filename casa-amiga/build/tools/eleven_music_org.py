# Eleven Music: jazz cálido instrumental para el estilo orgánico (composition_plan por secciones del video).
# Uso: python3 tools/eleven_music_org.py salida.mp3   (la conexión a api.elevenlabs.io pone la clave; nunca escribirla aquí)
# Ojo: la pista sale con ~1,4 s de silencio al inicio; se recorta con ffmpeg -ss antes de mezclar.
import json, sys, urllib.request, urllib.error
out = sys.argv[1]
G = ["instrumental", "warm cozy jazz", "polished modern production", "upright bass", "brushed drums with soft swing",
     "Rhodes electric piano", "warm nylon guitar", "92 BPM", "F major", "sunny weekend mood", "organic acoustic feel", "hi-fi studio mix"]
NG = ["vocals", "singing", "choir", "spoken word", "harsh synths", "distorted guitar", "EDM drops", "sad", "dark"]
plan = {"positive_global_styles": G, "negative_global_styles": NG, "sections": [
  {"section_name": "camino", "positive_local_styles": ["starts immediately on the downbeat, no fade-in", "bass and brushes groove with Rhodes chords", "light and curious"], "negative_local_styles": ["silence", "slow intro"], "duration_ms": 5000, "lines": []},
  {"section_name": "llegada", "positive_local_styles": ["nylon guitar melody enters", "gentle lift", "warm and welcoming"], "negative_local_styles": [], "duration_ms": 3400, "lines": []},
  {"section_name": "piezas", "positive_local_styles": ["full band groove", "playful Rhodes fills", "bright and happy"], "negative_local_styles": [], "duration_ms": 3200, "lines": []},
  {"section_name": "final", "positive_local_styles": ["band resolves to a final sustained Fmaj9 chord", "long natural ring-out tail", "soft vibraphone shimmer"], "negative_local_styles": ["abrupt cut", "new groove"], "duration_ms": 3400, "lines": []},
]}
body = {"model_id": "music_v1", "composition_plan": plan}
req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", data=json.dumps(body).encode(),
                             headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
try:
    r = urllib.request.urlopen(req, timeout=300); open(out, 'wb').write(r.read()); print('ok', out)
except urllib.error.HTTPError as e:
    print('HTTP', e.code, e.read().decode()[:600]); sys.exit(1)


"""Orienteering lab core: magnetic/back bearings, offset, detour ratio."""
import math
DEMO = {'legs': [{'bearing': 42, 'distanceM': 380}, {'bearing': 88, 'distanceM': 520}, {'bearing': 15, 'distanceM': 300}, {'bearing': 64, 'distanceM': 610}, {'bearing': 120, 'distanceM': 280}], 'declination': -19, 'paceMinKm': 11}
def _r2(x): return round(float(x) + 1e-9, 2)
def _norm(deg): return _r2(deg % 360)
def analyze(data):
    legs = (data or {}).get("legs")
    if not isinstance(legs, list) or not legs:
        raise ValueError("legs must be a non-empty array")
    decl = float((data or {}).get("declination", 0))
    pace = float((data or {}).get("paceMinKm", 12))
    if pace <= 0: raise ValueError("paceMinKm must be positive")
    east = north = total = 0.0
    magnetic = []
    for leg in legs:
        if leg.get("distanceM", 0) <= 0: raise ValueError("each leg needs distanceM>0")
        b = math.radians(float(leg["bearing"]))
        east += leg["distanceM"] * math.sin(b); north += leg["distanceM"] * math.cos(b)
        total += leg["distanceM"]
        magnetic.append(_norm(float(leg["bearing"]) - decl))
    straight = _r2(math.hypot(east, north))
    ratio = _r2(total / straight) if straight > 0 else 0
    minutes = _r2(total / 1000 * pace)
    verdict = "zigzag" if ratio >= 1.6 or straight == 0 else ("declination" if abs(decl) >= 15 else "direct")
    return {"verdict": verdict,
      "metrics": [
        {"k": "m1", "v": len(legs), "suffix": ""},
        {"k": "m2", "v": total, "suffix": "m"},
        {"k": "m3", "v": straight, "suffix": "m"},
        {"k": "m4", "v": ratio, "suffix": "x"},
        {"k": "m5", "v": minutes, "suffix": "min"},
        {"k": "m6", "v": decl, "suffix": ""}],
      "details": [{"k": "d1", "v": str(magnetic[0])},
                  {"k": "d2", "v": str(_norm(magnetic[0] + 180))},
                  {"k": "d3", "v": f"{_r2(east)} / {_r2(north)}"}],
      "magneticBearings": magnetic}

LABELS = ['Legs', 'Total distance (m)', 'Straight-line distance (m)', 'Detour ratio', 'Estimated minutes', 'Declination (°)']
def grafico_svg(result):
    mx = max([abs(m["v"]) for m in result["metrics"]] + [1])
    rows = []
    for i, m in enumerate(result["metrics"]):
        y = 64 + i * 44; w = abs(m["v"]) / mx * 420
        rows.append(f'<text x="24" y="{y+16}" fill="#cbd5e1" font-size="14">{LABELS[i]}</text>'
          f'<rect x="270" y="{y}" width="420" height="20" rx="10" fill="#232b3d"/>'
          f'<rect x="270" y="{y}" width="{w:.2f}" height="20" rx="10" fill="#fb923c"/>'
          f'<text x="700" y="{y+16}" fill="#f4f7fb" font-size="14">{m["v"]:g}{m["suffix"]}</text>')
    h = 64 + len(result["metrics"]) * 44 + 24
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{h}" viewBox="0 0 800 {h}">'
      f'<rect width="800" height="{h}" fill="#0a0e16"/>'
      f'<text x="24" y="38" fill="#f4f7fb" font-size="20" font-weight="bold">ARA 1746 · Orienteering Lab — demo</text>'
      + "".join(rows) + "</svg>\n")

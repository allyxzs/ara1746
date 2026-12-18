
import json, re, sys, threading, unittest, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from orienteering_lab.core import DEMO, analyze, grafico_svg
from orienteering_lab.web import DICIONARIOS, pagina_html
from orienteering_lab.server import make_server

class CoreTest(unittest.TestCase):

    def test_demo_values(self):
        r = analyze(DEMO)
        self.assertEqual(r["metrics"][0]["v"], 5)
        self.assertEqual(r["metrics"][1]["v"], 2090)
        self.assertEqual(r["magneticBearings"][0], 61)
        self.assertEqual(r["details"][1]["v"], "241.0")
        self.assertIn(r["verdict"], ("direct", "zigzag", "declination"))
    def test_square_course_is_zigzag(self):
        data = {"legs": [{"bearing": b, "distanceM": 400} for b in (0, 90, 180, 270)],
                "declination": 0, "paceMinKm": 10}
        self.assertEqual(analyze(data)["verdict"], "zigzag")
    def test_invalid(self):
        with self.assertRaises(ValueError): analyze({"legs": []})
        with self.assertRaises(ValueError): analyze({"legs": [{"bearing": 10, "distanceM": 0}]})

    def test_grafico_deterministic(self):
        svg = grafico_svg(analyze(DEMO))
        self.assertEqual(svg, grafico_svg(analyze(DEMO)))
        self.assertIn("#fb923c", svg)

class I18nTest(unittest.TestCase):
    def test_same_keys_non_empty(self):
        en = sorted(DICIONARIOS["en"])
        self.assertEqual(sorted(DICIONARIOS["pt"]), en)
        self.assertEqual(sorted(DICIONARIOS["es"]), en)
        for lang in DICIONARIOS.values():
            for v in lang.values(): self.assertTrue(str(v).strip())
    def test_page_embeds_dicts_selector_localstorage(self):
        html = pagina_html()
        m = re.search(r'<script id="i18n-data" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m); data = json.loads(m.group(1))
        self.assertEqual(sorted(data), ["en", "es", "pt"])
        self.assertEqual(sorted(data["pt"]), sorted(data["en"]))
        for l in ("en", "pt", "es"): self.assertIn(f'data-lang="{l}"', html)
        self.assertIn('localStorage.getItem("ara1746-lang") || "en"', html)
        self.assertIn('localStorage.setItem("ara1746-lang"', html)
        self.assertIn('<html lang="en">', html)
        self.assertIsNone(re.search(r"https?://(?!127\.0\.0\.1)", html))
    def test_readmes_link_each_other(self):
        files = ["README.md", "README.pt-BR.md", "README.es.md"]
        for f in files:
            text = (ROOT / f).read_text(encoding="utf-8")
            for other in files:
                if other != f: self.assertIn(other, text[:1200])
            self.assertIn("assets/demo.gif", text)
            self.assertIn("127.0.0.1:17460", text)

class ServerTest(unittest.TestCase):
    def test_health_demo_post_page(self):
        server = make_server(0)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True); t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health") as r:
                self.assertEqual(json.load(r), {"ok": True, "agente": "ara1746", "porta": 17460})
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/demo") as r:
                self.assertTrue(json.load(r)["verdict"])
            req = urllib.request.Request(f"http://127.0.0.1:{port}/api/navigate",
                data=json.dumps(DEMO).encode(), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertEqual(r.status, 200)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as r:
                self.assertIn("#fb923c", r.read().decode())
        finally:
            server.shutdown(); server.server_close()

if __name__ == "__main__":
    unittest.main()

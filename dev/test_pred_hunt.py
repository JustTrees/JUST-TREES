"""(4.46) Treeocashing predators: one that notices you a way off keeps its distance (moves away, no attack); get close and it charges,
weaving side to side; and now and then a hunt: the predators round you watch you, circle, fake rushes and dart in, until it ends and they go."""
import sys, os, asyncio, json
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
GEN = open(os.path.join(HERE, "test_273.py")).read().split('GEN = """', 1)[1].split('"""', 1)[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 640, "height": 400})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_timeout(500)
        await pg.evaluate(GEN, "globe")
        r = await pg.evaluate("""() => { const o = {}, P = D.P; const still = () => { P.y = D.groundAt(P.x, P.z); D.camera.position.set(P.x, P.y + 1.7, P.z); D.camera.lookAt(P.x, P.y + 1.7, P.z - 10); D.camera.updateMatrixWorld(); };
          still(); D.MP.hp = 100; D.GEO.food = D.GEO.water = 100; D.PHUNT.next = 1e9;
          // a way off: it keeps away
          const A = D.addGround('coyote', P.x + 45, P.z + 10); A.predCool = 0; const d0 = Math.hypot(A.x - P.x, A.z - P.z);
          for (let i = 0; i < 6; i++) { D.predWatch(); tick(15, still); } o.wary = [!A.pred, +(Math.hypot(A.x - P.x, A.z - P.z) - d0).toFixed(1)];
          // close: it charges, weaving
          A.x = P.x + 9; A.z = P.z; A.predCool = 0; A.fleeT = 0; D.predWatch(); o.close = A.pred && A.pred.st;
          let left = 0, right = 0; for (let i = 0; i < 40 && A.pred; i++) { tick(1, still); if (A.target) { const s = (A.target[0] - P.x) * 0 + (A.target[1] - P.z); if (s > .5) left++; if (s < -.5) right++; } }
          o.weave = [left, right]; A.gone = true; A.x += 9000;
          // a hunt: the predators round you come for you, raptor style, then it ends
          D.MP.hp = 1e6; const H = [D.addGround('coyote', P.x + 60, P.z), D.addGround('bear', P.x - 50, P.z + 30), D.addGround('lion', P.x, P.z - 70)]; H.forEach(B => { B.predCool = 0; });
          D.PHUNT.next = .1; D.predWatch(); o.hunt = [D.PHUNT.on, D.PHUNT.list.length, H.map(B => B.pred && B.pred.st).join(',')];
          const seen = new Set(); let minD = 1e9; for (let i = 0; i < 30 * 40; i++) { tick(1, still); if (i % 15 === 0) D.predWatch(); for (const B of H) { if (B.pred) seen.add(B.pred.st); minD = Math.min(minD, Math.hypot(B.x - P.x, B.z - P.z)); } }
          o.moves = [...seen].sort().join(','); o.minD = +minD.toFixed(1);
          D.PHUNT.t = 200; D.predWatch(); o.ended = [!D.PHUNT.on, H.every(B => !B.pred || B.dead), D.PHUNT.next > 100];
          return o; }""")
        print(json.dumps(r))
        ok = r["wary"][0] and r["wary"][1] > 3 and r["close"] == "zig" and r["weave"][0] > 2 and r["weave"][1] > 2 and r["hunt"][0] and r["hunt"][1] == 3 \
             and "watch" in r["hunt"][2] and "circle" in r["moves"] and ("dart" in r["moves"] or "feint" in r["moves"]) and r["minD"] < 12 and all(r["ended"])
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

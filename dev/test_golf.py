"""(4.69) Golf (beta), on a PC. A sunny island and a nine-hole course laid out from where you start (tees, fairways, greens, flags; par by
length); a club in your hand instead of a gun; hold the trigger and let go: the ball flies down the hole and rolls; when it stops you're
put beside it facing the flag with the club that fits; in the water it's a penalty from where it was; a putt goes as hard as it's hit
and drops in the cup; then you're on the next tee.
Usage: python3 dev/test_golf.py dbg.html [pictures-dir]"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 640, "height": 360})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { for (const e of document.body.children) if (e.tagName !== 'CANVAS' && (!e.querySelector('canvas') || e.id === 'intro')) e.style.display = 'none'; }")
        await pg.evaluate("""() => { window.FREEZE = true; D.renderer.setAnimationLoop(null); D.setSeed(7311); D.setVR(true); D.vr.on = true; D.GOLF.want = true; D.setMode('hike');
          Object.assign(D.set, { hikeMap: 'island', huntMap: 'island', env: 'climate', land: 'natural', lat: 35, hemi: 1, month: 6, hour: 11, weather: 'clear', density: .55, rough: .3, size: 'large', dino: false }); D.mapRules(); D.generate(); D.state = 'play'; }""")
        await pg.evaluate(PC)
        r = await pg.evaluate("""() => { fr(5); const G = D.GOLF, o = {}; o.on = G.on; o.holes = G.holes.length; o.pars = G.holes.map(q => q.par); o.gun = !!(D.vr.gun && D.vr.gun.visible); o.club = G.club;
          const B = G.ball; o.nearBall = +Math.hypot(D.P.x - B.p.x, D.P.z - B.p.z).toFixed(2); const Q = G.holes[0], d0 = Math.hypot(B.p.x - Q.cx, B.p.z - Q.cz);
          const f = { x: Q.cx - B.p.x, z: Q.cz - B.p.z }, yaw = Math.atan2(-f.x, -f.z); D.PCX.yaw = yaw - D.vr.yaw; D.PCX.pitch = 0; fr(2);
          D.PCX.mb[0] = 1; for (let i = 0; i < 30; i++) fr(1); o.charge = +G.charge.toFixed(2); D.PCX.mb[0] = 0; fr(1); o.flying = B.st;
          let maxY = 0; for (let i = 0; i < 900 && B.st !== 'rest'; i++) { fr(1); maxY = Math.max(maxY, B.p.y - D.groundAt(B.p.x, B.p.z)); }
          const d1 = Math.hypot(B.p.x - Q.cx, B.p.z - Q.cz); o.closer = +(d0 - d1).toFixed(1); o.apex = +maxY.toFixed(1); o.strokes = G.strokes; o.placed = +Math.hypot(D.P.x - B.p.x, D.P.z - B.p.z).toFixed(2); o.club2 = G.club;
          // a putt: 4 m out, on the green
          const a = Math.random() * 6.28; D.golfPlaceAt(Q.cx + Math.cos(a) * 1.5, Q.cz + Math.sin(a) * 1.5, 'green'); o.putter = G.club; const B2 = G.ball, dir = new D.THREE.Vector3(Q.cx - B2.p.x, 0, Q.cz - B2.p.z).normalize();
          const s0 = G.strokes; D.golfHit(Math.sqrt(2 * .75 * 1.9), dir); let holed = false, near = 9; for (let i = 0; i < 600; i++) { fr(1); near = Math.min(near, Math.hypot(B2.p.x - Q.cx, B2.p.z - Q.cz)); if (B2.st === 'in') { holed = true; break; } } o.near = +near.toFixed(2); o.holed = holed; o.card = G.card.slice();
          for (let i = 0; i < 120; i++) fr(1); o.next = G.i; o.onTee2 = +Math.hypot(G.ball.p.x - G.holes[1].tx, G.ball.p.z - G.holes[1].tz).toFixed(1);
          return o; }""")
        print(json.dumps(r))
        if len(sys.argv) > 2:
            for v in ["tee", "green"]:
                await pg.evaluate("""(v) => { const G = D.GOLF, Q = G.holes[1]; if (v === 'green') { D.golfPlaceAt(Q.gx - Q.dx * 14, Q.gz - Q.dz * 14, 'fairway'); }
                  const B = G.ball, f = { x: Q.cx - B.p.x, z: Q.cz - B.p.z }; D.PCX.yaw = Math.atan2(-f.x, -f.z) - D.vr.yaw; D.PCX.pitch = v === 'tee' ? -.05 : -.15; fr(3); D.renderer.render(D.scene, D.camera); }""", v)
                await pg.screenshot(path=f"{sys.argv[2]}/golf_{v}.png")
        ok = r["on"] and r["holes"] == 9 and all(p in (3, 4, 5) for p in r["pars"]) and not r["gun"] and r["nearBall"] < 1 and r["charge"] > .3 and r["flying"] == "fly" \
             and r["closer"] > 40 and r["apex"] > 4 and r["strokes"] >= 1 and r["placed"] < 1 and r["putter"] == "putter" and r["holed"] and len(r["card"]) == 1 and r["next"] == 1 and r["onTee2"] < 1
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

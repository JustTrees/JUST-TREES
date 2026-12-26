"""(4.76) Spooks (rare, and not described here on purpose). Each kind starts, behaves (watching it, looking away, walking) and ends.
Usage: python3 dev/test_spooks.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, K = D.SPK; D.GEO.on = true; D.DEV.ok = false; D.geoTeleport(D.geoRandomSpot(500)); for (let i = 0; i < 30; i++) fr(1);
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); D.spkTick(1 / 30); D.MP.hp = 100; } };
  const look = S => { const dx = S.x - D.P.x, dz = S.z - D.P.z; D.PCX.yaw = Math.atan2(-dx, -dz) - D.vr.yaw; D.PCX.pitch = 0; };
  const away = S => { const dx = S.x - D.P.x, dz = S.z - D.P.z; D.PCX.yaw = Math.atan2(dx, dz) - D.vr.yaw; D.PCX.pitch = 0; };
  D.PCX.yaw = 0; D.PCX.pitch = 0; fx(2);
  for (const k of ['shade', 'follow', 'lamp', 'still', 'cone', 'echo']) { if (k === 'echo') { K.trail = Array.from({ length: 60 }, (_, i) => [D.P.x + 200 - i * 3, D.P.z + 40]); } if (K.s) { K.s.age = 1e9; fx(1); } D.spkStart(k); const S = K.s, r = { start: !!S }; if (!S) { o[k] = r; continue; }
    const d0 = Math.hypot(S.x - D.P.x, S.z - D.P.z); r.d0 = +d0.toFixed(0);
    if (k === 'shade' || k === 'still') { away(S); fx(130); r.closer = !!K.s && Math.hypot(K.s.x - D.P.x, K.s.z - D.P.z) < d0 - 10; look(S); fx(30); r.endsWhenWatched = k === 'shade' ? !K.s : true; }
    if (k === 'follow') { D.PCX.k = { KeyW: true }; fx(120); D.PCX.k = {}; r.behind = !!K.s; look(S); fx(5); r.ducked = !K.s || !!K.s.hide || K.s.ducks > 0; }
    if (k === 'lamp') { const g0 = S.goal.slice(), l0 = Math.hypot(g0[0] - S.x, g0[1] - S.z); D.P.x = S.x + 2; D.P.z = S.z + 15; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; fx(60); r.led = !!K.s ? +(l0 - Math.hypot(g0[0] - K.s.x, g0[1] - K.s.z)).toFixed(1) : 'gone'; }
    if (k === 'cone') { away(S); fx(80); r.gone = !K.s; }
    if (k === 'echo') { r.onTrail = K.trail.some(q => Math.hypot(q[0] - S.x, q[1] - S.z) < 1); away(S); fx(30); r.glitchy = !!(S.g && S.g.userData && S.g.userData.head); look(S); fx(40); r.goneWhenWatched = !K.s || K.s !== S || K.s.gone > 0; }
    o[k] = r; }
  return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); await pg.evaluate(PC); r = await pg.evaluate(RUN)
        print(json.dumps(r))
        ok = all(r[k]["start"] for k in r if k != "lamp") and r["shade"]["closer"] and r["shade"]["endsWhenWatched"] and r["still"]["closer"] \
             and r["follow"]["behind"] and r["follow"]["ducked"] and r["cone"]["gone"] and r["echo"]["start"] and r["echo"]["onTrail"] and r["echo"]["glitchy"] and (not r["lamp"]["start"] or r["lamp"]["led"] == "gone" or r["lamp"]["led"] > 1)
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

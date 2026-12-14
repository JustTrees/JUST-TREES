"""(4.41) Bigfoot in Treeocashing: a chance meeting like the UFOs (about 1 in 4 days and nights; none of the old 1-square-in-20 ones).
He steps out 100-170 m off and you can see him (no red sniper needed). Shoot and miss: he swerves off, runs right past you babbling,
and is gone for good. Left alone, he wanders off after a few minutes."""
import sys, asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_timeout(400)
        r = await pg.evaluate("""() => { window.FREEZE = true; D.renderer.setAnimationLoop(null); D.setSeed(4242); D.setVR(true); D.vr.on = true; D.setMode('hunt'); D.MP.code = ''; D.set.geoNet = false;
          Object.assign(D.set, { env: 'climate', land: 'natural', lat: 40, hemi: 1, month: 6, hour: 11, weather: 'clear', density: .6, rough: .5, dino: false }); D.set.huntMap = 'globe'; D.mapRules();
          D.generate(); D.state = 'play'; const o = { geo: D.GEO.on };
          for (let i = 0; i < 300; i++) { D.endlessTick(1 / 30); D.enAnimTick(1 / 30); }
          o.squareLegends = D.beasts.filter(a => (a.kind === 'bigfoot' || a.kind === 'yeti') && !a.enc).length;
          let n = 0; for (let i = 0; i < 400; i++) { D.BFE.ph = i % 2 ? 'd' : 'x'; D.geoBigfootTick(0); if (D.BFE.plan) n++; } o.chance = n / 400;
          D.BFE.A = null; D.BFE.plan = { at: .05 }; D.geoBigfootTick(.1); const A = D.BFE.A; o.met = !!A; if (!A) return o;
          o.kind = A.kind; o.dist = Math.round(Math.hypot(A.x - D.P.x, A.z - D.P.z)); o.seen = D.legendSeen();
          D.legendBolt(A); let minD = 1e9, babbled = false, t = 0;
          for (; t < 60 && D.beasts.includes(A); t += 1 / 30) { D.updateAnimals(1 / 30); D.geoBigfootTick(1 / 30); const d = Math.hypot(A.x - D.P.x, A.z - D.P.z); if (d < minD) minD = d; if (A.swerve && A.swerve.babbled) babbled = true; }
          o.passM = +minD.toFixed(1); o.babbled = babbled; o.goneAfterS = Math.round(t); o.goneForGood = !D.beasts.includes(A) && !D.BFE.A;
          D.BFE.plan = { at: .05 }; D.geoBigfootTick(.1); const B = D.BFE.A; o.met2 = !!B; if (B) { D.BFE.age = 301; D.geoBigfootTick(.1); o.wandersOff = !D.beasts.includes(B) && !D.BFE.A; }
          return o; }""")
        print(json.dumps(r))
        ok = r["geo"] and r["squareLegends"] == 0 and .15 < r["chance"] < .35 and r["met"] and 95 <= r["dist"] <= 175 and r["seen"] \
             and r["passM"] < 8 and r["babbled"] and r["goneForGood"] and r["met2"] and r.get("wandersOff")
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

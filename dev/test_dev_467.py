"""(4.67) The Dev screen: a Dev mode switch (on: every game at full level; the Dev button stays on the main menu either way once the key is
in), and its shortcuts. Weapons test: the Test Lab range with animals posted along its other side (they stand still; one shot dead gets
the kill chime and it's back in a few seconds), damage numbers on the targets, and every gun's numbers saved as a numbered setting with a
short code to send. Skull Rock: a Treeocashing planet, and you're put on the beach inside Skull Rock.
Usage: python3 dev/test_dev_467.py dbg.html"""
import sys, asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 240})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_timeout(400)
        r = await pg.evaluate("""() => { window.FREEZE = true; D.renderer.setAnimationLoop(null); localStorage.removeItem('jt-gunsets'); const o = {};
          D.DEV.key = 'k'; D.DEV.ok = false; D.DEV.full = false; D.devSwitch(); o.on = [D.DEV.ok, D.DEV.full, localStorage.getItem('jt-dev-ok')]; D.devSwitch(); o.off = [D.DEV.ok, D.DEV.full]; D.devSwitch();
          D.setSeed(4242); D.setMode('hunt'); Object.assign(D.set, { env: 'climate', land: 'natural', lat: 45, hemi: 1, month: 6, hour: 11, weather: 'clear', density: .7, rough: .5, huntMap: 'globe', dino: false });
          D.GEO.labWant = true; D.GUNLAB.want = true; D.GUNLAB.want2 = true; D.generate(); D.state = 'play'; for (let i = 0; i < 60; i++) { D.endlessTick(1 / 30); D.geoTick(1 / 30); } D.gunLabStart();
          for (let i = 0; i < 20; i++) { D.updateAnimals(1 / 30); D.gunLabTick(1 / 30); }
          const an = D.GUNLAB.anim || []; o.animals = an.filter(Q => Q.A && !Q.A.dead).length; const Q = an[0], p0 = Q && Q.A ? [Q.A.x, Q.A.z] : null;
          for (let i = 0; i < 60; i++) { D.updateAnimals(1 / 30); D.gunLabTick(1 / 30); } o.still = Q && Q.A ? +Math.hypot(Q.A.x - p0[0], Q.A.z - p0[1]).toFixed(3) : -1;
          if (Q && Q.A) { D.killAnimal(Q.A, 10); D.gunLabTick(1 / 30); o.chime = !!Q.was; for (let i = 0; i < 110; i++) { D.updateAnimals(1 / 30); D.gunLabTick(1 / 30); } o.back = !!Q.A && !Q.A.dead; }
          const Dm = D.GUNLAB.dummies[0]; D.gunLabDamage(Dm, 40, false); o.dummyHit = Dm.hp < 100 || Dm.sh < 100;
          D.GUNLAB.tune = { hunt: { dmg: 120 }, ar: { cool: 60 / 700 } }; D.GUNLAB.tier = 4; const s1 = D.gunSetSave(); o.code = D.gunCode(s1.t, s1.tier); o.n = s1.n;
          D.GUNLAB.tune = {}; D.gunSetLoad(); o.loaded = D.GUNLAB.tune.hunt && D.GUNLAB.tune.hunt.dmg; o.kept = JSON.parse(localStorage.getItem('jt-gunsets')).length;
          D.gunLabClear(); localStorage.removeItem('jt-gunsets');
          // Skull Rock
          D.GEO.labWant = false; D.GUNLAB.want = false; D.set.geoNet = false; D.MP.code = ''; D.SKULL.devGo = 1; D.setVR(true); D.vr.on = true; D.mapRules(); D.generate(); D.state = 'play';
          for (let i = 0; i < 900 && D.SKULL.devGo; i++) { D.endlessTick(1 / 30); D.geoTick(1 / 30); D.skullTick(1 / 30); }
          const S = D.SKULL; o.skull = [S.devGo, S.on, !!S.C, S.C ? +(Math.hypot(D.P.x - S.x, D.P.z - S.z) / S.C.R).toFixed(2) : -1, S.C ? +(D.P.y - D.water).toFixed(2) : -99];
          return o; }""")
        print(json.dumps(r))
        ok = r["on"] == [True, True, "1"] and r["off"] == [False, False] and r["animals"] == 6 and 0 <= r["still"] < .05 and r.get("chime") and r.get("back") and r["dummyHit"] \
             and r["code"] == "4★ S d120; A r700" and r["n"] == 1 and r["loaded"] == 120 and r["kept"] == 1 and r["skull"][0] == 0 and r["skull"][1] and r["skull"][2] and r["skull"][3] < 1 and r["skull"][4] > -1
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

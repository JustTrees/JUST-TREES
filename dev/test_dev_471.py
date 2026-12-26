"""(4.71) Dev shortcuts out to sea: Scuba (dive ship, straight in the water), Water ski (behind your own boat), Fishing boat (at the wheel).
Also the dev squad: the host's weapons test gives everyone its gun settings; the room shows as "Dev squad"; a random host pick that every
headset agrees on.
Usage: python3 dev/test_dev_471.py dbg.html"""
import sys, asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 240})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_timeout(400)
        r = await pg.evaluate("""() => { window.FREEZE = true; D.renderer.setAnimationLoop(null); const o = {};
          D.DEV.key = 'k'; D.DEV.ok = true; D.DEV.full = true;
          D.setSeed(4242); D.setMode('hunt'); Object.assign(D.set, { env: 'climate', land: 'natural', lat: 45, hemi: 1, month: 6, hour: 11, weather: 'clear', density: .7, rough: .5, huntMap: 'globe', dino: false });
          D.set.geoNet = false; D.MP.code = ''; D.setVR(true); D.vr.on = true; D.mapRules(); D.generate(); D.state = 'play';
          for (let i = 0; i < 60; i++) { D.endlessTick(1 / 30); D.geoTick(1 / 30); }
          const run = w => { D.devGoNow(w); for (let i = 0; i < 400 && D.DEVSEA.step; i++) { D.devSeaTick(1 / 30); D.endlessTick(1 / 30); } return [D.DEVSEA.step, !!(D.BT.me && D.BT.me.obj), D.BT.me ? D.BT.me.kind : '', +(D.H(D.P.x, D.P.z) - D.water).toFixed(1)]; };
          o.scuba = run('scuba').concat([D.DIVE.on]);
          o.ski = run('ski').concat([!!D.BT.ski, D.DIVE.on]);
          o.fish = run('fish').concat([!!D.BT.ride, !D.BT.ski]);
          D.GUNLAB.tune = {}; D.dsqDo({ op: 'guns', tune: { hunt: { dmg: 150 } }, tier: 3 }, true); o.guns = [D.WEAP.hunt.dmg, D.vr.own.hunt, D.GUNLAB.dummies.length > 0];
          D.gunLabClear();
          D.MP.dsq = true; o.name = D.roomMapName(); D.MP.dsq = false;
          const ids = ['a1', 'b2', 'c3', 'd4'], picks = new Set(); for (let g = 0; g < 40; g++) picks.add(D.mpPickHash('gone' + g + '|' + ids.join(',')) % 4); o.spread = picks.size;
          return o; }""")
        print(json.dumps(r))
        ok = r["scuba"][:3] == [0, True, "dive"] and r["scuba"][4] and r["ski"][:3] == [0, True, "boat"] and r["ski"][4] and not r["ski"][5] \
             and r["fish"][:3] == [0, True, "boat"] and r["fish"][4] and r["fish"][5] and r["guns"][0] == 150 and r["guns"][1] == 3 and r["guns"][2] \
             and r["name"] == "Dev squad" and r["spread"] == 4
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

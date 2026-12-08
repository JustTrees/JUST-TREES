"""3.81: Treeocashing's start screen and the wreck marks.
The start screen on the planet is a big floating globe (not the flat little map): pointing at it chooses the nearest land, a pin shows it,
the panel says where; Play builds the land there and puts your next cache close by. New planet / Play show (no Settings); a guest gets Play.
The shipwrecks only show on the maps (globe and flat) while you're aboard a dive ship or diving. Usage: python3 dev/test_381.py dbg.html"""
import os, sys, asyncio, json, re
from playwright.async_api import async_playwright
here = os.path.dirname(os.path.abspath(__file__))
GEN = re.search(r'GEN = """(.*?)"""', open(os.path.join(here, "test_275.py")).read(), re.S).group(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 400, "height": 260})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300])); pg.on("console", lambda m: errs.append(m.text[:300]) if m.type == "error" else None)
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_timeout(500)
        await pg.evaluate(GEN, 0)
        o = await pg.evaluate("""() => { const o = {}, T = D.THREE, P = D.P, G = D.GLOBE;
          o.on = D.geoPickOn(true);
          D.state = 'menu'; D.startFly(); o.stage = D.VRUI.stage; const U = D.VRUI.dio && D.VRUI.dio.userData; o.globe = !!(U && U.globe); o.fadeGo = !!D.VRUI.fadeGo;
          const Pv = D.VRUI.panels.preview, lab = w => w.labelFn ? w.labelFn() : w.label, shown = Pv.widgets.filter(w => w.kind === 'btn' && !(w.hide && w.hide())).map(lab); o.btns = shown;
          for (let i = 0; i < 400; i++) D.geoGlobeBump(U.U0);   // (let the bumps finish)
          // point at the far side of the planet: the pin moves there, on land
          const p0 = G.p.slice(), far = [-p0[0], -p0[1], -p0[2]]; const ok = D.geoPickAt(new T.Vector3(far[0] * .1, far[1] * .1, far[2] * .1));
          const q = D.GEO.pickP; o.pick = [ok, !!q, q ? +(D.glArc(q, far) * G.R / 1000).toFixed(2) : -1, q ? G.landAt(q) > 1.5 : false, q ? +(D.glArc(q, p0) * G.R / 1000).toFixed(1) : 0];
          const pp = U.pin.position.clone().normalize(); o.pin = q ? +Math.hypot(pp.x - q[0], pp.y - q[1], pp.z - q[2]).toFixed(3) : -1;
          D.uiDraw(Pv);
          // play: the land there, the next cache close by
          D.geoPickGo(); D.state = 'play'; for (let i = 0; i < 30; i++) { D.endlessTick(1 / 30); D.geoTick(1 / 30); }
          let bd = 1e9; for (const c of D.GEO.caches) if (!D.GEO.found.has(c.id)) bd = Math.min(bd, D.glArc(D.GLOBE.p, c.p) * G.R);
          o.after = [+(D.glArc(D.GLOBE.p, q) * G.R).toFixed(0), D.H(P.x, P.z) > D.water, Math.round(bd), D.GEO.pickP];
          // the sea alone (no land within 3 km): refused
          let sea = null; for (let k = 0; k < 4000 && !sea; k++) { const r = D.glNorm([Math.random() * 2 - 1, Math.random() * 2 - 1, Math.random() * 2 - 1]); if (G.contS(r, r[0] * G.R, r[1] * G.R, r[2] * G.R) < -.3 && !D.geoPickLand(r)) sea = r; }
          o.sea = sea ? D.geoPickLand(sea) === null : 'none found';
          // wrecks on the maps: only aboard a dive ship
          D.GEO.items.add('diveship'); o.wrk = [D.wrkOn(), D.wrkAboard()];
          D.BT.ride = { V: { kind: 'dive' } }; o.wrkRide = D.wrkAboard(); D.BT.ride = { V: { kind: 'boat' } }; o.wrkBoat = D.wrkAboard(); D.BT.ride = null;
          D.DIVE.on = true; o.wrkDive = D.wrkAboard(); D.DIVE.on = false;
          const Pa = D.VRUI.panels.pause, cs = Pa.widgets.find(w => w.label === 'Change settings'); o.pauseSet = [!!cs, cs && cs.hide()];
          return o; }""")
        print(json.dumps(o))
        ok = (o["on"] and o["stage"] == "preview" and o["globe"] and not o["fadeGo"] and o["btns"] == ["New planet", "Play"]
              and o["pick"][0] and o["pick"][3] and o["pick"][2] < 3.1 and o["pick"][4] > 10 and o["pin"] < .01
              and o["after"][0] < 300 and o["after"][1] and o["after"][2] < 800 and o["after"][3] is None and o["sea"] is True
              and o["wrk"] == [True, False] and o["wrkRide"] and not o["wrkBoat"] and o["wrkDive"] and o["pauseSet"] == [True, True])
        errs = [e for e in errs if "WebGL" not in e and "GPU" not in e]
        print("errors:", errs[:5] if errs else "none"); print("PASS" if ok and not errs else "FAIL"); await b.close(); sys.exit(0 if ok and not errs else 1)
asyncio.run(main())

"""(4.54) PC: every gun is locked to the view: after a big mouse move it sits exactly where it was on screen the very next frame
(no lag, no twitch when what's under the crosshair changes distance), barrel toward the crosshair 40 m out. AR, SMG, pistol, sniper.
Usage: python3 dev/test_pc_aim.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
GEN = re.search(r'GEN = """(.*?)"""', open(sys.path[0] + "/test_275.py").read(), re.S).group(1)
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 400, "height": 260})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(500)
        await pg.evaluate(GEN, 80); await pg.evaluate(PC)
        r = await pg.evaluate("""() => { const T = D.THREE, o = {};
          const rel = () => { D.camera.updateMatrixWorld(true); const G = D.vr.gun, ci = D.camera.quaternion.clone().invert();
            return { q: ci.clone().multiply(G.quaternion), p: G.position.clone().sub(D.camera.position).applyQuaternion(ci) }; };
          for (const g of ['ar', 'smg', 'pistol', 'hunt']) { D.pickGun(g); D.vr.climb = 0; D.vr.kick = 0;
            D.PCX.pitch = -Math.atan2(D.camera.position.y - D.groundAt(D.P.x, D.P.z), 25); fr(12); const a = rel();   // near ground
            D.PCX.pitch = .15; D.PCX.yaw = (D.PCX.yaw || 0) + .7; fr(1); const b = rel();                                 // one frame after a big mouse move, at the sky
            const turn = 2 * Math.acos(Math.min(1, Math.abs(a.q.dot(b.q)))) * 180 / Math.PI, slide = a.p.distanceTo(b.p);
            const G = D.vr.gun, S = D.GUNSPOT[D.vr.gunKind], mz = G.localToWorld(new T.Vector3(...S.muzzle)), fwd = new T.Vector3(0, 0, -1).applyQuaternion(G.quaternion);
            const cf = new T.Vector3(0, 0, -1).applyQuaternion(D.camera.quaternion), tgt = D.camera.position.clone().addScaledVector(cf, 40);
            o[g] = [+turn.toFixed(3), +slide.toFixed(4), +(fwd.angleTo(tgt.sub(mz)) * 180 / Math.PI).toFixed(2)]; }
          D.PCX.pitch = 0; fr(3); return o; }""")
        print(json.dumps(r))
        ok = all(v[0] < .2 and v[1] < .002 and v[2] < 1.0 for v in r.values())   # locked to the view (no lag or twitch), barrel at the crosshair 40 m out
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

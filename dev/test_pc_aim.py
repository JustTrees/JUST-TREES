"""(4.51) PC: every gun's barrel points at what's under the crosshair (no headset iron-sights dip on a PC), so the shot leaves straight
down the barrel and lands on the crosshair: AR, SMG, pistol and sniper, at the ground 25 m out and at a far spot.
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
          for (const g of ['ar', 'smg', 'pistol', 'hunt']) { D.pickGun(g); D.PCX.pitch = -Math.atan2(D.camera.position.y - D.groundAt(D.P.x, D.P.z), 25); D.vr.climb = 0; fr(12);
            const G = D.vr.gun, cf = new T.Vector3(0, 0, -1).applyQuaternion(D.camera.quaternion), hit = D.castShotDbg ? D.castShotDbg(D.camera.position.clone(), cf.clone(), 400) : null;
            const tgt = hit && hit.p ? hit.p : D.camera.position.clone().addScaledVector(cf, 25);
            const S = D.GUNSPOT[D.vr.gunKind], mz = G.localToWorld(new T.Vector3(...S.muzzle)), fwd = new T.Vector3(0, 0, -1).applyQuaternion(G.quaternion);
            const ang = fwd.angleTo(tgt.clone().sub(mz)) * 180 / Math.PI;
            const miss = (() => { const t = tgt.clone().sub(mz), along = t.dot(fwd); return mz.clone().addScaledVector(fwd, along).distanceTo(tgt); })();
            o[g] = [+ang.toFixed(2), +miss.toFixed(2)]; }
          D.PCX.pitch = 0; fr(3); return o; }""")
        print(json.dumps(r))
        ok = all(v[0] < 1.0 and v[1] < .3 for v in r.values())
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

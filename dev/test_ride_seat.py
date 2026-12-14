"""(4.44) Horseback archery in a headset: you sit in the saddle (your eyes about 0.8 m over it, whatever your height; the body's hips in the
saddle, legs astride, not walking), and when the horse turns you turn with it: looking off to its right, you're still looking off to its
right after a bend. (And pictures of the rider, if given a folder.)"""
import os, sys, asyncio, json, base64, math
from playwright.async_api import async_playwright
T = 'file://' + os.path.abspath(sys.argv[1]); SHOTS = sys.argv[2] if len(sys.argv) > 2 and os.path.isdir(sys.argv[2]) else None
HERE = os.path.dirname(os.path.abspath(__file__))
SETUP = open(os.path.join(HERE, "test_mp.py")).read().split('SETUP = """', 1)[1].split('"""', 1)[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 640, "height": 480})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto(T); await pg.wait_for_timeout(800); await pg.evaluate(SETUP, "host")
        await pg.evaluate("""() => { D.vr.on = true; L.head.set(0, 1.75, 0); L.R.set(.2, 1.3, -.3); L.Lh.set(-.2, 1.3, -.3);
          D.ARCH.want = 'ride'; D.setMode('hunt'); Object.assign(D.set, { huntMap: 'island', size: 'large', density: .8, rough: .5, weather: 'clear', hour: 11, dino: false });
          D.mapRules(); D.setSeed(5150); D.generate(); D.state = 'play'; placeAt(D.P.x, D.P.z); frames(90); return 1; }""")
        for _ in range(40):                                  # (the body's model loads over the network: give it a moment)
            if await pg.evaluate("() => { frames(6); return !!D.vr.meC; }"): break
            await pg.wait_for_timeout(500)
        r = await pg.evaluate("""() => { frames(10); const A = D.ARCH, o = { ride: !!A.ride, horse: !!A.horse };
          const head = () => D.vr.readInputs().head, hyaw = () => { const f = new D.THREE.Vector3(0, 0, -1).applyQuaternion(D.vr.readInputs().headQ); return Math.atan2(-f.x, -f.z); };
          const ad = (a, b) => { let d = a - b; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
          o.eyeOverSaddle = +(head().y - A.saddleY).toFixed(2);
          const C = D.vr.meC; o.body = !!C;
          if (C) { o.pelvisOverSaddle = +(C.by.pelvis.getWorldPosition(new D.THREE.Vector3()).y - A.saddleY).toFixed(2);
            const fl = C.by.foot_l.getWorldPosition(new D.THREE.Vector3()), fr = C.by.foot_r.getWorldPosition(new D.THREE.Vector3());
            o.feetBelowSaddle = [+(A.saddleY - fl.y).toFixed(2), +(A.saddleY - fr.y).toFixed(2)]; o.feetApart = +Math.hypot(fl.x - fr.x, fl.z - fr.z).toFixed(2); }
          hq.setFromAxisAngle(new D.THREE.Vector3(0, 1, 0), -Math.PI / 2); frames(2); o.rel0 = +ad(hyaw(), A.h).toFixed(2);
          let turned = 0, h0 = A.h; for (let i = 0; i < 600; i++) { frames(1); turned = Math.max(turned, Math.abs(ad(A.h, h0))); }
          o.horseTurned = +turned.toFixed(2); o.rel1 = +ad(hyaw(), A.h).toFixed(2); hq.set(0, 0, 0, 1); frames(2);
          return o; }""")
        if SHOTS:
            for nm, side in (("ride_side", 1), ("ride_front", 0)):
                u = await pg.evaluate("""(side) => { const A = D.ARCH, H = A.horse.g, h = A.h, fx = -Math.sin(h), fz = -Math.cos(h), rx = Math.cos(h), rz = -Math.sin(h), c = D.camera;
                  if (D.vr.meC) D.vr.meC.top.visible = true; const p = H.position; c.fov = 50; c.near = .05; c.updateProjectionMatrix();
                  if (side) c.position.set(p.x + rx * 4.2 - fx * .6, p.y + 2.1, p.z + rz * 4.2 - fz * .6); else c.position.set(p.x + fx * 4.5 + rx * 1.2, p.y + 2.3, p.z + fz * 4.5 + rz * 1.2);
                  c.lookAt(p.x, p.y + 1.9, p.z); c.updateMatrixWorld(); D.renderer.xr.enabled = false; D.renderer.render(D.scene, c); return D.renderer.domElement.toDataURL('image/jpeg', .9); }""", side)
                open(os.path.join(SHOTS, nm + ".jpg"), "wb").write(base64.b64decode(u.split(",")[1]))
        print(json.dumps(r))
        ok = r["ride"] and abs(r["eyeOverSaddle"] - .82) < .2 and r["horseTurned"] > .15 and abs(r["rel1"] - r["rel0"]) < .35 \
             and (not r["body"] or (abs(r["pelvisOverSaddle"]) < .2 and min(r["feetBelowSaddle"]) > .35 and r["feetApart"] > .35))
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

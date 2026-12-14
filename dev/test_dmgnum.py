"""(4.48) Damage numbers in deathmatch (4.50: and on animals, every mode): "-N" where your hit lands (white, gold head shot, red kill). Full auto can't flood it: 16 tags made once,
no new texture or material per hit, rapid hits on one target add up on one number. Never smaller than ~1.7 degrees (far off still readable);
in a scope they're shrunk by the zoom. A real bullet into a bot shows one. (Picture to the folder if given.)"""
import os, sys, asyncio, json, base64
from playwright.async_api import async_playwright
T = 'file://' + os.path.abspath(sys.argv[1]); SHOTS = sys.argv[2] if len(sys.argv) > 2 and os.path.isdir(sys.argv[2]) else None
HERE = os.path.dirname(os.path.abspath(__file__))
SETUP = open(os.path.join(HERE, "test_mp.py")).read().split('SETUP = """', 1)[1].split('"""', 1)[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 640, "height": 400})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto(T); await pg.wait_for_timeout(800); await pg.evaluate(SETUP, "host")
        r = await pg.evaluate("""() => { D.vr.on = true; D.setSeed(4242); D.generate(); D.state = 'play'; placeAt(D.P.x, D.P.z); frames(5);
          const T3 = D.THREE, h = D.vr.readInputs().head, f = new T3.Vector3(0, 0, -1), o = {};
          const at = m => h.clone().addScaledVector(f, m);
          D.dmgNum(at(10), 12, 'x', 0); frames(3); D.dmgNum(at(10), 15, 'x', 1); const t0 = D.DMGN.tags.find(q => q.key === 'x');
          o.addUp = [t0.v, t0.mat.color.getHexString(), D.DMGN.tags.filter(q => q.t < 1).length];
          const tex0 = D.renderer.info.memory.textures, geo0 = D.renderer.info.memory.geometries, prog0 = D.renderer.info.programs.length;
          for (let i = 0; i < 300; i++) { D.dmgNum(at(5 + (i % 40)), 9, 'k' + (i % 40), i % 7 === 0 ? 1 : 0); frames(1); }
          o.flood = [D.DMGN.tags.length, D.renderer.info.memory.textures - tex0, D.renderer.info.memory.geometries - geo0, D.renderer.info.programs.length - prog0];
          for (const q of D.DMGN.tags) q.t = 9;
          D.dmgNum(at(5), 30, 'n', 0); D.dmgNum(at(300), 30, 'f', 2); frames(1);
          const ang = k => { const q = D.DMGN.tags.find(x => x.key === k); return +(q.grp.scale.x * .93 / q.grp.position.distanceTo(h) * 57.3).toFixed(2); };
          o.near = ang('n'); o.far = ang('f'); o.text = D.DMGN.tags.find(x => x.key === 'f').glyphs.filter(m => m.visible).length;
          D.vr.scoped = true; D.vr.zoomK = 8; const s1 = D.DMGN.tags.find(x => x.key === 'f').grp.scale.x; D.dmgNumTick(0); o.scopeK = +(s1 / D.DMGN.tags.find(x => x.key === 'f').grp.scale.x).toFixed(1); D.vr.scoped = false; D.vr.zoomK = 1;
          D.setMode('hunt'); D.set.dino = false; D.generate(); D.state = 'play'; frames(2); for (const q of D.DMGN.tags) q.t = 9; const A = D.addGround('buck', D.P.x + 20, D.P.z + 4); D.hitAnimal(A, 20, 0, false, 'ar'); const ta = D.DMGN.tags.find(q => q.key === A);
          o.animal = ta ? [ta.v, ta.mat.color.getHexString(), A.dead] : null;
          return o; }""")
        if SHOTS:
            u = await pg.evaluate("""() => { for (const q of D.DMGN.tags) q.t = 9; const h = D.vr.readInputs().head, T3 = D.THREE; D.dmgNum(h.clone().add(new T3.Vector3(-1.2, 0, -6)), 24, 'a', 0); D.dmgNum(h.clone().add(new T3.Vector3(0, .3, -9)), 88, 'b', 1); D.dmgNum(h.clone().add(new T3.Vector3(1.6, 0, -7)), 100, 'c', 2); D.dmgNumTick(.1);
              const c = D.camera; c.position.copy(h); c.quaternion.identity(); c.fov = 70; c.updateProjectionMatrix(); c.updateMatrixWorld(); D.renderer.xr.enabled = false; D.renderer.render(D.scene, c); return D.renderer.domElement.toDataURL('image/jpeg', .9); }""")
            open(os.path.join(SHOTS, "dmgnums.jpg"), "wb").write(base64.b64decode(u.split(",")[1]))
        print(json.dumps(r))
        ok = r["addUp"][0] == 27 and r["addUp"][1] == "ffd23a" and r["addUp"][2] == 1 and r["flood"] == [16, 0, 0, 0] and r["near"] > 1.2 and 1.5 < r["far"] < 1.9 and r["text"] == 3 and abs(r["scopeK"] - 8) < .2 and r["animal"] == [30, "ff4a3a", True]
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

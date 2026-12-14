"""(4.49) The bird camera on a PC. Taking it out no longer crashes the graphics (its screen's render target is set up like the photo ones:
the plain sRGB one lost the WebGL context, the black screen). The mouse wheel swaps empty hands and the camera; looking through it (right
click) the wheel zooms instead; a photo still works.
Usage: python3 dev/test_pc_cam.py dbg.html"""
import sys, asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 180})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_timeout(1200)
        await pg.evaluate("""() => { window.FREEZE = true; D.renderer.setAnimationLoop(null); D.pcxStart(); if (D.VRUI.on) D.vruiClose();
          D.BW.want = true; D.setMode('hike'); D.set.hikeMap = 'endless'; D.mapRules(); D.setSeed(777); D.generate(); D.state = 'play';
          let T = performance.now(); window.step = n => { for (let i = 0; i < n; i++) { T += 33; D.loop(T); } }; step(10); return 1; }""")
        o = {}
        await pg.mouse.move(160, 90); await pg.mouse.wheel(0, 120); await pg.evaluate("() => { step(4); return 1; }")
        o["out"] = await pg.evaluate("() => [D.BW.camOut, !!(D.BW.camM && D.BW.camM.visible), D.renderer.getContext().isContextLost()]")
        await pg.evaluate("() => { D.PCX.mb[2] = true; step(3); return 1; }"); z0 = await pg.evaluate("() => D.BW.camZ")
        await pg.mouse.wheel(0, -120); await pg.evaluate("() => { step(3); return 1; }")
        o["vfZoom"] = [z0, await pg.evaluate("() => D.BW.camZ"), await pg.evaluate("() => [D.vr.camVF, D.BW.camOut]")]
        o["photo"] = await pg.evaluate("() => { try { D.bwCamShoot(); } catch (e) { return String(e); } step(2); return !D.renderer.getContext().isContextLost(); }")
        await pg.evaluate("() => { D.PCX.mb[2] = false; step(3); return 1; }"); await pg.mouse.wheel(0, 120); await pg.evaluate("() => { step(4); return 1; }")
        o["away"] = await pg.evaluate("() => [D.BW.camOut, !D.renderer.getContext().isContextLost()]")
        print(json.dumps(o))
        ok = o["out"] == [True, True, False] and o["vfZoom"][1] > o["vfZoom"][0] and o["vfZoom"][2] == [True, True] and o["photo"] is True and o["away"] == [False, True]
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

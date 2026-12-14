"""(4.52) Every shader the game builds compiles: a map in spring (wildflowers, the little life), everything built up front (`warmRound`),
then drawn, with no "Shader Error" in the console. (4.37's wildflowers had '#include <fog_vertex> }' on one line: the shader failed to
compile, which stalled the game at the start of a round, and since 4.47's warm-up, right after opening.)
Usage: python3 dev/test_shaders_ok.py dbg.html"""
import sys, asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 180})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:200])); pg.on("console", lambda m: errs.append(m.text[:200]) if "Shader Error" in m.text or m.type == "error" else None)
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_timeout(800)
        r = await pg.evaluate("""() => { window.FREEZE = true; D.renderer.setAnimationLoop(null); D.setSeed(2468); D.setMode('hike');
          Object.assign(D.set, { hikeMap: 'island', size: 'small', lat: 40, hemi: 1, month: 5, hour: 11, weather: 'clear', density: .6, rough: .4 }); D.mapRules(); D.generate(); D.state = 'play';
          let T = performance.now(); for (let i = 0; i < 6; i++) { T += 33; D.loop(T); } D.warmRound(); for (let i = 0; i < 3; i++) { T += 33; D.loop(T); } return D.renderer.info.programs.length; }""")
        print(json.dumps(r))
        print("PASS" if not errs and r > 5 else "FAIL", errs[:3]); await b.close()
        if errs or not r > 5: sys.exit(1)
asyncio.run(main())

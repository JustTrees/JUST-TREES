"""(4.44) The menus stay put: opened, they're centred in front of you; turning to a side panel and clicking a button opens the next screen
in the same place (not wherever you were looking). Closed and opened again (from the game), they centre on you afresh."""
import os, sys, asyncio, json
from playwright.async_api import async_playwright
T = 'file://' + os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
SETUP = open(os.path.join(HERE, "test_mp.py")).read().split('SETUP = """', 1)[1].split('"""', 1)[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 240})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto(T); await pg.wait_for_timeout(800); await pg.evaluate(SETUP, "host")
        r = await pg.evaluate("""() => { const Y = new D.THREE.Vector3(0, 1, 0), ry = () => +D.VRUI.root.rotation.y.toFixed(3);
          if (D.VRUI.on) D.vruiClose(); hq.setFromAxisAngle(Y, .3); D.vruiOpen('home'); const a = ry();
          hq.setFromAxisAngle(Y, 1.2); D.vruiOpen('rooms'); const b = ry(); D.vruiOpen('hostpick'); const c = ry();
          D.vruiClose(); D.vruiOpen('home'); const d = ry(); return { a, b, c, d }; }""")
        print(json.dumps(r))
        ok = r["a"] == r["b"] == r["c"] and abs(r["d"] - r["a"]) > .5
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

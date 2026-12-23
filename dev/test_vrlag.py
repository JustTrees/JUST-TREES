"""(4.60) Riding in the headset: the vehicle you're on is drawn against last frame's play space (what the headset draws from), then put back.
Usage: python3 dev/test_vrlag.py dbg.html"""
import sys, asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width":320,"height":200})).new_page(); errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto("file://"+sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000)
        r = await pg.evaluate("""() => { const T = D.THREE, o = new T.Object3D(); o.position.set(10, 0, 5); o.updateMatrixWorld(true);
          D.JET.ride = { J: { obj: o } };
          const W = (x, yaw) => new T.Matrix4().compose(new T.Vector3(x, 0, 0), new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0), yaw), new T.Vector3(1,1,1));
          D.vrLagFix(W(0, 0)); const a = o.position.toArray(); D.vrLagUndo(); D.vrLagFix(W(2, 0)); const b = o.position.toArray(); D.vrLagUndo(); const c = o.position.toArray(); D.JET.ride = null; return { a, b, c }; }"""); print(r, errs); ok = r['b'] == [8, 0, 5] and r['a'] == r['c'] == [10, 0, 5] and not errs; print('PASS' if ok else 'FAIL')
        await b.close()
asyncio.run(main())

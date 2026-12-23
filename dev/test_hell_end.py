"""(4.63) The end of Hell, on a PC. Below full rank the lavafall only burns; at rank 10 walking into it glows white and takes you to the
centre of Hell: the inside of a ball 600 m across. You walk on its inside (the ball turns under you, you stay on its floor, down is out to
the wall); over your head, across the ball, is more land. The boss shape-shifts through its four forms as you shoot it (demon, dragon,
lava dragon, the heart of Hell) and throws fireballs; when the last form dies it bursts, the blast swallows you, and you wake up on Earth
where you went into Hell: Hell level complete.
Usage: python3 dev/test_hell_end.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, X = D.UG_X, Z = D.UG_Z;
  D.UNDER.surf = { x: D.P.x, z: D.P.z, y: D.P.y, yaw: 0 }; const surf = Object.assign({}, D.UNDER.surf); D.GEO.on = true; D.ugEnter(4, 'top'); let L = D.UNDER.cur;
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); if (D.UNDER.on && D.UNDER.cur && D.UNDER.cur.wrap) D.ugBeastsTick(1 / 30); D.MP.hp = 100; } };
  const tp = (x, z) => { D.P.x = X + x; D.P.z = Z + z; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; fr(2); };
  for (const A of D.UGB.list) A.ul = [A.ul[0] + 400, A.ul[1]];
  const F = D.UW_LF, dx = F.door[0], dz = F.door[1];
  // rank 9: it only burns
  D.HELL.rank = 9; tp(dx + F.fx * 3, dz + F.fz * 3); D.PCX.yaw = Math.atan2(F.fx, F.fz) - D.vr.yaw; D.PCX.k = { KeyW: true }; fx(60); D.PCX.k = {}; o.shut = !D.UNDER.go && D.UNDER.idx === 4;
  // rank 10: through
  D.HELL.rank = 10; tp(dx + F.fx * 3, dz + F.fz * 3); fx(3); o.aimLF = !!D.HELL.aim && Math.abs(D.HELL.aim.x - dx) < 1; D.PCX.k = { KeyW: true }; let go = null; for (let i = 0; i < 90 && D.UNDER.idx !== 5; i++) { fx(1); if (D.UNDER.go) go = D.UNDER.go.at; } D.PCX.k = {}; fx(100);
  o.go = go; o.idx = D.UNDER.idx; L = D.UNDER.cur; if (!L || !L.sph) return o;
  o.onFloor = +(D.P.y - L.Y - D.sphFloorAt(L, 0, 0)).toFixed(2); o.r0 = +(-(D.P.y - L.Y)).toFixed(1);
  // walk on the inside of the ball
  const q0 = L.rot.quaternion.clone(); D.PCX.k = { KeyW: true }; let off = 0; for (let i = 0; i < 180; i++) { fx(1); off = Math.max(off, Math.abs(D.P.y - L.Y - D.sphFloorAt(L, 0, 0)), Math.abs(D.P.x - X), Math.abs(D.P.z - Z)); } D.PCX.k = {};
  o.turned = +(q0.angleTo(L.rot.quaternion) * D.SPH_R).toFixed(1); o.walkOff = +off.toFixed(2);
  o.overhead = D.sphBelow(L, new D.THREE.Vector3(X, L.Y + D.SPH_R - 2, Z)) && !D.sphBelow(L, new D.THREE.Vector3(X, L.Y + 0, Z));
  // the boss: shoot it through its four shapes
  D.HELL.owned = new Set(["club", "axe", "bow", "sling", "xbow", "swords", "gun"]); D.HELL.weapon = "gun"; const B = D.HELL.boss; o.forms = []; let fb = 0;
  for (let i = 0; i < 2400 && B.alive; i++) { const c = B.tgt.c, h = D.camera.position, ddx = c.x - h.x, ddy = c.y - h.y, ddz = c.z - h.z;
    D.PCX.yaw = Math.atan2(-ddx, -ddz) - D.vr.yaw; D.PCX.pitch = Math.atan2(ddy, Math.hypot(ddx, ddz)); D.PCX.mb[0] = 1; fx(1);
    if (!o.forms.includes(B.form)) o.forms.push(B.form); if (B.hp > 150 && B.morph <= 0) B.hp = 150; fb = Math.max(fb, L.fb.filter(f => f.on).length); }
  D.PCX.mb[0] = 0; o.fireballs = fb; o.won = !!L.won;
  for (let i = 0; i < 200 && D.UNDER.on; i++) fx(1); fx(30);
  o.home = !D.UNDER.on; o.homeD = +Math.hypot(D.P.x - surf.x, D.P.z - surf.z).toFixed(2); o.done = D.HELL.done || 0;
  return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); await pg.evaluate(PC); r = await pg.evaluate(RUN)
        print(json.dumps(r))
        ok = r.get("shut") and r.get("aimLF") and r.get("go") == "glow" and r.get("idx") == 5 and abs(r.get("onFloor", 9)) < .05 and r.get("r0", 0) > 250 \
             and r.get("turned", 0) > 15 and r.get("walkOff", 9) < .3 and r.get("overhead") and r.get("forms") == [0, 1, 2, 3] and r.get("fireballs", 0) >= 1 and r.get("won") \
             and r.get("home") and r.get("homeD", 9) < .5 and r.get("done") == 1
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

"""(4.59) The Underworld, through the gate of bones under Skull Rock. On a PC: arriving puts you on its flat ground by the gate back up;
there are 10+ beasts (the land animals as skeletons with burning eyes, charred raptors, a T. rex), and they come for you and bite; you walk its
ash and rock (following the ground, never under it); the dead trees and the mountains round it stop you; the lava burns; the storm builds,
black rain falls, lightning strikes; walking back into the gate takes you up to the catacomb under Skull Rock.
Usage: python3 dev/test_underworld.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, X = D.UG_X, Z = D.UG_Z, C = D.SKULL.C, W = C.ways[0];
  const c = Math.cos(D.SKULL.yaw), s = Math.sin(D.SKULL.yaw), RL = (u, v) => [W.end.x + u * W.rx + v * W.dx, W.end.z + u * W.rz + v * W.dz], [bx, bz] = RL(0, W.R.vc + W.R.Rr - 5);
  D.UNDER.surf = { x: D.SKULL.x + bx * c + bz * s, z: D.SKULL.z - bx * s + bz * c, y: D.water + W.yR, yaw: 0 }; D.GEO.on = true;
  D.ugEnter(4, 'top'); const L = D.UNDER.cur; fr(3);
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); if (D.UNDER.on) D.ugBeastsTick(1 / 30); else D.skullTick(1 / 30); } };
  const loc = () => [D.P.x - X, D.P.z - Z], tp = (x, z) => { D.P.x = X + x; D.P.z = Z + z; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; fr(2); };
  const face = (x, z) => { const [px, pz] = loc(), dx = x - px, dz = z - pz; D.PCX.yaw = Math.atan2(-dx, -dz) - D.vr.yaw; D.PCX.pitch = 0; };
  o.idx = D.UNDER.idx; o.arriveY = +(D.P.y - L.Y).toFixed(2); o.trees = L.trees;
  const U = D.UGB.list; o.beasts = U.length; o.kinds = [...new Set(U.map(A => A.kind))].sort(); o.skel = U.filter(A => !A.uwk.dino && A.skel).length; o.notDino = U.filter(A => !A.uwk.dino).length; o.eyes = U.filter(A => A.eyes).length;
  // walk the land for 12 s, keeping to the ground
  D.MP.hp = 100; let off = 0, moved = 0; const [x0, z0] = loc(); face(0, 60); D.PCX.k = { KeyW: true };
  for (let i = 0; i < 360; i++) { if (i % 30 === 0) { const [px, pz] = loc(); face(px + Math.sin(i) * 20, pz - 30); } fr(1); const [px, pz] = loc(); off = Math.max(off, Math.abs(D.P.y - L.Y - D.uwFloor(L, px, pz))); D.MP.hp = 100; }
  D.PCX.k = {}; { const [px, pz] = loc(); moved = Math.hypot(px - x0, pz - z0); } o.walked = +moved.toFixed(1); o.offGround = +off.toFixed(2);
  // the mountains round it stop you
  tp(0, 140); { let rMax = 0; face(0, -600); D.PCX.k = { KeyW: true }; for (let i = 0; i < 900; i++) { fr(1); D.MP.hp = 100; const [px, pz] = loc(); rMax = Math.max(rMax, Math.hypot(px, pz)); } D.PCX.k = {}; o.rMax = +rMax.toFixed(1); }
  // a dead tree is in the way
  { let tr = null; for (const l of L.tb.values()) { tr = l[0]; break; } o.treeBlocks = !!tr && D.ugBlocked(L, tr[0], tr[1], .3); }
  // the lava burns
  { let lv = null; for (let k = 0; k < 4000 && !lv; k++) { const x = (Math.random() - .5) * 300, z = (Math.random() - .5) * 300; if (Math.hypot(x, z) < 150 && D.uwFloor(L, x, z) < -.5) lv = [x, z]; }
    if (lv) { tp(lv[0], lv[1]); D.MP.hp = 100; fr(45); o.lavaHp = Math.round(D.MP.hp); } D.MP.hp = 100; }
  // a beast comes for you and bites
  tp(0, 150); { const A = U.find(a => !a.dead && a.kind === 'wolf') || U.find(a => !a.dead && !a.uwk.dino); if (A) { A.ul = [6, 150]; A.ugs.st = 'charge'; A.ugs.t = 0; A.ugs.cd = 0; D.MP.hp = 100; for (let i = 0; i < 120 && D.MP.hp >= 100; i++) fx(1); o.bitten = D.MP.hp < 100; o.biter = A.kind; } D.MP.hp = 100; }
  // the storm: it builds, black rain, lightning
  L.stormGo = 1; L.storm = .9; L.boltT = 0; let fl = 0, rain = 0; for (let i = 0; i < 300; i++) { fx(1); D.MP.hp = 100; fl = Math.max(fl, L.flash); if (L.rain.visible) rain++; } o.flash = +fl.toFixed(2); o.rainFrames = rain;
  // back into the gate: up to the catacomb
  { for (const A of U) { A.ul = [A.ul[0] + 500, A.ul[1]]; } const Dg = L.doors[0]; tp(Dg.x, Dg.z - 2.5); face(Dg.x, Dg.z + 5); D.PCX.k = { KeyW: true }; for (let i = 0; i < 200 && D.UNDER.on; i++) { fx(1); D.MP.hp = 100; } D.PCX.k = {}; fx(40);
    o.back = !D.UNDER.on; o.backD = +Math.hypot(D.P.x - D.UNDER.surf.x, D.P.z - D.UNDER.surf.z).toFixed(2); o.backY = +(D.P.y - D.UNDER.surf.y).toFixed(2); o.cave = D.SKULL.cave; }
  return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); await pg.evaluate(PC); r = await pg.evaluate(RUN)
        print(json.dumps(r))
        ok = r["idx"] == 4 and abs(r["arriveY"] - 7) < .3 and r["trees"] > 300 and r["beasts"] >= 10 and "raptor" in r["kinds"] and "trex" in r["kinds"] and r["skel"] == r["notDino"] and r["eyes"] == r["beasts"] \
             and r["walked"] > 20 and r["offGround"] < .05 and r["rMax"] < 240 - 76 and r["treeBlocks"] and r.get("lavaHp", 0) < 100 and r.get("bitten") \
             and r["flash"] > .5 and r["rainFrames"] > 100 and r["back"] and r["backD"] < .5 and abs(r["backY"]) < .3 and r["cave"]
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

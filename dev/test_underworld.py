"""(4.59, 4.61) The Underworld (Hell), through the gate of bones under Skull Rock. On a PC: arriving puts you on its flat ground by the gate back up;
there are 10+ beasts (the land animals as skeletons with burning eyes, charred raptors, a T. rex), and they come for you and bite; you walk its
ash and rock (following the ground, never under it); the dead trees and the mountains round it stop you; the lava burns; the storm builds,
black rain falls, lightning strikes; walking back into the gate takes you up to the catacomb under Skull Rock.
(4.61) Hell is one 1.2 km square that loops: you fall in from high above (no steering) and land by the gate; the land joins up across
the edges and you walk straight over them; the beasts come round the loop with you; the craters hold lava; the volcanoes throw lava bombs;
walking up to a hell cache opens it and puts you up a rank; the watch's arrow points to the nearest cache.
Usage: python3 dev/test_underworld.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, X = D.UG_X, Z = D.UG_Z, C = D.SKULL.C, W = C.ways[0];
  const c = Math.cos(D.SKULL.yaw), s = Math.sin(D.SKULL.yaw), RL = (u, v) => [W.end.x + u * W.rx + v * W.dx, W.end.z + u * W.rz + v * W.dz], [bx, bz] = RL(0, W.R.vc + W.R.Rr - 5);
  D.UNDER.surf = { x: D.SKULL.x + bx * c + bz * s, z: D.SKULL.z - bx * s + bz * c, y: D.water + W.yR, yaw: 0 }; D.GEO.on = true;
  D.ugGo(4, 'fall'); let L = null, fallH = 0, landT = -1, steer = 0; D.PCX.k = { KeyW: true };
  for (let i = 0; i < 600; i++) { fr(1); if (D.UNDER.on) D.ugBeastsTick(1 / 30); if (D.UNDER.on && !L) { L = D.UNDER.cur; const [ax, az] = [D.P.x - D.UG_X, D.P.z - D.UG_Z]; fallH = D.P.y - L.Y - D.uwFloor(L, ax, az); o.fallXZ = [ax, az]; }
    if (L && D.UNDER.fall) { const [ax, az] = [D.P.x - D.UG_X, D.P.z - D.UG_Z]; steer = Math.max(steer, Math.hypot(ax - o.fallXZ[0], az - o.fallXZ[1])); }
    if (L && !D.UNDER.fall && landT < 0) { landT = i; break; } }
  D.PCX.k = {}; o.fallH = +fallH.toFixed(1); o.landT = landT; o.steer = +steer.toFixed(2); fr(40);
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); if (D.UNDER.on) D.ugBeastsTick(1 / 30); else D.skullTick(1 / 30); } };
  const loc = () => [D.P.x - X, D.P.z - Z], tp = (x, z) => { D.P.x = X + x; D.P.z = Z + z; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; fr(2); };
  const face = (x, z) => { const [px, pz] = loc(), dx = x - px, dz = z - pz; D.PCX.yaw = Math.atan2(-dx, -dz) - D.vr.yaw; D.PCX.pitch = 0; };
  o.idx = D.UNDER.idx; o.arriveY = +(D.P.y - L.Y).toFixed(2); o.trees = L.trees; o.chunks = L.chunks.length; o.caches = L.caches.length;
  const U = D.UGB.list; o.beasts = U.length; o.kinds = [...new Set(U.map(A => A.kind))].sort(); o.skel = U.filter(A => !A.uwk.dino && A.skel).length; o.notDino = U.filter(A => !A.uwk.dino).length; o.eyes = U.filter(A => A.eyes).length;
  // walk the land for 12 s, keeping to the ground
  D.MP.hp = 100; let off = 0, moved = 0; const [x0, z0] = loc(); face(0, 60); D.PCX.k = { KeyW: true };
  for (let i = 0; i < 360; i++) { if (i % 30 === 0) { const [px, pz] = loc(); face(px + Math.sin(i) * 20, pz - 30); } fr(1); const [px, pz] = loc(); off = Math.max(off, Math.abs(D.P.y - L.Y - D.uwFloor(L, px, pz))); D.MP.hp = 100; }
  D.PCX.k = {}; { const [px, pz] = loc(); moved = Math.hypot(px - x0, pz - z0); } o.walked = +moved.toFixed(1); o.offGround = +off.toFixed(2);
  // the loop: the land joins up across the edges; you walk straight over one; the land over the edge is drawn there
  { let gap = 0; for (let z = 0; z < 1200; z += 37) gap = Math.max(gap, Math.abs(D.uwFloor(L, 1199.8, z) - D.uwFloor(L, 1200.2, z)), Math.abs(D.uwFloor(L, z, -.2) - D.uwFloor(L, z, .2))); o.seamGap = +gap.toFixed(2);
    let zs = null; for (let z = 0; z < 1200 && !zs; z += 3) { let ok = true; for (let x = 1180; x <= 1225 && ok; x += 1) if (D.ugBlocked(L, x, z, .5, D.uwFloor(L, x - .3, z)) || D.uwFloor(L, x, z) < D.uwLavaAt(x, z) + .5) ok = false; if (ok) zs = z; }
    o.seamZ = zs; if (zs !== null) { tp(1185, zs); face(1300, zs); D.PCX.k = { KeyW: true }; let off2 = 0; for (let i = 0; i < 420; i++) { fx(1); D.MP.hp = 100; const [px, pz] = loc(); off2 = Math.max(off2, Math.abs(D.P.y - L.Y - D.uwFloor(L, px, pz))); } D.PCX.k = {};
      const [px] = loc(); o.crossX = +px.toFixed(1); o.crossOff = +off2.toFixed(2); const C = L.chunks[0 + Math.floor(D.uwW(zs) < 0 ? 0 : 0)], Cn = L.chunks.find(c => c.cx === 100 && Math.abs(c.cz - (Math.floor(((zs % 1200) + 1200) % 1200 / 200) * 200 + 100)) < 1);
      o.overEdge = !!Cn && Cn.g.visible && Cn.g.position.x === 1200; } }
  // a beast left far behind comes round the loop
  { const A = U.find(a => !a.dead); if (A) { const [px, pz] = loc(); A.ul = [px - 1100, pz]; A.ugs.st = 'roam'; D.ugBeastsTick(1 / 30); o.beastWrap = +(A.ul[0] - px).toFixed(1); } }
  // the craters hold lava; the volcanoes throw lava bombs
  o.craterLava = D.UW_VOL.map(V => +D.uwLavaAt(V.x, V.z).toFixed(1)); { const [px, pz] = loc(); L.bombT = 0; let flew = 0, landed = 0; const V = D.UW_VOL[0];
    for (let i = 0; i < 360; i++) { fx(1); D.MP.hp = 100; const on = L.bombs.filter(b => b.on).length; flew = Math.max(flew, on); if (i > 0 && on < flew) landed = 1; if (i % 60 === 0) L.bombT = 0; } o.bombs = flew; o.bombLanded = landed; }
  // a hell cache: walk up to it and it opens, rank 2; the arrow points to the nearest
  { const Q = L.caches[0]; D.HELL.rank = 1; tp(Q.x + 8, Q.z); fx(2); D.hellArrowTick(D.vr.I || { head: D.camera.position, headQ: D.camera.quaternion, hands: {} }); o.arrow = !!(D.HELL.arrow && D.HELL.arrow.visible); o.aimed = D.HELL.aim === Q;
    tp(Q.x + 1, Q.z); fx(3); o.cacheOpen = Q.open; o.rank = D.HELL.rank; }
  // a dead tree is in the way
  { let tr = null; for (const l of L.tb.values()) { tr = l[0]; break; } o.treeBlocks = !!tr && D.ugBlocked(L, tr[0], tr[1], .3) && D.ugBlocked(L, tr[0] + 1200, tr[1] - 2400, .3); }
  // the lava burns
  { let lv = null; for (let k = 0; k < 4000 && !lv; k++) { const x = Math.random() * 1200, z = Math.random() * 1200; if (D.uwFloor(L, x, z) < -.5) lv = [x, z]; }
    if (lv) { tp(lv[0], lv[1]); D.MP.hp = 100; fr(45); o.lavaHp = Math.round(D.MP.hp); } D.MP.hp = 100; }
  // a beast comes for you and bites
  tp(D.UW_ARR[0], D.UW_ARR[1] - 6); { const A = U.find(a => !a.dead && a.kind === 'wolf') || U.find(a => !a.dead && !a.uwk.dino); if (A) { A.ul = [D.UW_ARR[0] + 6, D.UW_ARR[1] - 6]; A.ugs.st = 'charge'; A.ugs.t = 0; A.ugs.cd = 0; D.MP.hp = 100; for (let i = 0; i < 120 && D.MP.hp >= 100; i++) fx(1); o.bitten = D.MP.hp < 100; o.biter = A.kind; } D.MP.hp = 100; }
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
        ok = r["idx"] == 4 and 200 < r["fallH"] < 260 and 0 < r["landT"] < 420 and r["steer"] < .05 and abs(r["arriveY"] - 9) < .3 and r["trees"] > 800 and r["chunks"] == 36 and r["caches"] >= 10 \
             and r["beasts"] >= 10 and "raptor" in r["kinds"] and "trex" in r["kinds"] and r["skel"] == r["notDino"] and r["eyes"] == r["beasts"] \
             and r["walked"] > 20 and r["offGround"] < .05 and r["seamGap"] < 1 and r["seamZ"] is not None and r["crossX"] > 1205 and r["crossOff"] < .05 and r["overEdge"] and abs(r["beastWrap"] - 100) < 1 \
             and all(c > 40 for c in r["craterLava"]) and r["bombs"] >= 1 and r["bombLanded"] and r["arrow"] and r["aimed"] and r["cacheOpen"] and r["rank"] == 2 \
             and r["treeBlocks"] and r.get("lavaHp", 0) < 100 and r.get("bitten") and r["flash"] > .5 and r["rainFrames"] > 100 and r["back"] and r["backD"] < .5 and abs(r["backY"]) < .3 and r["cave"]
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

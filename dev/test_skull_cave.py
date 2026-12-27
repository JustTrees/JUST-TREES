"""(4.55, 4.59) Skull Rock's beach and tunnel. On a PC, from the beach at the back of the hollow: walk the torch-lit tunnel straight back and down
(140 m, under the sea, never "under water"), into the round room, then each winding way to its room: the catacomb (up to its gate of bones, by day
shut: you stop at it) and the tomb (through the brick passage, up the three steps, stopped by the great stone door). The walls stop you,
you can't climb them, the beach's sides don't lift you up the skull, and the sea's surface is cut out of the tunnel.
Usage: python3 dev/test_skull_cave.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = """(seed) => { window.FREEZE = true; D.renderer.setAnimationLoop(null); D.setSeed(seed); D.setVR(true); D.vr.on = true; D.setMode('hunt'); D.MP.code = ''; D.set.geoNet = false;
  Object.assign(D.set, { env: 'climate', land: 'natural', lat: 40, hemi: 1, month: 6, hour: 11, weather: 'clear', density: .6, rough: .5, dino: false }); D.set.huntMap = 'globe'; D.mapRules();
  D.generate(); D.state = 'play'; D.STZ.off = true; D.SKULL.show = true; D.geoTeleport(D.GLOBE.skull.c);   // (4.76: shown and open, as if the treasure map were done)
  for (let i = 0; i < 600 && !(D.SKULL.on && D.SKULL.C && D.SKULL.C.tg); i++) D.skullTick(1 / 30);
  const S = D.SKULL, C = S.C, c = Math.cos(S.yaw), s = Math.sin(S.yaw); window.W = (lx, lz) => [S.x + lx * c + lz * s, S.z - lx * s + lz * c];
  const b = W(0, -.62 * C.R); D.P.x = b[0]; D.P.z = b[1]; D.P.y = D.water + D.skBeachH(C, 0, -.62 * C.R) + .05; D.P.vy = 0; D.P.onGround = true; return { on: S.on, R: +C.R.toFixed(1), torches: C.tg.length }; }"""
WALK = """() => { const S = D.SKULL, C = S.C, o = { minUp: 1e9, under: 0, drown: 0, notCave: 0, maxLat: 0, stuck: 0 };
  const tp = (lx, lz, yl) => { const p = W(lx, lz); D.P.x = p[0]; D.P.z = p[1]; D.P.y = D.water + yl; D.P.vy = 0; D.P.onGround = true; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.oy = D.P.y + D.vr.hOff; D.vr.goodX = undefined; D.vr.lastL = null; D.skullTick(0); fr(3); };
  const loc = () => D.skullLocal(D.P.x, D.P.z), lat = (lx, lz) => Math.abs(lx - C.xm(C.z0 - lz));
  const face = (lx, lz) => { const [px, pz] = loc(), dx = lx - px, dz = lz - pz, wx = dx * Math.cos(S.yaw) + dz * Math.sin(S.yaw), wz = -dx * Math.sin(S.yaw) + dz * Math.cos(S.yaw); D.PCX.yaw = Math.atan2(-wx, -wz) - D.vr.yaw; D.PCX.pitch = 0; };
  const step = n => { for (let i = 0; i < n; i++) { fr(1); D.skullTick(1 / 30); if (D.UWunder) o.under++; if (D.UW.drown > 0) o.drown++; } };
  o.underBefore = D.UWunder; D.PCX.k = { KeyW: true };
  // the beach to the bottom of the tunnel
  let last = 0, t = 0;
  for (; t < 2400; t++) { const [lx, lz] = loc(), s = C.z0 - lz; if (s > C.L + 1) break; face(C.xm(s + 3), C.z0 - s - 3); step(1);
    const [lx2, lz2] = loc(), s2 = C.z0 - lz2; if (s2 > C.sOut + 3 && s2 < C.L) { if (!D.SKULL.cave) o.notCave++; o.maxLat = Math.max(o.maxLat, lat(lx2, lz2)); o.minUp = Math.min(o.minUp, D.P.y - (D.water + C.fm(s2))); }
    if (t % 60 === 59) { if (s2 - last < .5) o.stuck++; last = s2; } }
  const [lx, lz] = loc(); o.reachedS = +(C.z0 - lz).toFixed(1); o.walkSec = Math.round(t / 30); o.bottomY = +(D.P.y - D.water).toFixed(1); o.yJ = +C.yJ.toFixed(1); o.caveThere = D.SKULL.cave;
  o.waterCut = D.WATER_U.uCaveB.value.w;
  // a wall: turn and walk into it for 3 s
  { const s = 60; tp(C.xm(s), C.z0 - s, C.fm(s)); const q = loc(); face(q[0] + 20, q[1]); step(90); const r = loc(); o.wallLat = +lat(r[0], r[1]).toFixed(2); o.wallUp = +(D.P.y - D.water - C.fm(C.z0 - r[1])).toFixed(2); }
  // (4.59) each winding way: follow it to its room, then walk on toward the far wall (the gate of bones / the great stone door) and keep pushing
  o.ends = [];
  const BY = D.BEYOND, bh = BY.hell, bv = BY.heaven;
  for (const W of C.ways) { if (W.room === "dino") { BY.hell = BY.heaven = false; tp(C.cx, C.cz, C.yJ); let sm = 0; for (let i = 0; i < 300; i++) { const j = Math.min(W.pts.length - 1, 6); face(W.pts[j].x, W.pts[j].z); step(1); const w = D.skWayNear(W, ...loc()); if (w) sm = Math.max(sm, w[1]); } o.dShutT = +sm.toFixed(1); BY.hell = BY.heaven = true; BY.pick = ""; D.GEO.on = true; }
    tp(C.cx, C.cz, C.yJ); let tMax = -9, vMax = -9, uMax = 0, low = 1e9;
    const RL = (u, v) => [W.end.x + u * W.rx + v * W.dx, W.end.z + u * W.rz + v * W.dz];
    for (let i = 0; i < 1500; i++) { const [px, pz] = loc(), w = D.skWayNear(W, px, pz), t = w ? w[1] : W.L + 1;
      if (t < W.L - 1) { const j = Math.min(W.pts.length - 1, Math.ceil(t) + 2); face(W.pts[j].x, W.pts[j].z); } else { const g = RL(0, 40); face(g[0], g[1]); }
      step(1); const [qx, qz] = loc(), w2 = D.skWayNear(W, qx, qz); if (w2) tMax = Math.max(tMax, w2[1]);
      const du = qx - W.end.x, dv = qz - W.end.z, u = du * W.rx + dv * W.rz, v = du * W.dx + dv * W.dz; vMax = Math.max(vMax, v); if (v > 1) uMax = Math.max(uMax, Math.abs(u)); low = Math.min(low, D.P.y - D.water - W.yR);
      if (D.UNDER.go) break; }
    if (W.room === "cata") { D.SKULL.openAll = true; D.GEO.on = true; for (let i = 0; i < 150 && !D.UNDER.go; i++) step(1); o.gateGo = !!D.UNDER.go; o.surfY = D.UNDER.surf ? +(D.UNDER.surf.y - D.water - W.yR).toFixed(2) : null; D.UNDER.go = null; D.SKULL.openAll = false; }
    o.ends.push({ room: W.room, wayT: +tMax.toFixed(1), L: W.L, far: +vMax.toFixed(1), y: +(D.P.y - D.water - W.yR).toFixed(2), low: +low.toFixed(2), cave: D.SKULL.cave, went: !!D.UNDER.go || (W.room === "dino" && D.DW.n > 0) }); D.UNDER.go = null; }
  BY.hell = bh; BY.heaven = bv; o.branches = C.br.length; o.holes = C.holes.length;
  if (D.DW.n > 0) { D.geoTeleport(D.GLOBE.skull.c); for (let i = 0; i < 600 && !(D.SKULL.on && D.SKULL.C && D.SKULL.C.tg); i++) D.skullTick(1 / 30); }   // (4.78: the third way's portal took you to the Lost Islands: back)
  // the beach: walk to the side of the hollow, you stay on the sand
  { tp(0, -.62 * C.R, D.skBeachH(C, 0, -.62 * C.R)); const q = loc(); face(q[0] + 200, q[1]); step(240); o.beachSideY = +(D.P.y - D.water).toFixed(2); o.beachCave = D.SKULL.cave; o.beachDry = D.SKULL.dry; }
  D.PCX.k = {}; return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        a = await pg.evaluate(SETUP, int(sys.argv[2]) if len(sys.argv) > 2 else 4242); await pg.evaluate(PC); r = await pg.evaluate(WALK); r.update(a)
        print(json.dumps(r))
        ok = r["on"] and r["torches"] >= 12 and r["reachedS"] > 140 and r["under"] == 0 and r["drown"] == 0 and r["notCave"] == 0 and r["maxLat"] < 1.4 and r["minUp"] > -.3 \
             and abs(r["bottomY"] - r["yJ"]) < .6 and r["waterCut"] == 2 and r["wallLat"] < 1.4 and r["wallUp"] < .3 \
             and len(r["ends"]) == 3 and r["ends"][2]["room"] == "dino" and r["ends"][2]["went"] and r.get("dShutT", 9) < 4 and r["branches"] >= 6 and all(e["wayT"] > e["L"] - 2 and e["low"] > -.3 and (e["cave"] or e["room"] == "dino") for e in r["ends"]) and r["ends"][0]["room"] == "cata" and 16 < r["ends"][0]["far"] < 19.5 and r["ends"][1]["room"] == "tomb" and 24 < r["ends"][1]["far"] < 26.7 and r["ends"][1]["y"] > .5 and r.get("gateGo") and r.get("surfY") == 0 and r["beachSideY"] < 2 and not r["beachCave"] and r["beachDry"]
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

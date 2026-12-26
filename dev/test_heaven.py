"""(4.72) Heaven and the alien truth, on a PC. The portal lock (pick one, the other is stone till yours is beaten). Olympus: the white horse
(ride the cloud road, hit 16 of 24 discs), the stones (fling yourself up from stone to stone, ring the bell), the cloud maze (find the way out); each medal moves the sky on
toward night; champion: the marble fades to alien, and you're on the mothership. The false god: shoot it down; the alien's beam takes you
to the moon: crawlers and the void worm; kill it and you wake on Earth with globe teleport. And losing: the clock runs out, you wake on Earth.
Usage: python3 dev/test_heaven.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, X = D.UG_X, Z = D.UG_Z, H = D.HV, BY = D.BEYOND;
  Object.assign(BY, { pick: '', hell: 0, heaven: 0, tp: 0 }); o.lock0 = [D.beyondCan('hell'), D.beyondCan('heaven')];
  BY.pick = 'hell'; o.lock1 = [D.beyondCan('hell'), D.beyondCan('heaven')]; BY.pick = '';
  D.UNDER.surf = { x: D.P.x, z: D.P.z, y: D.P.y, yaw: 0 }; const surf = Object.assign({}, D.UNDER.surf); D.GEO.on = true; D.ugEnter(6, 'top'); let L = D.UNDER.cur;
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); if (!H.trial || H.trial.t > 1) D.MP.hp = 100; } };
  const tp = (x, z, y) => { D.P.x = X + x; D.P.z = Z + z; if (y !== undefined) D.P.y = L.Y + y; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; fr(2); };
  const aim = c => { const h = D.camera.position, dx = c.x - h.x, dy = c.y - h.y, dz = c.z - h.z; D.PCX.yaw = Math.atan2(-dx, -dz) - D.vr.yaw; D.PCX.pitch = Math.atan2(dy, Math.hypot(dx, dz)); };
  o.heaven = !!(L && L.hv === 'heaven'); o.onFloor = +(D.P.y - L.Y).toFixed(2); o.weapon = D.HELL.weapon; fx(10); o.sky0 = +H.sky.toFixed(2);
  // the stones first: on a PC, Space by a stone throws you at the stone you look at; you catch it. The bell, and the Eye of Apollo
  tp(62, 0); fx(5); o.horseLocked = !H.trial;
  tp(0, -63); fx(5); o.stonesStart = H.trial && H.trial.k; fx(110); const st = L.stones; let best = 0, caught = 0;
  tp(st[0].c.x + .8, st[0].c.z + .8);
  for (let n = 0; n < 6; n++) { const me = H.hang || st[0], nx = st.filter(q => q !== me && q.c.y > me.c.y && q.c.distanceTo(me.c) < 6).sort((p, q) => p.c.distanceTo(me.c) - q.c.distanceTo(me.c))[0];
    aim(nx.c.clone().add(L.group.position)); D.input.jump = true; for (let i = 0; i < 90; i++) { fx(1); best = Math.max(best, D.P.y - L.Y); if (H.hang && H.hang !== me) break; } if (H.hang && H.hang !== me) caught++; }
  o.flungUp = +best.toFixed(1); o.caught = caught; H.hang = null;
  tp(L.bell.x + .5, L.bell.z + .5, 124); fx(10); o.stonesDone = H.done.has('stones'); o.eye = H.eye; fx(180); o.medals1 = H.medals; o.medalVis = L.medals.filter(m => m.visible).length;
  // the white horse: one arrow at each target, near it, and the Eye of Apollo turns it in
  tp(62, 0); fx(5); o.horseStart = H.trial && H.trial.k; o.riding = !!H.ride; fx(110); let real = 0, s0 = -1, shots = 0; const shotAt = new Set();
  for (let i = 0; i < 9000 && H.trial; i++) { const T = H.tg.filter(t => t.on && !shotAt.has(t) && t.c.distanceTo(D.camera.position) < 40 && t.c.distanceTo(D.camera.position) > 8)[0];
    if (T) { const off = new D.THREE.Vector3(.6, .5, 0); D.PCX.mb[0] = 1; for (let k = 0; k < 28; k++) { aim(T.c.clone().add(off)); fx(1); } D.PCX.mb[0] = 0; fx(1); shotAt.add(T); shots++; }
    const h0 = H.trial ? H.trial.hits : 0; fx(1); if (H.trial && H.trial.hits > h0) real++; if (i === 300) s0 = H.ride ? H.ride.s : -1; }
  D.PCX.mb[0] = 0; o.realHits = real; o.shots = shots; o.rode = s0 > 50; o.horseDone = H.done.has('horse'); o.stillUp = D.UNDER.on; fx(180);
  // the cloud labyrinth: its walls stop you; the centre finishes it
  tp(-56, 0); fx(5); o.mazeStart = H.trial && H.trial.k; fx(110); o.mz0 = +(D.P.x - X).toFixed(1); D.PCX.yaw = Math.PI / 2 - D.vr.yaw; D.PCX.pitch = 0; D.PCX.k = { KeyW: true }; fx(300); D.PCX.k = {}; o.mazeX = +(D.P.x - X).toFixed(1);
  o.walls = L.lab.segs.length; tp(D.HV_LB ? -124 : -124, 0); fx(10); o.mazeDone = H.done.has('maze'); o.skyGo = H.skyGo; o.realSky = D.sky ? D.sky.visible : null;
  fx(120); o.phase = H.phase; o.spear = D.HELL.owned.has('spear'); H.champT = 14.5; for (let i = 0; i < 900 && D.UNDER.idx !== 7; i++) fx(1); o.alien = +H.alien.toFixed(2); o.ship = D.UNDER.idx;
  L = D.UNDER.cur; if (!L || L.hv !== 'ship') return o; fx(30);
  // the false god
  const B = H.boss; o.plasma = D.HELL.weapon; let orbs = 0; for (let i = 0; i < 150; i++) { fx(1); orbs = Math.max(orbs, H.orbs.filter(q => q.on).length); }
  for (let i = 0; i < 2400 && !B.dead; i++) { aim(B.T.c); D.PCX.mb[0] = 1; fx(1); orbs = Math.max(orbs, H.orbs.filter(q => q.on).length); if (B.hp > 300) B.hp = 300; }
  D.PCX.mb[0] = 0; o.godDead = B.dead; o.orbs = orbs; for (let i = 0; i < 700 && D.UNDER.idx !== 8; i++) fx(1); o.moon = D.UNDER.idx;
  L = D.UNDER.cur; if (!L || L.hv !== 'moon') return o; fx(30); o.crawlers = H.crawl.length; o.ray = D.HELL.weapon;
  const W = H.worm; for (let i = 0; i < 2400 && W.st !== 'up'; i++) { fx(1); for (const C of H.crawl) { C.x += 500; } } o.wormUp = W.st;
  for (let i = 0; i < 1200 && !W.dead; i++) { aim(W.T.c); D.PCX.mb[0] = 1; fx(1); if (W.hp > 200) W.hp = 200; if (W.st === 'under' || W.st === 'dive') { W.st = 'up'; W.t = 0; } }
  D.PCX.mb[0] = 0; o.wormDead = W.dead; for (let i = 0; i < 300 && D.UNDER.on; i++) fx(1); fx(20);
  o.home = !D.UNDER.on; o.homeD = +Math.hypot(D.P.x - surf.x, D.P.z - surf.z).toFixed(2); o.saved = [BY.heaven, BY.tp, BY.pick];
  // losing: back up, start the climb, let the clock run out
  BY.pick = 'heaven'; D.ugEnter(6, 'top'); L = D.UNDER.cur; o.reset = [H.medals, H.sky]; tp(0, -63); fx(5); fx(110); H.trial.t = .05; for (let i = 0; i < 200 && D.UNDER.on; i++) fr(1); fx(10);
  o.lostHome = !D.UNDER.on; o.lockAfterLoss = [D.beyondCan('hell'), D.beyondCan('heaven')];
  // falling out of Heaven: through the clouds to random Earth land, no gliding
  BY.pick = 'heaven'; D.ugEnter(6, 'top'); L = D.UNDER.cur; tp(0, -200); let fellY = 0, glided = false;
  for (let i = 0; i < 1500 && (D.UNDER.on || H.skyfall); i++) { fr(1); D.MP.hp = 100; if (!D.UNDER.on && H.skyfall) { fellY = Math.max(fellY, D.P.y - D.groundAt(D.P.x, D.P.z)); D.input.glide = true; if (D.P.gliding) glided = true; } }
  D.input.glide = false; fx(5); o.fell = [!D.UNDER.on, +fellY.toFixed(0), glided, !H.skyfall, D.P.onGround];
  // a miss on the horse: you fall
  BY.pick = 'heaven'; D.ugEnter(6, 'top'); L = D.UNDER.cur; H.done.add('stones'); H.eye = true; tp(62, 0); fx(5); fx(110); for (let i = 0; i < 120; i++) fx(1);
  D.PCX.yaw = 0 - D.vr.yaw; D.PCX.pitch = .9; fx(1); D.PCX.mb[0] = 1; fx(28); D.PCX.mb[0] = 0; let missFell = false; for (let i = 0; i < 200; i++) { fx(1); if (H.skyfall) { missFell = true; break; } }
  o.missFell = missFell; for (let i = 0; i < 1500 && H.skyfall; i++) fr(1);
  // globe teleport
  const x0 = D.P.x, z0 = D.P.z; H.tpQ = D.glNorm([.3, .5, .8]); H.tpT = .001; for (let i = 0; i < 60; i++) fr(1); o.tpMoved = Math.hypot(D.P.x - x0, D.P.z - z0) > 50 || D.GLOBE.p.some((v, i) => Math.abs(v - [.3,.5,.8][i]) > 0) ;
  return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); await pg.evaluate(PC); r = await pg.evaluate(RUN)
        print(json.dumps(r))
        ok = r.get("lock0") == [True, True] and r.get("lock1") == [True, False] and r.get("heaven") and abs(r.get("onFloor", 9)) < .05 and r.get("weapon") == "gbow" and r.get("horseLocked") \
             and r.get("stonesStart") == "stones" and r.get("flungUp", 0) > 6 and r.get("caught", 0) >= 5 and r.get("stonesDone") and r.get("eye") and r.get("medals1") == 1 and r.get("medalVis") == 1 \
             and r.get("horseStart") == "horse" and r.get("riding") and r.get("rode") and r.get("realHits", 0) >= 16 and r.get("horseDone") and r.get("stillUp") \
             and r.get("mazeStart") == "maze" and r.get("mazeX", -999) > -117 and r.get("walls", 0) > 200 and r.get("mazeDone") and r.get("skyGo") == 1 and r.get("realSky") and r.get("spear") and r.get("ship") == 7 \
             and r.get("plasma") == "plasma" and r.get("godDead") and r.get("orbs", 0) >= 1 and r.get("moon") == 8 and r.get("crawlers", 0) >= 6 and r.get("ray") == "ray" \
             and r.get("wormUp") == "up" and r.get("wormDead") and r.get("home") and r.get("homeD", 9) < .5 and r.get("saved") == [1, 1, ""] \
             and r.get("reset") == [0, 0] and r.get("lostHome") and r.get("lockAfterLoss") == [False, True] \
             and r.get("fell", [0])[0] and r.get("fell")[1] > 300 and not r.get("fell")[2] and r.get("fell")[3] and r.get("fell")[4] and r.get("missFell") and r.get("tpMoved")
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

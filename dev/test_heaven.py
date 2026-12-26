"""(4.72) Heaven and the alien truth, on a PC. The portal lock (pick one, the other is stone till yours is beaten). Olympus: the golden bow
trial (shoot 12 moving discs), the climb (up the cliff, ring the bell), the run (hit 5 discs, reach the arch); each medal moves the sky on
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
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); if (!H.trial || H.trial.k !== 'climb') D.MP.hp = 100; } };
  const tp = (x, z, y) => { D.P.x = X + x; D.P.z = Z + z; if (y !== undefined) D.P.y = L.Y + y; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; fr(2); };
  const aim = c => { const h = D.camera.position, dx = c.x - h.x, dy = c.y - h.y, dz = c.z - h.z; D.PCX.yaw = Math.atan2(-dx, -dz) - D.vr.yaw; D.PCX.pitch = Math.atan2(dy, Math.hypot(dx, dz)); };
  o.heaven = !!(L && L.hv === 'heaven'); o.onFloor = +(D.P.y - L.Y).toFixed(2); o.weapon = D.HELL.weapon; fx(10); o.sky0 = +H.sky.toFixed(2);
  // the golden bow
  tp(64, 0); fx(5); o.bowStart = H.trial && H.trial.k; fx(110); let shots = 0;
  for (let i = 0; i < 2400 && H.trial; i++) { const T = H.tg.filter(t => t.on)[0]; if (!T) { fx(1); continue; } aim(T.c); D.PCX.mb[0] = i % 4 < 2 ? 1 : 0; fx(1); }
  D.PCX.mb[0] = 0; o.bowDone = H.done.has('bow'); fx(120); o.backAt = [+(D.P.x - X).toFixed(1), +(D.P.z - Z).toFixed(1)]; o.medals1 = H.medals; o.medalVis = L.medals.filter(m => m.visible).length;
  // the climb
  tp(0, -64); fx(5); o.climbStart = H.trial && H.trial.k; fx(110); tp(0, -77.5); D.PCX.yaw = 0 - D.vr.yaw; D.PCX.pitch = 0; D.PCX.k = { KeyW: true }; let topY = 0;
  for (let i = 0; i < 900 && D.P.y - L.Y < 35.9; i++) { fx(1); topY = Math.max(topY, D.P.y - L.Y); } o.climbTop = +(D.P.y - L.Y).toFixed(1);
  for (let i = 0; i < 300 && H.trial; i++) fx(1); D.PCX.k = {}; o.climbDone = H.done.has('climb'); fx(120);
  // the run
  tp(-64, 0); fx(5); o.runStart = H.trial && H.trial.k; fx(110); tp(-100, 14); for (const T of H.tg) D.hvHit(T, 100); o.runHits = H.trial && H.trial.hits; tp(-212, 16, 8); fx(20); o.runDone = H.done.has('run'); o.skyGo = H.skyGo;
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
  BY.pick = 'heaven'; D.ugEnter(6, 'top'); L = D.UNDER.cur; o.reset = [H.medals, H.sky]; tp(0, -64); fx(5); fx(110); H.trial.t = .05; for (let i = 0; i < 200 && D.UNDER.on; i++) fr(1); fx(10);
  o.lostHome = !D.UNDER.on; o.lockAfterLoss = [D.beyondCan('hell'), D.beyondCan('heaven')];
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
        ok = r.get("lock0") == [True, True] and r.get("lock1") == [True, False] and r.get("heaven") and abs(r.get("onFloor", 9)) < .05 and r.get("weapon") == "gbow" \
             and r.get("bowStart") == "bow" and r.get("bowDone") and r.get("medals1") == 1 and r.get("medalVis") == 1 and r.get("climbStart") == "climb" and r.get("climbTop", 0) >= 35.9 and r.get("climbDone") \
             and r.get("runStart") == "run" and r.get("runHits") == 5 and r.get("runDone") and r.get("skyGo") == 1 and r.get("spear") and r.get("ship") == 7 \
             and r.get("plasma") == "plasma" and r.get("godDead") and r.get("orbs", 0) >= 1 and r.get("moon") == 8 and r.get("crawlers", 0) >= 6 and r.get("ray") == "ray" \
             and r.get("wormUp") == "up" and r.get("wormDead") and r.get("home") and r.get("homeD", 9) < .5 and r.get("saved") == [1, 1, ""] \
             and r.get("reset") == [0, 0] and r.get("lostHome") and r.get("lockAfterLoss") == [False, True] and r.get("tpMoved")
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

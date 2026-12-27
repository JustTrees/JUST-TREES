"""(4.78) The Lost Islands, on a PC. They're on the planet: a ring of islands round a big mountainous one, the volcano the highest point, deep
sea all round. Through the green portal (dwEnter) you're on a beach in the storm at night; the trees are twice the size; dinosaurs half as big
again; the bugs come (spiders, beetles, dragonflies) and bite; a bullet kills one; the Widow stops when you look at her. The five amber stones;
the camp gives the flamethrower (it burns what's in front of you); the nest gives the big LMG (one round, 160); the stones in the nest bring the
King (2.6 times a T. rex, 7000); kill it: the islands are beaten. The green ring takes you home. The Test Lab's Weapons page changes their damage.
Usage: python3 dev/test_lost_islands.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, G = D.GLOBE, Dw = G.dw, S = Dw && Dw.S, W = D.DW, B = D.DWB;
  o.dw = !!Dw; if (!Dw) return o; o.isl = S.isl.length;
  const h = (u, v) => S.h(u, v, () => -50); let top = -1e9, topAt = null, sea = 0, land = 0, mts = 0;
  for (let i = 0; i < 3000; i++) { const u = (Math.random() - .5) * 6000, v = (Math.random() - .5) * 6000, y = h(u, v); if (y > top) { top = y; topAt = [u, v]; } if (y < -5) sea++; else if (y > 1) land++; if (y > 150 && Math.hypot(u - S.volc[0], v - S.volc[1]) > 1200) mts++; }
  o.volcH = Math.round(h(S.volc[0] + S.CR + 5, S.volc[1])); o.top = Math.round(top); o.topNearVolc = Math.hypot(topAt[0] - S.volc[0], topAt[1] - S.volc[1]) < 400; o.crater = Math.round(h(S.volc[0], S.volc[1])); o.sea = sea; o.land = land; o.mts = mts;
  o.ringSea = Array.from({ length: 24 }, (_, i) => h(4000 * Math.sin(i / 24 * 6.283), 4000 * Math.cos(i / 24 * 6.283)) < -10).filter(Boolean).length;
  // through the portal
  D.STZ.off = false; W.bugT = 1e9; W.widowT = 1e9; D.dwEnter(); const fx = n => { for (let i = 0; i < n; i++) { fr(1); D.updateAnimals(1 / 30); D.MP.hp = 100; } }; fx(120);
  o.in = W.in; o.onLand = D.H(D.P.x, D.P.z) > D.water; o.stz = +D.STZ.k.toFixed(2); o.night = D.hourNow > 22 || D.hourNow < 2.5;
  let big = 0, all = 0; for (const ch of D.ENDLESS.chunks.values()) for (const t of ch.trees || []) { all++; if (t.s > 1.4) big++; } o.bigTrees = all ? +(big / all).toFixed(2) : 0;
  fx(200); const dinos = D.beasts.filter(A => /trex|raptor|parasaur|triceratops|stego|bronto/.test(A.kind) && !A.dead); o.dinos = dinos.length; o.dinoBig = dinos.length ? dinos.every(A => A.dwBig) : null;
  // the bugs
  for (let k = 0; k < 8; k++) { W.bugT = 0; fx(2); } W.bugT = 1e9; o.bugKinds = [...new Set(B.list.map(A => A.bug))].sort();
  for (const A of B.list.slice()) { A.root.visible = false; A.dead = true; A.deadT = 99; } W.bugT = 0; fx(1); W.bugT = 1e9; for (const A of B.list.slice()) D.dwBugRemove ? 0 : 0;
  const sp = D.dwBugMake('spider', D.P.x + 1.5, D.P.z); sp.st = 'charge'; let hp0 = 100; D.MP.hp = 100; for (let i = 0; i < 40; i++) { fr(1); } o.bitten = D.MP.hp < 100; D.MP.hp = 100;
  const cam = D.camera.getWorldPosition(new D.THREE.Vector3()), tgt = new D.THREE.Vector3(sp.x, sp.y, sp.z), dir = tgt.clone().sub(cam).normalize(), hit = D.castShot(cam, dir, 60);
  o.shotHits = !!(hit && hit.kind === 'animal' && hit.animal === sp); if (o.shotHits) { for (let q = 0; q < 4; q++) D.hitAnimal(sp, 3, 0, false, 'ar', 5); } o.spiderDead = sp.dead;
  // the Widow
  const wd = D.dwBugMake('widow', D.P.x, D.P.z - 25); wd.st = 'stalk'; wd.t = 0; D.PCX.yaw = Math.atan2(-(wd.x - D.P.x), -(wd.z - D.P.z)) - D.vr.yaw; D.PCX.pitch = 0; fx(3); const w0 = [wd.x, wd.z]; fx(30); o.widowFroze = Math.hypot(wd.x - w0[0], wd.z - w0[1]) < .3;
  D.PCX.yaw += Math.PI; fx(40); o.widowMoved = Math.hypot(wd.x - w0[0], wd.z - w0[1]) > .5; wd.st = 'away'; wd.t = 99; fx(2);
  // the amber stones
  const tpTo = at => { D.P.x = at[0]; D.P.z = at[1]; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; D.P.y = D.ENDLESS.hW(D.P.x, D.P.z); D.P.vy = 0; D.P.onGround = true; fx(3); D.P.y = Math.max(D.P.y, D.ENDLESS.hW(D.P.x, D.P.z)); };
  tpTo(W.objs.nest.userData.at); fx(40); o.nestLocked = W.prog[7] === 0 && !W.caps.has(7);
  tpTo(W.objs.caps[0].userData.at); fx(60); o.filling = W.prog[0] > 1.5; const p0 = W.prog[0]; tpTo(W.objs.camp.userData.at); fx(60); o.drains = W.prog[0] < p0 - .5;   // (stepping out: it drains)
  tpTo(W.objs.caps[0].userData.at); W.prog[0] = 19.9; fx(5); o.cap1 = W.caps.has(0); o.woke = B.list.filter(A => !A.dead && A.st === 'charge').length;
  D.MP.hp = -5; fr(2); o.lostAll = W.caps.size === 0; for (let i = 0; i < 600 && (D.MP.dead > 0 || D.MP.hp <= 0); i++) { fr(1); D.updateAnimals(1 / 30); } o.respawned = D.MP.hp > 0; D.dwEnter(); fx(60);
  for (let i = 0; i < 7; i++) { tpTo(W.objs.caps[i].userData.at); W.prog[i] = 19.9; fx(4); } o.amber = W.caps.size;
  for (const A of B.list.slice()) { A.dead = true; A.deadT = 99; } W.bugT = 0; fx(1); W.bugT = 1e9;
  // the camp: the flamethrower
  tpTo(W.objs.camp.userData.at); o.flame = W.own.has('flame') && D.wheelKeys().includes('flame') && W.wOn === 'flame';
  const bt = D.dwBugMake('beetle', D.P.x, D.P.z - 4); bt.st = 'roam'; bt.K = Object.assign({}, bt.K, { sense: 0, sp: .01 }); D.PCX.yaw = Math.atan2(-(bt.x - D.P.x), -(bt.z - D.P.z)) - D.vr.yaw; D.PCX.pitch = -.15;
  for (let i = 0; i < 25; i++) { D.PCX.mb[0] = true; fr(1); D.MP.hp = 100; } D.PCX.mb[0] = false; o.burnt = bt.hpMax - bt.hp; fx(2);
  // the nest: the LMG; the stones; the King
  tpTo(W.objs.nest.userData.at); o.lmg = W.own.has('lmg'); D.pickGun('lmg'); W.prog[7] = 19.9; fx(5); o.placed = W.caps.size; o.kingCountdown = W.kingT > 0;
  const bt2 = D.dwBugMake('beetle', D.P.x + 0, D.P.z - 6); bt2.st = 'roam'; bt2.K = Object.assign({}, bt2.K, { sense: 0, sp: .01 }); fx(2); D.PCX.yaw = Math.atan2(-(bt2.x - D.P.x), -(bt2.z - D.P.z)) - D.vr.yaw;
  const c2 = D.camera.getWorldPosition(new D.THREE.Vector3()); D.PCX.pitch = Math.atan2(bt2.y - c2.y, Math.hypot(bt2.x - c2.x, bt2.z - c2.z)); fx(2);
  const hb = bt2.hp; W.cool = 0; D.PCX.mb[0] = true; fr(1); D.PCX.mb[0] = false; fr(1); o.lmgHit = hb - bt2.hp; o.lmgAmmo = W.lmgAmmo;
  for (let i = 0; i < 200 && !W.king; i++) fx(1); const K = W.king; o.king = !!K && K.hpMax === 7000 && K.scale > 2;
  if (K) { K.hp = 1; D.hitAnimal(K, 20, 50, false, null, 0); } fx(5); o.won = W.won; o.beyond = D.BEYOND.dino; o.score = D.hunt.score;
  // the Test Lab's Weapons page
  D.GUNLAB.on = true; D.wlStep('lmg', 'dmg', 1); D.wlStep('club', 'rate', 2); fx(1); o.lmgDmg = D.DW_W.lmg.dmg; o.code = D.gunCode(D.GUNLAB.tune, D.GUNLAB.tier, D.GUNLAB.wt); D.GUNLAB.on = false; D.GUNLAB.wt = {};
  // home
  tpTo(W.objs.home.userData.at); fx(40); o.home = !W.in && W.fade !== undefined;
  return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); await pg.evaluate(PC); r = await pg.evaluate(RUN)
        print(json.dumps(r))
        g = r.get
        ok = g("dw") and g("isl") == 7 and g("topNearVolc") and g("volcH", 0) > 450 and g("crater", 999) < g("volcH", 0) - 40 and g("mts", 0) > 5 and g("sea", 0) > 300 and g("land", 0) > 300 and g("ringSea") == 24 \
             and g("in") and g("onLand") and g("stz", 0) > .9 and g("night") and g("bigTrees", 0) > .3 and g("dinos", 0) > 3 and g("dinoBig") \
             and {"beetle", "fly", "spider"} <= set(g("bugKinds", [])) and g("bitten") and g("shotHits") and g("spiderDead") and g("widowFroze") and g("widowMoved") \
             and g("nestLocked") and g("filling") and g("drains") and g("cap1") and g("woke", 0) >= 2 and g("lostAll") and g("amber") == 7 and g("flame") and g("burnt", 0) > 20 and g("lmg") and g("placed") == 8 and g("kingCountdown") and g("lmgHit", 0) >= 150 and g("lmgAmmo") == 99 \
             and g("king") and g("won") and g("beyond") and g("score", 0) >= 500 and abs(g("lmgDmg", 0) - 176) < .5 and "lmg d×1.1" in g("code", "") and "club r×1.2" in g("code", "") and g("home")
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
asyncio.run(main())

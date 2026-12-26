"""(4.77) The island of the dinosaurs, on a PC. In through the green portal's level: the volcano, the ridges of roots, the giant trees, the sea;
the animals come (dinosaurs half as big again, crocodiles, hippos, baboons up in the trees); an earthquake; the five amber stones to the altar;
the King comes; kill it and you wake on Earth with the island beaten. And dying there: you wake on Earth.
Usage: python3 dev/test_dino.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, X = D.UG_X, Z = D.UG_Z, N = D.DN, BY = D.BEYOND; Object.assign(BY, { pick: 'dino', hell: 1, heaven: 1 });
  D.UNDER.surf = { x: D.P.x, z: D.P.z, y: D.P.y, yaw: 0 }; const surf = Object.assign({}, D.UNDER.surf); D.GEO.on = true; D.ugEnter(9, 'glow'); let L = D.UNDER.cur;
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); D.ugBeastsTick(1 / 30); D.MP.hp = 100; } };
  const tp = (x, z) => { D.P.x = X + x; D.P.z = Z + z; D.P.y = L.Y + D.dnH(x, z) + .1; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; fr(2); };
  o.dn = !!(L && L.dn); o.onFloor = +(D.P.y - L.Y - D.dnH(D.P.x - X, D.P.z - Z)).toFixed(2); o.volc = Math.round(D.dnH(D.DN_R ? 0 : 0, 60)); o.crater = Math.round(D.dnH(0, 0)); o.sea = Array.from({ length: 72 }, (_, i) => D.dnH(560 * Math.sin(i / 72 * 6.283), 560 * Math.cos(i / 72 * 6.283)) < 0).filter(Boolean).length;
  o.trees = L.trees.length; o.amber = L.amber.map(([x, z]) => +D.dnH(x, z).toFixed(1)); fx(60);
  o.beasts = D.UGB.list.length; o.kinds = [...new Set(D.UGB.list.map(A => A.dnKind))].sort(); o.big = D.UGB.list.filter(A => A.dnKind === 'trex' || A.dnKind === 'raptor' || A.dnKind === 'triceratops').every(A => (A.scale || 1) >= 1.45);
  o.perched = D.UGB.list.filter(A => A.perch).length; o.weapon = D.HELL.weapon;
  // walk forward 6 s: you stay on the ground, the trees stop you
  const p0 = [D.P.x, D.P.z]; D.PCX.k = { KeyW: true }; let off = 0; for (let i = 0; i < 180; i++) { fx(1); off = Math.max(off, Math.abs(D.P.y - L.Y - D.dnH(D.P.x - X, D.P.z - Z))); } D.PCX.k = {};
  o.walked = +Math.hypot(D.P.x - p0[0], D.P.z - p0[1]).toFixed(1); o.walkOff = +off.toFixed(2);
  // the animals move and some come at you
  fx(300); o.moving = D.UGB.list.filter(A => A.speed > .3).length; o.hunting = D.UGB.list.filter(A => A.ugs && /circle|come|charge|back/.test(A.ugs.st)).length;
  // an earthquake
  N.quakeT = .01; fx(30); o.quake = N.quake > 0; o.rocks = N.rocks.length; fx(240); o.quakeOver = N.quake <= 0 && Math.abs(L.group.position.x - X) < .001;
  // the amber stones, then the altar
  for (const [x, z] of L.amber) { tp(x, z); fx(4); } o.got = N.amber; tp(L.altar[0] + 2, L.altar[1] + 2); fx(4); o.placed = N.placed;
  o.lit = L.sockets.filter(s => s.material.color.r > 1).length; D.dnKing(L); fx(5); o.king = !!(N.king && N.king.scale >= 2.5); o.kingHp = N.king && N.king.hp;
  N.king.dead = true; for (let i = 0; i < 200 && D.UNDER.on; i++) { fr(1); D.ugBeastsTick(1 / 30); } fx(5); o.home = !D.UNDER.on; o.homeD = +Math.hypot(D.P.x - surf.x, D.P.z - surf.z).toFixed(1); o.saved = [BY.dino, BY.pick];
  // dying there: you wake on Earth, and it's all reset when you go back
  BY.pick = ''; D.ugEnter(9, 'glow'); L = D.UNDER.cur; o.reset = [N.amber, N.placed, !!N.king]; D.MP.hp = -5; for (let i = 0; i < 400 && D.UNDER.on; i++) { fr(1); D.ugBeastsTick(1 / 30); } o.diedHome = !D.UNDER.on;
  return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); await pg.evaluate(PC); r = await pg.evaluate(RUN)
        print(json.dumps(r))
        ok = r.get("dn") and abs(r.get("onFloor", 9)) < .2 and r.get("volc", 0) > 300 and r.get("crater", 0) < r.get("volc", 0) - 40 and r.get("sea", 0) > 20 and r.get("trees", 0) > 300 \
             and all(h > 1 for h in r.get("amber", [0])) and r.get("beasts", 0) >= 12 and {"crocodile", "hippo", "baboon", "raptor"} <= set(r.get("kinds", [])) and r.get("big") and r.get("perched", 0) >= 3 \
             and r.get("walked", 0) > 3 and r.get("walkOff", 9) < .6 and r.get("moving", 0) >= 3 and r.get("quake") and r.get("rocks", 0) >= 3 and r.get("quakeOver") \
             and r.get("got") == 5 and r.get("placed") == 5 and r.get("lit") == 5 and r.get("king") and r.get("kingHp", 0) >= 6000 and r.get("home") and r.get("saved") == [1, ""] \
             and r.get("reset") == [0, 0, False] and r.get("diedHome")
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
asyncio.run(main())

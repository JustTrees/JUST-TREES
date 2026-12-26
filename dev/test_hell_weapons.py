"""(4.62) Hell's weapons, on a PC. In Hell your guns are put away and Hell's own weapons are in your hand. Each one, with a beast just in
front of you: the club, the bone axe and the twin swords swing and hurt it; the flaming bow (4.75: the real bow: draw and let go) sets it alight (it runs off burning, then dies);
the flaming slingshot keeps firing glowing BBs as long as the trigger is held; the demon crossbow hits hard; the Hell Gun fires three
rounds a second and sets it alight. F changes weapon. Ogres and giants come in at the higher ranks; tougher ranks take less damage.
Usage: python3 dev/test_hell_weapons.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, X = D.UG_X, Z = D.UG_Z;
  D.UNDER.surf = { x: D.P.x, z: D.P.z, y: D.P.y, yaw: 0 }; D.GEO.on = true; D.ugEnter(4, 'top'); const L = D.UNDER.cur;
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); D.ugBeastsTick(1 / 30); D.MP.hp = 100; } };
  fx(3); o.hellOn = D.hellOn(); o.gunHidden = !(D.vr.gun && D.vr.gun.visible);
  for (const A of D.UGB.list) A.ul = [A.ul[0] + 300, A.ul[1]];                         // (the others well away)
  const [px, pz] = [D.P.x - X, D.P.z - Z]; D.PCX.yaw = 0 - D.vr.yaw; D.PCX.pitch = -.05; fx(2);
  const beast = (dist, kind) => { const A = D.uwSpawn2(L, kind || 'bear', 1, 2, [px, pz - dist]); if (!A) return null; A.ul = [px, pz - dist]; A.hp = A.hpMax; A.hellBurn = 0; A.ugs.st = 'roam'; A.ugs.goal = [px, pz - dist]; A.uwk = Object.assign({}, A.uwk, { walk: 0, run: 0, sense: 0 }); fx(1); return A; };
  o.w = {};
  for (const k of D.HW_ORDER || ["club", "axe", "bow", "sling", "xbow", "swords", "gun"]) {
    D.HELL.owned = new Set(["club", "axe", "bow", "sling", "xbow", "swords", "gun"]); D.HELL.weapon = k; D.HELL.cool = 0; D.HELL.swing = null;
    const W = D.HW[k], A = beast(W.melee ? 1.9 : 12); if (!A) { o.w[k] = 'nobeast'; continue; } const hp0 = A.hp, hb = D.hwBox(A); D.PCX.pitch = Math.atan2(A.y + hb.h * .5 - D.camera.position.y, 12); fx(1);
    D.PCX.mb[0] = 1; let shots0 = 0, real = false; for (let i = 0; i < (k === 'sling' || k === 'gun' ? 45 : W.real ? 30 : 6); i++) { fx(1); shots0 = Math.max(shots0, D.HELL.shots.length); real = real || !!D.HELL.bowNow; } D.PCX.mb[0] = 0; fx(25);
    const r = { hurt: +(hp0 - Math.max(0, A.hp)).toFixed(0), burn: A.hellBurn > 0 || A.dead, dead: !!A.dead, model: W.real ? real : !!(D.HELL.models[k] && D.HELL.models[k].visible), shots: shots0 };
    if (W.ignite && !A.dead) { fx(170); r.burnedOut = !!A.dead; }
    o.w[k] = r; A.ul = [A.ul[0] + 500, A.ul[1]]; fx(1); }
  // F changes weapon
  D.HELL.owned = new Set(["club", "axe"]); D.HELL.weapon = "club"; D.PCX.k = { KeyF: true }; fx(2); D.PCX.k = {}; fx(2); o.changed = D.HELL.weapon;
  // ogres and giants at the higher ranks; tougher ranks
  D.HELL.rank = 8; const pool = D.uwPool ? D.uwPool() : []; o.pool = [...new Set(pool)].sort(); const og = beast(30, 'ogre'), gi = beast(40, 'giant'); fx(40);
  o.ogre = !!og && og.hpMax >= 700 && !og.skel; o.giant = !!gi && gi.hpMax >= 2000 && D.hwBox(gi).h > 4; o.giantH = gi && gi.hb ? +gi.hb.h.toFixed(1) : (gi ? +D.hwBox(gi).h.toFixed(1) : 0);
  o.armor = +D.hellArmor().toFixed(2);
  return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); await pg.evaluate(PC); r = await pg.evaluate(RUN)
        print(json.dumps(r)); w = r["w"]
        ok = r["hellOn"] and r["gunHidden"] and all(isinstance(w[k], dict) and w[k]["model"] for k in w) \
             and all(w[k]["hurt"] > 0 for k in ["club", "axe", "swords", "sling", "xbow", "gun"]) and w["bow"]["burn"] and w["bow"].get("burnedOut", w["bow"]["dead"]) and w["gun"]["burn"] \
             and w["sling"]["hurt"] >= 90 and w["gun"]["hurt"] >= 140 and w["xbow"]["hurt"] >= 200 and r["changed"] == "axe" \
             and "ogre" in r["pool"] and "giant" in r["pool"] and r["ogre"] and r["giant"] and r["armor"] == 0.7
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

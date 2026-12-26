"""(4.70) Radios and phones, crews, and the Deathmatch starts (pretend players, their messages caught).
Radio: a thing you hold; hold the trigger to talk (everyone with a radio on, on your half of the planet, gets your voice, with a beep);
one at a time; X switches it. Phone: held out, every phone owner hears you anywhere, and you them. Crew (friends started together):
with chat Open they hear each other anywhere; Together, a crewmate waking up after a death lands within 500 m of the nearest crewmate;
only the host picks the start spot. Deathmatch starts are evenly round a ring.
Usage: python3 dev/test_comms.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, sent = [], mk = (id, tag) => ({ id, tag, open: true, conn: { send: m => sent.push([id, m.t, m.on]) }, R: null });
  const A = mk('a', 'Ann'), B = mk('b', 'Bo'); D.MP.links.set('a', A); D.MP.links.set('b', B); D.MP.code = 'TEST'; D.MP.tag = 'Me'; D.set.geoNet = true; D.GEO.on = true;
  const hs = D.callHemi(); D.GEO.items = new Set(['radio']); D.RADIO.on = true;
  // radio: Ann talks on hers; I have mine on: I hear her; off: I don't
  D.commsMsg(A, { t: 'kit', r: 1, p: 0, po: 0, hs }); D.commsMsg(A, { t: 'rtx', on: 1, hs }); o.hearAnn = D.radioHears(A) && A.radioTx;
  D.RADIO.on = false; o.offDeaf = !D.radioHears(A); D.RADIO.on = true;
  D.commsMsg(B, { t: 'kit', r: 1, p: 0, po: 0, hs: -hs }); D.commsMsg(B, { t: 'rtx', on: 1, hs: -hs }); o.farDeaf = !D.radioHears(B); D.commsMsg(B, { t: 'rtx', on: 0, hs: -hs });
  // I hold mine: while Ann talks I can't; when she stops I can
  D.geoHeld('radio'); const main = { trig: 1 }; sent.length = 0; D.commsHeld(main); o.blocked = !D.RADIO.tx;
  D.commsMsg(A, { t: 'rtx', on: 0, hs }); D.commsHeld(main); o.talking = D.RADIO.tx && sent.some(s => s[1] === 'rtx' && s[2] === 1);
  D.commsHeld({ trig: 0 }); o.over = !D.RADIO.tx && sent.some(s => s[1] === 'rtx' && s[2] === 0);
  // phone
  D.GEO.items = new Set(['satphone']); D.geoHeld('satphone'); D.commsHeld({ trig: 0 }); D.commsMsg(B, { t: 'kit', r: 0, p: 1, po: 0, hs: -hs }); o.phoneB = D.phoneLink(B);
  D.commsMsg(A, { t: 'kit', r: 1, p: 0, po: 0, hs }); o.phoneNotA = !D.phoneLink(A); D.geoHeld(null); D.commsHeld({ trig: 0 }); D.RADIO.phone = false;
  D.commsMsg(B, { t: 'kit', r: 0, p: 1, po: 1, hs: -hs }); o.theirPhone = D.phoneLink(B);
  // a crew: Open chat hears each other anywhere; strangers only within 1 km
  D.crewMsg(A, { t: 'crew', tags: ['Me', 'Ann'], lead: 'Ann', apart: 0 }); D.set.comms = 0; o.crewOn = D.crewOn(); o.crewHear = D.mpHear(A)[0] === 1 && D.mpHear(A)[1] === true;
  o.strangerFar = D.mpHear(B)[0] === 0; o.noPick = D.geoPickAt({ x: 1, y: 0, z: 0 }) === false;
  // after a death: within 500 m of Ann
  const ap = D.GLOBE.p.slice(); D.crewMsg(A, { t: 'crewp', p: ap, lead: 0 }); D.geoTeleport(D.geoRandomSpot()); D.geoRespawn(); o.wakeNear = Math.round(D.glArc(D.GLOBE.p, ap) * D.GLOBE.R);
  D.CREW.tags = null; D.MP.links.delete('a'); D.MP.links.delete('b'); D.MP.code = ''; D.set.geoNet = false; return o; }"""
RING = """() => { const n = 4, pts = []; for (let i = 0; i < n; i++) pts.push(D.dmRingSpot(i, n)); let mn = 1e9; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) mn = Math.min(mn, Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]));
  const two = [D.dmRingSpot(0, 2), D.dmRingSpot(1, 2)]; return { ok: pts.every(Boolean), minGap: Math.round(mn), edge: Math.round(D.EDGE), opp: Math.round(Math.hypot(two[0][0] - two[1][0], two[0][1] - two[1][1])) }; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); r = await pg.evaluate(RUN)
        await pg.evaluate("""() => { D.setMode('pvp'); Object.assign(D.set, { pvpMap: 'island', size: 'medium', arena: null }); D.mapRules(); D.setSeed(777); D.generate(); }""")
        r["ring"] = await pg.evaluate(RING)
        print(json.dumps(r)); g = r["ring"]
        ok = r["hearAnn"] and r["offDeaf"] and r["farDeaf"] and r["blocked"] and r["talking"] and r["over"] and r["phoneB"] and r["phoneNotA"] and r["theirPhone"] \
             and r["crewOn"] and r["crewHear"] and r["strangerFar"] and r["noPick"] and r["wakeNear"] <= 520 and g["ok"] and g["minGap"] > g["edge"] * .55 and g["opp"] > g["edge"] * 1.0
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

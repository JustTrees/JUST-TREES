"""(4.76) The treasure map. Below level 50 Skull Rock isn't there at all. At 50 you have the map: no caches and no GPS target while you
follow it; ten X's round the planet on land, the last one Skull Rock. Walk to each chest and it opens: a level, and the X moves on. At the
skull the wall at the back of the beach shuts the tunnel until the last chest (on the beach) is opened; then it sinks and the way is open.
Also saves a picture of the paper map (work/shots/tmap.png).
Usage: python3 dev/test_tmap.py dbg.html"""
import sys, re, asyncio, json, base64
from playwright.async_api import async_playwright
PC = re.search(r'PC = """(.*?)"""', open(sys.path[0] + "/test_357.py").read(), re.S).group(1)
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, G = D.GLOBE, T = D.TMAP; D.SKULL.show = false; D.GEO.on = true; D.DEV.ok = false; D.DEV.full = false; D.GEO.full = false;
  const lv = n => { D.GEO.found = new Set(Array.from({ length: n }, (_, i) => i + 1)); };
  const fx = n => { for (let i = 0; i < n; i++) { fr(1); D.skullTick(1 / 30); D.MP.hp = 100; } };
  lv(10); fx(60); o.hiddenLow = [D.skullShown(), D.SKULL.on];
  lv(50); fx(5); o.phase = D.tmPhase(); D.geoTarget(); o.noTarget = D.GEO.target === null; const S = D.tmSpots(); o.n = S.length;
  o.land = S.slice(0, 9).every(p => D.glHgtAt(p) > 0); o.lastSkull = S[9].every((v, i) => Math.abs(v - G.skull.c[i]) < 1e-9);
  let minArc = 1e9; for (let i = 1; i < 10; i++) minArc = Math.min(minArc, D.glArc(S[i - 1], S[i]) * G.R); o.minGapKm = +(minArc / 1000).toFixed(1);
  const P2 = D.tmParch(); D.tmDraw(); o.pic = P2.userData.cv.toDataURL('image/png');
  o.chests = [];
  for (let k = 0; k < 9; k++) { D.geoTeleport(S[k]); let seen = false; for (let i = 0; i < 40; i++) { fx(1); seen = seen || !!T.obj; } const C = T.obj; if (C) { D.P.x = C.position.x + .6; D.P.z = C.position.z + .6; D.P.y = C.position.y; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; } fx(150); o.chests.push(seen ? D.GEO.found.size : 'none'); if (!seen) break; }
  o.k9 = D.tmK(); o.skullNow = D.skullShown();
  D.geoTeleport(G.skull.c); for (let i = 0; i < 900 && !(D.SKULL.on && D.SKULL.C && D.SKULL.C.tg); i++) D.skullTick(1 / 30);
  const SK = D.SKULL, C = SK.C, c = Math.cos(SK.yaw), s = Math.sin(SK.yaw), W = (lx, lz) => [SK.x + lx * c + lz * s, SK.z - lx * s + lz * c];
  fx(5); o.shut = C.shut; o.wallSeen = !!(C.wallM && C.wallM.visible);
  const walkIn = () => { const b = W(0, C.z0 + 1); D.P.x = b[0]; D.P.z = b[1]; D.P.y = D.water + C.fm(0) + .05; D.P.vy = 0; D.P.onGround = true; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined;
    const f = W(0, C.z0 - 30); D.PCX.yaw = Math.atan2(-(f[0] - D.P.x), -(f[1] - D.P.z)) - D.vr.yaw; D.PCX.pitch = 0; D.PCX.k = { KeyW: true }; fx(150); D.PCX.k = {}; const q = D.skullLocal(D.P.x, D.P.z); return +(C.z0 - q[1]).toFixed(1); };
  o.sShut = walkIn(); o.wS = +C.wS.toFixed(1);
  fx(5); const ch = T.obj; o.beachChest = !!ch; if (ch) { D.P.x = ch.position.x + .5; D.P.z = ch.position.z + .5; D.P.y = ch.position.y; D.vr.ox = D.P.x; D.vr.oz = D.P.z; D.vr.goodX = undefined; D.vr.lastL = null; fx(220); }
  o.lv60 = D.GEO.found.size; o.open = !C.shut; o.phaseAfter = D.tmPhase(); o.sOpen = walkIn();
  return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); await pg.evaluate(PC); r = await pg.evaluate(RUN)
        pic = r.pop("pic", None)
        if pic: open("/home/claude/work/shots/tmap.png", "wb").write(base64.b64decode(pic.split(",")[1]))
        print(json.dumps(r))
        ok = r["hiddenLow"] == [False, False] and r["phase"] and r["noTarget"] and r["n"] == 10 and r["land"] and r["lastSkull"] and r["minGapKm"] > .5 \
             and r["chests"] == list(range(51, 60)) and r["k9"] == 9 and r["skullNow"] and r["shut"] and r["wallSeen"] and r["sShut"] < r["wS"] \
             and r["beachChest"] and r["lv60"] == 60 and r["open"] and not r["phaseAfter"] and r["sOpen"] > r["wS"] + 3
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

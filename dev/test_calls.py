"""(4.66) The radio and the satellite phone, online Treeocashing. The 5th find brings a radio, the 25th a satellite phone. With one you get
a Call button on each player in the list beside the map. A radio reaches players on your half of the planet who have a radio or phone too;
the phone reaches anyone who has one. They see Answer; answered, you're on a call; hang up and it ends; a radio call drops if you end up on
different halves; no answer in 25 s and it gives up. (Two pretend players, their messages caught.)
Usage: python3 dev/test_calls.py dbg.html"""
import sys, re, asyncio, json
from playwright.async_api import async_playwright
SETUP = re.search(r'SETUP = """(.*?)"""', open(sys.path[0] + "/test_skull_cave.py").read(), re.S).group(1)
RUN = """() => { const o = {}, sent = [], mk = (id, tag) => ({ id, tag, open: true, conn: { send: m => sent.push([id, m.t, m.k, m.why]) }, R: null });
  const A = mk('a', 'Ann'), B = mk('b', 'Bo'); D.MP.links.set('a', A); D.MP.links.set('b', B); D.MP.code = 'TEST'; D.set.geoNet = true; D.GEO.on = true;
  const g4 = D.geoGearFromCount(4).items, g5 = D.geoGearFromCount(5).items, g24 = D.geoGearFromCount(24).items, g25 = D.geoGearFromCount(25).items;
  o.items = [g4.has('radio'), g5.has('radio'), g24.has('satphone'), g25.has('satphone')];
  D.GEO.items = new Set(); o.noKitButton = D.plCallOn();
  D.CALL.st = 'idle'; D.callMsg(B, { t: 'call', k: 'phone', hs: 1 }); o.noKit = sent.pop();
  D.GEO.items = new Set(['radio']); o.button = D.plCallOn(); const hs = D.callHemi();
  D.callStart(A); o.out = [D.CALL.st, sent.pop()]; D.callMsg(A, { t: 'calla' }); o.on = D.CALL.st;
  D.callMsg(A, { t: 'callh', hs: -hs }); o.lost = [D.CALL.st, sent.pop()];
  D.callMsg(B, { t: 'call', k: 'radio', hs: -hs }); o.far = [D.CALL.st, sent.pop()];
  D.callMsg(B, { t: 'call', k: 'radio', hs }); o.ring = D.CALL.st; D.callMsg(A, { t: 'call', k: 'radio', hs }); o.busy = sent.pop();
  D.callAnswer(); o.answered = [D.CALL.st, sent.pop()]; D.callEnd(true); o.hung = [D.CALL.st, sent.pop()];
  D.GEO.items = new Set(['satphone']); D.callMsg(B, { t: 'call', k: 'phone', hs: -hs }); o.phoneFar = D.CALL.st; D.callMsg(B, { t: 'callx' }); o.missed = D.CALL.st;
  D.callStart(A); D.callTick(10); D.callTick(16); o.timeout = [D.CALL.st, sent.pop()];
  D.MP.links.delete('a'); D.MP.links.delete('b'); return o; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 320, "height": 200})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300]))
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP, 4242); r = await pg.evaluate(RUN)
        print(json.dumps(r))
        ok = r["items"] == [False, True, False, True] and not r["noKitButton"] and r["noKit"][1:4] == ["callx", None, "none"] and r["button"] \
             and r["out"][0] == "out" and r["out"][1][1:3] == ["call", "radio"] and r["on"] == "on" and r["lost"][0] == "idle" and r["lost"][1][1] == "callx" \
             and r["far"][0] == "idle" and r["far"][1][3] == "far" and r["ring"] == "in" and r["busy"][3] == "busy" and r["answered"] == ["on", ["b", "calla", None, None]] \
             and r["hung"][0] == "idle" and r["hung"][1][1] == "callx" and r["phoneFar"] == "in" and r["missed"] == "idle" and r["timeout"][0] == "idle" and r["timeout"][1][1] == "callx"
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

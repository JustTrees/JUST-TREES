"""(4.42) Online bird watching. Bird watching drops you on a public bird planet (no open one: you host it, listed as "Bird watching");
a second player joins it, lands in the bird world on the same planet, somewhere of their own. Walk over to each other: the same birds
(the other's birds show in your game, in the right places, and the binoculars find them); walking up to someone else's bird flushes it;
the host leaves and the planet goes on with the other as host.
Needs a local PeerJS server on 127.0.0.1:9000/jt (see dev/peer_server.js)."""
import os, sys, asyncio, json
from playwright.async_api import async_playwright
T = 'file://' + os.path.abspath(sys.argv[1])
HERE = os.path.dirname(os.path.abspath(__file__))
SETUP = open(os.path.join(HERE, "test_mp.py")).read().split('SETUP = """', 1)[1].split('"""', 1)[0]
async def run_frames(pg, n, chunk=6):
    for _ in range(n // chunk): await pg.evaluate(f"() => frames({chunk})"); await pg.wait_for_timeout(chunk * 16)
async def both(A, B, n): await asyncio.gather(run_frames(A, n), run_frames(B, n))
async def wait(pg, js, tries=120, ms=250, run=()):
    for _ in range(tries):
        if await pg.evaluate(js): return True
        if run: await asyncio.gather(*(run_frames(q, 12) for q in run))
        else: await pg.wait_for_timeout(ms)
    return False
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--disable-features=WebRtcHideLocalIpsWithMdns"])
        A = await (await b.new_context(viewport={"width": 320, "height": 240})).new_page(); B = await (await b.new_context(viewport={"width": 320, "height": 240})).new_page()
        errs = []
        for nm, pg in (("A", A), ("B", B)): pg.on("pageerror", lambda e, nm=nm: errs.append(nm + " PE " + str(e)[:300]))
        await A.goto(T); await B.goto(T); await A.wait_for_timeout(800)
        await A.evaluate(SETUP, "host"); await B.evaluate(SETUP, "guest")
        out = {}
        # A: Bird watching with no open planet: hosts a public one
        await A.evaluate("() => { D.MP.tag = 'AAA'; D.MP.roomsUrl = 'http://127.0.0.1:9/none'; D.bwNetGo(); return 1; }")
        await wait(A, "() => (D.state === 'play' || D.state === 'fly') && D.MP.peer && D.MP.peer.open", run=(A,))
        await A.evaluate("() => { D.state = 'play'; if (D.VRUI.on) D.vruiClose(); placeAt(D.P.x, D.P.z); frames(3); return 1; }"); await wait(A, "() => D.BW.on", tries=20, run=(A,))
        await run_frames(A, 30)
        out["host"] = await A.evaluate("() => [D.BIRDWORLD, D.bwNet(), D.MP.host, D.MP.pub, D.roomMapName(), D.BW.birds.length]")
        code = await A.evaluate("() => D.MP.code")
        await B.evaluate(f"() => {{ D.MP.tag = 'BBB'; D.BW.want = true; D.mpJoin('{code}'); D.vruiOpen('lobby'); return 1; }}")
        await wait(B, "() => (D.state === 'play' || D.state === 'fly') && D.BIRDWORLD", run=(A, B))
        await B.evaluate("() => { D.state = 'play'; if (D.VRUI.on) D.vruiClose(); placeAt(D.P.x, D.P.z); frames(3); return 1; }"); await wait(B, "() => D.BW.on", tries=20, run=(A, B))
        await both(A, B, 60)
        out["guest"] = await B.evaluate("() => [D.BIRDWORLD, D.bwNet(), D.BW.on, !D.MP.host, D.seed]") + [await A.evaluate("() => D.seed")]
        out["apart"] = await B.evaluate("() => { const L = [...D.MP.links.values()][0]; return L && L.R && L.R.cur ? Math.round(L.R.head.distanceTo(D.vr.head)) : -1; }")
        await wait(B, "() => { const L = [...D.MP.links.values()][0]; return !!(L && L.R && L.R.cur); }", tries=40, run=(A, B))
        # B walks over to A (onto A's spot on the planet, 6 m off)
        await B.evaluate("() => { const L = [...D.MP.links.values()][0], h = L.R.head; D.enEnsure(h.x + 6, h.z, 200); placeAt(h.x + 6, h.z); frames(3); return 1; }")
        await both(A, B, 120)
        out["near"] = await B.evaluate("() => { const L = [...D.MP.links.values()][0]; return L && L.R && L.R.cur ? +L.R.head.distanceTo(D.vr.head).toFixed(1) : -1; }")
        out["aDbg"] = await A.evaluate("() => [D.BW.on, D.BW.t.toFixed(1), D.BW.birds.length, D.BIRDWORLD, D.state, D.gameMode, +D.P.x.toFixed(0), +D.P.z.toFixed(0), +D.H(D.P.x, D.P.z).toFixed(1), D.water]")
        out["aBirds"] = await A.evaluate("() => D.BW.birds.filter(b => !b.net).map(b => [b.nid || 0, D.BW_SP.indexOf(b.sp), +b.x.toFixed(1), +b.z.toFixed(1)])")
        out["bNet"] = await B.evaluate("() => D.BW.birds.filter(b => b.net).map(b => [b.nid, D.BW_SP.indexOf(b.sp), +b.x.toFixed(1), +b.z.toFixed(1)])")
        # the same bird in the same place: compare each net bird to A's, relative to the other player (layouts differ)
        rel = await A.evaluate("() => { const L = [...D.MP.links.values()][0], h = L.R.head; return D.BW.birds.filter(b => !b.net && b.nid).map(b => [b.nid, +(b.x - h.x).toFixed(1), +(b.z - h.z).toFixed(1)]); }")
        relB = await B.evaluate("() => D.BW.birds.filter(b => b.net).map(b => [b.nid, +(b.x - D.vr.head.x).toFixed(1), +(b.z - D.vr.head.z).toFixed(1)])")
        ra = {r[0]: r for r in rel}; errsM = [((ra[r[0]][1] - r[1]) ** 2 + (ra[r[0]][2] - r[2]) ** 2) ** .5 for r in relB if r[0] in ra]
        out["sameSpotM"] = round(max(errsM), 1) if errsM else None
        out["bothCountSame"] = await B.evaluate("() => D.BW.birds.filter(b => Math.hypot(b.x - D.P.x, b.z - D.P.z) < 170).length")
        # B walks right up to one of A's sitting birds: it flies off on A's game
        tgt = await B.evaluate("() => { const b = D.BW.birds.find(b => b.net && b.st === 'sit' && b.sp.at !== 'soar'); return b ? [b.nid, b.x, b.z] : null; }")
        out["flush"] = None
        if tgt:
            await B.evaluate(f"() => {{ D.enEnsure({tgt[1]} + 1.2, {tgt[2]}, 150); placeAt({tgt[1]} + 1.2, {tgt[2]}); frames(2); return 1; }}")
            await both(A, B, 60)
            out["flush"] = await A.evaluate(f"() => {{ const b = D.BW.birds.find(b => b.nid === {tgt[0]} && !b.net); return b ? b.st : 'gone'; }}")
        # the host leaves: B runs the planet now
        await A.evaluate("() => { D.mpLeave(); return 1; }")
        await run_frames(B, 180)
        out["after"] = await B.evaluate("() => [D.MP.host, D.bwNet(), D.MP.pub, D.state, D.BW.birds.filter(b => b.net).length]")
        print(json.dumps(out))
        ok = (out["host"][:5] == [True, True, True, True, "Bird watching"] and out["guest"][:4] == [True, True, True, True] and out["guest"][4] == out["guest"][5]
              and out["near"] != -1 and out["near"] < 20 and len(out["bNet"]) > 0 and out["sameSpotM"] is not None and out["sameSpotM"] < 3
              and out["flush"] in ("fly", "run", "gone") and out["after"][:4] == [True, True, True, "play"] and out["after"][4] == 0)
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

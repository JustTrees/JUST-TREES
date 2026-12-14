"""(4.40) Host hand-off in every mode. Three players hunting (host A, guests B and C). The host leaves: the next one takes over
(everyone agrees who), runs the animals the old host ran (same ids, nobody gets doubles) and the other guest keeps seeing them move.
Then the new host drops out with no goodbye (closed tab): the last one takes over the same way. And in the lobby: the host leaves,
the guest becomes the host and the room stays open (no "the host left" fail).
Needs a local PeerJS server on 127.0.0.1:9000/jt (see dev/peer_server.js)."""
import os, sys, asyncio, json
from playwright.async_api import async_playwright
T = 'file://' + os.path.abspath(sys.argv[1])
HERE = os.path.dirname(os.path.abspath(__file__))
SETUP = open(os.path.join(HERE, "test_mp.py")).read().split('SETUP = """', 1)[1].split('"""', 1)[0]
async def run_frames(pg, n, chunk=6):
    for _ in range(n // chunk): await pg.evaluate(f"() => frames({chunk})"); await pg.wait_for_timeout(chunk * 16)
async def all_(P, n): await asyncio.gather(*(run_frames(p, n) for p in P))
async def wait(pg, js, tries=80, ms=250):
    for _ in range(tries):
        if await pg.evaluate(js): return True
        await pg.wait_for_timeout(ms)
    return False
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--disable-features=WebRtcHideLocalIpsWithMdns"])
        pages = [await (await b.new_context(viewport={"width": 320, "height": 240})).new_page() for _ in range(3)]; A, B, C = pages
        errs = []
        for nm, pg in zip("ABC", pages): pg.on("pageerror", lambda e, nm=nm: errs.append(nm + " PE " + str(e)))
        for pg in pages: await pg.goto(T)
        await A.wait_for_timeout(800)
        for pg, r in zip(pages, ("host", "guest", "guest")): await pg.evaluate(SETUP, r)
        ANIM = "() => { window._f = window.frames; window.frames = n => { for (let i = 0; i < n; i++) { window._f(1); if (D.state === 'play') D.updateAnimals(1 / 60); } }; return 1; }"
        for pg in pages: await pg.evaluate(ANIM)
        out = {}
        await A.evaluate("() => { D.MP.tag = 'AAA'; D.setMode('hunt'); D.set.dino = false; D.set.size = 'small'; D.mpHost(); D.vruiOpen('lobby'); return 1; }")
        await wait(A, "() => D.MP.peer && D.MP.peer.open")
        code = await A.evaluate("() => D.MP.code")
        for pg, t in ((B, "BBB"), (C, "CCC")):
            await pg.evaluate(f"() => {{ D.MP.tag = '{t}'; D.mpJoin('{code}'); D.vruiOpen('lobby'); return 1; }}")
        for _ in range(100):
            await A.wait_for_timeout(250)
            if await A.evaluate("() => D.mpOpen().length === 2") and await B.evaluate("() => D.mpOpen().length === 2") and await C.evaluate("() => D.mpOpen().length === 2"): break
        out["connected"] = [await pg.evaluate("() => D.mpOpen().length") for pg in pages]
        await all_(pages, 30)
        await A.evaluate("() => { D.mpHostSetSync(); D.setSeed(777); D.generate(); D.state = 'play'; placeAt(D.P.x, D.P.z); frames(5); D.mpSendStart(); return 1; }")
        for pg in (B, C): await wait(pg, "() => D.state === 'play' && D.seed === 777 && D.gameMode === 'hunt'")
        hp = await A.evaluate("() => [D.P.x, D.P.z]")
        await B.evaluate(f"() => {{ placeAt({hp[0]} + 6, {hp[1]}); return 1; }}"); await C.evaluate(f"() => {{ placeAt({hp[0]} - 6, {hp[1]}); return 1; }}")
        await all_(pages, 120)
        cnt = "() => [D.beasts.filter(a => a.net).length, D.beasts.filter(a => !a.net && a.nid && !D.FLY[a.kind] && a.kind !== 'monkey').length]"
        out["before"] = [await pg.evaluate(cnt) for pg in pages]
        ids = sorted([await B.evaluate("() => D.MP.peer.id"), await C.evaluate("() => D.MP.peer.id")])
        nxt, oth = (B, C) if await B.evaluate("() => D.MP.peer.id") == ids[0] else (C, B)
        # ---- the host leaves (Leave game)
        await A.evaluate("() => { D.mpLeave(); return 1; }")
        await all_([B, C], 60)
        out["leave_hosts"] = [await B.evaluate("() => D.MP.host"), await C.evaluate("() => D.MP.host")]
        out["leave_agree"] = await B.evaluate("() => D.MP.hostId") == await C.evaluate("() => D.MP.hostId") == ids[0]
        out["newHostAnimals"] = await nxt.evaluate(cnt)
        out["newHostById"] = await nxt.evaluate("() => D.beasts.filter(a => a.nid && !a.net && D.MP.byNid.get(a.nid) === a).length")
        t0 = await oth.evaluate("() => performance.now()")
        await all_([B, C], 90)
        out["otherAnimals"] = await oth.evaluate(cnt)
        out["otherFresh"] = await oth.evaluate(f"() => D.beasts.filter(a => a.net && a.netT > {t0}).length")
        out["stillPlaying"] = [await B.evaluate("() => D.state"), await C.evaluate("() => D.state")]
        # ---- the new host drops out with no goodbye
        await nxt.evaluate("() => { D.MP.peer.destroy(); return 1; }")
        await wait(oth, "() => D.MP.host", tries=120)
        await run_frames(oth, 30)
        out["crash_host"] = await oth.evaluate("() => [D.MP.host, D.state, !!D.MP.code]")
        out["crashAnimals"] = await oth.evaluate(cnt)
        # ---- in the lobby: the host leaves, the guest takes over and the room stays open
        await oth.evaluate("() => { D.mpLeave(); return 1; }")
        await A.evaluate("() => { D.MP.tag = 'AAA'; D.setMode('pvp'); D.mpHost(); D.vruiOpen('lobby'); return 1; }")
        await wait(A, "() => D.MP.peer && D.MP.peer.open"); code = await A.evaluate("() => D.MP.code")
        await B.evaluate(f"() => {{ D.state = 'vrmenu'; D.mpJoin('{code}'); D.vruiOpen('lobby'); return 1; }}")
        await wait(B, "() => D.MP.on"); await all_([A, B], 30)
        await A.evaluate("() => { D.mpLeave(); return 1; }")
        await run_frames(B, 30)
        out["lobby"] = await B.evaluate("() => [D.MP.host, !!D.MP.code, D.MP.code === '" + code + "', D.MP.status]")
        print(json.dumps(out))
        bf = out["before"]
        ok = (out["connected"] == [2, 2, 2] and bf[1][0] > 3 and bf[2][0] > 3 and bf[0][1] > 3
              and out["leave_hosts"].count(True) == 1 and out["leave_agree"]
              and out["newHostAnimals"][0] == 0 and out["newHostAnimals"][1] >= bf[1][0] - 1 and out["newHostById"] >= bf[1][0] - 1
              and abs(out["otherAnimals"][0] - bf[2][0]) <= 2 and out["otherAnimals"][1] == 0 and out["otherFresh"] > 3 and out["stillPlaying"] == ["play", "play"]
              and out["crash_host"] == [True, "play", True] and out["crashAnimals"][0] == 0 and out["crashAnimals"][1] > 3
              and out["lobby"][:3] == [True, True, True])
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

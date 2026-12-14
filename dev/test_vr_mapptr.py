"""(4.38) The map pointer. Map up in the off hand, gun hand empty and pointed straight at the map: a laser to the map. Trigger: a mark
there (a gold pin on the map, a beam in the world, it stays); trigger on the mark takes it away. A gun in hand, or pointing past the map: no laser.
Bird watching: a book in the map's top-right corner; pointing at it opens the bird book where the map was, the stick turns its pages
(and doesn't turn you), the MAP corner goes back."""
import os, sys, asyncio, json, base64
from playwright.async_api import async_playwright
TARGET = 'file://' + os.path.abspath(sys.argv[1]); SHOTS = sys.argv[2] if len(sys.argv) > 2 and os.path.isdir(sys.argv[2]) else None
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 900, "height": 560})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)))
        await pg.goto(TARGET); await pg.wait_for_timeout(800)
        r = await pg.evaluate("""() => { window.FREEZE = true; const T = D.THREE, o = {};
          D.setSeed(12); D.setVR(true); D.setMode('hike'); D.set.size = 'large'; D.set.lat = 42; D.set.weather = 'clear'; D.generate(); D.state = 'play'; D.vr.on = true;
          D.vrHudParts(); const M = D.vrMap, mm = D.vrMapCv; D.drawMap(mm);
          const head = new T.Vector3(D.P.x, D.H(D.P.x, D.P.z) + 1.7, D.P.z);
          M.visible = true; M.position.set(head.x - .1, head.y - .2, head.z - .45); M.lookAt(head); M.updateMatrixWorld(true);
          const n = new T.Vector3(0, 0, 1).applyQuaternion(M.quaternion);
          const at = (px, py) => M.localToWorld(new T.Vector3((px / 512 - .5) * .26, (.5 - py / 512) * .26, 0));
          const main = { rayPos: new T.Vector3(), rayQ: new T.Quaternion(), trig: 0, sx: 0, sy: 0, a: 0, b: 0, grip: 0 };
          const aim = (w, off) => { main.rayPos.copy(w).addScaledVector(n, .35).add(off || new T.Vector3(.12, -.15, 0)); main.rayQ.setFromUnitVectors(new T.Vector3(0, 0, -1), w.clone().sub(main.rayPos).normalize()); };
          const tick = () => D.mptTick(main, 1 / 60), pull = () => { main.trig = 0; tick(); main.trig = 1; tick(); main.trig = 0; tick(); };
          o.free = D.mptFree(main);
          aim(at(300, 200)); tick(); o.laser = D.MPT.L.visible && D.MPT.D.visible; o.dotOnMap = +D.MPT.D.position.distanceTo(at(300, 200)).toFixed(4);
          pull(); const V = D.MAPV, ex = 300 / 512 * V.s + V.cx - V.half, ez = 200 / 512 * V.s + V.cz - V.half;
          o.mark = !!(D.vr.mark && D.vr.mark.visible); o.markErr = o.mark ? +Math.hypot(D.vr.mark.position.x - ex, D.vr.mark.position.z - ez).toFixed(2) : -1; o.stays = D.vr.markT > 1e6;
          let pin = 0; const g = mm.getContext('2d'); for (let y = 160; y < 205; y++) for (let x = 285; x < 315; x++) { const c = g.getImageData(x, y, 1, 1).data; if (c[0] > 220 && c[1] > 190 && c[2] < 140) pin++; } o.pin = pin;
          if (%SH%) o.mapImg = mm.toDataURL('image/png');
          aim(at(300, 192)); pull(); o.removed = !D.vr.mark.visible;
          aim(at(620, 200)); tick(); o.offMapNoLaser = !D.MPT.L.visible;
          aim(at(300, 200), new T.Vector3(1.2, 0, 0).applyQuaternion(M.quaternion)); tick(); o.sideOnNoLaser = !D.MPT.L.visible;
          const g0 = D.vr.gun; D.vr.gun = { visible: true }; aim(at(300, 200)); tick(); o.gunNoLaser = !D.MPT.L.visible; pull(); o.gunNoMark = !D.vr.mark.visible; D.vr.gun = g0;
          // bird watching: the book in the corner
          D.BW.on = true; D.drawMap(mm); let icon = 0; for (let y = 12; y < 60; y++) for (let x = 446; x < 500; x++) { const c = g.getImageData(x, y, 1, 1).data; if (c[0] > 200 && c[1] > 190 && c[2] > 150) icon++; } o.icon = icon;
          aim(at(472, 36)); pull(); o.bookOpen = D.MPT.book && D.MPT.bk && D.MPT.bk.visible && !M.material.visible;
          D.BW.pg = 0; main.sx = 1; tick(); main.sx = 0; tick(); o.pageNext = D.BW.pg; o.flip = D.MPT.flip; main.sx = -1; tick(); main.sx = 0; tick(); o.pageBack = D.BW.pg;
          const atB = (px, py) => M.localToWorld(new T.Vector3((px / 1600 - .5) * .384, (.5 - py / 1000) * .24, 0));
          aim(atB(800, 500)); tick(); o.bookLaser = D.MPT.L.visible;
          if (%SH%) o.bookImg = D.MPT.bk.userData.cv.toDataURL('image/png');
          aim(atB(1508, 66)); pull(); o.backToMap = !D.MPT.book && !D.MPT.bk.visible && M.material.visible;
          D.BW.on = false; D.vr.on = false; return o; }""".replace("%SH%", "true" if SHOTS else "false"))
        if SHOTS:
            for k, f in (("mapImg", "mapptr_map.png"), ("bookImg", "mapptr_book.png")):
                if r.get(k): open(os.path.join(SHOTS, f), "wb").write(base64.b64decode(r[k].split(",")[1]))
        r.pop("mapImg", None); r.pop("bookImg", None); print(json.dumps(r))
        ok = r["free"] and r["laser"] and r["dotOnMap"] < .002 and r["mark"] and r["markErr"] < 3 and r["stays"] and r["pin"] > 10 and r["removed"] and r["offMapNoLaser"] \
             and r["sideOnNoLaser"] and r["gunNoLaser"] and r["gunNoMark"] and r["icon"] > 200 and r["bookOpen"] and r["pageNext"] == 1 and r["flip"] and r["pageBack"] == 0 and r["bookLaser"] and r["backToMap"]
        print("PASS" if ok and not errs else "FAIL", errs or ""); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

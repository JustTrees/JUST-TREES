"""3.54: the dive ship (the level-72 prize), scuba diving from its ladder, and the shipwreck dives.
The dive ship: taken out in the sea like the boat (deeper water), driven with its ship's wheel (slower); pointing at the dive ladder from aboard
and pulling the trigger puts you in the water with scuba on; you swim where you look (left stick), the air tank runs down faster deep than
shallow, the old 5-second breath limit doesn't apply; back at the ladder at the surface the trigger puts you back at the wheel.
The wreck: with the dive ship, a site is found 16-34 m down (10-60 if nothing suits), the buoy floats above it, the wreck is built when you're
near, and opening its chest counts it found (saved) and starts the search for the next. Usage: python3 dev/test_354.py dbg.html"""
import os, sys, asyncio, json, re
from playwright.async_api import async_playwright
here = os.path.dirname(os.path.abspath(__file__))
GEN = re.search(r'GEN = """(.*?)"""', open(os.path.join(here, "test_275.py")).read(), re.S).group(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 400, "height": 260})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300])); pg.on("console", lambda m: errs.append(m.text[:300]) if m.type == "error" else None)
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_timeout(500)
        await pg.evaluate(GEN, 72)
        r = await pg.evaluate("""() => { const o = {}, T = D.THREE, P = D.P;
          try { localStorage.removeItem('jt-wreck'); } catch (_) {}
          o.prize = D.geoRewardOf(72).item; D.DEV.ok = false; o.gear = D.geoGearFromCount(72).items.has('diveship'); D.DEV.ok = true;
          D.GEO.items.add('diveship'); o.inPack = D.geoPackItems().includes('diveship');
          // somewhere deep, with deep water all round
          let spot = null; for (let k = 0; k < 40000 && !spot; k++) { const a = k * 2.4, rr = 30 + k * .6, x = P.x + Math.cos(a) * rr, z = P.z + Math.sin(a) * rr;
            if (D.H(x, z) > D.water - 12 || !D.geoSalty({ x, z })) continue; let ok = true; for (let i = 0; i < 12 && ok; i++) { const b = i / 12 * 6.283; for (const r of [15, 30, 45]) if (D.H(x + Math.cos(b) * r, z + Math.sin(b) * r) > D.water - 5) ok = false; } if (ok) spot = [x, z]; }
          o.spot = !!spot; if (!spot) return o;
          P.x = spot[0]; P.z = spot[1]; P.y = D.H(P.x, P.z); P.yaw = 0;
          o.out = D.btTakeOut('dive'); const V = D.BT.me; o.ship = [V && V.kind, !!(V && V.obj), !!(V && V.obj && V.obj.userData.wheel)];
          D.btDrive(); o.driving = !!D.BT.ride; o.seat = +Math.hypot(P.x - D.btSeatPose(V, 0).x, P.z - D.btSeatPose(V, 0).z).toFixed(2);
          const head = new T.Vector3(), hq = new T.Quaternion(), L = hand(new T.Vector3()), R = hand(new T.Vector3()), I = { head, headQ: hq, hands: { left: L, right: R } }; D.vr.I = I; D.vr.headLocalY = 1.6;
          const wheel = () => { const w = V.obj.userData.wheel; w.updateMatrixWorld(true); L.pos.copy(w.localToWorld(new T.Vector3(-.3, 0, 0))); R.pos.copy(w.localToWorld(new T.Vector3(.3, 0, 0))); head.set(P.x, P.y + 1.6, P.z); };
          wheel(); L.grip = R.grip = 1; D.btHandsTick(I, R); o.engine = D.BT.ride.eng; R.trig = 1;
          const x0 = V.x, z0 = V.z; for (let i = 0; i < 90; i++) { wheel(); D.btHandsTick(I, R); D.btRide(1 / 30); D.btTick(1 / 30); }
          o.drove = [+Math.hypot(V.x - x0, V.z - z0).toFixed(1), +V.sp.toFixed(1)];
          R.trig = 0; for (let i = 0; i < 200; i++) { wheel(); D.btRide(1 / 30); D.btTick(1 / 30); }   // let it drift to a stop
          // hands off the wheel, point at the dive ladder, pull the trigger
          L.grip = R.grip = 0; head.set(P.x, P.y + 1.6, P.z); D.btHandsTick(I, R);
          const lad = V.obj.localToWorld(D.DV_LADDER.clone()); R.rayPos.set(P.x, P.y + 1.3, P.z); R.rayQ.setFromUnitVectors(new T.Vector3(0, 0, -1), lad.clone().sub(R.rayPos).normalize());
          D.btHandsTick(I, R); o.ladAim = !!D.BT.ladAim; R.trig = 1; D.btHandsTick(I, R); R.trig = 0;
          o.diving = [D.DIVE.on, !D.BT.ride, +(P.y + 1.6 - D.water).toFixed(2)];
          // swim down, looking down: the stick forward
          const look = (pitch) => hq.setFromEuler(new T.Euler(pitch, 0, 0, 'YXZ'));
          const swim = (n, jy, run) => { D.input.jy = jy; D.input.jx = 0; D.input.run = !!run; for (let i = 0; i < n; i++) { head.set(P.x, P.y + 1.6, P.z); L.pos.set(P.x - .2, P.y + 1.1, P.z - .3); D.btRide(1 / 30); D.uwTick(1 / 30, I); } D.input.jy = 0; };
          look(-1.2); const y0 = P.y, a0 = D.DIVE.air; swim(60, 1); const shallowUse = a0 - D.DIVE.air; o.down = +(y0 - P.y).toFixed(2);
          swim(900, 1, true); const depth = D.water - (P.y + 1.6); o.depth = +depth.toFixed(1); o.floor = +(P.y + 1.6 - D.H(P.x, P.z)).toFixed(2);
          const a1 = D.DIVE.air; swim(60, 0); const deepUse = a1 - D.DIVE.air; o.airRatio = +(deepUse / Math.max(1e-9, shallowUse)).toFixed(2);
          swim(400, 0); o.noDrown = [D.UW.t, !(D.UW.drown > 0), D.DIVE.on]; o.hud = !!(D.DIVE.hud && D.DIVE.hud.visible);
          let wm = null; D.scene.traverse(q => { if (!wm && q.isMesh && q.geometry.type === 'PlaneGeometry' && q.geometry.parameters.width > 1000 && Math.abs(q.getWorldPosition(new T.Vector3()).y - D.water) < .01) wm = q; }); o.fog = [+D.scene.fog.far.toFixed(0), wm ? wm.material.side === T.DoubleSide : 'no water'];
          // back up, to the ladder, aboard
          look(1.3); swim(1500, 1, true); o.surface = +(P.y + 1.6 - D.water).toFixed(2);
          const lp = V.obj.localToWorld(D.DV_LADDER.clone().add(new T.Vector3(0, 0, .8))); P.x = lp.x; P.z = lp.z; swim(3, 0);
          o.near = D.DIVE.ladderAim; R.trig = 1; swim(1, 0); R.trig = 0; o.aboard = [!D.DIVE.on, !!D.BT.ride];
          D.UW.drown = 0;
          // the wreck: a site is found, the buoy is there, the wreck is built near, the chest opens
          let n = 0; while (!D.WRK.p && n++ < 4000) D.wrkTick(1 / 30, I, R);
          o.site = !!D.WRK.p; if (!D.WRK.p) return o;
          const xz = D.glFromSphere(D.WRK.p, [0, 0]); o.siteDepth = +(D.water - D.H(xz[0], xz[1])).toFixed(1);
          D.btOffBoat(); P.x = xz[0] + 8; P.z = xz[1]; P.y = D.H(P.x, P.z); D.wrkTick(1 / 30, I, R);
          o.built = [!!D.WRK.obj, !!(D.WRK.buoy && D.WRK.buoy.visible)];
          const B = D.BT.me; B.x = xz[0] + 14; B.z = xz[1]; D.btFloat(B, 0); D.diveStart('me');
          const c = D.WRK.chest.getWorldPosition(new T.Vector3()).add(new T.Vector3(0, .35, 0));
          P.x = c.x + 1.5; P.z = c.z; P.y = c.y - 1.6 + .3; head.set(c.x + 1.5, c.y + .3, c.z); R.rayPos.copy(head); R.rayQ.setFromUnitVectors(new T.Vector3(0, 0, -1), c.clone().sub(head).normalize());
          R.trig = 0; D.wrkTick(1 / 30, I, R); o.chestAim = D.WRK.aim; R.trig = 1; D.wrkTick(1 / 30, I, R); R.trig = 0;
          let saved = null; try { saved = JSON.parse(localStorage.getItem('jt-wreck')); } catch (_) {}
          o.found = [D.WRK.n, D.WRK.p === null, saved && saved.n];
          n = 0; while (!D.WRK.p && n++ < 4000) D.wrkTick(1 / 30, I, R); o.next = !!D.WRK.p;
          D.diveEnd(); return o; }""")
        r["errs"] = errs[:5]
        ok = (r.get("prize") == "diveship" and r.get("gear") and r.get("inPack") and r.get("spot") and r.get("out") and r.get("ship") == ["dive", True, True]
              and r.get("driving") and r.get("seat", 9) < .05 and r.get("engine") and r["drove"][0] > 12 and r.get("ladAim") and r["diving"][0] and r["diving"][1]
              and r.get("down", 0) > .4 and r.get("depth", 0) > 8 and r.get("floor", 0) >= .3 and r.get("airRatio", 0) > 1.5 and r["noDrown"] == [0, True, True] and r.get("hud")
              and r["fog"][1] is True and r.get("surface", -9) > -.3 and r.get("near") and r["aboard"] == [True, True]
              and r.get("site") and 9 <= r.get("siteDepth", 0) <= 61 and r["built"] == [True, True] and r.get("chestAim") and r["found"] == [1, True, 1] and r.get("next")
              and not errs)
        print(json.dumps(r)); print("PASS" if ok else "FAIL", errs[:3])
        await b.close()
asyncio.run(main())

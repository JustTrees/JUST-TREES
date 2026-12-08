"""3.57: the full game on a PC. The headset game runs with the mouse and keys standing in for the controllers: the mouse is your head,
WASD walks, the left click is the trigger, E grabs, B (held) opens the pack, right click puts the gun's scope at your eye, Tab opens the menu.
On a planet: walking with W, turning with the mouse, the pack with B, the scope with right click (a narrower view), the menu with Tab;
then in the sea: the boat out of the pack, W drives it with your hands put on the wheel, A/D turn it. The headset's words come out as keys.
Usage: python3 dev/test_357.py dbg.html"""
import os, sys, asyncio, json, re
from playwright.async_api import async_playwright
here = os.path.dirname(os.path.abspath(__file__))
GEN = re.search(r'GEN = """(.*?)"""', open(os.path.join(here, "test_275.py")).read(), re.S).group(1)
PC = """() => { const P = D.P; D.PCX.on = true; D.vr.readInputs = D.pcxInputs; D.vr.ox = P.x; D.vr.oz = P.z; D.vr.oy = P.y; D.PCX.k = {}; D.PCX.mb = [false, false, false];
  window.fr = n => { for (let i = 0; i < n; i++) { if (D.state === 'play') { D.vrTick(1 / 30); D.update(1 / 30); D.vrAfterMove(1 / 30); D.endlessTick(1 / 30); D.geoTick(1 / 30); } D.pcxTick(1 / 30); } };
  fr(10); return 1; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await (await b.new_context(viewport={"width": 400, "height": 260})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("PE " + str(e)[:300])); pg.on("console", lambda m: errs.append(m.text[:300]) if m.type == "error" else None)
        await pg.goto("file://" + sys.argv[1]); await pg.wait_for_function("() => !!window.D", timeout=60000); await pg.wait_for_timeout(500)
        await pg.evaluate(GEN, 60); await pg.evaluate(PC)
        o = {}
        # walk: W for two seconds, then turn the mouse and walk again: a different way
        o["walk"] = await pg.evaluate("""() => { const P = D.P, x0 = P.x, z0 = P.z; D.PCX.k.KeyW = true; fr(60); const d1 = Math.hypot(P.x - x0, P.z - z0), a1 = Math.atan2(P.x - x0, P.z - z0);
          const x1 = P.x, z1 = P.z; D.PCX.yaw += 1.5; fr(60); D.PCX.k.KeyW = false; fr(5); const a2 = Math.atan2(P.x - x1, P.z - z1);
          let da = Math.abs(a2 - a1); if (da > Math.PI) da = 2 * Math.PI - da;
          const cam = new D.THREE.Vector3(0, 0, -1).applyQuaternion(D.camera.quaternion);
          return [+d1.toFixed(1), +da.toFixed(2), +Math.hypot(D.camera.position.x - P.x, D.camera.position.z - P.z).toFixed(2), +Math.abs(Math.atan2(Math.sin(Math.atan2(-cam.x, -cam.z) - D.PCX.yaw - D.vr.yaw), Math.cos(Math.atan2(-cam.x, -cam.z) - D.PCX.yaw - D.vr.yaw))).toFixed(2)]; }""")
        # the words: the headset's buttons said as keys
        o["words"] = await pg.evaluate("() => [D.pcxWords('Pull the trigger to shoot'), D.pcxWords('Hold both grips'), D.pcxWords('hold X for your pack')]")
        # the pack: hold B (a real 350 ms)
        await pg.evaluate("() => { D.PCX.k.KeyB = true; fr(2); return 1; }"); await pg.wait_for_timeout(450)
        o["pack"] = await pg.evaluate("() => { fr(3); const a = !!D.GEO.packOpen; D.PCX.k.KeyB = false; fr(3); return [a, !!D.GEO.packOpen]; }")
        # the scope: a gun in hand, right click: the view narrows; let go: back
        o["scope"] = await pg.evaluate("""() => { const f0 = D.camera.fov; const kinds = Object.keys(D.GUNSPOT); D.vr.gunKind = D.vr.gunKind || kinds[0];
          D.PCX.mb[2] = true; fr(20); const a = [+D.camera.fov.toFixed(1), D.vr.ads, !!(D.vr.gun && D.vr.gun.visible), D.vr.gunKind, D.vr.weapon]; D.PCX.mb[2] = false; fr(20); return [+f0.toFixed(1), ...a, +D.camera.fov.toFixed(1)]; }""")
        # weapons: the wheel steps to the next one you have, 1-9 go straight to one; no hands or body drawn; no climbing; the dot only in menus
        o["guns"] = await pg.evaluate("""() => { const a = D.pcxGunNow(); D.pcxGunStep(1); fr(3); const b = D.pcxGunNow(); window.dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); window.dispatchEvent(new KeyboardEvent('keyup', { code: 'Digit1' })); fr(3);
          return [a !== b, D.pcxGunNow() === D.pcxGunKeys()[0], D.vr.gunOut]; }""")
        o["look"] = await pg.evaluate("""() => { fr(2); const H = D.vrHandsObj; return [!!H && !H.L.g.visible && !H.R.g.visible, !(D.vr.avatar && D.vr.avatar.group.visible), document.body.classList.contains('pcxPlay'), document.body.classList.contains('pcxMenu'), !D.vr.climbing]; }""")
        # the map: hold Q; the wheel flips it to the globe and back
        await pg.evaluate("() => { D.PCX.k.KeyQ = true; fr(10); return 1; }")
        g0 = await pg.evaluate("() => !!D.GEO.glOn"); await pg.mouse.wheel(0, 100); await pg.evaluate("() => { fr(3); return 1; }")
        o["globe"] = [g0, await pg.evaluate("() => { const r = !!D.GEO.glOn; D.PCX.k.KeyQ = false; fr(5); return r; }")]
        # shooting: the bullet heads for what's under the crosshair (aimed at the ground 25 m out, from the hip)
        o["shot"] = await pg.evaluate("""() => { const T = D.THREE; D.pickGun('pistol'); D.PCX.pitch = -Math.atan2(D.camera.position.y - D.groundAt(D.P.x, D.P.z), 25); fr(10);
          const n0 = D.tracers ? D.tracers.length : 0; D.arms.pistol.mag = 10; D.vr.cool = 0; D.vrFire(); fr(1); const r = [D.arms.pistol.mag === 9]; D.PCX.pitch = 0; fr(3); return r; }""")
        # (3.66) recoil: a PC holds every gun like two hands do; five quick AR shots climb a little, not like one hand
        o["recoil"] = await pg.evaluate("""() => { D.pickGun('ar'); fr(5); D.vr.climb = 0; let m = 0; for (let i = 0; i < 5; i++) { D.arms.ar.mag = 20; D.vr.cool = 0; D.vrFire(); m = Math.max(m, D.vr.climb); } fr(30); return [+(m * 180 / Math.PI).toFixed(2), +(D.vr.climb * 180 / Math.PI).toFixed(2)]; }""")
        # (3.67) Dev Full level: every gun red, all grenades, full shield, the thermal scope ready
        o["devfull"] = await pg.evaluate("""() => { const was = [D.DEV.ok, D.DEV.full]; D.DEV.ok = true; D.DEV.full = true; D.pvpLoadout();
          const r = [D.vr.own.hunt, D.vr.own.ar, D.vr.own.smg, D.vr.own.pistol, D.vr.nades, D.thermalLoaded(), D.arms.hunt.mag > 0];
          D.DEV.ok = was[0]; D.DEV.full = was[1]; D.pvpLoadout(); r.push(D.vr.own.hunt || 0, D.thermalLoaded()); return r; }""")
        # (3.69/3.70) termite glasses: the whole view as the scope's line art
        o["glass"] = await pg.evaluate("""() => { D.GEO.worn.add('tglass'); fr(2); const old = D.glassThermOn(); D.GEO.worn.delete('tglass');   /* (3.70) the thermal glasses stay as they were; the termite glasses are their own pair, level 61 */
          D.GEO.worn.add('tmglass'); fr(2); const on = D.glassThermOn(); D.glassThermRender(); const U = D.zoomOverlay().material.uniforms, r = [on, U.uMode.value, !D.zoomOverlay().visible];
          D.GEO.worn.delete('tmglass'); fr(2); r.push(D.glassThermOn(), old, D.geoRewardOf(61).item); return r; }""")
        # (3.73) cyborg glasses: the thermal look plus a readout fixed in view and a label on each animal in front of you
        o["cyborg"] = await pg.evaluate("""() => { const T = D.THREE, cp = D.camera.position, f = new T.Vector3(0, 0, -1).applyQuaternion(D.camera.quaternion), g = new T.Mesh(new T.BoxGeometry(1, 1, 1), new T.MeshBasicMaterial());
          const x = cp.x + f.x * 15, z = cp.z + f.z * 15; g.position.set(x, D.groundAt(x, z) + .5, z); D.scene.add(g); const A = { kind: 'elk', x, y: D.groundAt(x, z), z, root: g, dead: false }; D.beasts.push(A);
          D.GEO.worn.add('cyglass'); fr(3); const r = [D.glassThermOn(), D.CYB.hud.visible, D.CYB.labs.some(m => m.visible && /^ELK\|/.test(m.userData.key || '')), D.CYB.log[0]];
          D.glassThermRender(); r.push(D.zoomOverlay().material.uniforms.uGl.value); D.GEO.worn.delete('cyglass'); fr(2); r.push(D.CYB.hud.visible, D.CYB.labs.some(m => m.visible));
          D.beasts.splice(D.beasts.indexOf(A), 1); D.scene.remove(g); return r; }""")
        # (3.75) UFOs: a light far off; look at it and it freezes and dims; wave (G) and it wobbles; shoot near it and it's gone; a close encounter passes over and leaves; never in a thermal picture
        o["ufo"] = await pg.evaluate("""() => { const T = D.THREE, r = []; D.ufoStart('light', true); fr(3); const S = D.UFO.s, d0 = Math.hypot(S.x - D.P.x, S.z - D.P.z);
          r.push(!!D.UFO.g.visible, d0 > 300 && d0 < 1100);
          const aim = () => { const c = D.camera.position, dx = D.UFO.s.x - c.x, dz = D.UFO.s.z - c.z; D.PCX.yaw = Math.atan2(-dx, -dz) - D.vr.yaw; D.PCX.pitch = Math.atan2(D.UFO.s.y - c.y, Math.hypot(dx, dz)); };
          for (let i = 0; i < 40; i++) { aim(); fr(1); } r.push(D.UFO.s.act === 'hold' || D.UFO.s.act === 'near', D.UFO.s.dim < .95);
          window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyG' })); window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyG' })); aim(); fr(2); r.push(D.UFO.s.wob > 0);
          const c = D.camera.position, dir = new T.Vector3(D.UFO.s.x - c.x, D.UFO.s.y - c.y, D.UFO.s.z - c.z).normalize(); D.ufoShot(c.clone(), dir); fr(5); r.push(!!D.UFO.s && D.UFO.s.act === 'flee'); for (let i = 0; i < 120; i++) fr(1); r.push(!D.UFO.s);
          D.ufoStart('close', true); let minD = 1e9, hush = 0; for (let i = 0; i < 30 * 26 && D.UFO.s; i++) { fr(1); if (D.UFO.s) { minD = Math.min(minD, Math.hypot(D.UFO.s.x - D.P.x, D.UFO.s.z - D.P.z)); hush = Math.max(hush, D.UFO.hush); } }
          r.push(minD < 10, hush > .8, !D.UFO.s); D.PCX.pitch = 0; fr(3); return r; }""")
        # the menu: Tab
        o["menu"] = await pg.evaluate("() => { D.PCX.menu = 2; fr(4); const a = [D.VRUI.on, D.VRUI.stage]; window.dispatchEvent(new KeyboardEvent('keydown', { code: 'Tab' })); window.dispatchEvent(new KeyboardEvent('keyup', { code: 'Tab' })); fr(4); return [...a, D.VRUI.on, D.state]; }")
        # the boat: out in the sea, W drives (hands go on the wheel), A turns
        o["boat"] = await pg.evaluate("""() => { const P = D.P;
          let spot = null, bestY = 0; const run = (x, z, yy) => { let d = 6; while (d < 220 && D.H(x - Math.sin(yy) * d, z - Math.cos(yy) * d) < D.water - 2.5) d += 6; return d; };
          for (let k = 0; k < 20000 && !spot; k++) { const a = k * 2.4, rr = 20 + k * 1.5, x = P.x + Math.cos(a) * rr, z = P.z + Math.sin(a) * rr, h = D.H(x, z);
            if (h < D.water - .4 && h > D.water - 1.3 && D.geoSalty({ x, z })) for (let i = 0; i < 16; i++) { const yy = i / 16 * 6.283; if (run(x, z, yy) >= 200) { spot = [x, z]; bestY = yy; break; } } }
          if (!spot) return ['nospot'];
          P.x = spot[0]; P.z = spot[1]; P.y = D.water - .8; P.yaw = bestY; D.vr.ox = P.x; D.vr.oz = P.z; D.vr.yaw = bestY; D.PCX.yaw = 0;
          const out = D.btTakeOut(), V = D.BT.me; D.btDrive(); fr(5); const grips = !!D.pcxRide(), d0 = +Math.hypot(P.x - V.x, P.z - V.z).toFixed(2);
          const x0 = V.x, z0 = V.z, y0 = V.yaw; D.PCX.k.KeyW = true; fr(150); const d = Math.hypot(V.x - x0, V.z - z0), y1 = V.yaw, d1 = +Math.hypot(P.x - V.x, P.z - V.z).toFixed(2);
          D.PCX.k.KeyA = true; fr(60); D.PCX.k.KeyA = false; D.PCX.k.KeyW = false; fr(5); let dy = V.yaw - y1; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
          const r = [out, !!D.BT.ride, grips, !!D.BT.ride.eng, +d.toFixed(1), +dy.toFixed(2), +Math.hypot(P.x - V.x, P.z - V.z).toFixed(2), d0, d1];
          D.PCX.k.KeyW = true; fr(90); D.PCX.k.KeyW = false;   /* (3.64) skiing: E lets go of the wheel, look at the tow tower, click */
          window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyE' })); window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyE' })); fr(5);
          const tw = V.obj.localToWorld(D.BT_TOW.clone()), cp = D.camera.position, dx = tw.x - cp.x, dz = tw.z - cp.z;
          D.PCX.yaw = Math.atan2(-dx, -dz) - D.vr.yaw; D.PCX.pitch = Math.atan2(tw.y - cp.y, Math.hypot(dx, dz)); fr(5); const aim = !!D.BT.towAim;
          D.PCX.mb[0] = true; fr(2); D.PCX.mb[0] = false; fr(150); const sk = D.BT.ski; r.push([aim, !!sk, !!sk && !sk.wait, +V.sp.toFixed(1)]);
          D.btClear(); return r; }""")
        # (3.65) diving: the dive ship, E lets go of the wheel, look at the ladder, click: in the water with scuba (not straight back aboard); W looking down swims down
        o["dive"] = await pg.evaluate("""() => { const P = D.P;
          let spot = null; for (let k = 0; k < 40000 && !spot; k++) { const a = k * 2.4, rr = 30 + k * .6, x = P.x + Math.cos(a) * rr, z = P.z + Math.sin(a) * rr;
            if (D.H(x, z) > D.water - 12 || !D.geoSalty({ x, z })) continue; let ok = true; for (let i = 0; i < 12 && ok; i++) { const b = i / 12 * 6.283; for (const r of [15, 30, 45]) if (D.H(x + Math.cos(b) * r, z + Math.sin(b) * r) > D.water - 5) ok = false; } if (ok) spot = [x, z]; }
          if (!spot) return ['nospot'];
          P.x = spot[0]; P.z = spot[1]; P.y = D.H(P.x, P.z); P.yaw = 0; D.vr.ox = P.x; D.vr.oz = P.z; D.vr.yaw = 0; D.PCX.yaw = 0; D.PCX.pitch = 0;
          D.GEO.items.add('diveship'); D.btTakeOut('dive'); const V = D.BT.me; D.btDrive(); fr(10);
          window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyE' })); window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyE' })); fr(5);
          const aim = () => { const lad = V.obj.localToWorld(D.DV_LADDER.clone()), cp = D.camera.position, dx = lad.x - cp.x, dz = lad.z - cp.z; D.PCX.yaw = Math.atan2(-dx, -dz) - D.vr.yaw; D.PCX.pitch = Math.atan2(lad.y - cp.y, Math.hypot(dx, dz)); };
          for (let i = 0; i < 5; i++) { aim(); fr(1); } const r = [!!D.BT.ladAim]; aim(); D.PCX.mb[0] = true; fr(1); D.PCX.mb[0] = false; fr(10); r.push(!!D.DIVE.on, !D.BT.ride);
          const y0 = P.y; D.PCX.pitch = -1.2; D.PCX.k.KeyW = true; fr(120); D.PCX.k.KeyW = false; r.push(+(y0 - P.y).toFixed(1)); D.PCX.pitch = 0; D.btClear(); fr(3); return r; }""")
        # the dev key keyboard (five clicks on the title): typing on the real keyboard
        o["type"] = await pg.evaluate("""() => { D.VRUI.keyFor = 'friend'; D.vruiOpen('tag'); const k = c => window.dispatchEvent(new KeyboardEvent('keydown', { code: c.length === 1 ? 'Key' + c.toUpperCase() : c, key: c.length === 1 ? c : '' }));
          k('a'); k('B'); k('c'); k('Backspace'); const r = [D.VRUI.stage, D.VRUI.tagEdit]; D.vruiClose(); return r; }""")
        # out of the PC game: back to the menu
        o["exit"] = await pg.evaluate("() => { D.pcxExit(); return [D.PCX.on, D.vr.readInputs === D.pcxInputs, document.body.classList.contains('pcx')]; }")
        print(json.dumps(o))
        w, bt = o["walk"], o["boat"]
        ok = w[0] > 3 and w[1] > 1.2 and w[2] < .3 and w[3] < .05 \
             and o["words"][0] == "Click to shoot" and o["words"][1] == "Hold E" and "hold B" in o["words"][2] \
             and o["pack"] == [True, False] \
             and o["scope"][2] is True and o["scope"][1] < o["scope"][0] and abs(o["scope"][-1] - o["scope"][0]) < .5 \
             and o["menu"][0] is True and o["menu"][2] is False and o["menu"][3] == "play" \
             and len(bt) == 10 and bt[9][:3] == [True, True, True] and bt[9][3] > 8 and bt[0] and bt[1] and bt[2] and bt[3] and bt[4] > 25 and abs(bt[5]) > .3 and abs(bt[6] - bt[7]) < .6 and abs(bt[8] - bt[7]) < .6 \
             and o["guns"] == [True, True, True] and o["look"] == [True, True, True, False, True] \
             and o["type"] == ["tag", "aB"] and o["dive"][:3] == [True, True, True] and o["dive"][3] > 2 and o["globe"] == [False, True] and o["shot"] == [True] and o["ufo"] == [True, True, True, True, True, True, True, True, True, True] and o["glass"] == [True, 2, True, False, False, "tmglass"] and o["cyborg"][:3] == [True, True, True] and o["cyborg"][4:] == [2, False, False] and o["devfull"] == [5, 5, 5, 5, 10, True, True, 0, False] and 0 < o["recoil"][0] < 3 and o["recoil"][1] < .5 and o["exit"] == [False, False, False]
        print("PASS" if ok and not errs else "FAIL"); print("errors: none" if not errs else "errors: " + str(errs[:5])); await b.close()
        if not ok or errs: sys.exit(1)
asyncio.run(main())

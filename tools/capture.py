"""In-game captures for CMH Minimap Icons (test only, never shipped).

Starts the local test server and the test client, lists the modded living entities (probe), then photographs each
target creature alone, floating without AI in front of a magenta wall, three-quarter front view. Night + night vision
keeps undead from burning while lighting stays flat. Outputs in build/captures/: targets.json, one
<ns>__<id>.png per creature, report.json.
Usage: python -I tools/capture.py [--limit N] [--only id,id] [--all-uncovered] [--minimap id,id]
"""
import argparse, json, math, os, re, shutil, subprocess, sys, time, types
from pathlib import Path

ADDON = Path(__file__).resolve().parents[1]
# The pack's test tools: CMH_PACK_DIR, or the CMH Modpack checkout next to the CMH Addons folder.
TOOLS = Path(os.environ.get('CMH_PACK_DIR', ADDON.parents[1] / 'CMH Modpack' / 'CreateMeAHome')) / 'tools'
sys.path.insert(0, str(TOOLS))
import perf_bench as pb  # noqa: E402
sys.stdout.reconfigure(errors='replace')

P, PACK = pb.PROFILE, pb.PACK
OUT = ADDON / 'build' / 'captures'
X, Y, Z = 0.5, 250.0, 0.5           # creature centre
WALL_Z = -20                        # wall plane, north of the creature; the camera looks north at it
FLOOR_Y = int(Y) - 20               # floor plane under the creature, for the top-down shots
AQUATIC = {'water_creature', 'water_ambient', 'underground_water_creature', 'axolotls'}  # drawn lying on their side out of water
AROUND = f'x={X},y={Y},z={Z},distance=..80'
EXCLUDED_PACK = 'Even More Xaero'   # being replaced: its icons do not count as coverage
NOT_CREATURES = {'beachparty:beach_ball', 'supplementaries:hat_stand', 'armourers_workshop:seat', 'armourers_workshop:mannequin',
                 'justoutdoorstuffs:entity_sit', 'dummmmmmy:target_dummy', 'create:package', 'niftycarts:postilion',
                 'friendsandfoes:player_illusion', 'aquamirae:pillagers_patrol', 'spawn:tuna_egg'}  # living entities that are objects or helpers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int)
    ap.add_argument('--only', help='comma-separated entity ids')
    ap.add_argument('--all-uncovered', action='store_true', help='also non-GeckoLib creatures')
    ap.add_argument('--minimap', help='comma-separated ids: minimap HUD shots of these around the player instead')
    ap.add_argument('--distance', type=float, default=1.0, help='camera distance multiplier')
    ap.add_argument('--top', action='store_true', help='force the top-down view (fish lying on their side)')
    a = ap.parse_args()
    args = types.SimpleNamespace(rcon_password='cmh-local-benchmark', server_memory=6144)
    r = lambda c: pb.rcon(c, args.rcon_password)
    OUT.mkdir(parents=True, exist_ok=True)

    probe = P / 'kubejs/client_scripts/zz_cmh_icons_probe.js'
    shutil.copy(Path(__file__).parent / 'zz_cmh_icons_probe.js', probe)
    request = P / 'local/cmh_icons_request.json'
    request.parent.mkdir(exist_ok=True)
    request.write_text('{}', encoding='utf-8')
    klog = P / 'logs/kubejs/client.log'; klog.unlink(missing_ok=True)
    opts, iris = P / 'options.txt', P / 'config/iris.properties'
    radar = P / 'config/xaero/minimap/default_radar_categories_client.json'
    saved = {f: f.read_text(encoding='utf-8') for f in (opts, iris, radar)}
    # Xaero's default shows icons only while TAB is held ("icons": 1.0); 2.0 = always, to see what each creature really draws.
    radar.write_text(saved[radar].replace('"icons": 1.0', '"icons": 2.0', 1), encoding='utf-8')
    text = saved[opts]
    for k, v in (('pauseOnLostFocus', 'false'), ('fov', '-1.0'), ('ao', 'false'), ('entityShadows', 'false')):
        text = pb.set_option(text, k, v)
    opts.write_text(text, encoding='utf-8')
    iris.write_text(re.sub(r'(?m)^enableShaders=.*$', 'enableShaders=false', saved[iris]), encoding='utf-8')
    off = list((P / 'mods').glob('immersivepanoramas-*.jar')) + list((P / 'mods').glob('AFKcamera-*.jar'))
    for j in off: j.rename(j.with_name(j.name + '.off'))
    try:
        r('list')
    except OSError:
        pb.start_server(args)
    (P / 'logs/latest.log').unlink(missing_ok=True)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(PACK / 'scripts/launch-client-direct.ps1'),
                    '-ProfileName', P.name, '-Server', '127.0.0.1:25565', '-Width', '1280', '-Height', '720', '-MemoryMb', '6144'],
                   capture_output=True, text=True, timeout=120, env={**os.environ, 'CMH_JVM_ARGS': ''})
    log = lambda: klog.read_text(encoding='utf-8', errors='replace') if klog.exists() else ''
    seq = 0

    def shoot(name, hud=False):
        nonlocal seq
        seq += 1
        shot = P / 'screenshots' / f'cmh_icon_{name}.png'; shot.unlink(missing_ok=True)
        request.write_text(json.dumps({'seq': seq, 'name': name, 'hud': hud}), encoding='utf-8')
        for _ in range(60):
            if f'CMHICONS SHOT {seq}' in log() and shot.exists(): time.sleep(0.3); return shot
            time.sleep(0.25)
        return None

    try:
        deadline = time.time() + 600
        while time.time() < deadline and 'CMHREADY' not in log():
            time.sleep(5)
        targets = [json.loads(l.split('CMHICONS T ', 1)[1]) for l in log().splitlines() if 'CMHICONS T ' in l]
        for t in targets:
            t['covered_by'] = [p for p in t['covered_by'] if EXCLUDED_PACK not in p]
        (OUT / 'targets.json').write_text(json.dumps(targets, indent=1), encoding='utf-8')
        print('living modded entities:', len(targets), '| errors:', [l for l in log().splitlines() if 'CMHICONS ERR' in l][:5])
        p = pb.PLAYER
        for c in ('gamerule doMobSpawning false', 'gamerule doDaylightCycle false', 'gamerule doWeatherCycle false',
                  'time set 18000', 'weather clear', f'gamemode spectator {p}', f'effect give {p} night_vision infinite 0 true'):
            r(c)
        r(f'fill -30 {int(Y) - 25} {WALL_Z} 30 {int(Y) + 25} {WALL_Z} minecraft:magenta_concrete')
        r(f'fill -30 {FLOOR_Y} -19 30 {FLOOR_Y} 30 minecraft:magenta_concrete')
        r(f'fill -6 {int(Y) - 3} -6 6 {int(Y) - 3} 6 minecraft:air')  # floor left by a --minimap run

        if a.minimap:
            r(f'gamemode creative {p}'); r(f'fill -6 {int(Y) - 3} -6 6 {int(Y) - 3} 6 minecraft:smooth_stone')
            r(f'tp {p} 0.5 {int(Y) - 2} 0.5 180 60')
            r(f'tp @e[type=!player,{AROUND}] {X} -200 {Z}')
            for i, eid in enumerate(a.minimap.split(',')):
                ang = i * 2 * math.pi / len(a.minimap.split(','))
                r(f'summon {eid} {0.5 + 18 * math.sin(ang):.2f} {int(Y) - 2} {0.5 + 18 * math.cos(ang):.2f} {{NoAI:1b,Silent:1b,PersistenceRequired:1b}}')
            time.sleep(4)
            shot = shoot('minimap', hud=True)
            if shot: shutil.copy(shot, OUT / 'minimap_check.png'); print('minimap shot', OUT / 'minimap_check.png')
            return

        only = set(a.only.split(',')) if a.only else None
        todo = [t for t in targets if (t['id'] in only if only else not t['covered_by'] and t['id'] not in NOT_CREATURES and (t['geo'] or a.all_uncovered))]
        todo = todo[:a.limit] if a.limit else todo
        report = {'captured': [], 'skipped': []}
        for t in todo:
            size = max(t['width'], t['height'])
            d = (3.2 * size + 1.5) * a.distance
            cy = Y + t['height'] / 2
            r(f'tp @e[type=!player,{AROUND}] {X} -200 {Z}')  # out of view: no death particles, no split slimes
            top = a.top or t.get('category') in AQUATIC or t.get('water')
            out = r(f'summon {t["id"]} {X} {Y} {Z} {{NoAI:1b,Silent:1b,NoGravity:1b,Invulnerable:1b,PersistenceRequired:1b,Rotation:[{90 if top else 35}f,0f]}}')
            if 'Summoned' not in out:
                report['skipped'].append({'id': t['id'], 'reason': out.strip()[:120]}); continue
            if top:  # side profile seen from above, head to the left
                r(f'tp {p} {X} {Y + t["height"] + d - 1.62:.3f} {Z} 180 90')
            else:
                r(f'tp {p} {X} {cy - 1.62:.3f} {Z + d:.3f} 180 0')
            time.sleep(1.2)
            shot = shoot(t['id'].replace(':', '__'))
            if shot:
                shutil.copy(shot, OUT / (t['id'].replace(':', '__') + '.png')); report['captured'].append(t['id'])
            else:
                report['skipped'].append({'id': t['id'], 'reason': 'no screenshot'})
        r(f'tp @e[type=!player,{AROUND}] {X} -200 {Z}')  # out of view: no death particles, no split slimes
        (OUT / 'report.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
        print('captured', len(report['captured']), 'skipped', report['skipped'][:10])
    finally:
        try: r(f'gamemode survival {pb.PLAYER}'); r(f'effect clear {pb.PLAYER}'); r('gamerule doDaylightCycle true'); r('gamerule doWeatherCycle true'); r('gamerule doMobSpawning true')
        except OSError: pass
        pb.stop_client(args.rcon_password)
        probe.unlink(missing_ok=True); request.unlink(missing_ok=True)
        for j in off: j.with_name(j.name + '.off').rename(j)
        for f, t in saved.items(): f.write_text(t, encoding='utf-8')


if __name__ == '__main__':
    main()

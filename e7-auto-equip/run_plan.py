"""Auto-equip a whole RTA Gear Tool plan, hero by hero, through the E7 bridge.

The bridge (bridge/e7_bridge.py, from the MIT-licensed E7 Gear Planner) does the reading and clicking in
the game. This script only feeds it one hero at a time from the plan file the Gear Tool exports
("Export for auto-equip"), waits for each hero to finish, and keeps a log so a stopped run can resume.

  python run_plan.py                 equip every hero in the newest plan file
  python run_plan.py --test          find every piece but equip nothing (do this first)
  python run_plan.py --limit 2       only the first 2 heroes still to do
  python run_plan.py --only "Notos"  one hero
  python run_plan.py --restart       forget earlier progress for this plan
  python run_plan.py --plan FILE     use this plan file

Press F8 at any time to stop (the bridge listens for it). Keep the mouse off the game window.
"""
import argparse
import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BRIDGE = os.path.join(HERE, 'bridge')
LOGS = os.path.join(HERE, 'logs')
DONE_OK = ('equipped', 'already', 'found')


def read_json(path):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def write_atomic(path, obj):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f)
    for _ in range(20):                       # the bridge may be reading the old file
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.1)
    raise OSError(f'could not write {path}')


def find_plan(given):
    if given:
        return given
    places = [HERE, os.path.join(os.path.expanduser('~'), 'Downloads'), os.path.join(os.path.expanduser('~'), 'Desktop')]
    files = [f for p in places for f in glob.glob(os.path.join(p, '*auto-equip*.json'))]
    if not files:
        sys.exit('No plan file found. In the RTA Gear Tool, calculate your plan and press "Export for auto-equip", '
                 'then save the file in Downloads or in this folder.')
    return max(files, key=os.path.getmtime)


def bridge_state():
    beat = read_json(os.path.join(BRIDGE, 'status.json')) or {}
    alive = bool(beat) and time.time() * 1000 - beat.get('time', 0) < 6000
    return alive, bool(beat.get('game')) and alive, bool(beat.get('busy')) and alive


def wait_ready(timeout=60):
    t0 = time.time()
    while time.time() - t0 < timeout:
        alive, game, busy = bridge_state()
        if alive and game and not busy:
            return
        time.sleep(1)
    alive, game, busy = bridge_state()
    if not alive:
        sys.exit('The bridge is not running. Double-click "1 Start bridge (admin).bat" first and say Yes to the prompt.')
    if not game:
        sys.exit('The bridge cannot see Epic Seven. Start the game (PC client, 16:9 window) and try again.')
    sys.exit('The bridge is still busy with another run.')


def run_hero(h, dry):
    ident = int(time.time() * 1000)
    equip = {k: h[k] for k in ('hero', 'element', 'role', 'slots') if k in h}
    equip.update(unworn=False, focus=False)
    write_atomic(os.path.join(BRIDGE, 'cmd.json'), {'id': ident, 'equip': equip, 'dry': dry})
    last_step, t0 = '', time.time()
    while True:
        time.sleep(0.5)
        res = read_json(os.path.join(BRIDGE, 'result.json')) or {}
        if res.get('id') == ident:
            return res
        prog = read_json(os.path.join(BRIDGE, 'progress.json')) or {}
        if prog.get('id') == ident and prog.get('step') and prog['step'] != last_step:
            last_step = prog['step']
            print('    ' + last_step, flush=True)
        if time.time() - t0 > 20 * 60:
            return {'id': ident, 'ok': False, 'error': 'No answer from the bridge in 20 minutes.'}
        if not bridge_state()[0] and time.time() - t0 > 15:
            return {'id': ident, 'ok': False, 'error': 'The bridge stopped running.'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--plan')
    ap.add_argument('--test', action='store_true', help='find the pieces, equip nothing')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--only')
    ap.add_argument('--restart', action='store_true')
    a = ap.parse_args()

    path = find_plan(a.plan)
    plan = read_json(path)
    if not plan or plan.get('format') != 'rgt-autoequip' or not isinstance(plan.get('heroes'), list):
        sys.exit(f'{path} is not an auto-equip plan from the RTA Gear Tool.')
    heroes = [h for h in plan['heroes'] if h.get('slots')]
    if a.only:
        heroes = [h for h in heroes if h['hero'].lower() == a.only.lower()]
        if not heroes:
            sys.exit(f'{a.only} is not in the plan (or needs no changes).')

    os.makedirs(LOGS, exist_ok=True)
    key = f"{plan.get('created', '')}"
    state_file = os.path.join(LOGS, 'progress.json')
    state = read_json(state_file) or {}
    if a.restart or state.get('plan') != key:
        state = {'plan': key, 'done': []}
    todo = [h for h in heroes if a.test or h['hero'] not in state['done']]
    if a.limit:
        todo = todo[:a.limit]
    pieces = sum(len(h['slots']) for h in todo)
    print(f"Plan: {os.path.basename(path)} ({plan.get('created', '?')})")
    print(f"{'TEST RUN: finds each piece, equips nothing. ' if a.test else ''}"
          f"{len(todo)} heroes, {pieces} pieces to move. Press F8 to stop.\n")
    if not todo:
        print('Nothing left to do. Use --restart to run the whole plan again.')
        return
    wait_ready()

    log_path = os.path.join(LOGS, time.strftime('run-%Y%m%d-%H%M%S.txt'))
    missing = []
    with open(log_path, 'w', encoding='utf-8') as log:
        for n, h in enumerate(todo, 1):
            print(f"[{n}/{len(todo)}] {h['hero']}: {len(h['slots'])} pieces", flush=True)
            res = run_hero(h, a.test)
            slots = res.get('slots') or []
            ok = [s for s in slots if s.get('status') in DONE_OK]
            bad = [s for s in slots if s.get('status') not in DONE_OK]
            line = f"{h['hero']}: {len(ok)}/{len(h['slots'])} {'found' if a.test else 'done'}"
            if bad:
                line += ' | ' + ', '.join(f"{s.get('slot')} {s.get('status')}" for s in bad)
                missing += [(h['hero'], s.get('slot'), s.get('status')) for s in bad]
            if not res.get('ok', True):
                line += f" | STOPPED: {res.get('error')}"
            print('  ' + line, flush=True)
            log.write(line + '\n'); log.flush()
            if not res.get('ok', True):
                err = str(res.get('error') or '')
                print('\nThe run stopped. Fix what the message says, then run again: finished heroes are skipped.')
                if 'F8' in err or 'stop' in err.lower():
                    print('(You pressed F8.)')
                break
            if not a.test and not bad:
                state['done'].append(h['hero'])
                write_atomic(state_file, state)
            time.sleep(1.0)
    if missing:
        print(f'\n{len(missing)} pieces were not {"found" if a.test else "equipped"}:')
        for hero, slot, st in missing:
            print(f'  {hero} {slot}: {st}')
    print(f'\nLog: {log_path}')


if __name__ == '__main__':
    main()

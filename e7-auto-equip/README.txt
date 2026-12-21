RTA Gear Tool - Auto-equip (private use only, not for sale)
=============================================================

What it does
  Takes the plan from the RTA Gear Tool and equips it in the game for you, hero by hero.
  For every piece it opens the hero's slot, filters the list by set and substats, reads each piece,
  only picks the one whose main stat and substats match exactly, and presses Equip.

  The clicking and reading is done by the "bridge" from the E7 Gear Planner (MIT licence, see
  bridge\LICENSE.txt), copied here unchanged from commit cda7de4 (17 Dec 2026). It has a built-in guard
  that refuses every click on lock, sell, extract, store, reset or Modify buttons.

Before the first run
  1. Python 3 must be installed (python.org; tick "Add python.exe to PATH").
  2. Epic Seven PC client, English, window in 16:9 and at least 1280x720. Windowed is fine.
  3. Windows needs English OCR (it does if Windows is in English).

Every time
  1. In the RTA Gear Tool: import your newest inventory export, pick your heroes, Calculate plan,
     then press "Export for auto-equip". Save the file in Downloads (or in this folder).
  2. Start the game and go to the lobby.
  3. Double-click "1 Start bridge (admin).bat" and say Yes to the Windows prompt. Leave its window open.
  4. First time: double-click "2 Test run (finds pieces, equips nothing).bat". It opens 2 heroes and
     finds every planned piece without equipping anything. Check that it found them.
  5. Double-click "3 Auto-equip.bat". It works through the plan in order (highest pick rank first).

  Press F8 to stop at any time. Keep your mouse off the game window while it runs.
  Finished heroes are remembered (logs\progress.json): run "3 Auto-equip.bat" again to carry on.
  A new plan file starts fresh. To redo a plan: python run_plan.py --restart

Useful options (run from a command prompt in this folder)
  python run_plan.py --test              test the whole plan
  python run_plan.py --only "Notos"      one hero
  python run_plan.py --limit 5           the next 5 heroes
  python run_plan.py --plan "C:\path\plan.json"

If a piece is "not found"
  Usually the gear changed since your export (enhanced, reforged, sold). Export your inventory again,
  recalculate, export the plan, run again. A second copy of a hero is left out of the export: equip it by hand.

Logs: the logs folder has one text file per run.

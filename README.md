# E7 Auto-equip

Equips an Epic Seven gear plan in the game for you, hero by hero, on the PC client.

**This only works with the [RTA Gear Tool](https://github.com/mnmmmnnnnmn/rta-gear-tool).** It reads the plan file that the RTA Gear Tool saves with **Export for auto-equip** (`rgt-auto-equip-plan-*.json`). It can't use plans or exports from any other gear optimizer.

Private use only. Not for sale.

## How to use it

1. In the RTA Gear Tool, import your inventory, pick your heroes, press **Calculate plan**, then **Export for auto-equip**. Save the file in Downloads or in this folder.
2. Start Epic Seven (PC client, English, 16:9 window, at least 1280×720) and go to the lobby.
3. Double-click **1 Start bridge (admin).bat** and allow the Windows prompt. Leave its window open.
4. First time: double-click **2 Test run (finds pieces, equips nothing).bat** and check it finds every piece.
5. Double-click **3 Auto-equip.bat**.

Press **F8** to stop at any time, and keep your mouse off the game window while it runs. Finished heroes are remembered, so running it again carries on where it stopped.

You need Python 3 from [python.org](https://www.python.org/downloads/) (tick "Add python.exe to PATH"). See `README.txt` for options and troubleshooting.

## Credits

The bridge that reads and clicks the game window comes from the E7 Gear Planner, under the MIT licence (`bridge/LICENSE.txt`). It refuses every click on lock, sell, extract, store, reset and Modify buttons.

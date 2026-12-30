"""Print instruction windows for selected native call sites in Launcher 1383. See docs/methods.md."""

import arm
arm.load('R')
for st in (7154616, 7983176, 8012840, 8645084, 9408588, 10307668, 10311232):
    print(arm.nm.get(int(arm.caller(st), 16)), hex(st))
    arm.show(st - 92, 192)

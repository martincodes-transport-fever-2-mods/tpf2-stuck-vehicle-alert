# Checks the grouping into chains, without the game.
import os,sys
if os.environ.get('LUPA_PATH'): sys.path.insert(0,os.environ['LUPA_PATH'])
from lupa import lua52
M=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/stau_melder_1/res/scripts/'
L=lua52.LuaRuntime(); L.execute('package.path="%s?.lua"'%M)
group=L.eval('require("stau_melder/chains").group')
def run(stuck,ahead):
    return [(g.root,sorted(g.mutual.keys()) if g.mutual else None,g.since,list(g.waiting.values())) for g in group(L.table_from(stuck),L.table_from(ahead)).values()]
# Three trains, two only stand because of the first
assert run({1:10,2:20,3:30},{3:2,2:1})==[(1,None,10,[2,3])]
# The culprit has not been standing for long itself (or is stopped at a station)
assert run({2:20,3:30},{3:2,2:9})==[(9,None,20,[2,3])]
# Two independent jams, the bigger one first
assert run({1:10,2:20,3:30,7:5},{3:2,2:1})==[(1,None,10,[2,3]),(7,None,5,[])]
# Blocking each other, a third one waits behind
assert run({4:10,5:20,6:30},{4:5,5:4,6:5})==[(4,[4,5],10,[5,6])]
# Cycle of three, entered from outside via two vehicles
assert run({1:1,2:1,3:1,8:1,9:1},{1:2,2:3,3:1,8:2,9:8})==[(1,[1,2,3],1,[2,3,8,9])]
# Fork: two queues behind the same train
assert run({1:1,2:1,3:1,4:1},{2:1,3:1,4:3})==[(1,None,1,[2,3,4])]
assert run({},{1:2})==[]
print('chains ok')

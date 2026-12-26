# Checks the learned report limit, without the game.
import os,sys
if os.environ.get('LUPA_PATH'): sys.path.insert(0,os.environ['LUPA_PATH'])
from lupa import lua52
M=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/stau_melder_1/res/scripts/'
L=lua52.LuaRuntime(); L.execute('package.path="%s?.lua"'%M); P=L.eval('require("stau_melder/patience")')
def limit(waits,line=7):
    t=L.table()
    for w in waits: P.learn(t,line,w*1000)
    return P.limit(t,line)/1000
assert limit([])==90 and limit([40]*4)==90      # still too few samples
assert limit([40]*5)==100                       # two and a half times
assert limit([12]*50)==60 and limit([600]*50)==300  # lower and upper limit
assert limit([3]*50)==90                        # briefly slowing down does not count
assert limit([40]*30+[3600])<115                # a single jam changes little
assert limit([40]*50,-1)==90                    # without a line
print('report limit ok')

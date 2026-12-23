# Prueft das Zusammenfassen zu Ketten, ganz ohne Spiel.
import os,sys
if os.environ.get('LUPA_PATH'): sys.path.insert(0,os.environ['LUPA_PATH'])
from lupa import lua52
M=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/stau_melder_1/res/scripts/'
L=lua52.LuaRuntime(); L.execute('package.path="%s?.lua"'%M)
group=L.eval('require("stau_melder/chains").group')
def run(stuck,ahead):
    return [(g.root,sorted(g.mutual.keys()) if g.mutual else None,g.since,list(g.waiting.values())) for g in group(L.table_from(stuck),L.table_from(ahead)).values()]
# Drei Zuege, zwei stehen nur wegen des ersten
assert run({1:10,2:20,3:30},{3:2,2:1})==[(1,None,10,[2,3])]
# Verursacher steht selbst noch nicht lange (oder haelt an einer Station)
assert run({2:20,3:30},{3:2,2:9})==[(9,None,20,[2,3])]
# Zwei unabhaengige Staus, der groessere zuerst
assert run({1:10,2:20,3:30,7:5},{3:2,2:1})==[(1,None,10,[2,3]),(7,None,5,[])]
# Gegenseitig blockiert, ein dritter wartet dahinter
assert run({4:10,5:20,6:30},{4:5,5:4,6:5})==[(4,[4,5],10,[5,6])]
# Kreis aus drei, Einstieg von aussen ueber zwei Fahrzeuge
assert run({1:1,2:1,3:1,8:1,9:1},{1:2,2:3,3:1,8:2,9:8})==[(1,[1,2,3],1,[2,3,8,9])]
# Verzweigung: zwei Schlangen hinter demselben Zug
assert run({1:1,2:1,3:1,4:1},{2:1,3:1,4:3})==[(1,None,1,[2,3,4])]
assert run({},{1:2})==[]
print('Ketten ok')

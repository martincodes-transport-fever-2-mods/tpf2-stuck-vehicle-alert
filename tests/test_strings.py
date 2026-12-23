# Prueft alle Sprachen: gleiche Texte, gleiche Platzhalter, jeder im Mod benutzte Text vorhanden.
import glob,os,re,sys
if os.environ.get('LUPA_PATH'): sys.path.insert(0,os.environ['LUPA_PATH'])
from lupa import lua52
M=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/stau_melder_1/'
L=lua52.LuaRuntime(); L.execute(open(M+'strings.lua',encoding='utf8').read())
langs={l:dict(t.items()) for l,t in L.globals().data().items()}
assert set(langs)==set('de en es fr it ja ko nl pl pt_BR ru zh_CN zh_TW'.split())
en=langs['en']; ph=lambda t:re.findall(r'%(?:\.\d)?[a-z%]',t); fmt=L.eval('string.format')
for l,t in langs.items():
    assert set(t)==set(en),(l,set(t)^set(en))
    for k,v in t.items():
        assert v.strip(),(l,k)
        if re.search(r'%(?:\.\d)?[ds]',en[k]):
            assert ph(v)==ph(en[k]),(l,k,v)
            fmt(v,*['x' if p[-1]=='s' else 1 for p in ph(v) if p!='%%'])
code=''.join(open(f,encoding='utf8').read() for f in glob.glob(M+'**/*.lua',recursive=True)+glob.glob(M+'**/*.con',recursive=True) if not f.endswith('strings.lua'))
used=set(re.findall(r'"(sm_[a-z_]+)"',code)); prefixes={u for u in used if u.endswith('_')}
assert not {u for u in used-prefixes if u not in en},{u for u in used-prefixes if u not in en}
assert not {k for k in en if k not in used and not any(k.startswith(p) for p in prefixes)},'unbenutzt'
print(len(langs),'Sprachen ok')

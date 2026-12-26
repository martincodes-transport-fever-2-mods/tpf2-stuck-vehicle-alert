# With the Notifier active the jams are sent there instead of showing an own button.
import os,sys
if os.environ.get('LUPA_PATH'): sys.path.insert(0,os.environ['LUPA_PATH'])
from lupa import lua52
M=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/stau_melder_1/'
L=lua52.LuaRuntime(); L.execute('MOD="%s"; package.path=MOD.."res/scripts/?.lua"'%M)
print(L.execute(r'''
local sent={}
api={cmd={sendCommand=function(c) sent[#sent+1]=c end,make={sendScriptEvent=function(file,id,name,param) return {id=id,name=name,param=param} end}}}
_=function(k) return k end
package.loaded["stau_melder/window"]={groupText=function(g,now) return g.root.." "..math.floor((now-g.since)/60000) end}
local notify=require "stau_melder/notify"
local run={now=1000000,groups={{root=7,key="5",since=900000,cause="signal",waiting={}}}}
notify.send(run,{minutes=false})
local c=sent[1]; assert(c.id=="notifier" and c.name=="sync" and c.param.source=="martincodes_stau_melder" and c.param.complete==false)
local m=c.param.messages[1]; assert(m.key=="5" and m.entity==7 and m.level=="important" and m.text=="7 1")
notify.send(run,{minutes=false}); assert(#sent==1,"unchanged: nothing sent")
-- jam gone, but shortly after loading not all jams are found again: nothing withdrawn yet
run.groups={}; run.now=1100000; notify.send(run,{minutes=false}); assert(sent[2].name=="remove" and sent[2].param.key=="5" and sent[3].param.complete==false)
run.now=1610000; notify.send(run,{minutes=false}); assert(sent[4].param.complete==true and #sent[4].param.messages==0)
-- a fixed waiting time of 10 minutes needs a longer run-in
run={now=0,groups={}}; notify.send(run,{minutes=10}); run.now=590000; notify.send(run,{minutes=10}); assert(#sent==5)
-- the game script: own button without the Notifier, sending with it
local shown,notified=0,0
package.loaded["stau_melder/window"]={settle=function() end,show=function() shown=shown+1 end}
package.loaded["stau_melder/notify"]={send=function() notified=notified+1 end}
package.loaded["stau_melder/scan"]={step=function() return true end}
game={config={stauMelder={}}}
dofile(MOD.."res/config/game_script/stau_melder.lua"); local script=data()
script.guiUpdate(); assert(shown==1 and notified==0)
game.config.notifier={}; script.guiUpdate(); assert(shown==1 and notified==1)
return "notifier ok"
'''))

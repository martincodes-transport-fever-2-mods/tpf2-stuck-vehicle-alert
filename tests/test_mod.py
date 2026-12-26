# Runs the real game script against a fake game API.
# Unknown fields and queries abort the test, as in the game.
import os,sys
if os.environ.get('LUPA_PATH'): sys.path.insert(0,os.environ['LUPA_PATH'])
from lupa import lua52
M=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/stau_melder_1/'
L=lua52.LuaRuntime(); L.execute('MOD="%s"; package.path=MOD.."res/scripts/?.lua"'%M)
print(L.execute(r'''
local function strict(name,t) return setmetatable(t,{__index=function(_,k) error(name.." has no field "..tostring(k),2) end}) end
dofile(MOD.."strings.lua"); local en=data().en
_=function(k) return en[k] or error("missing text: "..k) end
-- Settings from mod.lua
dofile(MOD.."mod.lua"); local mod=data()
game={config={},gui={boxLayout_addItem=function(l,id) FALLBACK=l..">"..id end}}; getCurrentModId=function() return "m" end
mod.runFn({}, {m={}}); assert(game.config.stauMelder.minutes==false and not game.config.stauMelder.railOnly)
mod.runFn({}, {m={waitTime=5,vehicles=1}}); assert(game.config.stauMelder.minutes==10 and game.config.stauMelder.railOnly)
mod.runFn({}, {m={waitTime=3}}); assert(game.config.stauMelder.minutes==3)

local logs={}; print=function(s) logs[#logs+1]=s end
local clock,time=0,1000000; os.clock=function() return clock end
local C={}; for i,n in ipairs{"GAME_TIME","TRANSPORT_VEHICLE","MOVE_PATH","MOVE_PATH_AIRCRAFT","NAME"} do C[n]=n end
local State={IN_DEPOT=0,EN_ROUTE=1,AT_TERMINAL=2,GOING_TO_DEPOT=3}; local Carrier={ROAD=0,RAIL=1,TRAM=2,AIR=3,WATER=4}
local E,reads,maxReads,blocked,blockedCalls={},0,0,{},0
E[0]={GAME_TIME=setmetatable({},{__index=function(_,k) assert(k=="gameTime"); return time end})}
E[900]={NAME={name="Line 1"}}
PLACE={}; game.interface={getEntity=function(id) return {position=PLACE[id]} end}
local function add(id,o) o=o or {}
 PLACE[id]={0,0,0}
 E[id]={NAME={name="F"..id},TRANSPORT_VEHICLE=strict("tv",{state=o.state or 1,carrier=o.carrier or 1,userStopped=o.userStopped or false,noPath=o.noPath or false,line=o.line or -1})}
 if o.carrier==3 or o.carrier==4 then E[id].MOVE_PATH_AIRCRAFT=strict("mpa",{speed=o.speed or 0})
 else local edges={}; for i,e in ipairs(o.edges or {id}) do edges[i]={edgeId={entity=e,index=0},dir=true} end
  E[id].MOVE_PATH=strict("mp",{path={edges=edges},blocked=0,dyn=strict("dyn",{speed=o.speed or 0,timeStanding=0,approachingStation=o.approaching or false,pathPos={edgeIndex=0,pos01=o.pos or .5}})}) end end
local reg={}; frameCalls,maxCalls=0,0
local function widget(t) t=t or {}; t.visible=true; t.items={}
 function t:setId(i) assert(reg[i]==nil or i==nil,"duplicate id "..i); reg[i]=self; self.id=i end
 function t:setText(s) assert(type(s)=="string"); self.text=s end; function t:setVisible(v,e) assert(type(e)=="boolean"); self.visible=v end
 function t:isVisible() return self.visible end; function t:setTooltip(s) assert(type(s)=="string") end
 function t:onClick(f) self.click=f end; function t:setName() end; function t:setLayout(l) self.layout=l end
 function t:addItem(x) table.insert(self.items,x) end
 function t:getId() return self.id or "" end; function t:getContentRect() return {x=0,y=0,w=90,h=28} end
 function t:addHideOnCloseHandler() end; function t:setPosition() end; return strict("Bauteil",t) end
local bar=widget(); local aligned
function bar:getNumItems() return #self.items end; function bar:getItem(i) return self.items[i+1] end
function bar:setAlignment(i,x,y) aligned={i,x*(1920-90),y*(1080-28)} end
reg["menu.warningsButton"]={getContentRect=function() return {x=942,y=10,w=36,h=36} end,
 getParent=function() return {getLayout=function() return bar end,getContentRect=function() return {x=0,y=0,w=1920,h=1080} end} end}
local new=function(first) return {new=function(a) return widget{first=a} end} end
api=strict("api",{type=strict("type",{ComponentType=strict("ComponentType",C),enum=strict("enum",{TransportVehicleState=strict("State",State),Carrier=strict("Carrier",Carrier)})}),
 engine=strict("engine",{util={getWorld=function() return 0 end},entityExists=function(id) return E[id]~=nil end,
  getComponent=function(id,t) assert(type(t)=="string","wrong query"); assert(E[id],"object missing"); reads=reads+1
   if t=="MOVE_PATH" then assert(E[id].TRANSPORT_VEHICLE.carrier<3,"MOVE_PATH on ship or aircraft") end; return E[id][t] end,
  system=strict("system",{transportVehicleSystem=strict("tvs",{getVehiclesWithState=function(s) local r={}; for id,e in pairs(E) do if e.TRANSPORT_VEHICLE and e.TRANSPORT_VEHICLE.state==s then r[#r+1]=id end end; return r end,
   -- who is on these tracks now; blocked = { [waiting] = in front } puts its track ahead
   getVehicles=function(list,whole) assert(whole==false); blockedCalls=blockedCalls+1; frameCalls=frameCalls+1; maxCalls=math.max(maxCalls,frameCalls); if type(blocked)=="string" then error(blocked) end
    local r={}; for _,t in ipairs(list) do if E[t-100000] then r[#r+1]=t-100000 end end; return r end}),
   })}),
 gui=strict("gui",{util=strict("util",{getById=function(i) return reg[i] end,getGameUI=function() return {getMainRendererComponent=function() return {getCameraController=function() return {focus=function(_,id) FOCUS=id end} end} end,getViewManager=function() return {openWindow=function(_,id,a,b) assert(a==false and b==0,"the game requires three arguments"); OPEN=id end} end} end}),
  comp=strict("comp",{TextView=new(),Button=new(),ImageView=new(),Component=new(),Window=new()}),layout=strict("layout",{BoxLayout=new()})})})
dofile(MOD.."res/config/game_script/stau_melder.lua"); local script=data()
assert(script.save==nil and script.update==nil,"must not touch the savegame")
local function frame(dt) clock=clock+dt; time=time+dt*1000; reads=0; frameCalls=0; script.guiUpdate(); maxReads=math.max(maxReads,reads) end
local function play(seconds)
 if type(blocked)=="table" then for a,b in pairs(blocked) do E[a].MOVE_PATH.path.edges[2]={edgeId={entity=100000+a,index=0}}; E[a].MOVE_PATH.path.edges[3]={edgeId={entity=100000+b,index=0}} end end
 for i=1,seconds*10 do frame(.1) end end
local function button() return reg["stauMelder.button"] end
local function text(i) return reg["stauMelder.text"..i].text end
local function reset() for id in pairs(E) do if id>0 and id~=900 then E[id]=nil end end; blocked={}; play(20); assert(not button() or not button().visible) end

-- Nothing is standing: no button. Station stop, depot, stopped by the player: no report
add(1,{speed=20}); add(2,{state=2}); add(3,{state=0}); add(4,{userStopped=true}); play(400)
assert(button()==nil and blockedCalls==0)
-- Three trains, 13 stands because of 12, 12 because of 11
reset(); add(11,{line=900}); add(12); add(13); blocked={[12]=11,[13]=12}
play(150); assert(button()==nil,"too early"); play(60); assert(button().visible)
assert(reg["stauMelder.count"].text=="Stuck: 1" and #bar.items==1 and FALLBACK==nil)
assert(aligned[1]==0 and math.abs(aligned[2]-986)<1 and math.abs(aligned[3]-14)<1,"right of the exclamation mark")
button().click(); assert(not reg["stauMelder.window"],"do not build inside the click"); frame(.1)
assert(text(1):find("F11 (Line 1): waiting for a clear track\nStanding for 3 min. Waiting behind: 2 (F12, F13)",1,true),text(1))
assert(reg["stauMelder.row1"].visible and not reg["stauMelder.row2"].visible)
-- Pause: nothing is read except the clock, the standing time does not grow
local before=time; for i=1,300 do clock=clock+.1; reads=0; script.guiUpdate(); if i>30 then assert(reads<=1) end end; assert(time==before)
-- The first train moves on, the others too: button disappears, window empties
for id=11,13 do E[id].MOVE_PATH.dyn.speed=10; PLACE[id]={200,0,0} end; play(15); assert(not button().visible)
assert(reg["stauMelder.rest"].text==en.sm_none)
-- Creeping forward in a queue: a few metres do not count, 30 metres do
reset(); add(31); play(100); E[31].MOVE_PATH.dyn.speed=2; play(4); PLACE[31]={8,0,0}; E[31].MOVE_PATH.dyn.speed=0; E[31].MOVE_PATH.dyn.pathPos.pos01=.7
play(110); assert(button().visible,"creeping resets the time")
E[31].MOVE_PATH.dyn.speed=5; PLACE[31]={45,0,0}; play(8); E[31].MOVE_PATH.dyn.speed=0; play(100); assert(not button().visible,"weitergefahren")
-- Causes of the culprit
local function cause(o,expected,setup) reset(); add(21,o); add(22); blocked={[22]=21}; if setup then setup() end; play(215)
 assert(text(1):find("F21: "..en["sm_cause_"..expected],1,true),expected.." / "..text(1)) end
cause({noPath=true},"nopath"); cause({userStopped=true},"stopped"); cause({state=2},"terminal"); cause({speed=9},"moving"); cause({approaching=true},"signal")
cause({},"mutual",function() blocked={[21]=22,[22]=21} end); assert(text(1):find("Also involved: 1 (F22)",1,true))
-- Several trains ahead: the closest counts, not just any
reset(); add(81); add(82,{speed=9}); add(83,{speed=9}); do local e=E[81].MOVE_PATH.path.edges; for i=2,50 do e[i]={edgeId={entity=900000+i,index=0}} end; e[20]={edgeId={entity=100083,index=0}}; e[40]={edgeId={entity=100082,index=0}} end
play(215); assert(text(1):find("F83: "..en.sm_cause_moving,1,true),text(1)); assert(maxCalls<=8,"too many queries in one frame: "..maxCalls)
-- Chain query fails: trains are still reported, each on its own
cause({},"signal",function() blocked="broken" end); assert(reg["stauMelder.count"].text=="Stuck: 2")
-- If it drives a good distance in between, the time starts over
reset(); add(31); play(120); E[31].MOVE_PATH.dyn.pathPos.pos01=.6; PLACE[31]={40,0,0}; play(120); assert(not button().visible); play(80); assert(button().visible)
-- Road: vehicle in front on the same and on the next path edge
reset(); add(41,{carrier=0,edges={70,71},pos=.9}); add(42,{carrier=0,edges={70,71},pos=.4}); add(43,{carrier=0,edges={69,70},pos=.8}); add(44,{carrier=0,edges={50},pos=.1}); play(215)
assert(reg["stauMelder.count"].text=="Stuck: 2" and text(1):find("F41: cause not known\nStanding for 3 min. Waiting behind: 2 (F42, F43)",1,true),text(1))
reset(); add(47,{carrier=0,approaching=true}); play(215); assert(text(1):find("F47: "..en.sm_cause_station,1,true))
-- Vehicles at the same spot do not form a cycle
reset(); add(45,{carrier=0,edges={70}}); add(46,{carrier=0,edges={70}}); play(215); assert(reg["stauMelder.count"].text=="Stuck: 2")
-- Ship and aircraft
reset(); add(51,{carrier=4}); add(52,{carrier=3,speed=50}); play(215); assert(reg["stauMelder.count"].text=="Stuck: 1")
-- Trains only
reset(); game.config.stauMelder.railOnly=true; add(53,{carrier=0}); play(215); assert(not button().visible); game.config.stauMelder.railOnly=false
-- Automatic: unknown line after 90 s, one that usually waits 80 s is no longer reported later
-- Automatic: a single truck at the loading station is normal, report only with a queue
game.config.stauMelder.minutes=false; reset(); add(72,{carrier=0,approaching=true}); play(200); assert(not button().visible,"single truck reported"); play(200); assert(not button().visible,"single truck reported after 6 min")
reset(); add(73,{carrier=0,approaching=true,edges={70,71},pos=.9}); add(74,{carrier=0,edges={70,71},pos=.4}); play(580); assert(not button().visible,"queue at a station reported too early"); play(60); assert(button().visible and text(1):find("F74",1,true),"queue missing")
-- Automatic: a single waiting train is normal traffic, whatever it waits for, and only reported after 10 min
for name,front in pairs{clear={},moving={speed=9},stopping={}} do
 reset(); add(75); if name~="clear" then add(76,front); blocked={[75]=76} end
 for i=1,58 do if name=="stopping" then PLACE[76]={i*100,0,0} end; play(10); assert(not button().visible,"single train reported too early: "..name.." "..i*10) end
 if name=="stopping" then E[76].MOVE_PATH.dyn.speed=9 end; play(40); assert(button().visible,"single train never reported: "..name) end
-- A queue behind a train that moves or waits for a signal is traffic as well
for name,front in pairs{moving={speed=9},signal={}} do
 reset(); add(77,front); add(78); add(79); blocked={[78]=77,[79]=77}; play(570); assert(not button().visible,"queue reported too early: "..name); play(70); assert(button().visible,"queue never reported: "..name) end
-- One jam keeps its name when the front changes, so it is not announced again
local jams=require "stau_melder/chains"; local known={}
local function keys(...) local g={...}; jams.name(g,known); known=g; local o={}; for i,x in ipairs(g) do o[i]=x.key end; return table.concat(o," ") end
assert(keys({root=1,waiting={2,3}})=="1"); assert(keys({root=2,waiting={3,4}})=="1"); assert(keys({root=3,waiting={4}},{root=9,waiting={}})=="1 9")
assert(keys({root=1,waiting={7}},{root=4,waiting={5}})=="1b 1","a new jam never takes a name in use")
assert(keys({root=5,waiting={}},{root=4,waiting={}})=="1 4","split: one part keeps the name")
-- Stopped by the player, trains blocking each other and a train without a path are reported right away
reset(); add(77,{userStopped=true}); add(78); add(79); blocked={[78]=77,[79]=77}; play(120); assert(button().visible,"stopped by the player")
reset(); add(78); add(79); blocked={[78]=79,[79]=78}; play(120); assert(button().visible,"mutual")
reset(); add(78,{noPath=true}); play(120); assert(button().visible,"no path")
reset(); game.config.stauMelder.minutes=false; add(71,{line=900,carrier=0}); play(75); assert(not button().visible); play(560); assert(button().visible)
local function drive() E[71].MOVE_PATH.dyn.speed=9; PLACE[71]={PLACE[71][1]+100,0,0}; play(15) end
drive()
for i=1,6 do E[71].MOVE_PATH.dyn.speed=0; play(80); assert(not button().visible); drive() end
E[71].MOVE_PATH.dyn.speed=0; play(580); assert(not button().visible,"too early"); play(60); assert(button().visible)
game.config.stauMelder.minutes=3
-- More than ten jams, long queues; selling while the window is open
reset(); for i=101,112 do add(i) end; for i=113,118 do add(i); blocked[i]=101 end; play(215)
assert(text(1):find("Waiting behind: 6 (F113, F114, F115) and 3 more",1,true),text(1)); assert(reg["stauMelder.rest"].text=="and 2 more")
E[101]=nil; play(15); assert(reg["stauMelder.count"].text~="")
-- 3000 vehicles: only a few queries per frame, a round takes at most 20 s at 60 frames
reset(); for i=1001,4000 do add(i,{speed=5}) end; maxReads=0; play(100); assert(maxReads<=1+2*4,maxReads)
-- Click jumps to the culprit
reset(); add(61); play(215); local jump=reg["stauMelder.row1"].layout.items[1].click; jump(); assert(FOCUS==61 and OPEN==61)
E[61]=nil; FOCUS=nil; jump(); assert(FOCUS==nil)
for _,m in ipairs(logs) do assert(not m:find("Error") and not m:find("Click:"),m) end
-- After repeated errors it stops
api.engine.util.getWorld=function() error("gone") end; for i=1,100 do frame(5) end
local n=0; for _,m in ipairs(logs) do if m:find("Error:") then n=n+1 end end; assert(n==5,n)
return "Mod ok, at most "..maxReads.." queries per frame"
'''))

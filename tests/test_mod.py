# Laesst das echte Spielskript gegen eine nachgebaute Spiel-API laufen.
# Unbekannte Felder und Abfragen brechen den Test ab, wie im Spiel.
import os,sys
if os.environ.get('LUPA_PATH'): sys.path.insert(0,os.environ['LUPA_PATH'])
from lupa import lua52
M=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/stau_melder_1/'
L=lua52.LuaRuntime(); L.execute('MOD="%s"; package.path=MOD.."res/scripts/?.lua"'%M)
print(L.execute(r'''
local function strict(name,t) return setmetatable(t,{__index=function(_,k) error(name.." hat kein Feld "..tostring(k),2) end}) end
dofile(MOD.."strings.lua"); local de=data().de
_=function(k) return de[k] or error("Text fehlt: "..k) end
-- Einstellungen aus mod.lua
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
E[900]={NAME={name="Linie 1"}}
PLACE={}; game.interface={getEntity=function(id) return {position=PLACE[id]} end}
local function add(id,o) o=o or {}
 PLACE[id]={0,0,0}
 E[id]={NAME={name="F"..id},TRANSPORT_VEHICLE=strict("tv",{state=o.state or 1,carrier=o.carrier or 1,userStopped=o.userStopped or false,noPath=o.noPath or false,line=o.line or -1})}
 if o.carrier==3 or o.carrier==4 then E[id].MOVE_PATH_AIRCRAFT=strict("mpa",{speed=o.speed or 0})
 else local edges={}; for i,e in ipairs(o.edges or {id}) do edges[i]={edgeId={entity=e,index=0},dir=true} end
  E[id].MOVE_PATH=strict("mp",{path={edges=edges},blocked=0,dyn=strict("dyn",{speed=o.speed or 0,timeStanding=0,approachingStation=o.approaching or false,pathPos={edgeIndex=0,pos01=o.pos or .5}})}) end end
local reg={}; frameCalls,maxCalls=0,0
local function widget(t) t=t or {}; t.visible=true; t.items={}
 function t:setId(i) assert(reg[i]==nil or i==nil,"doppelte Nummer "..i); reg[i]=self; self.id=i end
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
  getComponent=function(id,t) assert(type(t)=="string","falsche Abfrage"); assert(E[id],"Objekt fehlt"); reads=reads+1
   if t=="MOVE_PATH" then assert(E[id].TRANSPORT_VEHICLE.carrier<3,"MOVE_PATH bei Schiff oder Flugzeug") end; return E[id][t] end,
  system=strict("system",{transportVehicleSystem=strict("tvs",{getVehiclesWithState=function(s) local r={}; for id,e in pairs(E) do if e.TRANSPORT_VEHICLE and e.TRANSPORT_VEHICLE.state==s then r[#r+1]=id end end; return r end,
   -- wer steht jetzt auf diesen Gleisen; blocked = { [Wartender] = Vordermann } legt dessen Gleis davor
   getVehicles=function(list,whole) assert(whole==false); blockedCalls=blockedCalls+1; frameCalls=frameCalls+1; maxCalls=math.max(maxCalls,frameCalls); if type(blocked)=="string" then error(blocked) end
    local r={}; for _,t in ipairs(list) do if E[t-100000] then r[#r+1]=t-100000 end end; return r end}),
   })}),
 gui=strict("gui",{util=strict("util",{getById=function(i) return reg[i] end,getGameUI=function() return {getMainRendererComponent=function() return {getCameraController=function() return {focus=function(_,id) FOCUS=id end} end} end,getViewManager=function() return {openWindow=function(_,id,a,b) assert(a==false and b==0,"das Spiel verlangt drei Angaben"); OPEN=id end} end} end}),
  comp=strict("comp",{TextView=new(),Button=new(),ImageView=new(),Component=new(),Window=new()}),layout=strict("layout",{BoxLayout=new()})})})
dofile(MOD.."res/config/game_script/stau_melder.lua"); local script=data()
assert(script.save==nil and script.update==nil,"darf den Spielstand nicht anfassen")
local function frame(dt) clock=clock+dt; time=time+dt*1000; reads=0; frameCalls=0; script.guiUpdate(); maxReads=math.max(maxReads,reads) end
local function play(seconds)
 if type(blocked)=="table" then for a,b in pairs(blocked) do E[a].MOVE_PATH.path.edges[2]={edgeId={entity=100000+a,index=0}}; E[a].MOVE_PATH.path.edges[3]={edgeId={entity=100000+b,index=0}} end end
 for i=1,seconds*10 do frame(.1) end end
local function button() return reg["stauMelder.button"] end
local function text(i) return reg["stauMelder.text"..i].text end
local function reset() for id in pairs(E) do if id>0 and id~=900 then E[id]=nil end end; blocked={}; play(20); assert(not button() or not button().visible) end

-- Nichts steht: kein Knopf. Halt an der Station, Depot, selbst angehalten: keine Meldung
add(1,{speed=20}); add(2,{state=2}); add(3,{state=0}); add(4,{userStopped=true}); play(400)
assert(button()==nil and blockedCalls==0)
-- Drei Zuege, 13 steht wegen 12, 12 wegen 11
reset(); add(11,{line=900}); add(12); add(13); blocked={[12]=11,[13]=12}
play(150); assert(button()==nil,"zu frueh"); play(60); assert(button().visible)
assert(reg["stauMelder.count"].text=="Stau: 1" and #bar.items==1 and FALLBACK==nil)
assert(aligned[1]==0 and math.abs(aligned[2]-986)<1 and math.abs(aligned[3]-14)<1,"rechts neben dem Ausrufezeichen")
button().click(); assert(not reg["stauMelder.window"],"nicht im Klick bauen"); frame(.1)
assert(text(1):find("F11 (Linie 1): wartet auf freie Strecke\nSteht seit 3 min. Dahinter warten 2: F12, F13",1,true),text(1))
assert(reg["stauMelder.row1"].visible and not reg["stauMelder.row2"].visible)
-- Pause: nichts wird gelesen ausser der Uhr, die Standzeit waechst nicht
local before=time; for i=1,300 do clock=clock+.1; reads=0; script.guiUpdate(); if i>30 then assert(reads<=1) end end; assert(time==before)
-- Der erste Zug faehrt weiter, die anderen auch: Knopf verschwindet, Fenster leert sich
for id=11,13 do E[id].MOVE_PATH.dyn.speed=10; PLACE[id]={200,0,0} end; play(15); assert(not button().visible)
assert(reg["stauMelder.rest"].text==de.sm_none)
-- Vorruecken in der Schlange: ein paar Meter zaehlen nicht, 30 Meter schon
reset(); add(31); play(100); E[31].MOVE_PATH.dyn.speed=2; play(4); PLACE[31]={8,0,0}; E[31].MOVE_PATH.dyn.speed=0; E[31].MOVE_PATH.dyn.pathPos.pos01=.7
play(110); assert(button().visible,"Vorruecken setzt die Zeit zurueck")
E[31].MOVE_PATH.dyn.speed=5; PLACE[31]={45,0,0}; play(8); E[31].MOVE_PATH.dyn.speed=0; play(100); assert(not button().visible,"weitergefahren")
-- Ursachen beim Verursacher
local function cause(o,expected,setup) reset(); add(21,o); add(22); blocked={[22]=21}; if setup then setup() end; play(215)
 assert(text(1):find("F21: "..de["sm_cause_"..expected],1,true),expected.." / "..text(1)) end
cause({noPath=true},"nopath"); cause({userStopped=true},"stopped"); cause({state=2},"terminal"); cause({speed=9},"moving"); cause({approaching=true},"signal")
cause({},"mutual",function() blocked={[21]=22,[22]=21} end); assert(text(1):find("Beteiligt außerdem 1: F22",1,true))
-- Mehrere Zuege voraus: der naechste zaehlt, nicht irgendeiner
reset(); add(81); add(82,{speed=9}); add(83,{speed=9}); do local e=E[81].MOVE_PATH.path.edges; for i=2,50 do e[i]={edgeId={entity=900000+i,index=0}} end; e[20]={edgeId={entity=100083,index=0}}; e[40]={edgeId={entity=100082,index=0}} end
play(215); assert(text(1):find("F83: "..de.sm_cause_moving,1,true),text(1)); assert(maxCalls<=8,"zu viele Abfragen in einem Bild: "..maxCalls)
-- Kettenabfrage scheitert: Zuege werden trotzdem gemeldet, jeder fuer sich
cause({},"signal",function() blocked="kaputt" end); assert(reg["stauMelder.count"].text=="Stau: 2")
-- Faehrt es zwischendurch ein ganzes Stueck, beginnt die Zeit neu
reset(); add(31); play(120); E[31].MOVE_PATH.dyn.pathPos.pos01=.6; PLACE[31]={40,0,0}; play(120); assert(not button().visible); play(80); assert(button().visible)
-- Strasse: Vordermann auf demselben und auf dem naechsten Wegstueck
reset(); add(41,{carrier=0,edges={70,71},pos=.9}); add(42,{carrier=0,edges={70,71},pos=.4}); add(43,{carrier=0,edges={69,70},pos=.8}); add(44,{carrier=0,edges={50},pos=.1}); play(215)
assert(reg["stauMelder.count"].text=="Stau: 2" and text(1):find("F41: Grund nicht erkennbar\nSteht seit 3 min. Dahinter warten 2: F42, F43",1,true),text(1))
reset(); add(47,{carrier=0,approaching=true}); play(215); assert(text(1):find("F47: "..de.sm_cause_station,1,true))
-- Fahrzeuge der gleichen Stelle werden kein Kreis
reset(); add(45,{carrier=0,edges={70}}); add(46,{carrier=0,edges={70}}); play(215); assert(reg["stauMelder.count"].text=="Stau: 2")
-- Schiff und Flugzeug
reset(); add(51,{carrier=4}); add(52,{carrier=3,speed=50}); play(215); assert(reg["stauMelder.count"].text=="Stau: 1")
-- Nur Zuege
reset(); game.config.stauMelder.railOnly=true; add(53,{carrier=0}); play(215); assert(not button().visible); game.config.stauMelder.railOnly=false
-- Automatik: unbekannte Linie nach 90 s, wer uebliche 80 s wartet, wird spaeter nicht mehr gemeldet
-- Automatik: ein einzelner Lkw vor der Ladestation ist normal, erst mit Schlange melden
game.config.stauMelder.minutes=false; reset(); add(72,{carrier=0,approaching=true}); play(200); assert(not button().visible,"einzelner Lkw gemeldet"); play(200); assert(not button().visible,"einzelner Lkw nach 6 min gemeldet")
reset(); add(73,{carrier=0,approaching=true,edges={70,71},pos=.9}); add(74,{carrier=0,edges={70,71},pos=.4}); play(200); assert(button().visible and text(1):find("F74",1,true),"Schlange fehlt")
reset(); game.config.stauMelder.minutes=false; add(71,{line=900}); play(75); assert(not button().visible); play(40); assert(button().visible)
local function drive() E[71].MOVE_PATH.dyn.speed=9; PLACE[71]={PLACE[71][1]+100,0,0}; play(15) end
drive()
for i=1,6 do E[71].MOVE_PATH.dyn.speed=0; play(80); assert(not button().visible); drive() end
E[71].MOVE_PATH.dyn.speed=0; play(160); assert(not button().visible,"zu frueh trotz ueblicher Wartezeit"); play(80); assert(button().visible)
game.config.stauMelder.minutes=3
-- Mehr als zehn Staus, lange Schlangen; Verkauf waehrend das Fenster offen ist
reset(); for i=101,112 do add(i) end; for i=113,118 do add(i); blocked[i]=101 end; play(215)
assert(text(1):find("warten 6: F113, F114, F115 und 3 weitere",1,true),text(1)); assert(reg["stauMelder.rest"].text=="und 2 weitere")
E[101]=nil; play(15); assert(reg["stauMelder.count"].text~="")
-- 3000 Fahrzeuge: pro Bild nur wenige Abfragen, Runde dauert hoechstens 20 s bei 60 Bildern
reset(); for i=1001,4000 do add(i,{speed=5}) end; maxReads=0; play(100); assert(maxReads<=1+2*4,maxReads)
-- Klick springt zum Verursacher
reset(); add(61); play(215); local jump=reg["stauMelder.row1"].layout.items[1].click; jump(); assert(FOCUS==61 and OPEN==61)
E[61]=nil; FOCUS=nil; jump(); assert(FOCUS==nil)
for _,m in ipairs(logs) do assert(not m:find("Fehler") and not m:find("Klick:"),m) end
-- Nach wiederholten Fehlern ist Schluss
api.engine.util.getWorld=function() error("weg") end; for i=1,100 do frame(5) end
local n=0; for _,m in ipairs(logs) do if m:find("Fehler:") then n=n+1 end end; assert(n==5,n)
return "Mod ok, hoechstens "..maxReads.." Abfragen pro Bild"
'''))

# Erzeugt strings.lua. Ein Text je Zeile, Reihenfolge wie in KEYS.
import os
KEYS="""name desc param_wait param_wait_tip wait_auto param_vehicles param_vehicles_tip vehicles_all vehicles_rail
button tooltip title jump none since waiting involved more
cause_nopath cause_mutual cause_stopped cause_terminal cause_station cause_signal cause_moving cause_unknown""".split()
T={
'de':"""Stau-Melder
Meldet Fahrzeuge, die unterwegs zu lange stehen, mit Ursache und wer dahinter wartet. Funktioniert in laufenden Spielständen und verändert sie nicht.
Melden nach
So lange muss ein Fahrzeug außerhalb einer Station stehen, bis es gemeldet wird. Gerechnet in Spielzeit bei normaler Geschwindigkeit. Automatisch: Der Mod misst je Linie, wie lange Fahrzeuge üblicherweise warten, und meldet erst deutlich längeres Stehen (1 bis 5 min).
Automatisch
Fahrzeuge
Welche Fahrzeuge überwacht werden.
Alle
Nur Züge
Stau: %d
Fahrzeuge stehen unterwegs. Klicken für die Liste.
Stau-Melder
Zum Fahrzeug springen
Zurzeit steht kein Fahrzeug zu lange.
Steht seit %d min
Dahinter warten %d: %s
Beteiligt außerdem %d: %s
und %d weitere
findet keinen Weg
Fahrzeuge blockieren sich gegenseitig
von dir angehalten
hält an einer Station und blockiert andere
wartet auf einen freien Platz an der Station
wartet auf freie Strecke
fährt, belegt aber den Weg für andere
Grund nicht erkennbar""",
'en':"""Stuck Vehicle Alert
Reports vehicles that stand still en route for too long, with the cause and who is waiting behind. Works in running savegames and does not change them.
Report after
How long a vehicle has to stand still outside a station before it is reported. Measured in game time at normal speed. Automatic: measures how long vehicles of each line usually wait and only reports much longer stops (1 to 5 min).
Automatic
Vehicles
Which vehicles are monitored.
All
Trains only
Stuck: %d
Vehicles are standing still en route. Click for the list.
Stuck Vehicle Alert
Jump to vehicle
No vehicle is standing still for too long.
Standing for %d min
Waiting behind: %d (%s)
Also involved: %d (%s)
and %d more
cannot find a path
vehicles are blocking each other
stopped by you
stopping at a station and blocking others
waiting for a free place at the station
waiting for a clear track
moving, but occupying the way for others
cause not known""",
'es':"""Aviso de atascos
Avisa de los vehículos que pasan demasiado tiempo parados en ruta, con la causa y quién espera detrás. Funciona en partidas en curso y no las modifica.
Avisar después de
Tiempo que un vehículo debe estar parado fuera de una estación antes de avisar. Se mide en tiempo de juego a velocidad normal. Automático: mide cuánto suelen esperar los vehículos de cada línea y solo avisa de paradas mucho más largas (de 1 a 5 min).
Automático
Vehículos
Qué vehículos se vigilan.
Todos
Solo trenes
Atascos: %d
Hay vehículos parados en ruta. Haz clic para ver la lista.
Aviso de atascos
Ir al vehículo
Ningún vehículo lleva demasiado tiempo parado.
Parado desde hace %d min
Esperan detrás: %d (%s)
También implicados: %d (%s)
y %d más
no encuentra ruta
los vehículos se bloquean entre sí
detenido por ti
parado en una estación y bloquea a otros
espera un sitio libre en la estación
espera vía libre
en marcha, pero ocupa el camino de otros
causa desconocida""",
'fr':"""Alerte embouteillage
Signale les véhicules arrêtés trop longtemps en route, avec la cause et ceux qui attendent derrière. Fonctionne dans les parties en cours sans les modifier.
Signaler après
Durée d'arrêt hors station avant le signalement. Mesurée en temps de jeu à vitesse normale. Automatique : mesure l'attente habituelle sur chaque ligne et ne signale que les arrêts nettement plus longs (1 à 5 min).
Automatique
Véhicules
Quels véhicules sont surveillés.
Tous
Trains seulement
Bloqués : %d
Des véhicules sont arrêtés en route. Cliquez pour voir la liste.
Alerte embouteillage
Aller au véhicule
Aucun véhicule n'est arrêté depuis trop longtemps.
Arrêté depuis %d min
Attendent derrière : %d (%s)
Également concernés : %d (%s)
et %d de plus
ne trouve pas d'itinéraire
des véhicules se bloquent mutuellement
arrêté par vous
à l'arrêt dans une station et bloque les autres
attend une place libre à la station
attend que la voie soit libre
roule, mais occupe la voie des autres
cause inconnue""",
'it':"""Avviso ingorghi
Segnala i veicoli fermi troppo a lungo lungo il percorso, con la causa e chi aspetta dietro. Funziona nelle partite in corso e non le modifica.
Segnala dopo
Per quanto tempo un veicolo deve restare fermo fuori da una stazione prima di essere segnalato. Misurato in tempo di gioco a velocità normale. Automatico: misura quanto aspettano di solito i veicoli di ogni linea e segnala solo soste molto più lunghe (da 1 a 5 min).
Automatico
Veicoli
Quali veicoli vengono controllati.
Tutti
Solo treni
Bloccati: %d
Ci sono veicoli fermi lungo il percorso. Clicca per l'elenco.
Avviso ingorghi
Vai al veicolo
Nessun veicolo è fermo da troppo tempo.
Fermo da %d min
In attesa dietro: %d (%s)
Coinvolti anche: %d (%s)
e altri %d
non trova un percorso
i veicoli si bloccano a vicenda
fermato da te
fermo in stazione e blocca altri
attende un posto libero in stazione
attende la via libera
in movimento, ma occupa il percorso di altri
causa sconosciuta""",
'nl':"""Filemelder
Meldt voertuigen die onderweg te lang stilstaan, met de oorzaak en wie erachter wacht. Werkt in lopende spellen en verandert ze niet.
Melden na
Hoe lang een voertuig buiten een station moet stilstaan voordat het wordt gemeld. Gemeten in speltijd op normale snelheid. Automatisch: meet per lijn hoe lang voertuigen gewoonlijk wachten en meldt alleen veel langere stops (1 tot 5 min).
Automatisch
Voertuigen
Welke voertuigen worden bewaakt.
Alle
Alleen treinen
Vast: %d
Er staan voertuigen stil onderweg. Klik voor de lijst.
Filemelder
Naar voertuig springen
Er staat geen voertuig te lang stil.
Staat al %d min stil
Erachter wachten: %d (%s)
Ook betrokken: %d (%s)
en nog %d
vindt geen route
voertuigen blokkeren elkaar
door jou gestopt
staat op een station en blokkeert anderen
wacht op een vrije plaats op het station
wacht op vrij spoor
rijdt, maar bezet de weg voor anderen
oorzaak onbekend""",
'pl':"""Alarm zatorów
Zgłasza pojazdy stojące zbyt długo na trasie, wraz z przyczyną i listą czekających za nimi. Działa w trwających grach i ich nie zmienia.
Zgłaszaj po
Jak długo pojazd musi stać poza stacją, zanim zostanie zgłoszony. Liczone w czasie gry przy normalnej prędkości. Automatycznie: mierzy, jak długo zwykle czekają pojazdy każdej linii, i zgłasza tylko znacznie dłuższe postoje (od 1 do 5 min).
Automatycznie
Pojazdy
Które pojazdy są obserwowane.
Wszystkie
Tylko pociągi
Zatory: %d
Pojazdy stoją na trasie. Kliknij, aby zobaczyć listę.
Alarm zatorów
Przejdź do pojazdu
Żaden pojazd nie stoi zbyt długo.
Stoi od %d min
Czekają za nim: %d (%s)
Biorą też udział: %d (%s)
i jeszcze %d
nie znajduje trasy
pojazdy blokują się nawzajem
zatrzymany przez ciebie
stoi na stacji i blokuje innych
czeka na wolne miejsce na stacji
czeka na wolny tor
jedzie, ale zajmuje drogę innym
przyczyna nieznana""",
'pt_BR':"""Alerta de congestionamento
Avisa sobre veículos parados por tempo demais no trajeto, com a causa e quem espera atrás. Funciona em jogos em andamento e não os altera.
Avisar após
Quanto tempo um veículo precisa ficar parado fora de uma estação até ser informado. Medido em tempo de jogo na velocidade normal. Automático: mede quanto os veículos de cada linha costumam esperar e só avisa sobre paradas bem mais longas (1 a 5 min).
Automático
Veículos
Quais veículos são monitorados.
Todos
Somente trens
Parados: %d
Há veículos parados no trajeto. Clique para ver a lista.
Alerta de congestionamento
Ir para o veículo
Nenhum veículo está parado por tempo demais.
Parado há %d min
Esperando atrás: %d (%s)
Também envolvidos: %d (%s)
e mais %d
não encontra um caminho
os veículos se bloqueiam mutuamente
parado por você
parado em uma estação e bloqueia outros
espera um lugar livre na estação
espera a via ficar livre
em movimento, mas ocupa o caminho de outros
causa desconhecida""",
'ru':"""Оповещение о заторах
Сообщает о транспорте, который слишком долго стоит в пути, с указанием причины и тех, кто ждёт позади. Работает в текущих играх и не изменяет их.
Сообщать через
Сколько транспорт должен простоять вне станции, прежде чем о нём сообщат. Считается по игровому времени при обычной скорости. Автоматически: мод измеряет обычное время ожидания на каждой линии и сообщает только о намного более долгих остановках (от 1 до 5 мин).
Автоматически
Транспорт
За каким транспортом следить.
Весь
Только поезда
Заторы: %d
Транспорт стоит в пути. Нажмите, чтобы открыть список.
Оповещение о заторах
Перейти к транспорту
Сейчас никто не стоит слишком долго.
Стоит %d мин
Ждут позади: %d (%s)
Также участвуют: %d (%s)
и ещё %d
не находит путь
транспорт блокирует друг друга
остановлен вами
стоит на станции и мешает другим
ждёт свободного места на станции
ждёт свободного пути
движется, но занимает путь других
причина неизвестна""",
'ja':"""渋滞アラート
走行中に長時間止まっている車両を、原因と後ろで待つ車両とともに知らせます。進行中のゲームで使え、セーブデータは変更しません。
通知までの時間
駅の外で車両がどれだけ止まると通知するか。通常速度のゲーム時間で計測します。自動: 路線ごとに普段の待ち時間を測り、それより大幅に長い停止だけを知らせます (1～5 分)。
自動
車両
監視する車両の種類。
すべて
列車のみ
渋滞: %d
走行中に止まっている車両があります。クリックで一覧を表示します。
渋滞アラート
車両へ移動
長時間止まっている車両はありません。
停止時間: %d 分
後ろで待機: %d (%s)
ほかの関係車両: %d (%s)
ほか %d
経路が見つかりません
車両が互いに妨げ合っています
プレイヤーが停止中
駅に停車中で、ほかの車両を妨げています
駅の空きを待っています
線路が空くのを待っています
走行中ですが、ほかの車両の進路をふさいでいます
原因不明""",
'ko':"""정체 알림
운행 중 너무 오래 멈춰 있는 차량을 원인과 뒤에서 기다리는 차량과 함께 알려 줍니다. 진행 중인 게임에서 작동하며 저장 데이터를 바꾸지 않습니다.
알림 기준 시간
차량이 역 밖에서 얼마나 멈춰 있어야 알리는지 정합니다. 보통 속도의 게임 시간으로 계산합니다. 자동: 노선별로 평소 대기 시간을 측정하여 그보다 훨씬 긴 정지만 알립니다(1~5분).
자동
차량
감시할 차량입니다.
전체
열차만
정체: %d
운행 중 멈춘 차량이 있습니다. 클릭하면 목록이 열립니다.
정체 알림
차량으로 이동
너무 오래 멈춰 있는 차량이 없습니다.
정지 시간: %d분
뒤에서 대기: %d (%s)
함께 관련됨: %d (%s)
외 %d
경로를 찾을 수 없음
차량들이 서로 막고 있음
플레이어가 정지시킴
역에 정차하여 다른 차량을 막고 있음
역의 빈자리를 기다리는 중
선로가 비기를 기다리는 중
운행 중이지만 다른 차량의 길을 차지함
원인을 알 수 없음""",
'zh_CN':"""拥堵提醒
提醒在途中停留过久的车辆，并显示原因以及后方等待的车辆。可用于进行中的存档，且不会更改存档。
提醒时间
车辆在车站外停留多久后提醒。按正常速度的游戏时间计算。自动：测量每条线路车辆通常的等待时间，只提醒明显更久的停留（1 至 5 分钟）。
自动
车辆
监控哪些车辆。
全部
仅列车
拥堵：%d
有车辆停在途中。点击查看列表。
拥堵提醒
跳转到车辆
目前没有车辆停留过久。
已停留 %d 分钟
后方等待：%d（%s）
其他相关车辆：%d（%s）
另有 %d
找不到路径
车辆互相阻挡
被你停下
停在车站并阻挡其他车辆
正在等待车站空位
正在等待线路空闲
正在行驶，但占用了其他车辆的路径
原因不明""",
'zh_TW':"""壅塞提醒
提醒在途中停留過久的車輛，並顯示原因以及後方等待的車輛。可用於進行中的存檔，且不會更改存檔。
提醒時間
車輛在車站外停留多久後提醒。按正常速度的遊戲時間計算。自動：測量每條路線車輛通常的等待時間，只提醒明顯更久的停留（1 至 5 分鐘）。
自動
車輛
監控哪些車輛。
全部
僅列車
壅塞：%d
有車輛停在途中。點擊查看清單。
壅塞提醒
跳至車輛
目前沒有車輛停留過久。
已停留 %d 分鐘
後方等待：%d（%s）
其他相關車輛：%d（%s）
另有 %d
找不到路徑
車輛互相阻擋
被你停下
停在車站並阻擋其他車輛
正在等待車站空位
正在等待路線淨空
正在行駛，但佔用了其他車輛的路徑
原因不明""",
}
out=['-- Erzeugt von tools/make_strings.py, dort aendern','function data()','\treturn {']
for l,t in T.items():
    rows=t.split('\n'); assert len(rows)==len(KEYS),(l,len(rows),len(KEYS))
    out.append('\t\t%s = {'%l)
    for k,v in zip(KEYS,rows): out.append('\t\t\tsm_%s = "%s",'%(k,v.replace('\\','\\\\').replace('"','\\"')))
    out.append('\t\t},')
out+=['\t}','end','']
open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'stau_melder_1/strings.lua'),'w',encoding='utf8').write('\n'.join(out))

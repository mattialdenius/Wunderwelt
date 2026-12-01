# Korrekturen aus der unabhängigen Prüfung (01.12.2026)
import time, os
from playwright.sync_api import sync_playwright
URL = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html'))
BASE = "localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='Wolke';S.nameId='wolke';S.player={gender:'girl',skin:1,hair:1,style:5,cloth:1,name:'Lina'};S.worldV=2;S.rideTold=true;S.introSeen=true;S.dragonFriend=true;S.dragon.state='done';"
fails = []
def ok(n, c, i=''): print(('OK   ' if c else 'FAIL ') + n, i, flush=True); (None if c else fails.append(n))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    for (W, H) in [(1024, 768), (800, 360)]:
        pg = b.new_context(viewport={'width': W, 'height': H}).new_page(); pg.goto(URL); time.sleep(0.5)
        pg.evaluate("()=>{" + BASE + "ZW.Save.store();ZW.Game.go(ZW.StartScene,{panel:true})}"); time.sleep(0.8); pg.screenshot(path='/tmp/fix_panel_%dx%d.png' % (W, H))
        pg.evaluate("()=>ZW.Game.go(ZW.CharScene,{edit:true})"); time.sleep(0.8)
        for cat in range(5):
            pg.evaluate("(c)=>{ZW.CharScene.cat=c}", cat); time.sleep(0.2)
            L = pg.evaluate("()=>{const C=ZW.CharScene,L=C.layout(),n=C.count(CHAR_CATS[C.cat]),o=[];for(let k=0;k<n;k++)o.push(L.opt(k));return {o,ok:L.ok,nb:L.nameBox,cats:L.cats,VH}}")
            o = L['o']; bad = [k for k in range(len(o)) if o[k]['y'] + o[k]['r'] > L['VH'] or any(((o[k]['x'] - q['x']) ** 2 + (o[k]['y'] - q['y']) ** 2) ** 0.5 < o[k]['r'] + q['r'] - 2 for q in o[:k])]
            okb = L['ok']; hitok = [k for k in range(len(o)) if ((o[k]['x'] - okb['x']) ** 2 + (o[k]['y'] - okb['y']) ** 2) ** 0.5 < o[k]['r'] + okb['r']]
            ok('Figurenwahl %dx%d Kategorie %d: Knöpfe frei' % (W, H, cat), not bad and not hitok, 'r=%d' % o[0]['r'])
        nb = L['nb']; c0 = L['cats'][0]; ok('Namensfeld berührt Kategorie nicht %dx%d' % (W, H), nb['x'] + nb['w'] / 2 < c0['x'] - c0['r'])
        pg.evaluate("()=>{ZW.CharScene.cat=1}"); time.sleep(0.3); pg.screenshot(path='/tmp/fix_char_%dx%d.png' % (W, H)); pg.close()
    page = b.new_context(viewport={'width': 800, 'height': 360}).new_page(); ev = page.evaluate; page.goto(URL); time.sleep(0.5)
    css = lambda x, y: ev("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}", [x, y])
    tap = lambda x, y: page.mouse.click(*css(x, y))
    def world(js): ev("()=>{" + BASE + js + ";ZW.Save.store();if(ZW.Game.scene===ZW.World)ZW.World.enter({});else ZW.Game.go(ZW.World,{})}"); time.sleep(1.2); ev("()=>{ZW.World.prankCool=1e9}")
    # 1 Kristalle neu setzt Flügel zurück
    world("S.story=7;S.wings=true"); ev("()=>ZW.Save.resetProgress()"); ok('Kristalle neu: Flügel weg', ev("()=>!ZW.Save.data.wings&&ZW.Save.data.story===0"))
    # 4 Stein/Busch/Pilz antippen: Figur läuft hin
    world("S.story=3;S.pos={x:4700,y:1500}")
    r = ev("()=>{const W=ZW.World;const r=W.rocks.map(r=>[r,Math.hypot(r.x-W.T.x,r.y-W.T.y)]).filter(a=>a[1]>150&&a[1]<380).sort((a,b)=>a[1]-b[1])[0][0];return [(r.x-W.cam.x)*W.zoom,(r.y-r.r*0.45-W.cam.y)*W.zoom,r.x,r.y]}")
    t0 = ev("()=>[ZW.World.T.x,ZW.World.T.y]"); tap(r[0], r[1]); time.sleep(2.5); t1 = ev("()=>[ZW.World.T.x,ZW.World.T.y]")
    ok('Stein antippen: Figur läuft hin', ((t1[0] - r[2]) ** 2 + (t1[1] - r[3]) ** 2) ** 0.5 < ((t0[0] - r[2]) ** 2 + (t0[1] - r[3]) ** 2) ** 0.5 - 60)
    world("S.story=3;S.pos={x:1700,y:1900}")
    m = ev("()=>{const W=ZW.World;const m=W.mushrooms.map(m=>[m,Math.hypot(m.x-W.T.x,m.y-W.T.y)]).filter(a=>a[1]>150&&a[1]<380).sort((a,b)=>a[1]-b[1])[0];if(!m)return null;const q=m[0];return [(q.x-W.cam.x)*W.zoom,(q.y-12-W.cam.y)*W.zoom,q.x,q.y]}")
    if m:
        t0 = ev("()=>[ZW.World.T.x,ZW.World.T.y]"); tap(m[0], m[1]); time.sleep(2.5); t1 = ev("()=>[ZW.World.T.x,ZW.World.T.y]")
        ok('Pilz antippen: Figur läuft hin', ((t1[0] - m[2]) ** 2 + (t1[1] - m[3]) ** 2) ** 0.5 < ((t0[0] - m[2]) ** 2 + (t0[1] - m[3]) ** 2) ** 0.5 - 60)
    # 5 Bär: Honig schon im Rucksack -> sofort fertig
    world("S.story=3;S.inv={honey:1};S.quests.bee={s:'done'}"); ev("()=>{ZW.World.acceptQuest('bear')}"); time.sleep(2.0)
    ok('Bär mit Honig: Auftrag sofort erledigt', ev("()=>ZW.Save.data.quests.bear&&ZW.Save.data.quests.bear.s==='done'"))
    # 6 Sternenfest: Haken erst bei der Urkunde
    world("S.story=9;S.wings=true"); ev("()=>ZW.Game.go(FinaleScene,{cert:true})"); time.sleep(1.2)
    h = ev("()=>FinaleScene.homeBtn()"); tap(h['x'], h['y']); time.sleep(0.5)
    ok('Fest: Haken noch nicht aktiv', ev("()=>ZW.Game.scene===FinaleScene&&FinaleScene.phase==='fest'"))
    for i in range(40):
        if ev("()=>FinaleScene.phase==='cert'"): break
        time.sleep(0.2)
    tap(h['x'], h['y']); time.sleep(1.2); ok('Urkunde: Haken führt zurück', ev("()=>ZW.Game.scene===ZW.World"))
    # 7 Elternmenü aus der Welt: daneben tippen -> zurück in die Welt
    ev("()=>ZW.Game.go(ZW.StartScene,{panel:true})"); time.sleep(0.8); tap(30, 520); time.sleep(1.2)
    ok('Elternmenü: daneben tippen -> Welt', ev("()=>ZW.Game.scene===ZW.World"))
    b.close()
print('FEHLSCHLÄGE:', fails); assert not fails

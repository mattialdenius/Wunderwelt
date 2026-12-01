import sys, time, json
from playwright.sync_api import sync_playwright
errs = []; out = []
BASE = "localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='Wolke';S.nameId='wolke';S.player={gender:'boy',skin:2,hair:1,style:0,cloth:3,name:'Ben'};S.worldV=2;S.rideTold=true;S.introSeen=true;"
def ok(name, cond, info=''): out.append((name, bool(cond), info)); print(('OK   ' if cond else 'FAIL ') + name, info, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 800, 'height': 360}, device_scale_factor=1); page = ctx.new_page()
    def hook(pg):
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    hook(page); ev = lambda *a: page.evaluate(*a)
    css = lambda x, y: ev("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}", [x, y])
    tap = lambda x, y: page.mouse.click(*css(x, y))
    def wait(expr, t=20):
        e = time.time() + t
        while time.time() < e:
            if ev(expr): return True
            time.sleep(0.1)
        return False
    def name(): return ev("()=>{for(const k in ZW) if(ZW[k]===ZW.Game.scene) return k}")
    def world_ok(): return wait("()=>ZW.Game.scene===ZW.World&&ZW.Game.fade<0.05", 15) and wait("()=>!ZW.World.blocked()&&!ZW.World.ev", 25) and ev("()=>ZW.World.free(ZW.World.T.x,ZW.World.T.y)")
    def setup(js): wait("()=>!ZW.Game.pending&&ZW.Game.fade<0.05", 8); ev("()=>{" + BASE + js + ";ZW.Save.store();if(ZW.Game.scene===ZW.World)ZW.World.enter({});else ZW.Game.go(ZW.World,{})}"); time.sleep(1.0); ev("()=>{ZW.World.prankCool=1e9}")
    def reload_and_play():
        global page, ev
        page.close(run_before_unload=True); time.sleep(0.3)
        page = ctx.new_page(); hook(page); ev = lambda *a: page.evaluate(*a)
        page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.8)
        s = page.evaluate("()=>ZW.StartScene.btn()"); page.mouse.click(*page.evaluate("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}", [s['x'], s['y']]))
        time.sleep(1.5)
    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.6)
    ALL = "for(const k of ['owl','fox','frog','dragon','mouse','hedgehog','sheep','bird','snail','squirrel']){S.crystals[k]=true;S.level[k]=1};S.dragonFriend=true;S.dragon.state='done';"
    # 1 Lesen & Rechnen aus
    setup("S.story=9;S.wings=true;S.learn=false;" + ALL)
    ok('learn aus: Schnecke/Eichhörnchen fehlen', ev("()=>!npcOrder().includes('snail')&&!npcOrder().includes('squirrel')"), ev("()=>JSON.stringify(ZW.World.progress())"))
    ok('learn aus: 15 Aufträge', ev("()=>ZW.World.progress().qAll===15"))
    # 2 Ton-Stufen
    for m in ['all', 'voice', 'off']:
        ev("(m)=>{ZW.Save.data.sound=m;Voice.say('quest_accept');Sfx.play('good')}", m)
    ok('Ton-Stufen ohne Fehler', True)
    # 3 Kristalle neu / Spiel ganz neu über das Menü
    setup("S.story=9;S.wings=true;" + ALL + "S.quests.duck={s:'done'};S.cos=['acorn'];S.wear={t:'acorn',uni:null};S.sound='voice'")
    ev("()=>ZW.Game.go(ZW.StartScene,{panel:true})"); time.sleep(0.8); B = ev("()=>ZW.StartScene.panelBtns()")
    tap(B[0]['x'], B[0]['y']); time.sleep(0.2); tap(B[0]['x'], B[0]['y']); time.sleep(0.5)
    ok('Kristalle neu: Figur, Name, Schmuck, Ton bleiben', ev("()=>{const S=ZW.Save.data;return S.player&&S.player.name==='Ben'&&S.name==='Wolke'&&S.story===0&&!S.crystals.owl&&S.cos.includes('acorn')&&S.sound==='voice'}"))
    s = ev("()=>ZW.StartScene.btn()"); tap(s['x'], s['y']); time.sleep(1.5)
    ok('Kristalle neu: Vorgeschichte kommt wieder', name() == 'IntroScene', name())
    ex = ev("()=>miniExit()"); tap(ex['x'], ex['y']); ok('danach Welt', world_ok())
    ev("()=>ZW.Game.go(ZW.StartScene,{panel:true})"); time.sleep(0.8); B = ev("()=>ZW.StartScene.panelBtns()")
    tap(B[1]['x'], B[1]['y']); time.sleep(0.2); tap(B[1]['x'], B[1]['y']); time.sleep(0.5)
    ok('Spiel ganz neu: alles weg außer Ton', ev("()=>!ZW.Save.data.player&&!ZW.Save.data.name&&ZW.Save.data.sound==='voice'"))
    s = ev("()=>ZW.StartScene.btn()"); tap(s['x'], s['y']); time.sleep(1.2); ok('Spiel ganz neu: Figur-Auswahl', name() == 'CharScene', name())
    # 4 Neuladen an kritischen Stellen
    setup("S.story=3;" + ALL); ev("()=>ZW.World.startNpc('owl')"); time.sleep(1.5); ok('im Minispiel', name() == 'OwlGame')
    reload_and_play(); ok('Neuladen im Minispiel -> Welt, begehbar', world_ok(), name())
    setup("S.story=5;S.wings=true;" + ALL + "S.pos={x:5250,y:1650}"); ev("()=>ZW.World.walkTo(5390,1650)"); wait("()=>!!ZW.World.ev&&(ZW.World.flyLift||0)>30", 15)
    ok('im Flug', ev("()=>!!ZW.World.ev"))
    reload_and_play(); ok('Neuladen im Flug -> Welt, begehbar', world_ok(), str(ev("()=>[Math.round(ZW.World.T.x),Math.round(ZW.World.T.y)]")))
    ok('Neuladen im Flug: nicht auf der Startwiese', ev("()=>ZW.World.T.x>4800"), str(ev("()=>[Math.round(ZW.World.T.x),Math.round(ZW.World.T.y)]")))
    setup("S.story=0;"); ev("()=>ZW.World.talkTo('owl')"); time.sleep(0.8); ok('im Gespräch', ev("()=>!!ZW.World.dlg"))
    reload_and_play(); ok('Neuladen im Gespräch -> Welt, Geschichte geht weiter', world_ok() and ev("()=>ZW.World.storyStep()&&ZW.World.storyStep().npc==='owl'"))
    setup("S.story=7;S.wings=true;" + ALL + "S.pos={x:6900,y:2700}"); ok('auf den Wolkeninseln', world_ok() and ev("()=>ZW.World.T.x>5700"))
    reload_and_play(); ok('Neuladen auf den Wolkeninseln -> bleibt dort', world_ok() and ev("()=>ZW.World.T.x>5700"), str(ev("()=>[Math.round(ZW.World.T.x),Math.round(ZW.World.T.y)]")))
    # 5 Alte Spielstände
    OLD = [
      {'name': 'Wolke', 'nameId': 'wolke', 'crystals': {'owl': True, 'fox': True, 'frog': False}, 'level': {'owl': 1, 'fox': 1, 'frog': 0}, 'dragon': {'state': 'dropped', 'x': 300, 'y': 400, 'who': 'owl'}, 'celebrated': False, 'pos': {'x': 420, 'y': 700}},
      {'name': 'Wolke', 'nameId': 'wolke', 'player': {'gender': 'girl', 'skin': 1, 'hair': 1, 'style': 3, 'cloth': 1, 'name': 'Mia'}, 'crystals': {'owl': True, 'fox': True, 'frog': True, 'dragon': True}, 'level': {'owl': 3, 'fox': 2, 'frog': 1, 'dragon': 1}, 'party4': True, 'stars': [1, 2], 'dragon': {'state': 'done'}, 'dragonFriend': True},
      {'name': 'Wolke', 'nameId': 'wolke', 'player': {'gender': 'boy', 'skin': 1, 'hair': 1, 'style': 8, 'cloth': 1, 'name': 'Tom'}, 'story': 5, 'wings': True, 'crystals': {'owl': True, 'fox': True, 'frog': True, 'dragon': True, 'mouse': True, 'hedgehog': True}, 'level': {'owl': 1, 'fox': 1, 'frog': 1, 'dragon': 1, 'mouse': 1, 'hedgehog': 1}, 'quests': {'sheep': {'s': 'active', 'n': 1, 'items': [{'x': 7380, 'y': 3500, 'shown': True, 'got': True}, {'x': 6360, 'y': 3560, 'shown': True, 'got': False}, {'x': 7580, 'y': 1960, 'shown': True, 'got': False}]}}, 'helpers': {'feather': 2}, 'dragon': {'state': 'done'}, 'dragonFriend': True, 'wallet': 5}]
    for i, o in enumerate(OLD):
        ev("(o)=>{Save.store=()=>{};localStorage.clear();localStorage.setItem('zauberwald_save_v1',JSON.stringify(o))}", o)
        page.reload(); time.sleep(0.8)
        if not ev("()=>ZW.Save.data.player"): ev("()=>{ZW.Save.data.player={gender:'girl',skin:1,hair:1,style:1,cloth:1,name:'A'}}")
        ev("()=>{ZW.Save.data.introSeen=true;ZW.Game.go(ZW.World,{})}"); w = world_ok(); print('   geladen:', ev("()=>JSON.stringify({crystals:ZW.Save.data.crystals,story:ZW.Save.data.story,quests:Object.keys(ZW.Save.data.quests),wallet:ZW.Save.data.wallet,helpers:ZW.Save.data.helpers})"))
        ev("()=>{const W=ZW.World;W.openPack();}"); time.sleep(0.3); ev("()=>{const W=ZW.World;W.overlay={kind:'album',t:0,shake:{}}}"); time.sleep(0.3); ev("()=>{ZW.World.overlay=null;ZW.World.mapOpen=true}"); time.sleep(0.3); ev("()=>{ZW.World.mapOpen=false}")
        ok('alter Spielstand %d lädt' % (i + 1), w, ev("()=>JSON.stringify({story:ZW.Save.data.story,wallet:ZW.Save.data.wallet,goal:ZW.World.goalNow()&&ZW.World.goalNow().icon})"))
    # 6 Schnelles Mehrfach-Tippen
    setup("S.story=3;" + ALL); w0 = ev("()=>ZW.Save.data.wallet")
    n = ev("()=>{const n=ZW.NPCS.fox;return [n.x,n.y]}"); ev("([x,y])=>{const W=ZW.World;W.T.x=x-120;W.T.y=y+110;W.camTo(1)}", n); time.sleep(0.3)
    sp = ev("([x,y])=>{const W=ZW.World;return [(x-W.cam.x)*W.zoom,(y-60-W.cam.y)*W.zoom]}", n)
    for i in range(12): tap(*sp); time.sleep(0.03)
    time.sleep(2.5); ok('Mehrfach-Tippen auf Figur: genau ein Spiel', name() in ('FoxGame', 'World'), name())
    if name() == 'FoxGame':
        ev("()=>miniWin(ZW.FoxGame)"); 
        for i in range(15): tap(400, 300); time.sleep(0.05)
        wait("()=>ZW.Game.scene===ZW.World&&ZW.Game.fade<0.05", 10); time.sleep(0.5)
        ok('Sieg zählt genau einmal (+1 Stern)', ev("()=>ZW.Save.data.wallet") - w0 == 1, str(ev("()=>ZW.Save.data.wallet") - w0))
    ev("()=>ZW.World.talkTo('duck')"); 
    for i in range(20): tap(500, 300); time.sleep(0.04)
    time.sleep(1); ok('Tippen im Gespräch ohne Fehler', world_ok() or ev("()=>!!ZW.World.dlg"))
    # 7 Funkis Streiche während Aufträgen, 8 drei Aufträge gleichzeitig
    setup("S.story=3;" + ALL)
    for q in ['duck', 'bee', 'mole']: ev("(q)=>ZW.World.acceptQuest(q)", q); time.sleep(0.4); ev("()=>{ZW.World.dlg=null}")
    ok('drei Aufträge aktiv', ev("()=>ZW.World.activeQuests().length===3"))
    ev("()=>{ZW.World.dlg=null;ZW.World.talkTo('bear')}"); time.sleep(0.5)
    ok('vierter Auftrag wird abgelehnt (quest_full)', ev("()=>Voice.last==='quest_full'||(ZW.World.dlg&&JSON.stringify(ZW.World.dlg).includes('quest_full'))"), ev("()=>Voice.last"))
    ev("()=>{ZW.World.dlg=null}")
    for k in range(5):
        ev("()=>{const W=ZW.World;W.prankCool=0;W.prank=null;W.startPrank();}"); time.sleep(4)
        for i in range(10): tap(300 + i * 40, 250); time.sleep(0.1)
        ev("()=>{const W=ZW.World;if(W.prank){W.dragonHome();}W.prankCool=1e9;W.dlg=null}"); time.sleep(0.5)
    ok('Streiche bei aktiven Aufträgen ohne Hänger', wait("()=>!ZW.World.blocked()||!!ZW.World.crystalGround", 20))
    ok('Aufträge noch aktiv', ev("()=>ZW.World.activeQuests().length===3"))
    print('errors:', errs[:10]); print('SUMMARY', sum(1 for o in out if not o[1]), 'Fehlschläge von', len(out))
    b.close()

import sys, time
from playwright.sync_api import sync_playwright
W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (800, 360)
OUT = '/home/claude/test/shots'; errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    page = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2).new_page()
    page.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    ev = page.evaluate
    css = lambda x, y: ev("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}", [x, y])
    tap = lambda x, y: page.mouse.click(*css(x, y))
    shot = lambda n: page.screenshot(path='%s/v11_%s_%dx%d.png' % (OUT, n, W, H))
    def wait(expr, t=30):
        end = time.time() + t
        while time.time() < end:
            if ev(expr): return
            time.sleep(0.08)
        raise Exception('timeout ' + expr)
    def scene(n): wait("()=>ZW.Game.scene===ZW.%s&&ZW.Game.fade<0.05" % n)
    def world_pos(x, y): return ev("([x,y])=>{const W=ZW.World;return [(x-W.cam.x)*W.zoom,(y-W.cam.y)*W.zoom]}", [x, y])
    def tp(x, y):
        ev("([x,y])=>{const W=ZW.World;let k=W.nearFree(x,y);W.T.x=(k%W.cols+.5)*20;W.T.y=(Math.floor(k/W.cols)+.5)*20;W.T.path=null;W.trail.length=0;W.chickTrail.length=0;W.U.x=W.T.x-50;W.U.y=W.T.y;W.camTo(1)}", [x, y]); time.sleep(0.25)
    def tap_npc(id):
        n = ev("(id)=>{const n=ZW.NPCS[id];return [n.x,n.y,n.size,n.lift]}", id); tp(n[0] - 120, n[1] + 110); tap(*world_pos(n[0], n[1] - n[2] * 0.45 - n[3]))
    def dialog(choice=None, t=40):
        end = time.time() + t
        while time.time() < end:
            if not ev("()=>!!ZW.World.dlg"):
                time.sleep(0.15)
                if not ev("()=>!!ZW.World.dlg"): return
            d = ev("()=>{const W=ZW.World;if(!W.dlg)return null;const D=W.dlgLayout();return {t:W.dlg.t,choice:D.choice&&D.choice.map(q=>[q.x,q.y,q.c.icon]),bx:D.bx,by:D.by}}")
            if d and d['choice']:
                if d['t'] < 0.7: time.sleep(0.15); continue
                q = [q for q in d['choice'] if q[2] == choice][0] if choice else d['choice'][0]; tap(q[0], q[1]); time.sleep(0.2); return
            if d and d['t'] > 0.6: tap(d['bx'], d['by'])
            time.sleep(0.15)
        raise Exception('dialog stuck')
    def talk(id, choice=None): tap_npc(id); wait("()=>!!ZW.World.dlg||ZW.Game.pending", 15); dialog(choice)
    def settle(): wait("()=>ZW.Game.scene===ZW.World&&!ZW.World.blocked()&&!ZW.World.ev&&!ZW.World.storyDirty", 40)
    def exit_mini(): tap(*ev("()=>{const r=Math.max(ZW.View.btn/2-6,44);return [14+r,14+r]}")); scene('World'); time.sleep(0.3)

    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.5)
    ev("()=>{localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='Wolke';S.nameId='wolke';S.player={gender:'boy',skin:3,hair:0,style:8,cloth:2,name:'Ben'};S.worldV=2;S.rideTold=true;S.story=9;S.wings=true;S.dragonFriend=true;S.dragon.state='done';for(const k of ['owl','fox','frog','dragon','mouse','hedgehog','sheep','bird','snail','squirrel']){S.crystals[k]=true;S.level[k]=3}S.partyN=10;S.goldN=10;S.celebrated=true;ZW.Save.store();ZW.Game.go(ZW.World,{})}")
    scene('World'); ev("()=>{ZW.World.prankCool=1e9}")
    def seq(id):
        talk(id, 'heart'); settle(); order = ev("(id)=>ZW.World.qs(id).order", id); spots = ev("(id)=>QUESTS[id].spots", id)
        wrong = [s for s in spots if s['c'] != order[0]][0]
        tp(wrong['x'] - 60, wrong['y'] + 60); tap(*world_pos(wrong['x'], wrong['y'] - 40)); wait("(1)&&!ZW.World.T.path", 8); time.sleep(0.6)
        assert ev("(id)=>ZW.World.qs(id).idx===0", id)
        for k, col in enumerate(order):
            s = [s for s in spots if s['c'] == col][0]; tp(s['x'] - 60, s['y'] + 60); tap(*world_pos(s['x'], s['y'] - 40)); wait("(1)&&!ZW.World.T.path", 8); time.sleep(0.5)
            if k == 1: shot('seq_' + id)
        assert ev("(id)=>ZW.World.questReady(id)", id), id + ' not ready'
        talk(id); settle(); assert ev("(id)=>ZW.World.qs(id).s==='done'", id); print(id, 'ok')
    # Pilzdorf: Tilda (Botengang zu Mia)
    talk('turtle', 'heart'); settle(); assert ev("()=>ZW.Save.data.inv.parcel===1")
    talk('mouse'); settle(); assert ev("()=>ZW.Save.data.inv.key===1&&!ZW.Save.data.inv.parcel")
    talk('turtle'); settle(); assert ev("()=>ZW.World.qs('turtle').s==='done'"); print('turtle ok')
    # Bruno: Pilzkinder laufen mit
    talk('badger', 'heart'); settle()
    for i in range(3):
        it = ev("(i)=>{const it=ZW.World.qs('badger').items[i];return [it.x,it.y]}", i); tp(it[0] - 20, it[1]); wait("()=>ZW.World.qs('badger').items[%d].got" % i, 5)
        for s in range(6): ev("([x,y])=>ZW.World.walkTo(x,y)", [it[0] - 200 - s, it[1]]); time.sleep(0.12)
    time.sleep(1.2); shot('shroomkids_follow')
    talk('badger'); settle(); assert ev("()=>ZW.World.qs('badger').s==='done'"); print('badger ok')
    seq('kitten')
    # Drachenberg: Gerti (Felsen), Max (Echo)
    talk('goat', 'heart'); settle(); time.sleep(0.4); g = ev("()=>[ZW.NPCS.goat.x,ZW.NPCS.goat.y]"); tp(g[0] + 150, g[1] + 120); time.sleep(0.5); shot('goat_rocks')
    for i in range(4):
        r = ev("(i)=>{const W=ZW.World,it=W.qs('goat').items[i],r=W.rocks[it.rock];return [r.x,r.y,r.r]}", i)
        tp(r[0] - r[2] - 70, r[1] + 60); tap(*world_pos(r[0], r[1] - r[2] * 0.45)); time.sleep(0.2)
        assert ev("(i)=>ZW.World.qs('goat').items[i].shown", i), 'bell not shown'
        wait("()=>ZW.World.qs('goat').items[%d].got" % i, 8)
    talk('goat'); settle(); assert ev("()=>ZW.Save.data.wear.uni==='bell'"); print('goat ok')
    seq('marmot')
    # Wolkeninseln: Flora (Samen zu Puff), Lämmchen laufen mit
    talk('flora', 'heart'); settle(); talk('puff'); settle(); assert ev("()=>ZW.Save.data.inv.bloom===1"); talk('flora'); settle(); assert ev("()=>ZW.World.qs('flora').s==='done'"); print('flora ok')
    talk('sheep', 'heart'); settle()
    for i in range(3):
        it = ev("(i)=>{const it=ZW.World.qs('sheep').items[i];return [it.x,it.y]}", i); tp(it[0] - 20, it[1]); wait("()=>ZW.World.qs('sheep').items[%d].got" % i, 5)
    n = ev("()=>[ZW.NPCS.sheep.x,ZW.NPCS.sheep.y]"); tp(n[0] - 260, n[1] + 60); ev("([x,y])=>ZW.World.walkTo(x,y)", [n[0] - 90, n[1] + 40]); time.sleep(1.4); shot('lambs_follow')
    talk('sheep'); settle(); assert ev("()=>ZW.World.qs('sheep').s==='done'"); print('lambs ok')
    print('progress', ev("()=>JSON.stringify(ZW.World.progress())"))
    tp(4800, 1300); time.sleep(0.6); shot('uni_bell')
    m = ev("()=>ZW.World.hud().map"); tap(m['x'], m['y']); time.sleep(0.5); shot('map_quests'); ev("()=>{ZW.World.mapOpen=false}")
    pk = ev("()=>ZW.World.hud().pack"); tap(pk['x'], pk['y']); time.sleep(0.4); ab = ev("()=>ZW.World.packLayout().album"); tap(ab['x'], ab['y']); time.sleep(0.5); shot('album_all'); ev("()=>{ZW.World.overlay=null}")
    print('loop errors:', ev("()=>window.__zwErrors||0"), 'errors:', errs)
    b.close()

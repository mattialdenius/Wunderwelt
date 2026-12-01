import sys, time, random, json
from playwright.sync_api import sync_playwright
GAMES = sys.argv[1].split(',') if len(sys.argv) > 1 and not sys.argv[1].isdigit() else ['owl', 'fox', 'frog', 'dragon', 'snail', 'squirrel', 'mouse', 'hedgehog', 'sheep', 'bird']
random.seed(7); errs = []; report = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 800, 'height': 360}, device_scale_factor=1).new_page(); ev = page.evaluate
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e))); page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    css = lambda x, y: ev("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}", [x, y])
    tap = lambda x, y: page.mouse.click(*css(x, y))
    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.5)
    ev(r"""()=>{window.__bad=[];const V=Voice,o=V.say.bind(V);V.say=(k,opt={})=>{if(!SPEECH[k])window.__bad.push('missing '+k);return o(k,opt)};
      window.__sfx=[];const So=Sfx.play.bind(Sfx);Sfx.play=(n,a)=>{window.__sfx.push(n);return So(n,a)}}""")
    VW = ev("()=>VW")
    for id in GAMES:
        for lv in range(3):
            ev("([id,lv])=>{localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='W';S.nameId='wolke';S.player={gender:'girl',skin:1,hair:1,style:5,cloth:1,name:'A'};S.story=9;S.wings=true;S.worldV=2;S.rideTold=true;S.dragonFriend=true;S.dragon.state='done';S.level[id]=lv;S.crystals[id]=lv>0;for(const h in S.helpers)S.helpers[h]=3;ZW.Save.store();ZW.Game.go(ZW.World,{})}", [id, lv])
            time.sleep(0.8); ev("()=>{ZW.World.prankCool=1e9}")
            ev("(id)=>ZW.World.startNpc(id)", id); time.sleep(1.0)
            g = ev("()=>{for(const k in ZW) if(ZW[k]===ZW.Game.scene) return k}")
            w0 = ev("()=>ZW.Save.data.wallet"); res = {'game': g, 'lv': lv}
            # zufälliges, schnelles Tippen (nicht auf den Zurück-Knopf)
            for i in range(40):
                x, y = random.uniform(130, VW - 20), random.uniform(20, 520)
                tap(x, y)
                if random.random() < 0.3: tap(x + 3, y + 3)
                time.sleep(random.uniform(0.02, 0.15))
            # Hinweis über Einhorn (unten links) und durch Warten
            ev("()=>{window.__sfx=[]}"); tap(62, 480); time.sleep(0.5); res['hint_tap'] = 'hint' in ev("()=>window.__sfx")
            ev("()=>{window.__sfx=[]}"); time.sleep(11.5); res['hint_idle'] = 'hint' in ev("()=>window.__sfx")
            # Zauberhelfer
            hk = ev("(id)=>HELPER_OF[id]", id); h0 = ev("(h)=>ZW.Save.data.helpers[h]", hk)
            hb = ev("()=>typeof helperBtn==='function'?helperBtn():null")
            if hb and ev("()=>ZW.Game.scene!==ZW.World"): tap(hb['x'], hb['y']); time.sleep(0.6)
            res['helper_used'] = h0 - ev("(h)=>ZW.Save.data.helpers[h]", hk)
            # noch etwas tippen, dann zurück in die Welt
            for i in range(15): tap(random.uniform(130, VW - 20), random.uniform(20, 520)); time.sleep(0.05)
            if ev("()=>ZW.Game.scene!==ZW.World"):
                ex = ev("()=>miniExit()"); tap(ex['x'], ex['y'])
            t0 = time.time()
            while time.time() - t0 < 8 and not ev("()=>ZW.Game.scene===ZW.World&&ZW.Game.fade<0.05"): time.sleep(0.2)
            res['back_in_world'] = ev("()=>ZW.Game.scene===ZW.World")
            res['wallet_delta'] = ev("()=>ZW.Save.data.wallet") - w0
            res['bad'] = ev("()=>window.__bad.splice(0)")
            report.append(res); print(json.dumps(res), flush=True)
    print('errors:', errs[:10])
    b.close()

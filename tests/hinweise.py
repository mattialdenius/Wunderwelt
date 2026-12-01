import time, json
from playwright.sync_api import sync_playwright
READY = {'owl': "G.state==='choose'", 'fox': "G.nextT<0", 'frog': "true", 'dragon': "true", 'snail': "G.state==='play'", 'squirrel': "G.state==='play'", 'mouse': "G.state==='play'&&G.auto<0", 'hedgehog': "G.lock<=0", 'sheep': "G.state==='play'", 'bird': "G.state==='you'"}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 800, 'height': 360}).new_page(); ev = page.evaluate; errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    css = lambda x, y: ev("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}", [x, y])
    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.5)
    ev("()=>{window.__sfx=[];const So=Sfx.play.bind(Sfx);Sfx.play=(n,a)=>{window.__sfx.push(n);return So(n,a)}}")
    for id in READY:
        ev("(id)=>{localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='W';S.nameId='wolke';S.player={gender:'girl',skin:1,hair:1,style:5,cloth:1,name:'A'};S.story=9;S.wings=true;S.worldV=2;S.introSeen=true;S.dragonFriend=true;S.dragon.state='done';ZW.Save.store();ZW.Game.go(ZW.World,{})}", id)
        time.sleep(1); ev("(id)=>{ZW.World.prankCool=1e9;ZW.World.startNpc(id)}", id); time.sleep(1.2)
        G = "ZW.Game.scene"
        t0 = time.time()
        while time.time() - t0 < 15 and not ev("()=>{const G=ZW.Game.scene;return %s}" % READY[id]): time.sleep(0.1)
        ev("()=>{window.__sfx=[]}"); page.mouse.click(*css(62, 480)); time.sleep(0.5); tapres = 'hint' in ev("()=>window.__sfx")
        t1 = time.time()
        while time.time() - t1 < 15 and not ev("()=>{const G=ZW.Game.scene;return %s}" % READY[id]): time.sleep(0.1)
        ev("()=>{window.__sfx=[]}"); time.sleep(11.5); idle = 'hint' in ev("()=>window.__sfx")
        uni = ev("()=>{const G=ZW.Game.scene;return G.draw.toString().includes(\"'unicorn'\")}")
        print(json.dumps({'id': id, 'unicorn_drawn': uni, 'hint_tap': tapres, 'hint_idle': idle}), flush=True)
    print('errors', errs); b.close()

import sys, time, os
from playwright.sync_api import sync_playwright
VPS = [(740, 360), (800, 360), (1024, 600), (360, 740)]
OUT = '/tmp/vp'; os.makedirs(OUT, exist_ok=True); errs = []
BASE = "localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='Wolke';S.nameId='wolke';S.player={gender:'girl',skin:1,hair:2,style:3,cloth:4,name:'Lina'};S.worldV=2;S.rideTold=true;S.introSeen=true;S.dragonFriend=true;S.dragon.state='done';for(const k of ['owl','fox','frog','dragon']){S.crystals[k]=true;S.level[k]=1};"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    for (W, H) in VPS:
        page = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1).new_page(); ev = page.evaluate
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.6)
        def shot(n, wait=0.9): time.sleep(wait); page.screenshot(path='%s/%dx%d_%s.png' % (OUT, W, H, n))
        def world(js, extra=''): ev("()=>{" + BASE + js + ";ZW.Save.store();if(ZW.Game.scene===ZW.World)ZW.World.enter({});else ZW.Game.go(ZW.World,{})}"); time.sleep(1.1); ev("()=>{ZW.World.prankCool=1e9;" + extra + "}")
        ev("()=>{" + BASE + "ZW.Save.store();ZW.Game.go(ZW.StartScene,{})}"); shot('01start')
        if H > W: page.close(); continue   # Hochformat: nur Dreh-Hinweis
        ev("()=>ZW.Game.go(ZW.StartScene,{panel:true})"); shot('02panel')
        ev("()=>ZW.Game.go(ZW.CharScene,{edit:true})"); shot('03char')
        ev("()=>ZW.Game.go(ZW.NamingScene,{})"); shot('04naming')
        ev("()=>ZW.Game.go(ZW.IntroScene,{})"); shot('05intro', 1.5)
        world("S.story=2;S.pos={x:1700,y:1900};S.quests.duck={s:'active',n:0,items:[]}"); shot('06forest')
        ev("()=>{ZW.World.talkTo('bee')}"); shot('07dialog', 2.2); ev("()=>{ZW.World.dlg=null}")
        ev("()=>{ZW.World.mapOpen=true}"); shot('08map'); ev("()=>{ZW.World.mapOpen=false}")
        ev("()=>{ZW.World.openPack()}"); shot('09pack'); ev("()=>{ZW.World.overlay={kind:'album',t:0,shake:{}}}"); shot('10album')
        ev("()=>{ZW.Save.data.shopOpen=true;ZW.Save.data.wallet=9;ZW.World.openShop()}"); shot('11shop'); ev("()=>{ZW.World.overlay=null}")
        world("S.story=4;S.pos={x:1500,y:4300}"); shot('12village')
        world("S.story=6;S.wings=true;S.pos={x:6600,y:1000}"); shot('13sky')
        world("S.story=8;S.wings=true;S.pos={x:4980,y:760}"); shot('14berg')
        for id in ['owl', 'fox', 'frog', 'dragon', 'snail', 'squirrel', 'mouse', 'hedgehog', 'sheep', 'bird']:
            world("S.story=9;S.wings=true;S.level['%s']=1" % id); ev("(id)=>ZW.World.startNpc(id)", id); shot('20game_' + id, 2.0)
        world("S.story=8;S.wings=true"); ev("()=>ZW.Game.go(FinaleScene,{})"); shot('30finale', 1.5)
        ev("()=>ZW.Game.go(FinaleScene,{cert:true})"); shot('31fest', 1.8); time.sleep(2.5); shot('32cert', 0.5)
        # Knopfgrößen auf dem Bildschirm (CSS-Pixel, Durchmesser)
        sz = ev("""()=>{const k=ZW.View.scale/ZW.View.dpr,d=r=>Math.round(2*r*k);ZW.Game.go(ZW.World,{});const H=ZW.World.hud();
          return {btn:Math.round(ZW.View.btn*k),hint:d(H.hint.r),pack:d(H.pack.r),map:d(H.map.r),menu:d(H.menu.r),exit:d(miniExit().r),helper:d(helperBtn().r),start:d(ZW.StartScene.btn().r)}}""")
        print('%dx%d' % (W, H), 'Knopfdurchmesser in px:', sz, flush=True)
        page.close()
    print('errors', errs[:5]); b.close()

import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox'])
    page=b.new_context(viewport={'width':800,'height':360},device_scale_factor=2).new_page(); ev=page.evaluate; errs=[]
    page.on('pageerror', lambda e: errs.append(str(e)))
    css=lambda x,y: ev("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}",[x,y])
    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.5)
    def setup(js):
        ev("()=>{localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='Wolke';S.nameId='wolke';S.player={gender:'girl',skin:1,hair:1,style:5,cloth:1,name:'Lina'};S.worldV=2;S.rideTold=true;S.dragonFriend=true;S.dragon.state='done';"+js+";ZW.Save.store();ZW.Game.go(ZW.World,{})}"); time.sleep(1.3); ev("()=>{ZW.World.prankCool=1e9}")
    setup("S.story=2;S.crystals.owl=true;S.level.owl=1;S.crystals.fox=true;S.level.fox=2;S.quests.duck={s:'done'};S.pos={x:2350,y:1300}")
    page.screenshot(path='/tmp/goal_world.png')
    gp=ev("()=>ZW.World.goalPill()"); page.mouse.click(*css(gp['x']+40,gp['y']+27)); time.sleep(0.4)
    print('goal hint', ev("()=>JSON.stringify(ZW.World.hint&&ZW.World.hint.target)"))
    ev("()=>{ZW.World.hint=null}")
    m=ev("()=>ZW.World.hud().map"); page.mouse.click(*css(m['x'],m['y'])); time.sleep(0.6); page.screenshot(path='/tmp/goal_map.png'); ev("()=>{ZW.World.mapOpen=false}")
    setup("S.story=2;for(const k of ['owl','fox','frog','dragon']){S.crystals[k]=true;S.level[k]=1}")
    time.sleep(0.5); page.screenshot(path='/tmp/goal_ready.png')
    setup("S.story=3;for(const k of ['owl','fox','frog','dragon']){S.crystals[k]=true;S.level[k]=1};S.crystals.mouse=true;S.level.mouse=1")
    page.screenshot(path='/tmp/goal_ch2.png')
    print('errors', errs); b.close()

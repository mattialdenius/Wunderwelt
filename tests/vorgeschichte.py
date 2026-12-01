import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox'])
    page=b.new_context(viewport={'width':800,'height':360},device_scale_factor=2).new_page(); ev=page.evaluate; errs=[]
    page.on('pageerror', lambda e: errs.append(str(e)))
    css=lambda x,y: ev("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}",[x,y])
    tap=lambda x,y: page.mouse.click(*css(x,y))
    name=lambda: ev("()=>{for(const k in ZW) if(ZW[k]===ZW.Game.scene) return k}")
    def wait(expr,t=20):
        e=time.time()+t
        while time.time()<e:
            if ev(expr): return
            time.sleep(0.1)
        raise Exception('timeout '+expr)
    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.5); ev("()=>{localStorage.clear();ZW.Save.reset();ZW.Game.go(ZW.StartScene,{})}"); time.sleep(0.8)
    s=ev("()=>ZW.StartScene.btn()"); tap(s['x'],s['y']); time.sleep(1.0); print('1', name()); page.screenshot(path='/tmp/i_char_empty.png')
    nb=ev("()=>ZW.CharScene.layout().nameBox"); tap(nb['x'],nb['y']); time.sleep(0.3); page.keyboard.type('Lina'); tap(nb['x'],nb['y']+150); time.sleep(0.4); page.screenshot(path='/tmp/i_char_name.png')
    ok=ev("()=>ZW.CharScene.layout().ok"); tap(ok['x'],ok['y']); time.sleep(1.0); print('2', name(), ev("()=>ZW.Save.data.player.name"))
    bt=ev("()=>ZW.NamingScene.layout().btns[0]"); tap(bt['x'],bt['y']); time.sleep(0.4); o=ev("()=>ZW.NamingScene.layout().ok"); tap(o['x'],o['y'])
    wait("()=>ZW.Game.scene===ZW.IntroScene&&ZW.Game.fade<0.05",10); print('3 intro')
    for i in range(6):
        wait("()=>ZW.IntroScene.page===%d"%i, 25); time.sleep(1.3); page.screenshot(path='/tmp/i_page%d.png'%i)
    wait("()=>ZW.Game.scene===ZW.World&&ZW.Game.fade<0.05",25); print('4 world, introSeen', ev("()=>ZW.Save.data.introSeen"))
    ev("()=>ZW.Game.go(ZW.StartScene,{})"); time.sleep(1); page.screenshot(path='/tmp/i_start.png')
    sb=ev("()=>ZW.StartScene.storyBtn()"); tap(sb['x'],sb['y']); wait("()=>ZW.Game.scene===ZW.IntroScene&&ZW.Game.fade<0.05",5)
    tap(400,200); time.sleep(0.3); print('tap next ->', ev("()=>ZW.IntroScene.page"))
    e=ev("()=>miniExit()"); tap(e['x'],e['y']); wait("()=>ZW.Game.scene===ZW.StartScene",5); print('5 back to start')
    print('errors', errs); b.close()

import time
from playwright.sync_api import sync_playwright
BASE = "localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='W';S.nameId='wolke';S.player={gender:'girl',skin:1,hair:1,style:5,cloth:1,name:'A'};S.worldV=2;S.rideTold=true;S.introSeen=true;S.story=9;S.wings=true;S.dragonFriend=true;S.dragon.state='done';"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 800, 'height': 360}, device_scale_factor=2.6); page = ctx.new_page(); ev = page.evaluate
    cdp = ctx.new_cdp_session(page); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(1)
    def fps(label, js, secs=5):
        ev("()=>{" + BASE + js + "}"); time.sleep(2)
        n = ev("""(s)=>new Promise(r=>{let n=0,worst=0,last=performance.now();const t0=last;function f(t){n++;worst=Math.max(worst,t-last);last=t;if(t-t0<s*1000)requestAnimationFrame(f);else r([n/((t-t0)/1000),worst])}requestAnimationFrame(f)})""", secs)
        print('%-34s %5.1f fps, längster Frame %4.0f ms' % (label, n[0], n[1]), flush=True)
    fps('Wald, reiten quer durch', "S.pos={x:600,y:1800};ZW.Save.store();ZW.Game.go(ZW.World,{});setTimeout(()=>{ZW.World.prankCool=1e9;ZW.World.mount&&ZW.World.mount();ZW.World.walkTo(3600,1200)},500)")
    fps('Pilzdorf (Laternen, Nachtlicht)', "S.pos={x:1500,y:4300};ZW.Save.store();ZW.Game.go(ZW.World,{})")
    fps('Wolkeninseln', "S.pos={x:6800,y:1100};ZW.Save.store();ZW.Game.go(ZW.World,{})")
    fps('Karte offen', "ZW.Save.store();ZW.Game.go(ZW.World,{});setTimeout(()=>{ZW.World.mapOpen=true},500)")
    fps('Froschspiel Stufe 3', "S.level.frog=2;ZW.Save.store();ZW.Game.go(ZW.World,{});setTimeout(()=>ZW.World.startNpc('frog'),500)")
    fps('Sternenfest mit Feuerwerk', "ZW.Save.store();ZW.Game.go(FinaleScene,{cert:true})")
    fps('Startbildschirm mit Logo', "ZW.Save.store();ZW.Game.go(ZW.StartScene,{})")
    b.close()

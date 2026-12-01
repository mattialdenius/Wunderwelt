import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':800,'height':360}); page=ctx.new_page(); ev=page.evaluate
    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.5)
    ev("()=>{localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='W';S.nameId='wolke';S.player={gender:'boy',skin:2,hair:1,style:0,cloth:3,name:'Ben'};S.worldV=2;S.introSeen=true;S.story=5;S.wings=true;S.pos={x:5250,y:1650};ZW.Save.store();ZW.Game.go(ZW.World,{})}"); time.sleep(1.2)
    ev("()=>{ZW.World.prankCool=1e9;ZW.World.walkTo(5390,1650)}")
    for i in range(80):
        if ev("()=>(ZW.World.flyLift||0)>100"): break
        time.sleep(0.03)
    print('mid-flight at', ev("()=>[Math.round(ZW.World.T.x),Math.round(ZW.World.flyLift)]"), 'saved pos', ev("()=>JSON.stringify(ZW.Save.data.pos)"))
    page.close(run_before_unload=True); time.sleep(0.3)
    page=ctx.new_page(); ev=page.evaluate; page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.6)
    print('after reload saved pos', ev("()=>JSON.stringify(ZW.Save.data.pos)"))
    ev("()=>ZW.Game.go(ZW.World,{})"); time.sleep(1.2)
    T = ev("()=>[ZW.World.T.x,ZW.World.T.y,ZW.World.free(ZW.World.T.x,ZW.World.T.y)]"); print('T', T)
    assert T[2] and 4800 < T[0] < 5600, 'nach dem Neuladen im Flug nicht am Startplatz'
    b.close()

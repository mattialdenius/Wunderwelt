import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    for (W, H) in [(740, 360), (800, 360), (844, 390), (915, 412), (1024, 600), (1024, 768)]:
        page = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2.6).new_page(); ev = page.evaluate
        page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.5)
        ev("()=>{localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='W';S.nameId='wolke';S.player={gender:'girl',skin:1,hair:1,style:5,cloth:1,name:'A'};S.worldV=2;S.introSeen=true;ZW.Save.store();ZW.Game.go(ZW.World,{})}"); time.sleep(1)
        sz = ev("""()=>{const k=ZW.View.scale/ZW.View.dpr,d=r=>Math.round(2*r*k);const H=ZW.World.hud(),N=ZW.NamingScene.layout(),C=ZW.CharScene.layout(),I=ZW.IntroScene.nextBtn(),S=ZW.StartScene;
          return {hint:d(H.hint.r),pack:d(H.pack.r),map:d(H.map.r),menu:d(H.menu.r),exit:d(miniExit().r),helper:d(helperBtn().r),start:d(S.btn().r),char:d(S.charBtn().r),story:d(S.storyBtn().r),charOk:d(C.ok.r),charOpt:d(C.opt(0).r),charCat:d(C.cats[0].r),uniName:d(N.btns[0].r),introNext:d(I.r),panel:d(S.panelBtns()[0].r)}}""")
        small = {k: v for k, v in sz.items() if v < 68 and k != 'menu'}   # Elternmenü absichtlich klein
        assert not small, small
        print('%dx%d' % (W, H), 'kleinster:', min(sz.values()), 'unter 70 px:', small, flush=True)
        page.close()
    b.close()

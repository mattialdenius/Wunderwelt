# Erreichbarkeit: alle Figuren, Sammelorte, Stationen, Sterne, Verstecke begehbar; nichts im Fluss oder See
import time, json, os
from playwright.sync_api import sync_playwright
JS_REACH = r"""()=>{
 const W=ZW.World, C=WORLD.cell, out=[];
 W.setGate(true);
 const comp=(x,y)=>{const seen=new Uint8Array(W.grid.length),k0=W.nearFree(x,y),q=[k0];seen[k0]=1;while(q.length){const k=q.pop(),i=k%W.cols,j=(k/W.cols)|0;for(const [di,dj] of [[1,0],[-1,0],[0,1],[0,-1]]){const ni=i+di,nj=j+dj;if(ni<0||nj<0||ni>=W.cols||nj>=W.rows)continue;const n=nj*W.cols+ni;if(!seen[n]&&!W.grid[n]){seen[n]=1;q.push(n);}}}return seen;};
 const ground=comp(START_POS.x,START_POS.y), sky=comp(LAND_PAD.x+110,LAND_PAD.y+10);
 const chk=(name,x,y,maxd)=>{const k=W.nearFree(x,y),cx=(k%W.cols+.5)*C,cy=((k/W.cols|0)+.5)*C,d=Math.hypot(cx-x,cy-y),inSkyArea=x>WOOD_W;const ok=(inSkyArea?sky:ground)[k]&&d<=maxd;if(!ok)out.push([name,Math.round(x),Math.round(y),Math.round(d),(inSkyArea?sky:ground)[k]?'reach':'UNREACHABLE']);};
 for(const id in NPCS){const n=NPCS[id];if(id==='dragon')continue;const s=W.npcSpot(n);chk('npc '+id,s.x,s.y,60);}
 {const s={x:DRAGON_HOME.x-64,y:DRAGON_HOME.y+30};chk('dragon home',s.x,s.y,60);chk('dragon altar',ALTAR.x+110-64,ALTAR.y+60,60);}
 for(const id in QUESTS){const q=QUESTS[id];if(q.spots&&q.type==='collect')q.spots.forEach((p,i)=>chk('item '+id+i,p[0],p[1],140));if(q.type==='sequence'&&q.spots)q.spots.forEach((f,i)=>chk('station '+id+i,f.x,f.y+40,70));}
 BEE_FLOWERS.forEach((f,i)=>chk('beeflower'+i,f.x,f.y+34,70));
 W.glitter.forEach((g,i)=>chk('glitter'+i,g.x,g.y,40));
 chk('skypad',SKY_PAD.x,SKY_PAD.y,40);chk('landpad',LAND_PAD.x,LAND_PAD.y,40);chk('altar',ALTAR.x,ALTAR.y+90,60);
 const g=NPCS.squirrel; W.trees.forEach((tr,i)=>{const d=Math.hypot(tr.x-g.x,tr.y-g.y);if(d>140&&d<900&&tr.y>220&&tr.x>140)chk('nuttree'+i,tr.x+34,tr.y+24,62);});
 const go=NPCS.goat; W.rocks.forEach((r,i)=>{const d=Math.hypot(r.x-go.x,r.y-go.y);if(d>120&&d<800)chk('goatrock'+i,r.x+r.r+20,r.y+10,62);});
 [0,1,2,3,4,5].forEach(i=>{const b=W.bushes[2+i];chk('questbush'+i,b.x,b.y+40,90);});
 return JSON.stringify({problems:out, ground:ground.reduce((a,b)=>a+b,0), sky:sky.reduce((a,b)=>a+b,0)});
}"""
JS_RIVER = r"""()=>{const out=[],chk=(n,x,y)=>{if(x>WOOD_W)return;const d=Math.abs(x-riverX(y));if(d<130)out.push([n,x,y,Math.round(d)]);const inLake=[LAKE,POND].some(L=>L&&inEll(x,y,L,-10));if(inLake)out.push([n,x,y,'see']);};
 for(const id in NPCS)chk('npc '+id,NPCS[id].x,NPCS[id].y);
 for(const id in QUESTS){const q=QUESTS[id];if(q.spots)q.spots.forEach((p,i)=>Array.isArray(p)?chk('spot '+id+i,p[0],p[1]):chk('station '+id+i,p.x,p.y));}
 CAKE_SPOTS.forEach((p,i)=>chk('cake'+i,p[0],p[1]));LANTERNS.forEach((p,i)=>chk('lantern'+i,p[0],p[1]));BEE_FLOWERS.forEach((f,i)=>chk('bee'+i,f.x,f.y));
 HOUSES.forEach((h,i)=>chk('house'+i,h.x,h.y));GLITTER.forEach((g,i)=>chk('glitter'+i,g[0],g[1]));QUEST_BUSHES.forEach((b,i)=>chk('qbush'+i,b[0],b[1]));
 return JSON.stringify(out);}"""
URL = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html'))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 800, 'height': 360}).new_page(); ev = page.evaluate
    page.goto(URL); time.sleep(0.5)
    river = json.loads(ev(JS_RIVER)); print('am Wasser:', river)
    ev("()=>{localStorage.clear();ZW.Save.reset();const S=ZW.Save.data;S.name='W';S.nameId='wolke';S.player={gender:'girl',skin:1,hair:1,style:5,cloth:1,name:'A'};S.story=9;S.wings=true;S.worldV=2;S.introSeen=true;ZW.Save.store();ZW.Game.go(ZW.World,{})}"); time.sleep(1.2)
    r = json.loads(ev(JS_REACH)); print('begehbare Felder', r['ground'], r['sky'], 'Probleme:', r['problems'])
    assert not river and not r['problems'], 'Erreichbarkeit verletzt'
    print('OK'); b.close()

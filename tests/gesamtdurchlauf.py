import sys, time
from playwright.sync_api import sync_playwright
W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (800, 360)
OUT = '/tmp'; errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
    page = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2).new_page()
    page.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    ev = page.evaluate
    css = lambda x, y: ev("([x,y])=>{const V=ZW.View;return [(x*V.scale+V.ox)/V.dpr,(y*V.scale+V.oy)/V.dpr]}", [x, y])
    tap = lambda x, y: page.mouse.click(*css(x, y))
    shot = lambda n: page.screenshot(path='%s/full_%s_%dx%d.png' % (OUT, n, W, H))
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

    def settle():
        for _ in range(8):
            wait("()=>ZW.Game.scene===ZW.World&&ZW.Game.fade<0.05&&!ZW.World.blocked()&&!ZW.World.ev&&!ZW.World.storyDirty", 60)
            if ev("()=>!!ZW.World.crystalGround"):
                g = ev("()=>{const W=ZW.World,g=W.crystalGround;return [g.x,g.y]}"); tp(g[0] - 60, g[1] + 40); tap(*world_pos(g[0], g[1] - 16))
                wait("()=>!ZW.World.crystalGround", 20); continue
            time.sleep(0.3)
            if ev("()=>ZW.Game.scene===ZW.World&&!ZW.World.blocked()&&!ZW.World.ev&&!ZW.World.storyDirty&&!ZW.World.crystalGround"): return
    def in_world(): wait("()=>ZW.Game.scene===ZW.World&&ZW.Game.fade<0.05", 30)
    def go_npc(id, game): scene(game)
    def go(id, game): scene(game)
    def exit_mini(): tap(*ev("()=>{const r=Math.max(ZW.View.btn/2-6,44);return [14+r,14+r]}")); scene('World'); time.sleep(0.3)
    def owl(lv):
        go_npc('owl', 'OwlGame'); assert ev("()=>ZW.OwlGame.lv") == lv
        k = 0
        while not ev("()=>ZW.OwlGame.winT>=0"):
            wait("()=>ZW.OwlGame.state==='choose'||ZW.OwlGame.winT>=0")
            if ev("()=>ZW.OwlGame.winT>=0"): break
            if ev("()=>ZW.OwlGame.gaps.length>1&&ZW.OwlGame.gi===0") and not k: (lambda n: None)('owl2gaps_L%d' % lv); k = 1
            c = ev("()=>{const G=ZW.OwlGame,L=G.layout();return L.opts[G.opts.indexOf(G.ans)]}"); tap(c['x'], c['y']); time.sleep(0.6)
        in_world()
    def fox(lv):
        go_npc('fox', 'FoxGame')
        for r in range(2):
            wait("()=>ZW.FoxGame.round===%d&&ZW.FoxGame.nextT<0" % r); time.sleep(0.5)
            n = ev("()=>ZW.FoxGame.n")
            if r == 1: (lambda n: None)('fox_L%d_r2' % lv)
            if ev("()=>ZW.FoxGame.m>ZW.FoxGame.n"):   # erst auf den Täusch-Schatten ziehen
                q = ev("()=>{const G=ZW.FoxGame,L=G.layout();const j=G.slots.indexOf(-1);return [G.items[0].x,G.items[0].y,L.slot[j].x,L.slot[j].y]}")
                a = css(q[0], q[1]); d = css(q[2], q[3]); page.mouse.move(*a); page.mouse.down(); page.mouse.move(*d, steps=6); page.mouse.up(); time.sleep(0.5)
                assert not ev("()=>ZW.FoxGame.items[0].placed"), 'decoy accepted'
            for i in range(n):
                q = ev("(i)=>{const G=ZW.FoxGame,L=G.layout();const j=G.slots.indexOf(i);return [G.items[i].x,G.items[i].y,L.slot[j].x,L.slot[j].y]}", i)
                a = css(q[0], q[1]); d = css(q[2], q[3]); page.mouse.move(*a); page.mouse.down(); page.mouse.move(*d, steps=6); page.mouse.up(); time.sleep(0.4)
                assert ev("(i)=>ZW.FoxGame.items[i].placed", i), 'fox item %d round %d' % (i, r)
        in_world()
    def frog(lv):
        go_npc('frog', 'FrogGame'); assert ev("()=>ZW.FrogGame.lv") == lv
        ev("""()=>{const G=ZW.FrogGame,K=ZW.Input.keys;window.__bot=setInterval(()=>{if(ZW.Game.scene!==G||G.winT>=0){K.delete('ArrowRight');K.delete('Space');clearInterval(window.__bot);return}
          K.add('ArrowRight');const p=G.p;const pl=G.pl.find(q=>p.x>q.x-10&&p.x<q.x+q.w+10&&Math.abs(p.y-q.y)<2);
          if(pl&&p.ground&&p.x>pl.x+pl.w-30&&pl!==G.pl[G.pl.length-1])K.add('Space');else K.delete('Space');
          const s=G.stars.find(s=>!s.got&&Math.abs(s.x-p.x)<26&&s.y<p.y-100&&s.y>p.y-200);if(s&&p.ground)K.add('Space');},8)}""")
        time.sleep(6); (lambda n: None)('frog_L%d' % lv)
        wait("()=>ZW.FrogGame.winT>=0", 180)
        print('  frog L%d: platforms %d stars %s/%s falls %s springs %d' % (lv, ev("()=>ZW.FrogGame.pl.length"), ev("()=>ZW.FrogGame.got"), ev("()=>ZW.FrogGame.stars.length"), ev("()=>ZW.FrogGame.falls"), ev("()=>ZW.FrogGame.pl.filter(p=>p.spring).length")))
        in_world()
    def dragon(lv):
        go_npc('dragon', 'DragonGame'); assert ev("()=>ZW.DragonGame.lv") == lv
        shotted = False; bunnies = 0; t0 = time.time()
        while not ev("()=>ZW.DragonGame.winT>=0"):
            o = ev("()=>{const G=ZW.DragonGame,L=G.layout();for(const o of G.pops){if(!o.caught&&G.popP(o)>0.8){const s=L.spots[o.spot];return [o.who,s.x,s.y-72*s.s]}}return null}")
            if o:
                if o[0] == 'bunny' and bunnies < 1: bunnies += 1; tap(o[1], o[2]); time.sleep(0.1); continue
                if o[0] == 'dragon':
                    if not shotted: (lambda n: None)('dragon_L%d' % lv); shotted = True
                    tap(o[1], o[2]); time.sleep(0.15)
            time.sleep(0.05)
            assert time.time() - t0 < 120, 'dragon game too long'
        print('  dragon L%d: got %d in %.0fs, slow %.2f' % (lv, ev("()=>ZW.DragonGame.got"), time.time() - t0, ev("()=>ZW.DragonGame.slow")))
        in_world()

    def read(lv):
        go('snail','ReadGame'); assert ev("()=>ZW.ReadGame.lv")==lv
        types=set(); wrong_done=False
        while not ev("()=>ZW.ReadGame.winT>=0"):
            wait("()=>ZW.ReadGame.state==='play'||ZW.ReadGame.winT>=0")
            if ev("()=>ZW.ReadGame.winT>=0"): break
            ty=ev("()=>ZW.ReadGame.type")
            if ty not in types: types.add(ty); time.sleep(0.3); (lambda n: None)('read_L%d_%s'%(lv,ty))
            if ty=='build':
                while ev("()=>ZW.ReadGame.state==='play'&&ZW.ReadGame.type==='build'"):
                    o=ev("()=>{const G=ZW.ReadGame,L=G.layout();const i=G.tiles.findIndex(q=>!q.used&&q.ch===G.word[G.filled]);return L.opts[i]}"); tap(o['x'],o['y']); time.sleep(0.12)
            else:
                if not wrong_done:
                    o=ev("()=>{const G=ZW.ReadGame,L=G.layout();return L.opts[(G.ansIndex()+1)%3]}"); tap(o['x'],o['y']); time.sleep(0.3); wrong_done=True
                    assert ev("()=>ZW.ReadGame.state==='play'")
                o=ev("()=>{const G=ZW.ReadGame,L=G.layout();return L.opts[G.ansIndex()]}"); tap(o['x'],o['y'])
            wait("()=>ZW.ReadGame.state==='right'||ZW.ReadGame.winT>=0",5); time.sleep(0.2)
        print('  read L%d ok, types %s'%(lv,sorted(types)))
        wait("()=>ZW.Game.scene===ZW.World&&ZW.Game.fade<0.05",15)
    def math(lv):
        go('squirrel','MathGame'); assert ev("()=>ZW.MathGame.lv")==lv
        n=0
        while not ev("()=>ZW.MathGame.winT>=0"):
            wait("()=>ZW.MathGame.state==='play'||ZW.MathGame.winT>=0")
            if ev("()=>ZW.MathGame.winT>=0"): break
            t=ev("()=>{const T=ZW.MathGame.task;return [T.a,T.op,T.b,T.total,T.ans]}")
            a,op,bb,tot,ans=t
            assert (op=='+' and a+bb==ans) or (op=='-' and a-bb==ans) or (op=='fill' and a+ans==tot), t
            assert 0<=ans<=20 and (op!='fill' or tot<=20) and (op!='+' or a+bb<=20), t
            if n==1: time.sleep(0.3); (lambda n: None)('math_L%d'%lv)
            if n==2 and lv==2:   # falsche Antwort -> Hilfe zeigt Nüsse
                o=ev("()=>{const G=ZW.MathGame,L=G.layout();return L.opts[(G.opts.indexOf(G.task.ans)+1)%G.opts.length]}"); tap(o['x'],o['y']); time.sleep(0.2); tap(o['x'],o['y']); time.sleep(0.4)
                assert ev("()=>ZW.MathGame.help"); (lambda n: None)('math_help')
            o=ev("()=>{const G=ZW.MathGame,L=G.layout();return L.opts[G.opts.indexOf(G.task.ans)]}"); tap(o['x'],o['y']); n+=1
            wait("()=>ZW.MathGame.state==='right'||ZW.MathGame.winT>=0",5); time.sleep(0.2)
        print('  math L%d ok'%lv)
        wait("()=>ZW.Game.scene===ZW.World&&ZW.Game.fade<0.05",15)
    def count_game(lv):
        assert ev("()=>ZW.CountGame.lv") == lv
        types = set()
        while not ev("()=>ZW.CountGame.winT>=0"):
            wait("()=>ZW.CountGame.state==='play'||ZW.CountGame.winT>=0")
            if ev("()=>ZW.CountGame.winT>=0"): break
            ty = ev("()=>ZW.CountGame.type")
            n = ev("()=>ZW.CountGame.type==='more'?null:ZW.CountGame.flies[0].filter(f=>ZW.CountGame.counts(f)).length")
            if n is not None: assert n == ev("()=>ZW.CountGame.ans"), 'count mismatch'
            if ty not in types:
                types.add(ty)
                if ty != 'more':   # mitzählen durch Antippen
                    f = ev("()=>{const f=ZW.CountGame.flies[0].find(f=>ZW.CountGame.counts(f));return [f.x,f.y]}"); tap(*f); time.sleep(0.2); assert ev("()=>ZW.CountGame.marks===1")
                time.sleep(0.3); (lambda n: None)('count_L%d_%s' % (lv, ty))
            if ty == 'more':
                j = ev("()=>{const J=ZW.CountGame.jars()[ZW.CountGame.ans];return [J.x,J.y]}"); tap(*j)
            else:
                o = ev("()=>{const G=ZW.CountGame,L=G.layout();return L.opts[G.opts.indexOf(G.ans)]}"); tap(o['x'], o['y'])
            wait("()=>ZW.CountGame.state==='right'||ZW.CountGame.winT>=0", 5); time.sleep(0.2)
        print('  count L%d ok %s' % (lv, sorted(types))); scene('World')
    def memo_game(lv):
        assert ev("()=>ZW.MemoryGame.lv") == lv; first = True
        while not ev("()=>ZW.MemoryGame.winT>=0"):
            wait("()=>ZW.MemoryGame.lock<=0&&ZW.MemoryGame.sel.length===0||ZW.MemoryGame.winT>=0")
            if ev("()=>ZW.MemoryGame.winT>=0"): break
            pr = ev("()=>{const G=ZW.MemoryGame,L=G.layout();const a=G.cards.findIndex(c=>!c.done);const b=G.cards.findIndex((c,i)=>i!==a&&!c.done&&c.pic===G.cards[a].pic);const w=G.cards.findIndex((c,i)=>i!==a&&!c.done&&c.pic!==G.cards[a].pic);return [L.pos[a],L.pos[b],w>=0?L.pos[w]:null]}")
            if first and pr[2]:   # erst ein falsches Paar
                tap(pr[0]['x'], pr[0]['y']); time.sleep(0.15); tap(pr[2]['x'], pr[2]['y']); time.sleep(0.35); (lambda n: None)('memo_L%d' % lv); first = False
                wait("()=>ZW.MemoryGame.sel.length===0", 5); continue
            tap(pr[0]['x'], pr[0]['y']); time.sleep(0.12); tap(pr[1]['x'], pr[1]['y']); time.sleep(0.3)
        print('  memory L%d ok' % lv); scene('World')

    def size_game(lv):
        assert ev("()=>ZW.SizeGame.lv") == lv; seen=set()
        while not ev("()=>ZW.SizeGame.winT>=0"):
            wait("()=>ZW.SizeGame.state==='play'||ZW.SizeGame.winT>=0")
            if ev("()=>ZW.SizeGame.winT>=0"): break
            k = ev("()=>ZW.SizeGame.plan[ZW.SizeGame.round]")
            if k not in seen:
                seen.add(k); time.sleep(0.4)
                w = ev("()=>{const G=ZW.SizeGame,i=G.order[G.order.length-1],p=G.pos(G.clouds[i]);return [p.x,p.y]}"); tap(*w); time.sleep(0.2)
                assert ev("()=>ZW.SizeGame.next===0"), 'wrong pick accepted'
                (lambda n: None)('size_L%d_%d' % (lv, k))
            while ev("()=>ZW.SizeGame.state==='play'"):
                q = ev("()=>{const G=ZW.SizeGame,c=G.clouds[G.order[G.next]],p=G.pos(c);return [p.x,p.y]}"); tap(*q); time.sleep(0.15)
            time.sleep(0.2)
        print('  size L%d ok' % lv, sorted(seen)); scene('World')
    def melody_game(lv):
        assert ev("()=>ZW.MelodyGame.lv") == lv; first = True
        while not ev("()=>ZW.MelodyGame.winT>=0"):
            wait("()=>ZW.MelodyGame.state==='you'||ZW.MelodyGame.winT>=0", 30)
            if ev("()=>ZW.MelodyGame.winT>=0"): break
            S = ev("()=>ZW.MelodyGame.stars().map(s=>[s.x,s.y])"); seq = ev("()=>ZW.MelodyGame.seq")
            if first:
                (lambda n: None)('melody_L%d' % lv); first = False
                tap(*S[(seq[0] + 1) % len(S)]); time.sleep(0.2); assert ev("()=>ZW.MelodyGame.state==='listen'"), 'wrong note not replayed'; continue
            for i in seq: tap(*S[i]); time.sleep(0.12)
            wait("()=>ZW.MelodyGame.state==='right'||ZW.MelodyGame.winT>=0", 5)
        print('  melody L%d ok' % lv); scene('World')

    # ---------- Hilfen für den Gesamtdurchlauf ----------
    SPEECH_BAD = []
    def hook_voice():
        ev(r"""()=>{if(window.__vh)return;window.__vh=1;window.__badSpeech=[];const V=ZW.Voice,o=V.say.bind(V);V.say=(k,opt={})=>{const e=SPEECH[k];if(!e)window.__badSpeech.push('missing '+k);else{const pl=ZW.Save.data.player,vars=Object.assign({name:ZW.Save.data.name||'x',spieler:(pl&&pl.name)||'du'},opt.vars||{});const ts=Array.isArray(e.text)?e.text:[e.text];for(const t of ts){const r=t.replace(/\{(\w+)\}/g,(m,kk)=>vars[kk]!=null?vars[kk]:m);if(/\{\w+\}/.test(r))window.__badSpeech.push('placeholder '+k+': '+r)}}return o(k,opt)}}""")
    def solve(game, lv=None):
        scene(game); lv = ev("()=>ZW.%s.lv" % game) if lv is None else lv
        {'OwlGame': owl, 'FoxGame': fox, 'FrogGame': frog, 'DragonGame': dragon, 'ReadGame': read, 'MathGame': math, 'CountGame': count_game, 'MemoryGame': memo_game, 'SizeGame': size_game, 'MelodyGame': melody_game}[game](lv)
        in_world(); settle(); print('   %s L%d gewonnen' % (game, lv))
    def cur(): return ev("()=>{for(const k in ZW) if(ZW[k]===ZW.Game.scene) return k}")
    def talk_any(id, choice=None):   # ansprechen; startet evtl. Geschichte und danach ein Minispiel
        if id == 'dragon':
            D = ev("()=>[ZW.World.dragon.x,ZW.World.dragon.y]"); tp(D[0] - 130, D[1] + 80); tap(*world_pos(D[0], D[1] - 60))
        else: tap_npc(id)
        wait("()=>!!ZW.World.dlg||ZW.Game.pending||ZW.Game.scene!==ZW.World", 15); dialog(choice); time.sleep(0.6)
        c = cur(); return c if c != 'World' else None
    def play_npc(id):   # Figur ansprechen, bis ihr Minispiel läuft, dann lösen
        for _ in range(4):
            g = talk_any(id)
            if g and g.endswith('Game'): solve(g); return
            settle()
        raise Exception('kein Spiel bei ' + id)
    def goal():
        return ev("()=>{const W=ZW.World,G=W.goalNow();return G?[G.ids.filter(i=>ZW.Save.data.crystals[i]).length,G.ids.length]:null}")
    def check_hint():   # Hinweis-Knopf antippen: Ziel muss erreichbar sein
        h = ev("()=>ZW.World.hud().hint"); tap(h['x'], h['y']); time.sleep(0.3)
        t = ev("()=>{const W=ZW.World;if(!W.hint)return null;const t=W.hint.target,k=W.nearFree(t.x,t.y);return [t.x,t.y,!!W.findPath(W.T.x,W.T.y,(k%W.cols+.5)*20,((k/W.cols|0)+.5)*20)||t.pad||Math.hypot(t.x-W.T.x,t.y-W.T.y)<80]}") if ev("()=>typeof ZW.World.findPath==='function'") else ev("()=>{const W=ZW.World;return W.hint?[W.hint.target.x,W.hint.target.y,!!(W.hint.path&&W.hint.path.length)||W.hint.target.pad]:null}")
        ev("()=>{ZW.World.hint=null}"); return t
    def quest_flow(id):   # Auftrag annehmen und mit echten Tipp-Eingaben erledigen
        S = lambda e: ev(e)
        talk_any(id, 'heart'); settle()
        q = ev("(id)=>JSON.stringify(QUESTS[id])", id); import json; q = json.loads(q)
        st = lambda: json.loads(ev("(id)=>JSON.stringify(ZW.World.qs(id))", id))
        if q['type'] == 'collect' and q.get('hide') == 'bush':
            for _ in range(12):
                if ev("(id)=>ZW.World.questReady(id)", id): break
                s = st(); bi = s.get('cur') if q.get('seq') else [it['bush'] for it in s['items'] if not it['got']][0]
                b = ev("(i)=>[ZW.World.bushes[i].x,ZW.World.bushes[i].y]", bi); tp(b[0] - 90, b[1] + 70); tap(*world_pos(b[0], b[1] - 18)); time.sleep(0.4); settle(); time.sleep(2.6 if q.get('seq') else 0.3)
        elif q['type'] == 'collect' and q.get('hide') in ('tree', 'rock'):
            for i in range(q['n']):
                if q['hide'] == 'tree': t = ev("(i)=>{const W=ZW.World,tr=W.trees[W.qs('%s').items[i].tree];return [tr.x,tr.y,tr.y-80*tr.s]}" % id, i)
                else: t = ev("(i)=>{const W=ZW.World,r=W.rocks[W.qs('%s').items[i].rock];return [r.x,r.y,r.y-r.r*0.45]}" % id, i)
                tp(t[0] - 110, t[1] + 80); tap(*world_pos(t[0], t[2])); time.sleep(0.3)
                it = ev("(i)=>{const it=ZW.World.qs('%s').items[i];return [it.x,it.y,it.got]}" % id, i)
                if not it[2]: tap(*world_pos(it[0], it[1] - 12))
                wait("()=>ZW.World.qs('%s').items[%d].got" % (id, i), 12)
        elif q['type'] == 'collect':
            for i in range(len(st()['items'])):
                it = st()['items'][i]
                if it['got']: continue
                tp(it['x'] + 20, it['y'] + 110); tap(*world_pos(it['x'], it['y'] - 12)); wait("()=>ZW.World.qs('%s').items[%d].got" % (id, i), 12); time.sleep(0.3)
        elif q['type'] == 'sequence':
            spots = q.get('spots') or ev("()=>BEE_FLOWERS")
            for col in st()['order']:
                f = [f for f in spots if f['c'] == col][0]; tp(f['x'] - 90, f['y'] + 80); tap(*world_pos(f['x'], f['y'] - 40)); wait("(1)&&!ZW.World.T.path", 10); time.sleep(0.6)
        elif q['type'] == 'deliver':
            time.sleep(1.5); settle()
            if ev("(id)=>ZW.World.qs(id).s==='done'", id): print('   Auftrag %s sofort erledigt (Gegenstand war schon da)' % id); return
        elif q['type'] == 'errand':
            talk_any(q['to']); settle()
        settle(); assert ev("(id)=>ZW.World.questReady(id)", id), 'Auftrag nicht fertig: ' + id
        talk_any(id); settle(); assert ev("(id)=>ZW.World.qs(id).s==='done'", id); print('   Auftrag %s erledigt' % id)

    def walk(xt, yt, until=None, t=40):   # echtes Gehen: immer auf einen sichtbaren Punkt Richtung Ziel tippen
        end = time.time() + t
        while time.time() < end:
            if until and ev(until): return
            T = ev("()=>[ZW.World.T.x,ZW.World.T.y]")
            if not until and abs(T[0] - xt) + abs(T[1] - yt) < 50: return
            sx, sy = world_pos(xt, yt); vw, vh = ev("()=>[VW,VH]")
            cx, cy = world_pos(*T)
            if not (60 < sx < vw - 60 and 120 < sy < vh - 60):
                k = 1.0
                for _ in range(20):
                    k *= 0.8; sx2, sy2 = cx + (sx - cx) * k, cy + (sy - cy) * k
                    if 60 < sx2 < vw - 60 and 120 < sy2 < vh - 60: break
                sx, sy = sx2, sy2
            tap(sx, sy); time.sleep(0.4); wait("()=>!ZW.World.T.path||ZW.World.T.path.length===0", 15); time.sleep(0.2)
        raise Exception('walk timeout %s %s' % (xt, yt))
    # ---------- 1. Neues Spiel wie ein Kind ----------
    page.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))); time.sleep(0.5); ev("()=>{localStorage.clear();ZW.Save.reset();ZW.Game.go(ZW.StartScene,{})}"); time.sleep(0.9); hook_voice()
    s = ev("()=>ZW.StartScene.btn()"); tap(s['x'], s['y']); scene('CharScene')
    D = ev("()=>{const L=ZW.CharScene.layout();return {nb:L.nameBox,ok:L.ok,cat:L.cats[1],o:L.opt(3)}}")
    tap(D['cat']['x'], D['cat']['y']); time.sleep(0.2); tap(D['o']['x'], D['o']['y']); time.sleep(0.2)
    tap(D['nb']['x'], D['nb']['y']); time.sleep(0.3); page.keyboard.type('Lina'); tap(D['ok']['x'] - 300, D['ok']['y'] - 100); time.sleep(0.3); tap(D['ok']['x'], D['ok']['y'])
    scene('NamingScene'); time.sleep(1.2); L = ev("()=>ZW.NamingScene.layout()"); tap(L['btns'][1]['x'], L['btns'][1]['y']); time.sleep(0.3); tap(L['ok']['x'], L['ok']['y'])
    scene('IntroScene'); print('1 Figur, Name, Einhorn ok')
    for i in range(6): time.sleep(0.9); N = ev("()=>ZW.IntroScene.nextBtn()"); tap(N['x'], N['y'])
    scene('World'); assert ev("()=>ZW.Save.data.introSeen&&ZW.Save.data.player.name==='Lina'"); print('2 Vorgeschichte ok, Welt erreicht')
    print('   Hinweis am Start:', check_hint(), 'Ziel', goal())
    # ---------- 2. Kapitel 1: Zauberwald ----------
    play_npc('owl')
    for id in ['fox', 'frog']: play_npc(id)
    print('   Ziel', goal(), 'Hinweis', check_hint())
    play_npc('dragon')
    print('   Ziel', goal())
    for _ in range(3):
        if ev("()=>ZW.Save.data.story>=3"): break
        st = ev("()=>{const s=ZW.World.storyStep();return s&&s.npc}"); print('   Geschichte bei', st)
        if st: talk_any(st); settle()
        else: break
    assert ev("()=>ZW.Save.data.story===3&&ZW.World.gateOpen"), 'Tor nicht offen'
    # Nebenaufgaben Wald (Lesen & Rechnen sind an)
    for id in ['duck', 'bee', 'bear', 'mole', 'bunny']: quest_flow(id)
    play_npc('snail'); quest_flow('snail'); play_npc('squirrel'); quest_flow('squirrel')
    print('3 Kapitel 1 + 7 Waldaufträge ok'); open('/tmp/save_ch1.json','w').write(ev("()=>JSON.stringify(ZW.Save.data)"))
    # ---------- 3. Pilzdorf: durchs Tor laufen (echtes Gehen) ----------
    tp(1500, 3300); walk(1500, 3820, "()=>ZW.World.T.y>3700"); time.sleep(0.5); assert ev("()=>ZW.World.area==='dorf'")
    play_npc('mouse'); play_npc('hedgehog')
    for _ in range(3):
        if ev("()=>ZW.Save.data.story>=5"): break
        st = ev("()=>{const s=ZW.World.storyStep();return s&&s.npc}")
        if st: talk_any(st); settle()
    assert ev("()=>ZW.Save.data.wings"), 'keine Flügel'
    for id in ['mouse', 'hedgehog', 'turtle', 'badger', 'kitten']: quest_flow(id)
    print('4 Pilzdorf + 5 Dorfaufträge ok')
    # ---------- 4. Wolkeninseln: Startplatz antippen ----------
    tp(5200, 1650); walk(5390, 1650, "()=>!!ZW.World.ev"); wait("()=>!ZW.World.ev&&ZW.World.T.x>5700", 15); settle()
    play_npc('sheep'); play_npc('bird')
    for _ in range(3):
        if ev("()=>ZW.Save.data.story>=7"): break
        st = ev("()=>{const s=ZW.World.storyStep();return s&&s.npc}")
        if st: talk_any(st); settle()
    assert ev("()=>ZW.Save.data.story===7")
    for id in ['sheep', 'puff', 'flora']: quest_flow(id)
    print('5 Wolkeninseln + 3 Aufträge ok')
    tp(6050, 1660); walk(5900, 1660, "()=>!!ZW.World.ev"); wait("()=>!ZW.World.ev&&ZW.World.T.x<5600", 15); settle()
    # ---------- 5. Drachenberg-Aufträge, Finale ----------
    for id in ['goat', 'marmot']: quest_flow(id)
    print('   Hinweis vor Finale:', check_hint())
    talk_any('dragon'); settle(); assert ev("()=>ZW.Save.data.story===8")
    wait("()=>ZW.World.dragon.mode==='visit'", 30); settle()
    g = talk_any('dragon'); assert g == 'FinaleScene', g
    scene('FinaleScene')
    for i in range(8): q = ev("(i)=>{const p=ZW.FinaleScene.pieces[i],t=ZW.FinaleScene.t;return [p.x,p.y+Math.sin(t*2+p.ph)*8]}", i); tap(*q); time.sleep(0.25)
    wait("()=>ZW.FinaleScene.phase==='fest'", 20); tap(300, 100); wait("()=>ZW.FinaleScene.phase==='cert'", 20); time.sleep(1); shot('cert')
    h = ev("()=>ZW.FinaleScene.homeBtn()"); tap(h['x'], h['y']); scene('World'); settle(); assert ev("()=>ZW.Save.data.story===9")
    print('6 Finale + Urkunde ok')
    # ---------- 6. Nach dem Finale ----------
    print('   Fortschritt', ev("()=>JSON.stringify(ZW.World.progress())"))
    assert ev("()=>{const P=ZW.World.progress();return P.qDone===P.qAll}"), 'nicht alle Aufträge'
    tp(1500, 3300); walk(1500, 3820, "()=>ZW.World.T.y>3700")
    tp(5200, 1650); walk(5390, 1650, "()=>!!ZW.World.ev"); wait("()=>!ZW.World.ev&&ZW.World.T.x>5700", 15); settle()
    pk = ev("()=>ZW.World.hud().pack"); tap(pk['x'], pk['y']); time.sleep(0.4); cb = ev("()=>ZW.World.packLayout().cert"); assert cb; tap(cb['x'], cb['y']); scene('FinaleScene'); h = ev("()=>ZW.FinaleScene.homeBtn()"); wait("()=>ZW.FinaleScene.phase==='cert'", 15); time.sleep(0.5); tap(h['x'], h['y']); scene('World')
    print('7 Rückreise, Urkunde im Rucksack ok')
    print('Sprache:', ev("()=>JSON.stringify(window.__badSpeech)"))
    print('loop errors:', ev("()=>window.__zwErrors||0"), 'errors:', errs)
    b.close()

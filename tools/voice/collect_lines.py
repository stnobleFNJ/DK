"""게임이 읽는 문장을 모아 tools/voice/lines.json 을 만든다.
1) 게임을 자동으로 마구 눌러 DK.speak에 들어온 글과 [듣기] 버튼의 글을 모으고
2) 게임 코드 안의 문장(따옴표 글)도 모은다.  3) extra_lines.json(조합 문장)도 더한다.
먼저 로컬 서버: python -m http.server 8034 --bind 127.0.0.1 --directory src
사용: python tools/voice/collect_lines.py [게임 ...]   (필요: playwright, Edge)"""
import asyncio, json, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
HERE = Path(__file__).parent; ROOT = HERE.parents[1]; SRC = ROOT / 'src'
BASE = 'http://127.0.0.1:8034/'
SECONDS, ROUNDS = 45, 2
INIT = r"""
window.__said=[];window.__voiceLog=(t,r)=>window.__said.push([t,r]);
const st=window.setTimeout;window.setTimeout=(f,ms,...a)=>st(f,Math.min((ms||0)/25,300),...a);
const si=window.setInterval;window.setInterval=(f,ms,...a)=>si(f,Math.max(4,(ms||0)/25),...a);
try{SpeechSynthesis.prototype.speak=function(u){st(()=>u.onend&&u.onend({}),5)}}catch(e){}
HTMLMediaElement.prototype.play=function(){st(()=>{try{this.dispatchEvent(new Event('ended'))}catch(e){}},20);return Promise.resolve()};
window.print=window.alert=()=>{};window.confirm=()=>true;window.open=()=>null;HTMLAnchorElement.prototype.click=()=>{};HTMLInputElement.prototype.showPicker=()=>{};
"""
MONKEY = r"""async sec=>{
 const end=Date.now()+sec*1000,seen=new Map(),sleep=ms=>new Promise(r=>requestAnimationFrame(()=>setTimeout(r,ms*25)));
 const scan=()=>document.querySelectorAll('[data-say]').forEach(b=>window.__said.push([b.dataset.say,'']));
 while(Date.now()<end){
  const dlg=document.querySelector('dialog[open]');if(dlg){dlg.close();}
  document.querySelectorAll('select').forEach(x=>{if(Math.random()<.3&&x.options.length){x.selectedIndex=Math.floor(Math.random()*x.options.length);x.dispatchEvent(new Event('change',{bubbles:true}))}});
  const els=[...document.querySelectorAll('button,[data-act],[role=button],label,input[type=radio],input[type=checkbox],.hot,[tabindex]')].filter(e=>!e.disabled&&e.getClientRects().length&&!e.closest('a[href]')&&e.type!=='file'&&!e.querySelector('input[type=file]')&&!/^(help|print|save)$/.test(e.dataset.act||''));
  if(!els.length){scan();await sleep(30);continue}
  let best=null,bw=-1;
  for(const e of els){const k=(e.dataset.act||'')+'|'+(e.dataset.i||'')+(e.dataset.v||'')+'|'+(e.textContent||e.getAttribute('aria-label')||'').slice(0,30);
   const n=seen.get(k)||0;let w=Math.random()/(1+n*.5);if(e.dataset.act==='home')w*=.05;if(w>bw){bw=w;best=[e,k]}}
  seen.set(best[1],(seen.get(best[1])||0)+1);
  try{best[0].dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));best[0].click()}catch(e){}
  await sleep(15+Math.random()*60);scan();
 }
 const u=new Map();window.__said.forEach(x=>u.set(x.join('\u0001'),x));return [...u.values()];
}"""

def literals(g):
    t = (SRC / 'games' / g / 'index.html').read_text(encoding='utf-8')
    out = []
    for js in re.findall(r'<script>(.*?)</script>', t, re.S):
        js = re.sub(r'^\s*//.*$|/\*.*?\*/', '', js, flags=re.M | re.S)
        for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", js):
            x = (m[1] or m[2] or '').replace("\\'", "'").replace('\\n', ' ')
            if 'data:' in x or '${' in x or not re.search('[가-힣]', x): continue
            if re.search(r'[.!?]$|(요|다|까)$', re.sub('<[^>]+>', '', x).strip()): out.append([re.sub('<[^>]+>', ' ', x), ''])
    return out

async def main(games):
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='msedge')
        sem = asyncio.Semaphore(8); rawf = HERE / 'raw.tmp.json'; res = json.loads(rawf.read_text(encoding='utf-8')) if rawf.exists() else {}
        async def one(g):
            async with sem:
                said = []
                for r in range(ROUNDS):
                    cx = await br.new_context(viewport={'width': 500, 'height': 950}); pg = await cx.new_page()
                    await pg.route('**/admin/**', lambda ro: ro.abort())
                    await pg.add_init_script(INIT); pg.on('pageerror', lambda e: print('  !', g, str(e)[:150]))
                    await pg.goto(BASE + f'games/{g}/index.html', wait_until='domcontentloaded'); await pg.wait_for_timeout(900)
                    try: said += await pg.evaluate(MONKEY, SECONDS)
                    except Exception as e: print('  x', g, str(e)[:120])
                    await cx.close()
                res[g] = said; print(g, len({a for a, _ in said}), flush=True)
        if '--reuse' in sys.argv: pass
        else: await asyncio.gather(*[one(g) for g in games])
        pg = await br.new_page(); await pg.goto(BASE + 'games/h-manage/index.html')
        f = HERE / 'lines.json'; old = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
        ex = HERE / 'extra_lines.json'; ex = json.loads(ex.read_text(encoding='utf-8')) if ex.exists() else {}
        (HERE / 'raw.tmp.json').write_text(json.dumps(res, ensure_ascii=False), encoding='utf-8')
        combos = (HERE / 'combos.js').read_text(encoding='utf-8')
        for g in games:
            lit = literals(g) if g != 'm7-3' else []
            pc = await br.new_page(); await pc.goto(BASE + f'games/{g}/index.html'); await pc.wait_for_timeout(500)
            said_txt = ' '.join(a for a, _ in res[g])
            tot = sorted(set(re.findall(r'(\d+)(?=(?:개|문제) 중)', said_txt)))
            await pc.evaluate("([t,said])=>{window.__tot=x=>t.includes(x.match(/^\\d+/)[0])&&said.includes(x.replace(/^\\d+/,'').match(/^\\D+/)[0]);window.urgentLine=x=>x.replace(/\\. /g,'! ').replace(/\\.$/,'!')}", [tot, said_txt])
            cb = []
            for name in ('*', g):
                try: cb += await pc.evaluate(f"(()=>{{const C={combos.split(chr(10),2)[2].rstrip()};const f=C['{name}'];return f?f():[]}})()")
                except Exception as e: sys.exit(f'조합 오류 {g}: {str(e)[:300]} — lines.json을 바꾸지 않고 멈췄습니다')
            await pc.close()
            allx = [list(x) for x in res[g] if not (g == 'm3-2' and '있을 때, ' in x[0])] + lit + [[x, ''] if isinstance(x, str) else x for x in ex.get(g, []) + cb]
            d = await pg.evaluate("a=>{const o={};a.forEach(([t,r])=>DK.voice.split(t).forEach(s=>{if(/[가-힣0-9]/.test(s)&&s.length<160)o[DK.voice.key(s,r)]=[s,r]}));return o}", allx)
            old[g] = dict(sorted(d.items(), key=lambda kv: kv[1]))
        f.write_text(json.dumps(old, ensure_ascii=False, indent=0), encoding='utf-8')
        await br.close()
    tot = {k for g in old.values() for k in g}
    print('문장', len(tot), '글자', sum(len(v[0]) for v in {k: v for g in old.values() for k, v in g.items()}.values()))

if __name__ == '__main__':
    gate = re.findall(r"href:'games/([^/]+)/", (SRC / 'index.html').read_text(encoding='utf-8'))
    asyncio.run(main([a for a in sys.argv[1:] if a[0] != '-'] or gate))

// 고른 것에 따라 달라지는 문장을 모두 만들어 낸다. collect_lines.py가 각 게임 화면 안에서 실행한다(게임의 상수를 그대로 쓴다).
// [글, role] 또는 글. 규칙을 바꾸면 게임 코드의 문장과 똑같이 맞춰야 한다.
({
'*':()=>[...Array.from({length:21},(_,r)=>[5,6,8,10,12,15,16,20].flatMap(t=>r<=t?[`${t}개 중 ${r}개 맞혔어요.`,`${t}개 중 ${r}개를 한 번에 맞혔어요.`,`${t}문제 중 ${r}개를 한 번에 맞혔어요.`,`${t}문제 중 ${r}개 맞혔어요.`,`${t}개 중에서 ${r}개를 맞혔어요.`]:[])).flat()].filter(x=>window.__tot(x)),
'm7-3':()=>S.flatMap(s=>s.cuts.flat().map(l=>[l[2]||l[1],l[0]])).concat(S.flatMap(s=>[s.rule,s.cuts[19][1][1]])),
'm-spend':()=>{const out=[];for(let k=1;k<=50;k++){out.push(`합계 ${won(k*1000)}이에요.`,`${won(k*1000)}이 남았어요.`)}for(let n=1;n<=16;n++)out.push(`장바구니에 ${n}개를 담았어요.`);
  CATS.forEach(c=>{const ps=PRODUCTS.filter(p=>p.cat===c.id),s=new Set();for(let a=0;a<=16;a++)for(let b=0;b<=16;b++){const t=ps[0].price*a+(ps[1]?ps[1].price*b:0);if(t&&t<=BUDGET)s.add(t)}s.forEach(t=>out.push(`${c.name}에 ${won(t)}을 썼어요.`))});
  PRODUCTS.forEach(p=>{const c=CATS.find(c=>c.id===p.cat);out.push(`${p.short} 담았어요.`,`${p.short}${DK.eun(p.short)} 어떤 소비일까요?`,`맞아요! ${p.short}${DK.eun(p.short)} ${c.name}${DK.ieyo(c.name)}.`)});return out},
'1-4':()=>{const out=[];DAYS.forEach(d=>{out.push(`${d[0]}요일, 오전과 오후 중에서 골라요.`);HALF.forEach(h=>PROGS.forEach(p=>out.push(`${d[0]}요일 ${h[0]}에 ${p.v}${DK.eul(p.v)} 골랐어요!`,`${d[0]}요일 ${h[0]}, ${p.v}.`)))});PROGS.forEach(p=>out.push(`${p.v}. ${p.a}. ${p.say}`));return out},
'4-1':()=>GEN.flatMap(x=>{const I=ITEMS[x.g],n=k=>I[k].map(v=>v[0]);return [x.v,...n('top'),...n('bottom'),...n('shoes'),...n('top').flatMap(a=>n('bottom').flatMap(b=>n('shoes').map(c=>`상의는 ${a}, 하의는 ${b}, 신발은 ${c}${DK.ieyo(c)}.`)))]}),
'm8-2':()=>Array.from({length:251},(_,i)=>`체질량지수는 ${(150+i)/10}이에요.`).concat(LV.flatMap(l=>[`${l.name}이에요. ${l.head} ${l.tip}`])),
'5-2':()=>{const out=[];for(let v=1;v<=6;v++)out.push(`${v}!`);Q.forEach((q,i)=>{const c=i+1;out.push(`${cname(c)}에 왔어요.`,cname(c),`${c}번 칸으로 돌아가요.`)});for(let k=1;k<=12;k++)out.push(`아직 남은 문제가 ${k}개 있어요.`);
  for(let p=1;p<=6;p++){out.push(`${p}번 사람 차례예요! 주사위를 굴려 보세요. 남은 문제를 풀어요.`,`${p}번 사람이 1등으로 도착!`,`${p}번 사람이 승리했어요.`,`${p}명`,`내 차례예요!`);for(let r=2;r<=6;r++)out.push(`${p}번 사람이 ${r}등으로 도착했어요!`)}return out},
'7-3':()=>{const out=[];for(let p=1;p<=4;p++){out.push(`${p}번 사람 차례예요!`,`${p}번 사람이 1등으로 도착!`,`${p}번 사람이 승리했어요.`,`${p}명`);}return out},
'm5-1':()=>{const out=[];for(let i=1;i<=40;i++)out.push(`${i}번 칸`,`${i}번 칸에 왔어요.`);for(let v=1;v<=6;v++)out.push(`${v}칸 가요`,`${v}!`);Object.values(T).forEach(t=>out.push(t.ok&&t.ok[1],t.no&&t.no[1],t.ok&&t.ok[0]));READ.forEach(r=>out.push(`${r} 승리!`,`${r}이 가장 먼저 도착했어요!`,`${r} 차례예요!`));Object.values(T).forEach(t=>out.push(t.text));return out.filter(Boolean)},
'm5-2':()=>{const out=[];for(let i=1;i<=40;i++)out.push(`${i}번 칸`,`${i}번 칸에 왔어요.`);for(let v=1;v<=6;v++)out.push(`${v}칸 가요`,`${v}!`);Object.values(T).forEach(t=>out.push(t.ok&&t.ok[1],t.no&&t.no[1],t.ok&&t.ok[0]));READ.forEach(r=>out.push(`${r} 승리!`,`${r}이 가장 먼저 도착했어요!`,`${r} 차례예요!`));Object.values(T).forEach(t=>out.push(t.text));return out.filter(Boolean)},
'm6-1':()=>Object.values(SERVICES).flatMap(s=>[`나에게 가장 필요한 서비스는 ${s.name}${DK.ieyo(s.name)}.`,...[1,2,3,4,5,6,7].flatMap(p=>[`${p}순위, ${s.name}.`,`공동 ${p}순위, ${s.name}.`])]),
'm6-2':()=>Object.values(TYPES).map(t=>`나에게 어울리는 주거유형은 「${t.name}」`),
'7-1':()=>Object.values(RESULT),
'2-1':()=>Q.flatMap(q=>{const K=DEF[q.kind];return [`찾았어요! 여기에 ${K.name}${DK.iga(K.name)} 쓰여 있어요.`,`${q.name}${DK.eun(q.name)} 날짜가 어디에 쓰여 있을까요?`,`${K.name}${DK.eun(K.name)} 언제까지예요?`,`맞아요! ${K.name}${DK.eun(K.name)} ${md(q.m,q.d)}까지예요.`,`오늘은 ${md(q.m,q.today)}이에요. ${q.name}, 먹어도 될까요?`,'정답은 먹을 수 있어요.','정답은 먹을 수 없어요.',why(q)]}),
'8-1b':()=>PL.map(p=>`${p.n}에 갈 때는 ${p.need.map(x=>IT[x]).join(', ')}${DK.eul(IT[p.need[p.need.length-1]])} 챙겨요.`).concat(['가방을 다 챙겼어요!',`가방 ${PL.length}개를 모두 챙겼어요!`]),
'h4-3':()=>[[urgentLine(ANSWER),'u'],[urgentLine(REPLY),'u'],'일','구'].concat(['0','2','3','4','5','6','7','8','별표','우물 정자'].map(d=>`${d}가 아니에요.`)),
'h3-1':()=>Array.from({length:30},(_,i)=>`내가 고른 도움은 모두 ${i+1}개예요.`),
'm-check':()=>ORDER.flatMap(o=>[0,1,2,3].map(n=>`${o.t}${DK.eun(o.t)} ${n+1}번째가 아니에요. 다시 골라 봐요.`)).concat(ORDER.map((o,n)=>`${n+1}번, ${o.t}.`)),
'm7-2':()=>Array.from({length:12},(_,i)=>`${i+1}번째 연락이에요.`),
'1-1':()=>KEYS.flatMap(k=>DATA[k].map(x=>say1(k,x.name))).concat(DATA.people.flatMap(p=>[intro({people:{win:p.name}},''),...DATA.activity.map(a=>intro({people:{win:p.name},activity:{win:a.name}},''))]),DATA.food.map(x=>intro({food:{win:x.name}},'')),DATA.place.map(x=>intro({place:{win:x.name}},'')),DATA.activity.map(x=>intro({activity:{win:x.name}},''))),
'1-2':()=>['5/18(월)','5/19(화)','5/21(목)','5/23(토)'].map(d=>read(d)+'.').concat(['괜찮아요, 다시 해 봐요!','맞아요!']),
'5-3b':()=>CASES.flatMap((c,k)=>[`상황 ${k+1}. ${c.desc} 나는 어떤 기분인가요?`,...c.feel.map((f,i)=>sayOf(c,i)),...c.feel.map(f=>'나는 '+f[0])]).concat(['일번 사람 차례예요.','이번 사람 차례예요.','상황판을 돌려 보세요.']),
'm3-2':()=>PLACES.flatMap(p=>PEOPLE.map(w=>`나는 ${p.v}에서 ${w.v}${DK.wa(w.v)} 있을 때.`)).concat(SITS.flatMap(s=>LEVELS.map(l=>`${s.v} 마음이 ${l.w} 힘들어요.`))),
'h5-2':()=>Q[0].opts.flatMap(w=>Q[2].opts.flatMap(h=>Q[1].opts.map(t=>`${w.at} ${h.v} ${t.v}.`))),
'm7-4':()=>Array.from({length:8},(_,i)=>[`7문제 중 ${i}개 맞혔어요.`,`12문제 중 ${i}개 맞혔어요.`,`12문제 중 ${i+5}개 맞혔어요.`]).flat(),
'm-disease':()=>D.map(q).concat(['나의 문진표가 완성됐어요! 모르는 것은 의사 선생님께 물어봐요.'])
})

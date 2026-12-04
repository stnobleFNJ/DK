/* 영상 QR 활동 공통: 들어오면 바로 영상 재생 → 끝까지 보면 「영상을 본 뒤 이야기 나누기」 질문이 열린다(12/04 기본 방식).
   각 게임 index.html에서 V={brand,eb,h1,intro,qs} 를 정하고 이 파일을 불러온다. 영상은 ./video.mp4, 표지는 ./poster.jpg
   video.mp4 가 아직 없으면 「영상 준비 중」 화면을 보여 준다(QR 주소를 미리 정해 두려고). 영상이 오면 파일만 넣고 qs 를 채우면 된다.
   DKV.play / DKV.watch 는 문진표 질병(m-disease)도 같이 쓴다. */
'use strict';
window.DKV={
  /* 소리를 켜고 자동 재생. 브라우저가 막으면 소리 없이 재생하고 「소리 켜기」 버튼을 띄운다 */
  play(v){
    v.play().catch(()=>{
      v.muted=true;
      v.play().then(()=>{
        const box=v.parentElement,b=document.createElement('button');
        b.className='unmute';b.type='button';b.textContent='🔊 소리 켜기';
        b.onclick=e=>{e.stopPropagation();v.muted=false;b.remove()};
        v.addEventListener('volumechange',()=>{if(!v.muted)b.remove()});
        box.append(b);
      }).catch(()=>{});
    });
  },
  /* 끝까지 봤는지: 실제로 재생된 시간이 영상 길이의 90% 이상이고 끝났을 때 onDone. 앞으로 건너뛰고 끝내면 onSkip */
  watch(v,onDone,onSkip){
    let last=0,played=0;
    v.addEventListener('timeupdate',()=>{const d=v.currentTime-last;if(d>0&&d<=1.5*Math.max(1,v.playbackRate))played+=d;last=v.currentTime});
    v.addEventListener('seeking',()=>{last=v.currentTime});
    v.addEventListener('ended',()=>{(!v.duration||played>=v.duration*.9?onDone:onSkip||(()=>{}))()});
  }
};
if(typeof V!=='undefined')(()=>{
  const root=document.getElementById('app');
  const LOCK='영상을 끝까지 보면 질문이 열려요',SKIP='영상을 건너뛰었어요. 끝까지 보면 질문이 열려요';
  let seen=false;
  const head=()=>`<section class="hero vhero"><span class="eb">${V.eb}</span><h1 class="h1">${V.h1}</h1></section>`;
  function ready(){
    DK.mount(root,`${DK.hbar(V.brand)}${head()}
    <div class="vbox"><video id="v" src="video.mp4" poster="poster.jpg" controls playsinline preload="auto"></video></div>
    <p class="vnote">소리를 켜고 봐요. 화면을 크게 보려면 영상 오른쪽 아래 ⛶ 를 눌러요.</p>
    <div class="talk${seen?'':' lock'}" id="talk"><h2>💬 영상을 본 뒤 이야기 나누기</h2>
      ${V.qs.length?`<ol>${V.qs.map((q,i)=>`<li><b>${i+1}</b><span>${DK.esc(q)}</span><button class="spk" data-say="${DK.esc(q)}" aria-label="질문 듣기">${DK.SPK}</button></li>`).join('')}</ol>`:'<p class="hint">이야기 나누기 질문은 선생님이 알려 줘요.</p>'}
      ${seen?'<p class="hint">선생님, 친구와 함께 이야기해 봐요. 정답은 영상 속에 있어요.</p>':`<p class="lk">${LOCK}</p>`}</div>
    <div class="acts two"><button class="btn sec" data-act="replay">↻ 다시 보기</button><button class="btn pri" data-act="done" ${seen?'':'disabled'}>다 이야기했어요 ✓</button></div>${DK.DKU}`,{
      home:ready,
      replay:()=>{const v=root.querySelector('#v');v.currentTime=0;DKV.play(v)},
      done:()=>{if(seen)finish()}
    });
    const v=root.querySelector('#v');
    DKV.play(v);
    DKV.watch(v,()=>{
      if(seen)return;seen=true;
      const t=root.querySelector('#talk');t.classList.remove('lock');
      const lk=t.querySelector('.lk');if(lk)lk.outerHTML='<p class="hint">선생님, 친구와 함께 이야기해 봐요. 정답은 영상 속에 있어요.</p>';
      root.querySelector('[data-act=done]').disabled=false;
      t.scrollIntoView({behavior:'smooth',block:'start'});
      DK.speak('영상을 본 뒤 이야기 나누기. '+V.qs.join(' '));
    },()=>{const lk=root.querySelector('#talk .lk');if(lk)lk.textContent=SKIP});
  }
  function finish(){
    DK.mount(root,`${DK.hbar(V.brand,true)}
    <div class="talk"><i class="stamp" style="background:var(--ok)">다 봤어요</i><h2>잘했어요!</h2><p style="margin:0 0 10px">영상을 보고 이야기를 나눴어요.</p>
      ${V.qs.length?`<ol>${V.qs.map((q,i)=>`<li><b>${i+1}</b><span>${DK.esc(q)}</span></li>`).join('')}</ol>`:''}</div>
    <div class="acts"><button class="btn sec" data-act="again">↻ 영상 다시 보기</button></div>${DK.DKU}`,{home:ready,again:ready});
    DK.done({video:true});
    DK.speak('잘했어요! 영상을 보고 이야기를 나눴어요.');
  }
  function soon(){
    DK.mount(root,`${DK.hbar(V.brand)}
    <section class="hero"><span class="eb">${V.eb}</span><h1 class="h1">${V.h1}</h1><p>${V.intro}</p></section>
    <div class="soon"><b>🎬</b><h2>영상을 만들고 있어요</h2><p>영상이 나오면 이 QR로 바로 볼 수 있어요.<br>조금만 기다려 주세요.</p></div>${DK.DKU}`,{});
  }
  // file:// 로 열었거나 확인이 안 되면 영상이 있다고 보고 연다
  fetch('video.mp4',{method:'HEAD',cache:'no-store'}).then(r=>r.ok&&!/html/.test(r.headers.get('content-type')||'')?ready():soon()).catch(ready);
})();

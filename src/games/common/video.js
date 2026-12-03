/* 영상 QR 활동 공통: 영상 보기 → 「영상을 본 뒤 이야기 나누기」 질문.
   각 게임 index.html에서 V={brand,eb,h1,intro,qs} 를 정하고 이 파일을 불러온다. 영상은 ./video.mp4, 표지는 ./poster.jpg */
'use strict';
(()=>{
  const root=document.getElementById('app');
  let seen=false;
  function home(){
    DK.mount(root,`${DK.hbar(V.brand)}
    <section class="hero"><span class="eb">${V.eb}</span><h1 class="h1">${V.h1}</h1><p>${V.intro}</p></section>
    <div class="photo tilt-l" style="margin-top:16px"><i class="tp"></i><span class="cp" style="aspect-ratio:16/9"><img src="poster.jpg" alt=""></span><span class="ct">영상을 보고 이야기 나누기<small>영상을 다 보면 질문 ${V.qs.length}개가 나와요</small></span></div>
    <div class="acts"><button class="btn pri" data-act="start">▶ 영상 보기</button><button class="btn sec" data-say="${DK.esc(V.intro)}">🔊 듣기</button></div>${DK.DKU}`,{start:watch});
  }
  function watch(){
    DK.mount(root,`${DK.hbar(V.brand,true)}
    <div class="vbox"><video id="v" src="video.mp4" poster="poster.jpg" controls playsinline preload="metadata"></video></div>
    <p class="vnote">소리를 켜고 봐요. 화면을 크게 보려면 영상 오른쪽 아래 ⛶ 를 눌러요.</p>
    <div class="talk${seen?'':' lock'}" id="talk"><h2>💬 영상을 본 뒤 이야기 나누기</h2>
      <ol>${V.qs.map((q,i)=>`<li><b>${i+1}</b><span>${DK.esc(q)}</span><button class="spk" data-say="${DK.esc(q)}" aria-label="질문 듣기">${DK.SPK}</button></li>`).join('')}</ol>
      ${seen?'<p class="hint">선생님, 친구와 함께 이야기해 봐요. 정답은 영상 속에 있어요.</p>':'<p class="lk">영상을 다 보면 질문이 열려요</p>'}</div>
    <div class="acts two"><button class="btn sec" data-act="replay">↻ 다시 보기</button><button class="btn pri" data-act="done">${seen?'다 이야기했어요 ✓':'질문 먼저 보기'}</button></div>${DK.DKU}`,{
      home,
      replay:()=>{const v=root.querySelector('#v');v.currentTime=0;v.play().catch(()=>{})},
      done:()=>{if(!seen){seen=true;watch();root.querySelector('#talk').scrollIntoView({behavior:'smooth',block:'start'});return}finish()}
    });
    const v=root.querySelector('#v');
    v.play().catch(()=>{});
    v.addEventListener('ended',()=>{if(seen)return;seen=true;const t=root.querySelector('#talk');t.classList.remove('lock');const lk=t.querySelector('.lk');if(lk)lk.outerHTML='<p class="hint">선생님, 친구와 함께 이야기해 봐요. 정답은 영상 속에 있어요.</p>';root.querySelector('[data-act=done]').textContent='다 이야기했어요 ✓';t.scrollIntoView({behavior:'smooth',block:'start'});DK.speak('영상을 본 뒤 이야기 나누기. '+V.qs.join(' '))});
  }
  function finish(){
    DK.mount(root,`${DK.hbar(V.brand,true)}
    <div class="talk"><i class="stamp" style="background:var(--ok)">다 봤어요</i><h2>잘했어요!</h2><p style="margin:0 0 10px">영상을 보고 이야기를 나눴어요.</p>
      <ol>${V.qs.map((q,i)=>`<li><b>${i+1}</b><span>${DK.esc(q)}</span></li>`).join('')}</ol></div>
    <div class="acts two"><button class="btn sec" data-act="again">↻ 영상 다시 보기</button><button class="btn line" data-act="home">처음으로</button></div>${DK.DKU}`,{home,again:watch});
    DK.done({video:true});
    DK.speak('잘했어요! 영상을 보고 이야기를 나눴어요.');
  }
  home();
})();

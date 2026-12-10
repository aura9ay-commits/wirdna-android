<script>
if('serviceWorker' in navigator&&location.protocol==='https:'){
  let clicked=false;
  const show=w=>{window.__wUpd=w;const b=document.getElementById('updBar');if(b)b.classList.remove('hide')};
  navigator.serviceWorker.register('sw.js').then(reg=>{
    if(reg.waiting&&navigator.serviceWorker.controller)show(reg.waiting);
    reg.addEventListener('updatefound',()=>{const w=reg.installing;if(w)w.addEventListener('statechange',()=>{if(w.state==='installed'&&navigator.serviceWorker.controller)show(w)})});
    setInterval(()=>reg.update().catch(()=>{}),30*60000);
    document.addEventListener('visibilitychange',()=>{if(!document.hidden)reg.update().catch(()=>{})});
  }).catch(()=>{});
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(clicked){clicked=false;location.reload()}});
  document.addEventListener('click',e=>{
    if(e.target.closest('#updGo')){clicked=true;const b=document.getElementById('updGo');b.textContent='جاري التحديث…';if(window.__wUpd)window.__wUpd.postMessage('skip');setTimeout(()=>location.reload(),4000)}
    if(e.target.closest('#updLater'))document.getElementById('updBar').classList.add('hide');
  });
}
</script>

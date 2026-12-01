(function(){
  var status=document.getElementById('copy-status');
  function legacyCopy(text){
    var t=document.createElement('textarea');
    t.value=text;t.setAttribute('readonly','');t.style.cssText='position:fixed;top:0;left:0;opacity:0';
    document.body.appendChild(t);t.select();
    var ok=false;try{ok=document.execCommand('copy')}catch(e){}
    document.body.removeChild(t);return ok;
  }
  function copy(text){
    if(navigator.clipboard&&window.isSecureContext){
      return navigator.clipboard.writeText(text).then(function(){return true},function(){return legacyCopy(text)});
    }
    return Promise.resolve(legacyCopy(text));
  }
  document.querySelectorAll('[data-copy]').forEach(function(box){
    var code=box.querySelector('code'),b=document.createElement('button'),timer;
    b.type='button';b.textContent='Copy';
    b.setAttribute('aria-label','Copy '+(box.querySelector('pre').getAttribute('aria-label')||'code').toLowerCase());
    b.addEventListener('click',function(){
      copy(code.textContent).then(function(ok){
        b.textContent=ok?'Copied':'Copy failed';
        b.dataset.state=ok?'done':'fail';
        status.textContent=ok?'Copied to clipboard.':'Copy failed. Select the text and copy it manually.';
        clearTimeout(timer);
        timer=setTimeout(function(){b.textContent='Copy';delete b.dataset.state;status.textContent=''},2000);
      });
    });
    box.appendChild(b);
  });

  var links=[].slice.call(document.querySelectorAll('.toc a'));
  if('IntersectionObserver' in window&&links.length){
    var map={};links.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){
        if(e.isIntersecting){links.forEach(function(a){a.removeAttribute('aria-current')});map[e.target.id].setAttribute('aria-current','true')}
      });
    },{rootMargin:'-20% 0px -70% 0px'});
    Object.keys(map).forEach(function(id){var el=document.getElementById(id);if(el)io.observe(el)});
  }
})();

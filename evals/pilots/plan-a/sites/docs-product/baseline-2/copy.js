(function(){
  var live=document.getElementById('copy-status');
  function fallback(text){
    var t=document.createElement('textarea');t.value=text;t.setAttribute('readonly','');
    t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();
    var ok=false;try{ok=document.execCommand('copy')}catch(e){}
    document.body.removeChild(t);return ok;
  }
  function copy(text){
    if(navigator.clipboard&&window.isSecureContext){
      return navigator.clipboard.writeText(text).then(function(){return true},function(){return fallback(text)});
    }
    return Promise.resolve(fallback(text));
  }
  document.querySelectorAll('.code[data-copy]').forEach(function(box){
    var pre=box.querySelector('pre');
    var b=document.createElement('button');
    b.type='button';b.className='copy';b.textContent='Copy';
    b.setAttribute('aria-label','Copy '+(box.getAttribute('data-copy')||'code')+' to clipboard');
    box.classList.add('has-btn');box.appendChild(b);
    var timer;
    b.addEventListener('click',function(){
      copy(pre.innerText.replace(/\n$/,'')).then(function(ok){
        b.textContent=ok?'Copied':'Copy failed';
        b.dataset.state=ok?'copied':'failed';
        if(live)live.textContent=ok?'Copied to clipboard':'Copy failed. Select the text and copy it manually.';
        clearTimeout(timer);
        timer=setTimeout(function(){b.textContent='Copy';delete b.dataset.state;if(live)live.textContent=''},2000);
      });
    });
  });
})();

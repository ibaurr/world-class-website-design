(function(){
  var doc=document.documentElement;
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(!reduce && 'IntersectionObserver' in window) doc.classList.add('js');

  var plates=[].slice.call(document.querySelectorAll('.plate'));
  var rings=[].slice.call(document.querySelectorAll('.g-ring'));
  var n=document.getElementById('gauge-n'), nm=document.getElementById('gauge-name');
  function setActive(p){
    rings.forEach(function(r){r.classList.toggle('on',r.id==='ring-'+p.dataset.ring)});
    n.textContent='0'+p.dataset.ring; nm.textContent=p.dataset.name;
  }
  setActive(plates[0]);
  if('IntersectionObserver' in window){
    var seen=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('seen');seen.unobserve(e.target)}})},{threshold:.15});
    plates.forEach(function(p){seen.observe(p)});
    var act=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)setActive(e.target)})},{rootMargin:'-45% 0px -45% 0px'});
    plates.forEach(function(p){act.observe(p)});
  }

  // Northlight timeline illustration
  var s=document.getElementById('scrub'), ticks=[].slice.call(document.querySelectorAll('.tick'));
  function scrub(){var v=+s.value;ticks.forEach(function(t,i){t.classList.toggle('on',i===v);t.classList.toggle('near',Math.abs(i-v)===1)})}
  s.addEventListener('input',scrub);scrub();

  // Copy email (progressive enhancement)
  var b=document.getElementById('copy'), st=document.getElementById('copy-status');
  if(b && navigator.clipboard){
    b.hidden=false;
    b.addEventListener('click',function(){
      navigator.clipboard.writeText('hello@hollowoak.example').then(function(){
        st.textContent='Address copied.';b.textContent='Copied';
        setTimeout(function(){b.textContent='Copy address';st.textContent=''},2500);
      },function(){st.textContent='Could not copy. The address is shown above.'});
    });
  }
})();

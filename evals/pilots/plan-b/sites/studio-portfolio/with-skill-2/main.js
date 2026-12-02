(function(){
  var reduce = matchMedia('(prefers-reduced-motion: reduce)');
  // estuary text lines (decorative, built here to keep markup short)
  var g = document.getElementById('lines'), ns='http://www.w3.org/2000/svg', s='';
  if(g){
    var seed=7; function r(){seed=(seed*9301+49297)%233280;return seed/233280}
    [[210,150],[650,150]].forEach(function(c,pi){
      for(var i=0;i<22;i++){
        var w=pi&&i>14?60+r()*40:150+r()*30; if(i===9||i===17)w*=.45;
        s+='<rect x="'+(pi?640-0:230)+'" y="'+(70+i*18)+'" width="'+w+'" height="3" rx="1.5" opacity=".85"/>';
      }
    });
    g.innerHTML=s;
  }
  // gauge + plate reveal
  var plates=[].slice.call(document.querySelectorAll('.plate'));
  var rings=[].slice.call(document.querySelectorAll('.g-ring'));
  var links=[].slice.call(document.querySelectorAll('.gauge a'));
  function setActive(n){
    rings.forEach(function(el){el.classList.toggle('on',el.dataset.ring==n)});
    links.forEach(function(a){ if(a.dataset['for']==n) a.setAttribute('aria-current','true'); else a.removeAttribute('aria-current'); });
  }
  setActive(1);
  if('IntersectionObserver' in window){
    var seen=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)e.target.classList.add('in')})},{threshold:.08});
    plates.forEach(function(p){seen.observe(p)});
    var act=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)setActive(e.target.dataset.ring)})},{rootMargin:'-35% 0px -55% 0px'});
    plates.forEach(function(p){act.observe(p)});
  } else plates.forEach(function(p){p.classList.add('in')});
  // slow turn of the hero rings with scroll
  var rg=document.querySelector('.hero__rings'), tick=false;
  function turn(){tick=false; if(reduce.matches||!rg)return; var y=Math.min(scrollY,1400); rg.style.transform='rotate('+(y*0.025)+'deg) scale('+(1+y*0.00018)+')'}
  addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(turn)}},{passive:true});
  // northlight timeline
  var tl=document.getElementById('tl'), fr=document.getElementById('frames'), out=document.getElementById('tl-out'), stage=document.getElementById('stage');
  if(tl&&fr){
    for(var i=1;i<=12;i++){fr.appendChild(document.createElement('li'))}
    var upd=function(){var v=+tl.value;[].forEach.call(fr.children,function(li,k){li.classList.toggle('on',k===v-1)});
      out.textContent='Frame '+v+' of 12'; stage.style.setProperty('--x',((v-.5)/12*100)+'%');
      stage.querySelector('.north__beam').style.clipPath='inset(0 '+(100-v/12*100)+'% 0 0)'};
    tl.addEventListener('input',upd); upd();
  }
  // copy email
  var b=document.getElementById('copy'), m=document.getElementById('copy-msg');
  if(b){b.addEventListener('click',function(){
    var t='hello@hollowoak.example';
    var done=function(ok){m.textContent=ok?'Copied. hello@hollowoak.example is on your clipboard.':'Could not copy. Select the address above instead.'};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(function(){done(true)},function(){done(false)})}else done(false);
  })}
})();

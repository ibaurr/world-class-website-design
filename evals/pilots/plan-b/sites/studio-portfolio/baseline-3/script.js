(function(){
  document.documentElement.classList.add('js');
  // stagger ring draw-in
  document.querySelectorAll('.rings .ring').forEach(function(r,i){
    r.style.setProperty('--i',i);
    r.setAttribute('pathLength','1');
  });
  // link ring <-> legend highlighting
  var pairs=document.querySelectorAll('[data-p]');
  function set(p,on){pairs.forEach(function(el){if(el.dataset.p===p)el.classList.toggle('on',on)})}
  pairs.forEach(function(el){
    ['mouseenter','focus'].forEach(function(e){el.addEventListener(e,function(){set(el.dataset.p,true)})});
    ['mouseleave','blur'].forEach(function(e){el.addEventListener(e,function(){set(el.dataset.p,false)})});
  });
  // reveal projects on scroll
  var items=document.querySelectorAll('.project,.serv-list li');
  items.forEach(function(el){el.classList.add('reveal')});
  if(!('IntersectionObserver' in window)){items.forEach(function(el){el.classList.add('in')});return}
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.15});
  items.forEach(function(el){io.observe(el)});
  // anchored targets must be visible even if not yet intersected
  addEventListener('hashchange',function(){var t=document.querySelector(location.hash);if(t)t.classList.add('in')});
})();

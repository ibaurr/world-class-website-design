(function(){
  var NS='http://www.w3.org/2000/svg';
  function el(n,a){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);return e;}
  // Tree rings: wobbly closed paths with a seeded pseudo-random so the shape is stable.
  var g=document.getElementById('ringGroup');
  if(g){
    var seed=7;function rnd(){seed=(seed*16807)%2147483647;return seed/2147483647;}
    g.textContent='';
    for(var i=0;i<14;i++){
      var base=62+i*17,steps=72,d='',ph=rnd()*6.28,ph2=rnd()*6.28,amp=1.5+i*.45;
      for(var s=0;s<=steps;s++){
        var a=s/steps*Math.PI*2,r=base+Math.sin(a*3+ph)*amp+Math.sin(a*5+ph2)*amp*.6;
        d+=(s?'L':'M')+(Math.cos(a)*r).toFixed(1)+' '+(Math.sin(a)*r).toFixed(1);
      }
      var p=el('path',{d:d+'Z'});
      if(i%5===4)p.setAttribute('style','stroke:#a8472a;stroke-width:2.4');
      g.appendChild(p);
    }
    var reduce=window.matchMedia('(prefers-reduced-motion: reduce)');
    window.addEventListener('scroll',function(){
      if(reduce.matches)return;
      var y=Math.min(window.scrollY,900);
      g.style.transform='rotate('+(y*.03)+'deg) scale('+(1+y*.0002)+')';
    },{passive:true});
  }
  // Seats along The Long Table plate
  var seats=document.getElementById('seats');
  if(seats){for(var k=0;k<11;k++){var x=62+k*47.6;
    seats.appendChild(el('circle',{cx:x,cy:244,r:11}));seats.appendChild(el('circle',{cx:x,cy:326,r:11}));}}
  // Timeline ticks for Northlight plate
  var t=document.getElementById('ticks');
  if(t){for(var j=0;j<=36;j++){var x2=30+j*15,long=j%6===0;
    t.appendChild(el('line',{x1:x2,x2:x2,y1:long?236:246,y2:260}));}}
})();

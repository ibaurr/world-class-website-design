// Tidy the tree rings: give each ring a slightly wobbly, hand-drawn outline.
(function(){
  var g=document.querySelector('#rings g');
  if(g){
    var seed=7;function rnd(){seed=(seed*16807)%2147483647;return seed/2147483647}
    g.innerHTML='';
    [280,236,196,160,128,100,76].forEach(function(r){
      var n=36,pts=[],ph=rnd()*6.28,amp=r*0.025;
      for(var i=0;i<n;i++){var a=i/n*6.283,rr=r+Math.sin(a*3+ph)*amp+(rnd()-.5)*amp*.6;pts.push([Math.cos(a)*rr,Math.sin(a)*rr])}
      var d='M'+pts[0].join(' ');
      for(var i=0;i<n;i++){var p0=pts[(i-1+n)%n],p1=pts[i],p2=pts[(i+1)%n],p3=pts[(i+2)%n];
        d+='C'+[p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6,p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6,p2[0],p2[1]].map(function(v){return v.toFixed(1)}).join(' ')}
      var el=document.createElementNS('http://www.w3.org/2000/svg','path');
      el.setAttribute('d',d+'Z');g.appendChild(el);
    });
  }
  // Northlight timeline demo
  var ticks=document.getElementById('ticks'),input=document.getElementById('scrub');
  if(ticks&&input){
    var ns='http://www.w3.org/2000/svg';
    for(var i=0;i<=24;i++){var l=document.createElementNS(ns,'line');var x=20+i*(360/24);
      l.setAttribute('x1',x);l.setAttribute('x2',x);l.setAttribute('y1',i%4?224:216);l.setAttribute('y2',236);ticks.appendChild(l)}
    input.closest('.scrub').hidden=false;
    var band=document.getElementById('band'),knob=document.getElementById('knob');
    function upd(){var v=+input.value/100;
      knob.setAttribute('cx',20+v*360);
      band.setAttribute('x',-40+v*280);
      band.setAttribute('height',90+Math.sin(v*6.283)*40+40)}
    input.addEventListener('input',upd);upd();
  }
})();

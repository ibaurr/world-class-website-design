(function(){
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var NS='http://www.w3.org/2000/svg';
  // Growth rings with a hollow centre. Seeded so it is the same on every load.
  var svg=document.getElementById('rings');
  if(svg){
    var s=11;function rnd(){s=(s*16807)%2147483647;return s/2147483647}
    var g=document.createElementNS(NS,'g');svg.appendChild(g);
    var rings=[];
    for(var i=0;i<22;i++){
      var r=34+i*12+(i>14?(i-14)*3:0), pts=[], ph=rnd()*6, a2=rnd()*3+1, amp=1.5+i*.25;
      for(var k=0;k<=96;k++){
        var t=k/96*Math.PI*2;
        var rr=r+Math.sin(t*3+ph)*amp+Math.sin(t*5+ph*2)*amp*.5*a2/4;
        pts.push((Math.cos(t)*rr).toFixed(1)+','+(Math.sin(t)*rr).toFixed(1));
      }
      var p=document.createElementNS(NS,'path');
      p.setAttribute('d','M'+pts.join('L')+'Z');
      p.style.opacity=(1-i*.032).toFixed(2);
      g.appendChild(p);rings.push(p);
      if(!reduce){
        var len=p.getTotalLength();
        p.style.strokeDasharray=len;p.style.strokeDashoffset=len;
        p.style.transition='stroke-dashoffset 1.6s ease '+(i*.08)+'s';
        (function(p){requestAnimationFrame(function(){requestAnimationFrame(function(){p.style.strokeDashoffset=0})})})(p);
      }
    }
    // the hollow: a dark disc the rings drift around
    var hole=document.createElementNS(NS,'circle');
    hole.setAttribute('r',26);hole.setAttribute('fill','#1b1612');hole.setAttribute('stroke','#efe6d6');hole.setAttribute('stroke-width','2');
    svg.appendChild(hole);
    if(!reduce){
      window.addEventListener('pointermove',function(e){
        var x=(e.clientX/innerWidth-.5),y=(e.clientY/innerHeight-.5);
        rings.forEach(function(p,i){p.style.transform='translate('+(x*i*1.6)+'px,'+(y*i*1.6)+'px)'});
        hole.style.transform='translate('+(x*-14)+'px,'+(y*-14)+'px)';
      },{passive:true});
    }
  }
  // Northlight timeline demo
  var frames=document.getElementById('frames'),ticks=document.getElementById('ticks'),marker=document.getElementById('marker'),tl=document.getElementById('tl');
  if(frames&&tl){
    var N=21,hs=[150,110,190,90,160,130,200,100,170,120,180,95,155,140,195,105,165,125,185,115,145],bars=[];
    for(var i=0;i<N;i++){
      var x=30+i*(540/(N-1)),h=hs[i];
      var r=document.createElementNS(NS,'rect');
      r.setAttribute('x',x-11);r.setAttribute('width',22);r.setAttribute('y',300-h);r.setAttribute('height',h);r.setAttribute('rx',2);
      r.setAttribute('opacity',.3);frames.appendChild(r);bars.push(r);
      var l=document.createElementNS(NS,'line');
      l.setAttribute('x1',x);l.setAttribute('x2',x);l.setAttribute('y1',i%5?322:314);l.setAttribute('y2',338);ticks.appendChild(l);
    }
    function upd(){
      var v=+tl.value;
      marker.setAttribute('transform','translate('+(30+v*540/(N-1))+',0)');
      bars.forEach(function(b,i){var d=Math.abs(i-v);b.setAttribute('opacity',d===0?1:d===1?.65:.3);b.setAttribute('fill',d===0?'#e0a44f':'#7fb3c8')});
    }
    tl.addEventListener('input',upd);upd();
  }
})();

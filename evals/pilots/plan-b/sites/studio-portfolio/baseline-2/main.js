(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var NS='http://www.w3.org/2000/svg';
  function mk(tag,attrs,parent){var e=document.createElementNS(NS,tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e;}

  // Seeded random so the oak is the same every visit.
  var s=20240101; function rnd(){s=(s*1664525+1013904223)%4294967296;return s/4294967296;}

  // Hero: tree rings with a hollow, off-centre core.
  var rings=document.getElementById('rings');
  if(rings){
    var N=17, cx=14, cy=-8, phases=[];
    for(var i=0;i<6;i++)phases.push([rnd()*6.28,rnd()]);
    for(var r=N;r>=1;r--){
      var base=r*16+14, pts=[], steps=120;
      for(var a=0;a<steps;a++){
        var t=a/steps*Math.PI*2, w=0;
        for(var k=0;k<3;k++)w+=Math.sin(t*(k+2)+phases[k][0])*(2+phases[k][1]*3)*(r/N+.3);
        // Rings are drawn slightly offset so they crowd toward one side, like real growth.
        var rad=base+w, off=(N-r)*0.9;
        pts.push((Math.cos(t)*rad+cx+off*.4).toFixed(1)+','+(Math.sin(t)*rad+cy+off*.2).toFixed(1));
      }
      var p=mk('path',{d:'M'+pts.join('L')+'Z','stroke-width':r%5===0?2.2:1},rings);
      if(r===N-2||r===7||r===3)p.setAttribute('class','ember');
      if(!reduce){p.style.opacity=0;p.style.transition='opacity .9s ease '+((N-r)*0.07)+'s';}
    }
    var core=mk('path',{'class':'void',d:'M'+(function(){var o=[];for(var a=0;a<40;a++){var t=a/40*6.283,q=15+Math.sin(t*3+1)*2.5+Math.sin(t*5)*1.5;o.push((Math.cos(t)*q+cx+8).toFixed(1)+','+(Math.sin(t)*q+cy+3).toFixed(1));}return o.join('L');})()+'Z'},rings);
    if(!reduce){requestAnimationFrame(function(){rings.querySelectorAll('path').forEach(function(p){p.style.opacity=1;});});}
  }

  // Northlight: timeline of blank frames that lift toward the pointer.
  var tl=document.getElementById('tl');
  if(tl){
    mk('rect',{width:600,height:420,fill:'#14202b'},tl);
    var line=mk('line',{x1:0,x2:600,y1:300,y2:300,stroke:'#f1e9da','stroke-width':1.5},tl);
    var frames=[];
    for(var i=0;i<31;i++){
      var x=i*20;
      mk('line',{x1:x,x2:x,y1:300,y2:i%5===0?324:312,stroke:'#f1e9da','stroke-width':1},tl);
      if(i%5===0)(function(){var t=mk('text',{x:x+3,y:346,fill:'#f1e9da','font-size':12,'font-family':'system-ui,sans-serif',opacity:.8},tl);t.textContent=['23','','','','','24','',''][i/5]||'';})();
    }
    for(var j=0;j<9;j++){
      var w=34+((j*37)%22), h=44+((j*53)%50), fx=26+j*62;
      var g=mk('g',{},tl);
      mk('rect',{x:fx,y:300-h-14,width:w,height:h,fill:j===4?'#e08a5c':'none',stroke:'#f1e9da','stroke-width':1.5},g);
      g._fx=fx+w/2; frames.push(g);
    }
    var cur=-1;
    function lift(px){frames.forEach(function(g){var d=Math.abs(g._fx-px),l=Math.max(0,1-d/110)*-26;g.style.transform='translateY('+l+'px)';});}
    frames.forEach(function(g){g.style.transition='transform .25s ease';});
    if(!reduce){
      tl.parentNode.addEventListener('pointermove',function(e){var r=tl.getBoundingClientRect();lift((e.clientX-r.left)/r.width*600);});
      tl.parentNode.addEventListener('pointerleave',function(){lift(-999);});
    }
  }

  // Gentle reveal on scroll.
  var items=document.querySelectorAll('.project,.services li,.contact h2');
  if(!reduce&&'IntersectionObserver' in window){
    items.forEach(function(el){el.classList.add('rise');});
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12});
    items.forEach(function(el){io.observe(el);});
  }
})();

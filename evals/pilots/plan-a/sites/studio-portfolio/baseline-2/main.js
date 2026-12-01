// Tree rings: irregular closed paths around a hollow centre.
(function(){
  var svg=document.getElementById('rings'),NS='http://www.w3.org/2000/svg';
  if(svg){
    var out='',n=17,pts=96;
    var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    svg.textContent='';
    for(var i=0;i<n;i++){
      var base=70+i*19+i*i*.35,ph=i*1.7,d='';
      for(var k=0;k<=pts;k++){
        var a=k/pts*Math.PI*2,
            w=1+Math.sin(a*2+ph)*.018+Math.sin(a*3+ph*1.9)*.012+Math.sin(a*7+ph*.6)*.006,
            r=base*w, x=Math.cos(a)*r*1.02, y=Math.sin(a)*r;
        d+=(k?'L':'M')+x.toFixed(1)+' '+y.toFixed(1);
      }
      var p=document.createElementNS(NS,'path');
      p.setAttribute('d',d+'Z');p.setAttribute('fill','none');p.setAttribute('stroke','currentColor');
      if(i%5===2)p.setAttribute('class','heavy');
      p.style.setProperty('--len',Math.round(base*6.6));p.style.setProperty('--i',i);
      if(reduce){p.style.strokeDasharray='none';p.style.strokeDashoffset='0'}
      svg.appendChild(p);
    }
    // a split in the trunk: the hollow
    var h=document.createElementNS(NS,'circle');h.setAttribute('r',52);h.setAttribute('fill','var(--paper)');h.setAttribute('stroke','none');svg.appendChild(h);
  }

  // Northlight timeline scrubber
  var range=document.getElementById('nl-range'),beam=document.getElementById('nl-beam'),
      ticks=document.getElementById('nl-ticks'),outEl=document.getElementById('nl-out');
  if(range&&beam&&ticks){
    var NS2='http://www.w3.org/2000/svg',els=[],N=12;
    for(var j=0;j<N;j++){
      var x=40+j*(320/(N-1)),l=document.createElementNS(NS2,'line');
      l.setAttribute('x1',x);l.setAttribute('x2',x);l.setAttribute('y1',190);ticks.appendChild(l);els.push(l);
    }
    var upd=function(){
      var v=+range.value;
      els.forEach(function(l,idx){var near=Math.abs(idx-v);
        l.setAttribute('y2',near===0?110:near===1?150:near===2?168:178);
        l.setAttribute('stroke-opacity',near===0?1:Math.max(.25,.8-near*.15));});
      beam.setAttribute('x',40+v*(320/(N-1))-50);
      outEl.textContent='Position '+(v+1)+' of '+N;
    };
    range.addEventListener('input',upd);upd();
  }
})();

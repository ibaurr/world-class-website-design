(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var NS='http://www.w3.org/2000/svg';

  // Tree rings: wobbly closed curves around a hollow. Two rust rings mark the two project years.
  var rings=document.getElementById('rings');
  if(rings){
    var seed=11; function rnd(){seed=(seed*16807)%2147483647;return (seed-1)/2147483646;}
    var N=14, hot={5:1,9:1};
    for(var i=1;i<=N;i++){
      var r=40+i*17.5, pts=[], k=36, ph=rnd()*6.28, amp=1.5+i*.55;
      for(var j=0;j<k;j++){
        var a=j/k*6.2832, rr=r+Math.sin(a*3+ph)*amp+Math.sin(a*5+i)*amp*.5+(rnd()-.5)*1.2;
        pts.push([Math.cos(a)*rr,Math.sin(a)*rr*0.96]);
      }
      var d='M'+pts[0][0].toFixed(1)+' '+pts[0][1].toFixed(1);
      for(var m=0;m<k;m++){
        var p0=pts[(m-1+k)%k],p1=pts[m],p2=pts[(m+1)%k],p3=pts[(m+2)%k];
        d+='C'+(p1[0]+(p2[0]-p0[0])/6).toFixed(1)+' '+(p1[1]+(p2[1]-p0[1])/6).toFixed(1)+' '+
          (p2[0]-(p3[0]-p1[0])/6).toFixed(1)+' '+(p2[1]-(p3[1]-p1[1])/6).toFixed(1)+' '+p2[0].toFixed(1)+' '+p2[1].toFixed(1);
      }
      var path=document.createElementNS(NS,'path');
      path.setAttribute('d',d+'Z'); if(hot[i]) path.setAttribute('class','hot');
      if(!reduce){
        path.setAttribute('pathLength','1');
        path.style.strokeDasharray='1'; path.style.strokeDashoffset='1';
        path.style.transition='stroke-dashoffset 1.6s ease '+(i*0.09)+'s';
        requestAnimationFrame(function(p){return function(){requestAnimationFrame(function(){p.style.strokeDashoffset='0';});};}(path));
      }
      rings.appendChild(path);
    }
    var hollow=document.createElementNS(NS,'circle'); hollow.setAttribute('r','34'); rings.appendChild(hollow);
    if(!reduce){
      var ticking=false;
      window.addEventListener('scroll',function(){
        if(ticking)return; ticking=true;
        requestAnimationFrame(function(){rings.style.setProperty('--s',(1+Math.min(window.scrollY,800)/1600).toFixed(3));ticking=false;});
      },{passive:true});
    }
  }

  // Northlight timeline art: ticks plus a marker that follows the pointer.
  var ticks=document.getElementById('ticks');
  if(ticks){
    for(var t=0;t<=40;t++){
      var x=24+t*(352/40), major=t%10===0, l=document.createElementNS(NS,'line');
      l.setAttribute('x1',x);l.setAttribute('x2',x);
      l.setAttribute('y1',major?70:110);l.setAttribute('y2',major?230:190);
      l.setAttribute('stroke-width',major?3:1.5);
      ticks.appendChild(l);
    }
    var fig=document.getElementById('archive-art'),sc=document.getElementById('scrub'),dot=document.getElementById('scrubdot');
    fig.addEventListener('pointermove',function(e){
      var b=fig.getBoundingClientRect(), x=Math.max(24,Math.min(376,(e.clientX-b.left)/b.width*400));
      sc.setAttribute('x1',x);sc.setAttribute('x2',x);dot.setAttribute('cx',x);
    });
  }
})();

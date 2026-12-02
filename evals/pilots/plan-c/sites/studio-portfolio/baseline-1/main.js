(function(){
  var NS='http://www.w3.org/2000/svg';
  function el(n,a,p){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
  function rng(s){return function(){s=(s*16807)%2147483647;return (s-1)/2147483646}}

  // Tree rings
  var svg=document.getElementById('rings');
  if(svg){
    var r=rng(42),N=15,reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var ph1=r()*6,ph2=r()*6,ph3=r()*6;
    var radius=38,labels={};
    for(var i=0;i<N;i++){
      radius+=10+r()*(i>8?12:9);
      var pts=[],steps=160;
      for(var s=0;s<=steps;s++){
        var t=s/steps*Math.PI*2,
            w=1+0.045*Math.sin(2*t+ph1)+0.03*Math.sin(3*t+ph2)+0.015*Math.sin(7*t+ph3)+0.01*(i/N)*Math.sin(5*t);
        var rr=radius*w;
        pts.push((s?'L':'M')+(Math.cos(t)*rr).toFixed(1)+' '+(Math.sin(t)*rr).toFixed(1));
      }
      var cls='ring'+(i===6?' y23':'')+(i===N-1?' y24':'');
      var p=el('path',{d:pts.join('')+'Z','class':cls},svg);
      if(!reduce){var len=Math.ceil(p.getTotalLength());p.style.setProperty('--len',len);p.style.setProperty('--d',(i*0.12)+'s');p.setAttribute('class',cls+' draw')}
      if(i===6)labels.a=radius;
      if(i===N-1)labels.b=radius;
    }
    // hollow centre with cracks
    el('circle',{cx:0,cy:0,r:22,fill:'#231a12'},svg);
    for(var c=0;c<5;c++){var a=r()*6.28,l=40+r()*50;el('path',{d:'M'+Math.cos(a)*22+' '+Math.sin(a)*22+'L'+Math.cos(a+.05)*l+' '+Math.sin(a+.05)*l,stroke:'#231a12','stroke-width':1.5,fill:'none'},svg)}
    var t1=el('text',{x:labels.a+8,y:-6,'class':'ring-label'},svg);t1.textContent='2023';
    var t2=el('text',{x:labels.b+10,y:-6,'class':'ring-label r'},svg);t2.textContent='2024';
  }

  // Plates on the long table
  var pl=document.getElementById('plates');
  if(pl){for(var j=0;j<10;j++){var x=70+j*52;el('circle',{cx:x,cy:262,r:15},pl);el('circle',{cx:x,cy:320,r:15},pl)}}

  // Timeline
  var tl=document.getElementById('tl'),sc=document.getElementById('scrub');
  if(tl){
    el('rect',{width:600,height:420,fill:'#17120e'},tl);
    var rg=rng(9),g=el('g',{},tl),ticks=[];
    for(var k=0;k<=60;k++){
      var major=k%10===0,h=major?120:(k%5===0?72:34);
      var x=30+k*9.5;
      var ln=el('line',{x1:x,x2:x,y1:210-h/2,y2:210+h/2,stroke:major?'#e08a5c':'#efe7d6','stroke-width':major?3:2,opacity:major?1:.6},g);
      ticks.push(ln);
    }
    el('line',{x1:20,x2:580,y1:210,y2:210,stroke:'#efe7d6','stroke-width':1,opacity:.5},tl);
    var mk=el('g',{},tl);
    el('rect',{x:-26,y:70,width:52,height:280,fill:'none',stroke:'#e08a5c','stroke-width':2},mk);
    el('circle',{cx:0,cy:210,r:6,fill:'#e08a5c'},mk);
    function move(){var v=+sc.value;mk.setAttribute('transform','translate('+(30+v/100*570)+' 0)');}
    sc.addEventListener('input',move);move();
  }
})();

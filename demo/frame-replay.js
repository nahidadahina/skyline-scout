/* Frame replay: 60fps canvas interpolation of 2s aggregate bins.
   Interpolated aggregate density — NOT a real round, no player
   movement, cast origin only. Pure helpers exported for Node tests. */
(function () {
  "use strict";
  var SECTORS = ["Sector A1","Sector B1","Sector C1","Sector A2","Sector B2","Sector C2","Sector A3","Sector B3","Sector C3"];
  function smoothstep(x){ x=Math.max(0,Math.min(1,x)); return x*x*(3-2*x); }
  function cumulative(bins, upto){ var out=SECTORS.map(function(){return 0;});
    for(var i=0;i<upto && i<bins.length;i++){ SECTORS.forEach(function(s,j){ out[j]+=(bins[i].sectors[s]||0); }); } return out; }
  function densityAt(bins, t, binS){
    var idx=Math.floor(t/binS), frac=smoothstep((t-idx*binS)/binS);
    var a=cumulative(bins,idx), b=cumulative(bins,idx+1);
    return a.map(function(v,j){ return v+(b[j]-v)*frac; });
  }
  function frameStats(times){ if(times.length<2) return {fps:0,p95:0};
    var d=[]; for(var i=1;i<times.length;i++) d.push(times[i]-times[i-1]);
    d.sort(function(x,y){return x-y;});
    return {fps:1000/(d.reduce(function(s,v){return s+v;},0)/d.length),
            p95:d[Math.min(d.length-1,Math.floor(0.95*d.length))]}; }
  if (typeof module!=="undefined" && module.exports){
    module.exports={SECTORS:SECTORS,smoothstep:smoothstep,densityAt:densityAt,frameStats:frameStats}; return; }
  var canvas=document.getElementById("frameCanvas"); if(!canvas) return;
  var ctx=canvas.getContext("2d"), status=document.getElementById("frameStatus");
  var playBtn=document.getElementById("framePlay"), bins=null, binS=2, duration=100;
  var playing=false, t=0, last=null, frameTimes=[];
  function draw(){
    var W=canvas.width,H=canvas.height; ctx.fillStyle="#0a111c"; ctx.fillRect(0,0,W,H);
    var dens=densityAt(bins,t,binS), max=Math.max.apply(null,dens.concat([1]));
    var cw=W/3, ch=(H-60)/3;
    dens.forEach(function(v,j){ var col=j%3,row=Math.floor(j/3),a=Math.sqrt(v/max);
      ctx.fillStyle="rgba(0,200,180,"+(0.08+0.85*a)+")";
      ctx.fillRect(col*cw+4,row*ch+4,cw-8,ch-8);
      ctx.fillStyle="#ebf2fa"; ctx.font="bold 22px sans-serif";
      ctx.fillText(SECTORS[j].replace("Sector ",""),col*cw+18,row*ch+36);
      ctx.font="20px sans-serif"; ctx.fillText(String(Math.round(v)),col*cw+18,row*ch+64); });
    ctx.fillStyle="#96aabe"; ctx.font="18px sans-serif";
    var st=frameStats(frameTimes.slice(-120));
    ctx.fillText("t+"+t.toFixed(1)+"s · interpolated aggregate — not a real round"+
      (st.fps?" · "+st.fps.toFixed(0)+" fps · p95 "+st.p95.toFixed(1)+"ms":""),14,H-18);
  }
  function step(now){ if(!playing) return;
    if(last!==null){ frameTimes.push(now); t+=(now-last)/1000*4; if(t>=duration){t=duration;playing=false;playBtn.textContent="Play";} }
    last=now; draw(); if(playing) requestAnimationFrame(step); }
  fetch("docs/replay-aggregate.json").then(function(r){return r.json();}).then(function(d){
    bins=d.bins; binS=d.bin_s; duration=d.duration_s; draw();
    status.textContent="Frame replay ready: "+bins.length+" aggregate bins interpolated at display refresh rate. Interpolated aggregate — not a real round.";
    playBtn.disabled=false;
  }).catch(function(){ status.textContent="Frame replay data unavailable."; });
  playBtn.addEventListener("click",function(){ if(!bins) return;
    if(t>=duration) t=0; playing=!playing; last=null;
    playBtn.textContent=playing?"Pause":"Play"; playBtn.setAttribute("aria-pressed",String(playing));
    if(playing) requestAnimationFrame(step); });
})();

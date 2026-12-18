import {bands} from './bands.mjs';
const $=id=>document.getElementById(id);
let stream,ctx,frame,starting=false,generation=0;
$('reduce').checked=matchMedia('(prefers-reduced-motion: reduce)').matches;
async function stop(){
  generation++;
  cancelAnimationFrame(frame);
  stream?.getTracks().forEach(t=>t.stop()); stream=null;
  const old=ctx;ctx=null;
  if(old && old.state!=='closed') await old.close();
  $('status').textContent='Stopped';$('level').textContent='Relative level: 0%';
  $('canvas').getContext('2d').clearRect(0,0,900,360);
}
$('stop').onclick=stop;
$('start').onclick=async()=>{
  if(starting||ctx)return;
  starting=true;const token=++generation;
  try{
    const acquired=await navigator.mediaDevices.getUserMedia({audio:true});
    if(token!==generation){acquired.getTracks().forEach(t=>t.stop());return;}
    stream=acquired;ctx=new AudioContext();await ctx.resume();
    if(token!==generation)return;
    const analyser=ctx.createAnalyser();analyser.fftSize=1024;
    ctx.createMediaStreamSource(stream).connect(analyser);
    const data=new Uint8Array(analyser.frequencyBinCount),c=$('canvas').getContext('2d');
    $('status').textContent='Microphone active; no recording or playback';
    let last=0;
    function draw(t){
      if(token!==generation)return;
      if(t-last>($('reduce').checked?500:100)){
        last=t;analyser.getByteFrequencyData(data);const a=bands(data);
        c.clearRect(0,0,900,360);a.forEach((v,i)=>{c.fillStyle='#38bdf8';c.fillRect(i*37.5,360-v*340,30,v*340);});
        $('level').textContent='Relative level: '+Math.round(a.reduce((x,y)=>x+y,0)/a.length*100)+'%';
      }
      frame=requestAnimationFrame(draw);
    }
    frame=requestAnimationFrame(draw);
  }catch(e){if(token===generation){await stop();$('status').textContent='Microphone unavailable: '+e.message;}}
  finally{starting=false;}
};
addEventListener('pagehide',()=>{stream?.getTracks().forEach(t=>t.stop());});

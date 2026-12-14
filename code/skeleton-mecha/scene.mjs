import * as THREE from 'three';
import {parts,rig} from './anatomy.mjs';

const W=1440, H=1080, center=1043, S=2;
const canvas=document.querySelector('#film');
const c=canvas.getContext('2d',{alpha:false});
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
const scene=new THREE.Scene();
const camera=new THREE.OrthographicCamera(-402,402,540,-540,1,3000);
camera.position.z=1600;
renderer.setSize(804*S,H*S);
rig.position.y=540;
scene.add(rig);
scene.add(new THREE.HemisphereLight(0xfff8ee,0x6a8da4,1.34));
function lamp(color,strength,x,y,z) {
  const l=new THREE.DirectionalLight(color,strength);
  l.position.set(x,y,z);
  scene.add(l);
}
lamp(0xfff3e5,2.38,-4,6,5);
lamp(0x66dbed,2.6,6,4,-3);
lamp(0xffbb60,2.4,-5,-3,-5);
const clamp=x=>Math.max(0,Math.min(1,x));
const smooth=x=>clamp(x)**2*(3-2*clamp(x));
const tau=Math.PI*2;
const gold='#ecc078', mint='#7fe0d0', ivory='#fff4df';
function layer(w=W,h=H) {
  const el=document.createElement('canvas');
  el.width=w*S; el.height=h*S;
  const ctx=el.getContext('2d');
  ctx.scale(S,S);
  return ctx;
}
function line(ctx,pts,color,width=1) {
  ctx.strokeStyle=color;
  ctx.lineWidth=width;
  ctx.beginPath();
  for(const [x,y] of pts) ctx.lineTo(x,y);
  ctx.stroke();
}
function circle(ctx,x,y,r,color,width=0) {
  ctx.beginPath(); ctx.arc(x,y,r,0,tau);
  if(width) {ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();}
  else {ctx.fillStyle=color;ctx.fill();}
}
function star(ctx,x,y,r,color) {
  ctx.beginPath();
  for(let i=0;i<8;i++){
    const a=i*tau/8,d=i%2?r*.25:r;
    ctx.lineTo(x+Math.cos(a)*d,y+Math.sin(a)*d);
  }
  ctx.fillStyle=color;
  ctx.fill();
}
function type(ctx,txt,x,y,font,color=ivory,width=620) {
  ctx.fillStyle=color;ctx.font=font;ctx.fillText(txt,x,y,width);
}

// Engraved construction lines and a faint, full-size tracing behind the moving parts.
function makePlate() {
  const bg=layer();
  bg.fillStyle='#0b1c2c';bg.fillRect(0,0,W,H);
  bg.save();
  bg.translate(center,540);
  const light=bg.createRadialGradient(0,0,45,0,0,678);
  light.addColorStop(0,'#1d4b56');
  light.addColorStop(.58,'#123243');
  light.addColorStop(1,'#0b1c2c');
  bg.fillStyle=light;bg.fillRect(-720,-540,1140,1080);
  bg.beginPath();bg.arc(0,0,359,0,tau);bg.clip();
  for(let i=-12;i<=12;i++){
    const t=i*30;
    line(bg,[[t,-360],[t,360]],'#8acfc919',.85);
    line(bg,[[-360,t],[360,t]],'#8acfc919',.85);
  }
  bg.restore();
  bg.save(); bg.translate(center,540);
  for (const r of [300,358,366]) circle(bg,0,0,r,r===358?'#d7c08a80':'#6aa8a665',1.25);
  bg.setLineDash([6,9]);
  for(const r of [234,320]) circle(bg,0,0,r,'#82c4be75',1);
  line(bg,[[0,-514],[0,514]],'#e4cd9766',1);
  for(const y of [-257,0,132,296]){
    const x=Math.sqrt(366**2-y**2)+25;
    line(bg,[[-x,y],[x,y]],'#a4c7b869',1);
  }
  bg.setLineDash([]);
  for(let i=0;i<144;i++){
    line(bg,[[0,357],[0,i%6?351:341]],i%6?'#74b9bc95':'#f1c379cd',i%6?1:2);
    if(!(i%18)) star(bg,0,362,13,gold);
    bg.rotate(tau/144);
  }
  bg.restore();

  for(const p of parts) p.group.position.copy(p.at);
  renderer.render(scene,camera);
  const ghost=layer(804,H);
  ghost.drawImage(renderer.domElement,0,0,804,H);
  const pic=ghost.getImageData(0,0,804*S,H*S);
  const px=pic.data, stride=pic.width*4;
  // Detect silhouettes and internal engraving lines just once, at export resolution.
  const mask=new Uint8ClampedArray(px.length/4);
  for(let i=0;i<px.length;i+=4) mask[i/4]=px[i+3]?(70+px[i+1]*.7):0;
  for(let i=0;i<px.length;i+=4){
    if (!px[i+3]) continue;
    const k=i/4, value=mask[k];
    const edge=Math.max(Math.abs(value-mask[k-S]),Math.abs(value-mask[k+S]),
      Math.abs(value-mask[k-stride/4*S]),Math.abs(value-mask[k+stride/4*S]));
    px[i]=118;px[i+1]=209;px[i+2]=209;
    px[i+3]=Math.min(134,edge*.76+value*.16);
  }
  ghost.putImageData(pic,0,0);
  bg.drawImage(ghost.canvas,center-402,0,804,H);

  // The cover lettering and signature stay still while the illustration changes.
  type(bg,'Back to Basics',76,119,'italic 48px Georgia',gold);
  line(bg,[[411,104],[612,104]],'#caa464',1.5);
  star(bg,626,104,11,gold);
  type(bg,'The Backbone',72,233,'bold 84px Georgia',ivory,579);
  type(bg,'of Impact Evaluation',74,314,'62px Georgia',ivory,578);
  type(bg,'Methods',73,394,'73px Georgia');
  type(bg,'Augusto Cerqua',76,996,'42px Georgia',ivory);
  return bg.canvas;
}
const plate=makePlate();
const phases=[
  [0,'Potential outcomes','How would the same person fare','with and without treatment?'],
  [3.15,'Identification','Which assumptions make a causal','comparison credible?'],
  [6.5,'Research designs','How can we estimate the outcome','we never observe?'],
  [9.6,'Matching','Which untreated units resemble','the treated ones?'],
  [12.6,'Treatment effects','Whose individual effects','are we averaging?'],
  [15.8,'The counterfactual','What would have happened','without the intervention?']
];

// A single branching path echoes the cover and the book's opening example.
function paths(t) {
  c.save();
  c.lineCap='round';
  const fork=[244,837];
  const past=[[86,879],[141,857],[192,864],fork];
  const high=[fork,[315,818],[380,829],[444,790],[505,770]];
  const low=[fork,[315,852],[380,877],[444,876],[505,895]];
  line(c,past,'#a4bbc2',3);
  for(const p of past) circle(c,...p,5,ivory);
  c.setLineDash([9,11]);
  line(c,low,gold,3);
  c.setLineDash([]);
  line(c,high,mint,4);
  for(const p of high.slice(1)) circle(c,...p,5,mint);
  circle(c,...fork,11,ivory,2);
  circle(c,...low.at(-1),7,gold,3);
  circle(c,...high.at(-1),8,mint);
  type(c,'Y(1)',531,783,'italic 39px Georgia',mint);
  type(c,'Y(0)',531,908,'italic 39px Georgia',gold);
  // Follow the observed path once per cycle, then illuminate both possibilities.
  const phase=clamp(t/15.8)*7;
  const i=Math.min(6,Math.floor(phase)), u=phase-i;
  const pts=past.concat(high.slice(1));
  const [x,y]=pts[i].map((v,j)=>v+(pts[i+1][j]-v)*u);
  c.globalAlpha=smooth(t/.5)*(1-smooth((t-19.2)/.8));
  circle(c,x,y,13,mint,2);
  if(t>15.8){
    c.globalAlpha*=smooth((t-15.8)/.45);
    circle(c,...low.at(-1),15,gold,2);
  }
  c.restore();
}

function editorial(t){
  const n=phases.findLastIndex(p=>p[0]<=t);
  const [start,title,a,b]=phases[n];
  const next=phases[n+1]?.[0]??20;
  const fade=(n===0?1:smooth((t-start)/.24))*smooth((next-t)/.24);
  for(let i=0;i<phases.length;i++) {
    const x=80+i*94;
    line(c,[[x,489],[x+81,489]],i<=n?gold:'#37515f',4);
  }
  c.save();
  c.globalAlpha=fade;
  c.translate(0,8*(1-fade));
  type(c,title,74,588,'bold 56px Georgia',mint,578);
  type(c,a,76,659,'38px Calibri, Arial',ivory,566);
  type(c,b,76,707,'38px Calibri, Arial',ivory,566);
  c.restore();
  paths(t);
}

// Cross-fade to the opening frame, including the first heading, at the loop boundary.
const opening=layer();
window.renderAt=function(t) {
  const finish=smooth((t-19.30)/.7);
  const turn=.16*Math.sin(t*.85)*smooth(t/2)*(1-smooth((t-14)/3.4));
  rig.rotation.y=turn;
  for(const p of parts) {
    const q=clamp((t-p.start)/1.05);
    const v=(1-q)**3*(1+3*q);
    p.group.visible=q>0;
    p.group.position.copy(p.at).addScaledVector(p.offset,v);
    p.group.rotation.set(-v*.45,v*p.spin,v*p.spin*.37);
    p.group.scale.setScalar(smooth(q/.38));
  }
  renderer.render(scene,camera);
  const scale=canvas.width/W;
  c.setTransform(scale,0,0,scale,0,0);
  c.drawImage(plate,0,0,W,H);
  editorial(t);
  c.save();
  c.drawImage(renderer.domElement,center-402,0,804,H);
  if(t===0) opening.drawImage(canvas,0,0,W,H);
  if(finish>0) {
    c.globalAlpha=finish;
    c.drawImage(opening.canvas,0,0,W,H);
  }
  c.restore();
  return {triangles:renderer.info.render.triangles,parts:parts.filter(p=>p.group.visible).length};
};
window.captureScale=s=>{canvas.width=W*s;canvas.height=H*s;};
window.renderAt(0);
window.ready=true;

// Render the original looping cartoon and its print frame with Node.js.
// Dependencies: @napi-rs/canvas and sharp. Use --preview for a contact sheet.
const {createCanvas, Path2D} = require('@napi-rs/canvas');
const sharp = require('sharp');
const path = require('node:path');
const os = require('node:os');

const W = 1200, H = 720;
const target = path.join(__dirname, '../images/kitchen-sink-regression');
const ink = '#162437', blue = '#34c7f1', skin = '#ffbd83', shade = '#df794f';
const paper = '#fff9e9', white = '#fffefa', red = '#ee5036';
const {sin, cos, PI} = Math;
const clamp = x => Math.max(0, Math.min(1,x));
const ease = x => clamp(x)**2 * (3-2*clamp(x));
const strips = [
  // Impact time, control, tape color, angle, horizontal offset
  [2.4, 'AGE',           '#ffe05b', -.045, -16],
  [4.1, 'EDUCATION',     '#ffa47a',  .034,   9],
  [5.8, 'REGION',        '#fff0bd', -.034,  -3],
  [7.5, 'EXPERIENCE',    '#b2e8ad',  .028,  14],
  [9.2, 'PAST EARNINGS', '#ffdb55', -.022, -10]
];
const tapeY = i => 303 + i*54;
const cache = new Map();
let c;
function layer(x,y,angle,scale,draw) {
  c.save();
  c.translate(x,y);
  c.rotate(angle);
  c.scale(scale,scale);
  draw();
  c.restore();
}
function paint(p,fill,border=ink,w=6) {
  if(fill) {c.fillStyle=fill;c.fill(p);}
  if(border && w) {c.strokeStyle=border;c.lineWidth=w;c.stroke(p);}
}
function shape(d,fill,border,w) {
  if(!cache.has(d)) cache.set(d,new Path2D(d));
  paint(cache.get(d),fill,border,w);
}
const stroke = (d,color=ink,w=5) => shape(d,null,color,w);
function oval(x,y,rx,ry,fill,border,w,angle=0) {
  const p=new Path2D();
  p.ellipse(x,y,rx,ry,angle,0,PI*2);
  paint(p,fill,border,w);
}
function text(str,x,y,size,color=ink,width=500,font='Franklin Gothic Heavy',italic=false) {
  c.save();
  c.translate(x,y);
  if(italic)c.transform(1,0,-.08,1,0,0);
  c.textAlign='center';
  c.font=size+'px "'+font+'", sans-serif';
  c.fillStyle=color;
  const m=c.measureText(str);
  c.fillText(str,0,(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2,width);
  c.restore();
}
function backdrop() {
  c.fillStyle='#fff0ce';
  c.fillRect(0,0,W,H);
  for(let i=0;i<32;i++) {
    layer(458,398,i*PI/16,1,()=>shape('M0 0 L1100 -51 L1100 51 Z','#ffe5ac',null));
  }
  for(let x=0;x<650;x+=12)for(let y=0;y<650;y+=12) {
    const r=3.1*clamp(1.05-x/370+y/2000);
    if(r>.25)oval(x,y+(x%24?0:6),r,r,'#ecaa536e',null);
  }
  c.fillStyle='#e2b883';c.fillRect(0,632,W,88);
  stroke('M0 632H1200',ink,5);
  oval(861,663,340,32,'#af764d',null);
  shape('M342 675 Q326 658 450 648 Q408 629 512 627 Q564 618 650 642 Q718 644 774 651 Q855 654 858 670 Q855 685 759 687 Q792 703 649 701 Q571 707 545 692 Q388 700 342 675Z',blue,ink,4);
  stroke('M384 673 Q403 665 449 667 M625 689 L700 688 M764 670 L811 668',white,5);
}
function tank(t) {
  const steel='#85a2ac',rim='#cbdedf';
  shape('M606 71 H1151 V611 Q1151 682 879 682 Q606 682 606 611 Z',steel);
  shape('M623 77 H1134 V606 Q1124 657 879 657 Q638 657 623 606 Z','#d6f1e8');
  shape('M627 146 Q851 93 1130 146 L1130 599 Q1130 650 873 650 Q627 650 627 599Z','#67d8e6',null);
  oval(878,146,251,31,'#b5f6ef','#1b879c',4);
  for(let i=0;i<13;i++) {
    const x=i%2 ? 665+46*sin(i*8) : 1086+22*cos(i*7);
    const y=610-((i*179+t*23)%419);
    oval(x+sin(i+t*2)*4,y,4+i%6,4+i%6,null,'#caf9f3',2);
  }
  shape('M627 147 L674 163 V579 Q674 610 763 635 Q631 624 627 600Z M1130 148 L1077 165 V594 Q1070 624 1010 638 Q1130 628 1130 598Z','#1688ac62',null);
  shape('M637 97 L657 99 V566 L637 554Z M665 133 L674 135 V303 L665 298Z M1099 98 L1113 94 V558 L1099 563Z','#ffffff9c',null);
  for(const d of [0,555]) layer(0,d,0,1,()=>{
    shape('M600 60 Q609 28 873 28 Q1146 28 1157 61 V90 Q1137 125 877 125 Q607 125 600 90Z',steel);
    shape('M614 65 Q800 94 1144 64 V86 Q1088 110 874 110 Q650 109 614 87Z',rim,null);
    stroke('M666 80L666 102 M1075 86L1075 105','#ffffff',16);
    for(const x of [638,726,881,1029,1121]) {
      const y=102-((x-880)/65)**2;
      oval(x,y,6,6,'#426574',ink,2);
      oval(x-2,y-2,2,2,white,null);
    }
    if(!d) {
      oval(878,58,279,33,rim,ink,6);
      oval(878,55,230,20,'#527783',ink,4);
      oval(878,59,211,12,'#baeff2',null);
    }
  });
  layer(896,205,-.025,1,()=>{
    shape('M-191 -51H188L183 51H-197Z',paper,ink,5);
    text('OMITTED VARIABLE',-4,-20,42,ink,355,'Franklin Gothic Heavy',true);
    text('BIAS',-5,24,51,'#c93224',245,'Franklin Gothic Heavy',true);
  });
}
function tape(i) {
  const [,label,color]=strips[i];
  c.scale(1,.87);
  const d='M-185 -36L182 -36L175 -27L184 -20L178 -14L186 -9L179 1L186 9L180 20L187 28L181 36L-182 36L-177 29L-187 23L-180 14L-185 6L-179 -4L-187 -13L-180 -24Z';
  layer(3,5,0,1,()=>shape(d,'#1327384f',null));
  shape(d,color,ink,4);
  stroke('M-171 -29H165 M-170 -25H5','#ffffff96',3);
  stroke('M-171 29H166 M127 26L153 21 M-157 18L-166 14','#50332544',3);
  text(label,0,-3,44,ink,319,'Franklin Gothic Heavy',true);
}
function drop(x,y,s,angle=0) {
  layer(x,y,angle,s,()=>{
    shape('M0 -20Q16 0 9 10Q1 20 -9 10Q-16 0 0 -20Z',blue,ink,3);
    stroke('M-4 0Q-7 6 -2 9',white,3);
  });
}
function leak(t,count,flow) {
  const x=758, y=tapeY(count)+3;
  const fixed=t>=9.2 && t<11.52;
  if(!fixed) {
    // Keep the tip above the stream as the leak moves down the tank.
    const tip=y+.17*(666-y)-51;
    c.beginPath();c.moveTo(706,202);c.bezierCurveTo(566,191,543,tip-66,587,tip-11);
    c.strokeStyle=ink;c.lineWidth=7;c.stroke();
    layer(596,tip,.86,1,()=>shape('M0 0L-28 -15L-28 15Z',ink,ink,3));
  }
  if(fixed) return;
  if(!count) {
    layer(x,y,0,1,()=>{
      shape('M-14 -14L6 -23L19 -9L34 -7L23 10L32 24L6 19L-5 32L-23 13L-29 -6Z','#194353',ink,5);
      stroke('M25 -3L69 -9L84 1L121 -4M22 18L41 40L38 53L64 80',ink,4);
    });
  } else oval(x,y-8,20,11,'#12697d',ink,3);
  if(flow<.1) {
    drop(x,y+3+85*((t*2)%1),.7);
    return;
  }
  const end=666;
  const jet=new Path2D();
  const point=(u,side)=>{
    const splash=sin(u*33-t*18)*2.1+sin(u*59-t*21)*1.6;
    const px=x-(189+87*flow)*(1-(1-u)**1.55);
    const py=y+(end-y)*u*u-25*flow*sin(u*PI);
    const w=flow*(16+5*sin(t*16+u*50)) + 4;
    return [px+(w*side+splash)*u,py+(w*side+splash)*(1-u)];
  };
  for(let i=0;i<=56;i++)jet.lineTo(...point(i/56,-1));
  for(let i=56;i>=0;i--)jet.lineTo(...point(i/56,1));
  jet.closePath();
  paint(jet,'#25bef0',ink,4);
  c.beginPath();
  for(let i=1;i<55;i++)c.lineTo(...point(i/56,.36));
  c.strokeStyle='#c2fbff';c.lineWidth=4+3*flow;c.stroke();
  const [base]=point(1,0);
  for(let i=0;i<9;i++){
    const u=(i*.78+t*1.35)%1;
    const dx=(i%2?1:-1)*u*(60+6*i);
    drop(base+dx,661-sin(u*PI)*(30+(i%4)*16)*flow,.34+.21*(i%3),dx/58);
  }
  layer(base,662,0,.9,()=>{
    shape('M-63 7Q-57 -2 -44 0 Q-76 -28 -55 -27 Q-48 -26 -24 -15 L-24 -35Q7 -4 17 -31Q28 -57 36 -39 Q46 -31 29 -15 Q77 -35 57 -13L44 -2 Q65 -7 71 8',blue,ink,4);
    stroke('M-33 0Q-12 5 35 0',white,5);
  });
}

// The face, glasses, arms and hand are separate articulated drawings.
function face(t,fixed,shock) {
  shape('M136 342 Q90 326 100 284 Q78 259 108 241 Q113 205 151 207 Q163 162 215 174 Q256 135 292 160 Q339 125 370 163 Q413 174 381 217 Q366 250 331 264 L185 385Z','#22334b',ink,8);
  shape('M126 249Q135 208 172 222Q179 185 216 195Q239 169 270 177Q235 187 225 214Q181 208 165 247Z M275 186Q318 135 352 176Q314 158 275 186Z','#45597a',null);
  shape('M155 284 Q177 215 229 219 Q273 240 350 214 Q380 248 366 298 Q379 318 376 344 Q389 407 337 428 Q285 452 211 409 L173 361Z',skin,ink,8);
  shape('M166 338 Q232 423 330 412 L349 410 Q299 457 209 405L184 361Z',shade,null);
  shape('M134 294 Q176 279 167 236 Q223 250 213 213 Q243 239 327 216 Q217 270 211 244 L188 318Z','#263649',ink,6);
  shape('M179 310 Q135 277 129 321 Q128 364 184 361',skin,ink,7);
  stroke('M144 327 Q151 307 166 330 Q147 329 159 343','#ba563b',5);
  oval(239,355,25,11,'#eb805c',null);
  for(const x of [251,352]) {
    const far=x===352;
    const rx=far?37:49;
    const y=far?292:298;
    oval(x,y,rx,44,'#fffbed',ink,8);
    const blink=[1.6,4.55,7.88,10.96,14.7].some(d=>Math.abs(t-d)<.07);
    if(fixed || blink) {
      layer(x,y,0,1,()=>stroke('M-16 5Q0 -17 16 5',ink,5));
    } else {
      const px=x+(far?13:18);
      const py=y+(shock?15:7+4*sin(t*4));
      oval(px,py,shock?6:9,shock?8:14,ink,null);
      oval(px+3,py-5,3,3,white,null);
    }
    layer(x-rx*.65,y-10,0,1,()=>stroke('M0 5L13 -12 M3 14L21 -10','#c9e6e9',5));
    layer(x,y-(shock?65:53),far?.08:-.15,1,()=>{
      stroke(fixed?'M-24 0Q-5 -12 18 2':shock?'M-22 5Q0 -17 19 -3':'M-24 2Q-8 -7 20 5',ink,9);
    });
  }
  stroke('M298 294 Q309 287 318 292 M201 298L164 305',ink,9);
  shape('M312 307 Q318 326 345 330 Q362 351 313 353','#fda06d',ink,6);
  if(shock) {
    oval(308,392,24,25,ink,ink,4,-.14);
    oval(305,402,16,10,'#ed7963',null);
  } else if(fixed) {
    shape('M251 360Q285 381 346 363 Q308 434 251 360Z',white,ink,5);
    stroke('M274 376Q303 390 336 375',ink,3);
  } else {
    shape('M260 392Q287 350 334 378Q346 388 329 393 Q297 381 272 398Z',white,ink,5);
    stroke('M284 375L287 390 M309 373L310 386',ink,2.4);
  }
  if(!fixed) {
    drop(191,271+5*sin(t*6),.83,-.4);
    if(shock)drop(97,292+7*sin(t*6),.92,-.91);
  }
}

function body(t,k,fixed,shock) {
  shape('M-34 745 L15 555 Q36 472 162 447 L289 435 Q348 451 368 526 L380 754Z',paper,ink,9);
  shape('M243 491L277 451L329 682L247 712L192 483Z','#45a7a4',ink,5);
  shape('M178 365L168 444L239 498L275 445L256 389Z',skin,ink,6);
  shape('M174 367L262 396L269 444Q236 439 173 398Z',shade,null);
  shape('M242 497L257 481L274 503L264 524L301 675L275 713L247 666L251 526L230 509Z',red,ink,5);
  shape('M171 424L242 496L209 539L138 445Z M269 426L242 496L278 511L288 458Z',white,ink,5);
  shape('M240 688L127 544L163 531L100 514L142 443Z M302 621L300 526L333 506L286 447Z','#d4e5e3',ink,5);
  layer(211+k*20,423+3*sin(t*3),.06*k-(shock?.06:0),1,()=>{
    c.translate(-211,-423);
    face(t,fixed,shock);
  });
  // Roll of duct tape in the other hand.
  layer(159,624+sin(t*3)*6,.14,1,()=>{
    shape('M-50 -54L4 -65 Q67 -82 75 -19 Q87 45 14 67L-22 76Z','#648193',ink,7);
    oval(-18,10,63,69,'#b4c9d2',ink,7);
    oval(-18,10,35,42,'#e1b076',ink,5);
    oval(-24,11,26,34,'#704631',ink,3);
    stroke('M-68 1 Q-65 -30 -38 -39 M25 -58L41 -56',white,6);
    shape('M48 -38 Q95 -14 119 -49L109 -11L121 -4L105 14Q80 35 60 19Z','#b4c9d2',ink,5);
    shape('M-115 106L-80 32Q-52 14 -25 31L3 25 Q32 27 20 48 Q37 59 16 72 Q24 92 -22 108Z',skin,ink,7);
    stroke('M-21 56L19 48 M-18 77L15 71','#984b38',4);
    shape('M-171 125L-127 53L-62 97L-82 148Z',white,ink,6);
  });
}
function hand() {
  shape('M-31 -26 Q1 -34 13 -57 L22 -99 Q25 -125 43 -114 Q55 -107 49 -68 L48 -53 L146 -70 Q172 -72 171 -55 Q171 -44 145 -40 L190 -44 Q213 -44 208 -24 Q206 -16 184 -15 Q206 1 184 12 L156 15 Q174 32 148 39 L62 46 Q40 52 15 39 L-31 34Z',skin,ink,7);
  shape('M-21 19 Q42 35 77 30 L159 23Q159 37 104 37 L59 44 L9 34L-19 31Z',shade,null);
  stroke('M144 -40L80 -31 M184 -15L86 -8 M156 15L88 13',ink,4.5);
  stroke('M21 -26Q47 -25 43 4 M20 24 L28 19','#c26745',4);
  stroke('M58 -45 L129 -59 M152 -31L187 -34','#ffe0ac',5);
}
function slap(t,count) {
  const active=strips.findIndex(([when])=>t>when-.88 && t<when+.61);
  const a=active<0?count:active;
  const dt=active<0?-1:t-strips[active][0];
  const k=ease((dt+.42)/.42)*(1-ease((dt-.12)/.49));
  const wind=sin(PI*clamp((dt+.88)/.56));
  const happy=t>9.75 && t<11.63;
  const shock=t>=11.63;
  const x=396+376*k+34*wind;
  const y=546+(tapeY(a)+10-546)*k-66*wind+6*sin(3*t);
  const ang=-.96*(1-k)-.24*wind;
  body(t,k,happy,shock);
  const elbowX=333+159*k, elbowY=652-(596-tapeY(a))*.57*k;
  const p=new Path2D();
  p.moveTo(304,507);p.quadraticCurveTo(320,555,elbowX,elbowY);p.lineTo(x-17,y+14);
  for(const [w,color] of [[104,ink],[90,paper]]) {c.strokeStyle=color;c.lineWidth=w;c.stroke(p);}
  c.beginPath();c.moveTo(elbowX+4,elbowY+22);c.lineTo(x+3,y+12);c.lineWidth=22;c.strokeStyle='#c2deda';c.stroke();
  layer(x,y,ang,1,()=>{
    if(dt<0 && active>=0) {
      const [, , ,tilt,offset]=strips[a];
      layer(104+k*(15+offset),-9,tilt,.72+.28*k,()=>tape(a));
    }
    hand();
    shape('M-64 -44 L-12 -49L-8 47L-56 49Z',white,ink,6);
    stroke('M-49 37L-50 13','#b4d7de',8);
    oval(-31,26,6,6,'#6291aa',ink,2);
  });
  if(dt>=0&&dt<.32){
    layer(878,tapeY(a),0,1+dt*.65,()=>{
      for(const side of [-1,1])layer(0,0,0,1,()=>{
        c.scale(side,1);
        shape('M146 -60L201 -116L187 -77L241 -83L193 -45L216 -41L177 -29Z','#ffde4b',ink,4);
        stroke('M147 40L190 77 M181 37L218 55',ink,6);
      });
    });
  }
}
function words(t) {
  const lines=t<1.6?['My regression','is leaking!']:t<4.9?["I'll add some",'controls.']:t<9.5?['Just one more','control...']:t<11.7?['Fixed it!']:['We never measured','motivation!'];
  layer(0,0,0,1,()=>{
    shape('M42 20 Q252 0 506 22 Q555 27 551 84 Q548 141 493 139 L392 140 L414 185 L343 143 Q184 150 56 140 Q13 138 15 82 Q13 33 42 20Z',white,ink,7);
    if(lines.length===1) text(lines[0],280,80,74,'#167465',457,'Franklin Gothic Heavy',true);
    else {
      text(lines[0],280,55,47,ink,483,'Franklin Gothic Heavy',true);
      text(lines[1],280,106,51,t>=11.7?'#c83225':ink,480,'Franklin Gothic Heavy',true);
    }
    if(t>=11.7) {
      text('?!',457,242,73,'#c83225',120,'Franklin Gothic Heavy',true);
    }
  });
}
function draw(t,scale=1) {
  const canvas=createCanvas(W*scale,H*scale);
  c=canvas.getContext('2d');
  c.scale(scale,scale);c.lineCap='round';c.lineJoin='round';
  const count=strips.filter(([when])=>when<=t).length;
  const last=count?strips[count-1][0]:-1;
  const flow=count===5?ease((t-11.82)/.51):ease((t-last)/.52);
  backdrop();
  tank(t);
  for(let i=0;i<count;i++) {
    const [,,,tilt,offset]=strips[i];
    layer(893+offset,tapeY(i),tilt,1,()=>tape(i));
  }
  leak(t,count,flow);
  slap(t,count);
  words(t);
  return canvas;
}

async function render() {
  if(process.argv.includes('--preview')) {
    const samples=[.8,2.4,6.6,8.48,10.45,13.2];
    const sheet=createCanvas(1800,720);
    const ctx=sheet.getContext('2d');
    samples.forEach((time,i)=>ctx.drawImage(draw(time),600*(i%3),360*Math.floor(i/3),600,360));
    const file=path.join(os.tmpdir(),'kitchen-sink-check.png');
    require('node:fs').writeFileSync(file,sheet.toBuffer('image/png'));
    console.log(file);
    return;
  }
  const n=195, ms=80;
  const frames=Buffer.alloc(W*H*3*n);
  for(let i=0;i<n;i++) {
    const frame=draw(i*ms/1000);
    const rgb=await sharp(frame.data(),{raw:{width:W,height:H,channels:4}}).removeAlpha().raw().toBuffer();
    rgb.copy(frames,i*W*H*3);
  }
  await sharp(frames,{raw:{width:W,height:H*n,pageHeight:H,channels:3},limitInputPixels:false})
    .gif({loop:0,delay:Array(n).fill(ms),effort:3,dither:0,colours:128}).toFile(target+'.gif');
  await sharp(draw(13.2,2).toBuffer('image/png')).png().toFile(target+'.png');
  const {pages,delay}=await sharp(target+'.gif').metadata();
  const total=delay.reduce((a,b)=>a+b,0);
  if(total!==n*ms || pages<2)throw new Error('Invalid animation');
  console.log(pages+' frames, '+total+' ms');
}
render().catch(e=>{console.error(e);process.exitCode=1;});

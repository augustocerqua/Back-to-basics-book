import * as THREE from 'three';

// Model coordinates are points on the 1440 x 1080 plate, with depth toward the reader.
export const rig = new THREE.Group();
export const parts = [];
const sides = [-1, 1];
const vec = (x, y, z = 0) => new THREE.Vector3(x, -y, z);
const enamel = (color, shine = 35, specular = 0x38352e) =>
  new THREE.MeshPhongMaterial({color, shininess: shine, specular});
const ivory = enamel(0xfff4db);
const brass = enamel(0xd99842, 24, 0xffdf96);
const bronze = enamel(0x9b622f, 20, 0xae7845);
const steel = enamel(0x264456, 30, 0x759caa);
const dark = enamel(0x102039, 46, 0x355473);
const jade = enamel(0x1b908b, 30, 0x90f4ef);
const light = new THREE.MeshBasicMaterial({color: 0x89f5dc});
const ink = '#132536';

function part(name, x, y, start, dx, dy, spin, z = 0) {
  const group = new THREE.Group();
  rig.add(group);
  parts.push({name, group, start, at:vec(x,y,z), offset:vec(dx,dy,-110), spin});
  return group;
}
function mesh(g, geo, mat, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(geo, mat);
  m.position.copy(vec(x,y,z));
  g.add(m);
  return m;
}
function oval(g, x,y,z, rx,ry,rz, mat) {
  const m = mesh(g, new THREE.SphereGeometry(1,24,14),mat,x,y,z);
  m.scale.set(rx,ry,rz);
  return m;
}
function pipe(g, points, radius, mat) {
  const path = new THREE.CatmullRomCurve3(points.map(p => vec(...p)));
  return mesh(g,new THREE.TubeGeometry(path,points.length * 5,radius,10),mat);
}
function ring(g,x,y,z,r,w,mat) {
  return mesh(g,new THREE.TorusGeometry(r,w,8,36),mat,x,y,z);
}
function joint(g,x,y,z,r) {
  oval(g,x,y,z,r,r,r,steel);
  ring(g,x,y,z+r*.53,r*.85,r*.105,brass);
  ring(g,x,y,z+r*.87,r*.49,r*.08,jade);
  oval(g,x,y,z+r*.95,r*.29,r*.29,r*.17,brass);
  oval(g,x,y,z+r*1.1,r*.14,r*.14,r*.05,light);
}
function plate(g,shape,z,depth,edge,mat) {
  return mesh(g, new THREE.ExtrudeGeometry(shape, {
    depth, bevelEnabled:true, bevelThickness:edge, bevelSize:edge,
    bevelSegments:4, curveSegments:12
  }),mat,0,0,z-depth);
}

// Printed lettering on the enamel. Rasterize at high resolution to keep small
// characters crisp during the turns, without stretching individual letters.
function print(g,word,x,y,z,width,height,angle = 0,color = ink,arc = 0) {
  const h = height*1.6 + Math.abs(arc)*2;
  const canvas = document.createElement('canvas');
  canvas.width = Math.ceil(width*4);
  canvas.height = Math.ceil(h*4);
  const c = canvas.getContext('2d');
  c.translate(canvas.width/2, canvas.height/2);
  c.scale(4,4);
  c.fillStyle = color;
  c.font = 'bold ' + height + 'px "Arial Narrow", Arial, sans-serif';
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  if (!arc) c.fillText(word,0,0,width-1);
  else {
    const widths = [...word].map(l => c.measureText(l).width+.5);
    const total = widths.reduce((a,b) => a+b);
    const scale = Math.min(1,(width-8)/total);
    let at = -total/2;
    [...word].forEach((l,i) => {
      const px = (at + widths[i]/2)*scale, f = 2*px/width;
      c.save();
      c.translate(px,arc*(f*f-.5));
      c.rotate(Math.atan(4*arc*f/width));
      c.scale(scale,1);
      c.fillText(l,0,0);
      c.restore();
      at += widths[i];
    });
  }
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;
  const mat = new THREE.MeshBasicMaterial({map, transparent:true, depthWrite:false});
  mesh(g,new THREE.PlaneGeometry(width,h),mat,x,y,z).rotation.z = angle;
}

const skull = part('Head',0,141,-.53,0,-50,-1);
const face = new THREE.Shape();
face.moveTo(0,87);
face.bezierCurveTo(58,87,91,55,83,1);
face.bezierCurveTo(81,-13,75,-19,76,-26);
face.bezierCurveTo(80,-45,60,-45,47,-50);
face.quadraticCurveTo(35,-55,34,-66);
face.lineTo(-34,-66);
face.quadraticCurveTo(-35,-55,-47,-50);
face.bezierCurveTo(-60,-45,-80,-45,-76,-26);
face.bezierCurveTo(-75,-19,-81,-13,-83,1);
face.bezierCurveTo(-91,55,-58,87,0,87);
for (const s of sides) {
  const socket = new THREE.Path();
  socket.absellipse(s*39,-14,25,22,0,2*Math.PI,true);
  face.holes.push(socket);
  oval(skull,s*39,14,4,29,26,12,dark);
  ring(skull,s*39,14,12,22,1.8,brass).scale.y=.9;
  print(skull,s<0?'Y(1)':'Y(0)',s*39,14,20,36,19,0,'#9bf6e5');
}
const nose = new THREE.Path();
nose.moveTo(0,-24);
nose.bezierCurveTo(-5,-28,-14,-47,-7,-45);
nose.lineTo(0,-42);
nose.bezierCurveTo(15,-51,9,-38,0,-24);
face.holes.push(nose);
oval(skull,0,-7,-28,82,80,30,steel);
plate(skull,face,27,19,4.2,ivory);
print(skull,'COUNTERFACTUAL',0,-45,32,151,23,0,ink,29);
print(skull,'POTENTIAL OUTCOMES',0,-22,32,120,14);
for (const s of sides) {
  joint(skull,s*83,2,-1,11);
  pipe(skull,[[s*9,-78,31],[s*36,-71,31],[s*56,-59,31]],1.4,brass);
  pipe(skull,[[s*64,34,32],[s*50,40,32],[s*36,40,32]],1.7,bronze);
  pipe(skull,[[s*58,42,6],[s*50,69,11],[s*32,85,12],[0,89,13]],7,ivory);
  pipe(skull,[[s*49,59,17],[s*41,72,19],[s*25,81,18],[0,82,18]],3,brass);
}
oval(skull,0,74,7,40,12,10,dark);
for (let i=-3.5;i<4;i++) {
  oval(skull,i*8,67-i*i*.21,24,3.8,7.2,5,ivory);
  oval(skull,i*8,77-i*i*.21,20,3.7,5,5,ivory);
}

for (let i=0;i<20;i++) {
  const y=243+i*18.6, r=13+Math.abs(i-7)*.5;
  const g=part('Spine',0,y,2.88+i*.068,(i%2?1:-1)*145,-38,(i%2?1:-1)*1.6,-40);
  oval(g,0,0,0,10,16,10,steel);
  oval(g,0,0,0,r+8,6,9,brass);
  oval(g,0,0,4,r,9,11,ivory);
  ring(g,0,0,14,5,1.8,bronze);
  oval(g,0,0,15,3.8,3.8,2,jade);
}

const hips=part('Pelvis',0,617,4.14,0,188,-1);
for (const s of sides) {
  const shape = new THREE.Shape();
  shape.moveTo(0,20);
  shape.bezierCurveTo(35,51,98,63,105,43);
  shape.bezierCurveTo(119,11,80,-1,74,-25);
  shape.bezierCurveTo(41,-53,18,-41,0,-12);
  shape.closePath();
  const wing=plate(hips,shape,5,20,6,ivory);
  wing.scale.x=s;
  pipe(hips,[[0,-22,5],[s*46,-48,5],[s*100,-50,5],[s*109,-32,5]],3,brass);
  pipe(hips,[[s*67,11,-4],[s*63,48,3],[s*36,58,8],[s*17,44,7],[0,22,6]],9,ivory);
  pipe(hips,[[s*69,19,-7],[s*59,49,-7],[s*34,54,-7],[0,28,-7]],4,brass);
  joint(hips,s*91,-27,12,7);
}
oval(hips,0,0,5,31,37,11,ivory);
print(hips,'REGRESSION',0,-19,18,136,23);
print(hips,'DISCONTINUITY',0,3,18,143,23);
print(hips,'DESIGN',0,24,18,78,19);

for (const s of sides) {
  const g=part('Collar',0,265,3.46,s*159,-55,s*1.25);
  pipe(g,[[0,8,-2],[s*48,-4,4],[s*111,-6,5],[s*163,18,0]],11,ivory);
  pipe(g,[[0,12,0],[s*48,6,4],[s*111,4,5],[s*163,24,0]],3,brass);
  pipe(g,[[s*49,4,-33],[s*124,10,-33],[s*105,86,-33]],16,steel);
  joint(g,s*163,18,0,27);
  joint(g,s*24,9,9,12);
}
const names=['RANDOMIZED','CONTROLLED TRIALS','DIFFERENCE-IN-DIFFERENCES',
  'SYNTHETIC CONTROL','INSTRUMENTAL VARIABLES','FORECASTING'];
names.forEach((name,i)=>{
  const w=[104,121,133,132,122,103][i], s=i%2?1:-1;
  const g=part('Ribs',0,313+i*35,6.42+i*.31,s*168,-46,s*1.7);
  for(const side of sides) {
    pipe(g,[[0,-9,-41],[side*w*.9,-7,-37],[side*(w+5),4,1],[side*(w-10),0,26]],7,bronze);
  }
  const shape=new THREE.Shape();
  shape.moveTo(-w,-6);
  shape.bezierCurveTo(-w-1,19,-w*.45,13,0,13);
  shape.bezierCurveTo(w*.45,13,w+1,19,w,-6);
  shape.bezierCurveTo(w-2,-12,w*.72,-14,0,-14);
  shape.bezierCurveTo(-w*.72,-14,-w+2,-12,-w,-6);
  plate(g,shape,38,12,2.5,ivory);
  print(g,name,0,0,41,2*w-23,i===2||i===4?22:24);
  for (const side of sides) oval(g,side*(w-6),1,40,2.4,2.4,1.6,brass);
});

// Each long bone has a turned profile, a pair of cuffs and a recessed pin.
function bone(name,a,b,start,s,word,r) {
  const dx=b[0]-a[0],dy=b[1]-a[1], length=Math.hypot(dx,dy);
  const g=part(name,(a[0]+b[0])/2,(a[1]+b[1])/2,start,126*s,66,s*1.13);
  const shaft=new THREE.Group();
  g.add(shaft);
  shaft.rotation.z=Math.atan2(dx,dy);
  const half=length/2;
  const profile=[[0,0],[.9,0],[1.16,.06],[1.12,.12],[.91,.23],[.85,.5],
    [.91,.77],[1.12,.88],[1.16,.94],[.9,1],[0,1]];
  mesh(shaft,new THREE.LatheGeometry(profile.map(([v,u])=>
    new THREE.Vector2(v*r,(length-28)*(u-.5))),24),ivory);
  for(const end of sides) {
    ring(shaft,0,end*(half-24),0,r*1.14,2.9,brass).rotation.x=Math.PI/2;
    ring(shaft,0,end*(half-30),0,r,1.2,bronze).rotation.x=Math.PI/2;
  }
  pipe(shaft,[[s*r,24-half,-5],[s*r*1.28,1,-7],[s*r,half-24,-5]],3.5,brass);
  print(shaft,word,0,0,r*1.16,length-67,r*1.25,Math.PI/2*s);
  return g;
}

for(const s of sides) {
  const t=9.5+(s+1)*.18;
  const shoulder=[s*163,283], elbow=[s*210,457], wrist=[s*246,610];
  const arm=bone('Arm',shoulder,elbow,t,s,s<0?'MATCHING':'COVARIATES',19);
  joint(arm,s*23.5,87,0,20);
  const fore=bone('Arm',elbow,wrist,t+.48,s,s<0?'BALANCE':'OVERLAP',17);
  joint(fore,s*18,76.5,0,16);
  const hand=part('Hand',wrist[0],wrist[1],t+1.02,s*124,78,s*1.12);
  for(let i=0;i<5;i++){
    const u=i-2, x=s*(u*11+8), f=s*(u*19+15);
    const y=99-u*u*4-(i===0?10:0);
    pipe(hand,[[s*(u*4+1),8,0],[x,39,2]],4.7,ivory);
    joint(hand,x,40,1,5.6);
    pipe(hand,[[x,43,1],[(x+f)/2,66,4]],4,ivory);
    oval(hand,(x+f)/2,68,4,4.5,4.5,4,brass);
    pipe(hand,[[(x+f)/2,70,4],[f,y,7],[f-s*2,y+5,9]],3.4,ivory);
    oval(hand,f-s*2,y+5,9,3.4,3.4,3.4,ivory);
  }
  const hip=[s*66,672],knee=[s*84,836],ankle=[s*97,993];
  const leg=bone('Leg',hip,knee,12.38+(s+1)*.11,s,s<0?'ATE':'ATT',21);
  joint(leg,-s*9,-82,0,23);
  joint(leg,s*9,82,0,22);
  const shin=bone('Leg',knee,ankle,12.97+(s+1)*.11,s,s<0?'CATE':'LATE',19);
  joint(shin,s*6.5,78.5,0,15);
  const foot=part('Foot',s*97,993,13.55+(s+1)*.12,s*80,90,s*.93);
  for(let j=0;j<5;j++) {
    const x=s*(33-j*10),y=21+j*3;
    pipe(foot,[[x*.3,6,0],[x*.75,17,j*7],[x+s*9,y,j*8]],5,ivory);
    oval(foot,x+s*10,y,j*8,5.4,5,5,brass);
    pipe(foot,[[x+s*13,y,j*8],[x+s*(31-j*3),y+9,j*9]],4.8,ivory);
    oval(foot,x+s*(31-j*3),y+9,j*9,5,5,5,ivory);
  }
  oval(foot,0,22,-9,16,12,18,ivory);
}

'use strict';
// Local metres, north up. All picking and distance calculations use the same
// source coordinates as the mesh records, independently of canvas resolution.
window.layerInspector=function(data,atlas){
 const $=s=>document.getElementById('lm'+s),view=$('View'),ctx=view.getContext('2d');
 const motion=window.campusMotion||{};
 const area=document.getElementById('layers'),groups=data.map,bg=data.backdrop;
 const colors={a:'#4a7b8d',b:'#a35d43',p:'#657371',r:'#a86a12',f:'#416ca3',t:'#387755',h:'#917a30',m:'#b68c22',u:'#3a5563',d:'#8d4986'};
 const labels={a:'校界水域',b:'楼栋',p:'铺装',r:'路轴',f:'设施',t:'乔灌木',h:'草坡线',m:'标线',u:'路面部件',d:'复测点'};
 const styles={roadedge:'#a7aea6',asphalt:'#c1c6c5',walk:'#f6f2e7',pondwalk:'#f6ebcf',east:'#efe0c5',avenue:'#f5f1df',apron:'#ede9da'};
 const on=new Set(['a','b','p','r','t','f','h','m','u']);
 const flat=[],index=new Map(),toggles={},survey=new Map(atlas.revision.rows.map(r=>[r.id,r]));
 const intersections=new Map(data.cross.map(q=>[q.号,q])),byMark=new Map();
 for(const q of data.cross)q.读数.forEach((r,i)=>{
   const j=q.组合.map((p,n)=>[p,n]).filter(([p])=>p.序.includes(i))
       .sort(([a],[b])=>b.交会锐角_deg-a.交会锐角_deg)[0][1];
   byMark.set(r.机位+'/'+r.点号,'#layers/cross/'+q.号+'/'+(j+1));
 });
 const beam=['#126a66','#6a4d9c'];
 let cross=null;
 const pick=$('Find'),category=$('Kind'),limit=$('Limit');
 const clamp=(q,l,h)=>Math.max(l,Math.min(q,h)),dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
 const fmt=(n,k=2)=>Number(n).toFixed(k),pair=(p,k=3)=>p.map(x=>fmt(x,k)).join(' / ');
 const count=n=>n.toLocaleString('en-US');
 const node=(tag,value,cls='')=>{const el=document.createElement(tag);if(value!=null)el.textContent=value;el.className=cls;return el;};
 const pressed=(el,value)=>el.setAttribute('aria-pressed',String(value));
 const tone=(el,k)=>el.style.setProperty('--swatch',colors[k]);
 const action=(label,fn,cls='')=>{const el=node('button',label,cls);el.onclick=fn;return el;};
 const link=(title,url)=>{const el=node('a',title);el.href=url;if(!url.startsWith('#')){el.target='_blank';el.rel='noopener';}return el;};
 const shape=(sets,closed=true)=>{
   const p=new Path2D();
   for(const seq of sets){
     p.moveTo(...seq[0]);
     for(let i=1;i<seq.length;i++)p.lineTo(...seq[i]);
     if(closed)p.closePath();
   }
   return p;
 };
 const names=(g,o)=>{
   const p=o.p;
   if(g==='f')return p.位置+' · '+p.类型+' '+p.组内序号;
   if(g==='t')return p.类型+' · '+p.原型.replace(/^(BOT_|ME_)/,'').replace(/_\d+$/,'')+' '+p.序号;
   if(g==='d')return p.位置+' · '+p.部位;
   if(g==='h')return '草坡线 +'+fmt(p.相对Z_m)+' m';
   return p.名称||p.道路;
 };
 const normalize=q=>String(q).toLowerCase().replace(/[\s·｜]/g,'');
 for(const [k,group] of Object.entries(groups)){
   const toggle=action(null,()=>toggleLayer(k));
   tone(toggle,k);toggle.dataset.key=k;toggle.title=group.title+' · '+count(group.rows.length);
   pressed(toggle,on.has(k));toggle.append(node('i'),node('span',labels[k]));$('Legend').append(toggle);
   toggles[k]=toggle;
   category.append(new Option(group.title,k));
   const file=link(group.title+' '+count(group.rows.length),group.file);
   file.download=group.file.split('/').pop();
   file.insertAdjacentHTML('beforeend','<svg aria-hidden="true"><use href="#down"/></svg>');
   $('Downloads').append(file);
   for(const row of group.rows){
     row.kind=k;row.name=names(k,row);
     row.search=normalize([row.id,row.name,labels[k],row.p.对象,row.p.原型,row.p.用途,row.p.承托对象,row.p.要素ID,row.p.底图编号,
       row.p.分组,row.p.承托,row.p.编号,row.p.类型,row.p.位置依据,row.chosen?'建议复测':''].join(' '));
     if(row.path)row.draw=shape(row.path,k!=='r'&&k!=='h');
     else row.bounds=[...row.xy,...row.xy];
     index.set(row.id,row);
   }
 }
 for(const k of ['b','r','f','h','a','d','u','m','t','p'])flat.push(...groups[k].rows);
 const water=bg.water.map(p=>shape(p)),field=bg.pitch.map(p=>shape(p));
 const track=bg.track.map(p=>shape([p])),turf=shape([bg.turf]);
 const boundary=index.get('a1'),extent=boundary.bounds;
 const bounds=(xy)=>[Math.min(...xy.map(p=>p[0])),Math.min(...xy.map(p=>p[1])),Math.max(...xy.map(p=>p[0])),Math.max(...xy.map(p=>p[1]))];
 const full=bounds(flat.flatMap(o=>[o.bounds.slice(0,2),o.bounds.slice(2)]));
 const coords=p=>'X '+fmt(p[0])+'　Y '+fmt(p[1])+' m';
 const [east,north,angle]=data.frame,c=Math.cos(angle),s=Math.sin(angle);
 const grid=([x,y])=>[east+c*x+s*y,north-s*x+c*y];
 let cx=0,cy=0,w=0,h=0,dpr=1,z=1,framed=extent,framePad=1.12,pending=false;
 let active=null,ray=null,hover=null,results=flat,matches=null,emphasis=false,maxShown=48,clearance=null;
 let measure=false,points=[],magnet=null,ptCursor=null,stack=[];
 const pointers=new Map();
 let grip=null;
 const screen=([x,y])=>[w/2+(x-cx)*z,h/2+(cy-y)*z];
 const local=([x,y])=>[cx+(x-w/2)/z,cy-(y-h/2)/z];
 function redraw(){
   if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;if(!area.hidden)paint();});}
 }
 function fit(box,padding=1.12){
   framed=box;framePad=padding;
   if(w<=14||h<=18)return;
   cx=(box[0]+box[2])/2;cy=(box[1]+box[3])/2;
   const minSpan=clearance ? .52 : 2;
   z=Math.min(850,Math.min((w-14)/Math.max(minSpan,box[2]-box[0]),(h-18)/Math.max(minSpan,box[3]-box[1]))/padding);
   redraw();
 }
 function size(){
   if(area.hidden||view.clientWidth<=14||view.clientHeight<=18)return;
   w=view.clientWidth;h=view.clientHeight;dpr=Math.min(window.devicePixelRatio||1,3);
   view.width=Math.round(w*dpr);view.height=Math.round(h*dpr);
   if(framed)fit(framed,framePad);else redraw();
 }
 new ResizeObserver(size).observe(view);
 function zoom(value,place=[w/2,h/2],target=local(place)){
   framed=null;z=clamp(value,Math.min(w/1570,h/1160),850);
   cx=target[0]-(place[0]-w/2)/z;cy=target[1]+(place[1]-h/2)/z;
   clampCentre();redraw();
 }
 function clampCentre(){
   cx=clamp(cx,full[0]-24,full[2]+24);cy=clamp(cy,full[1]-24,full[3]+24);
 }
 function locate(feature){
   if(!feature)return;
   const [x,y]=feature.xy,range=feature.kind==='t'?11:feature.kind==='f'?17:27;
   fit(feature.path?feature.bounds:[x-range,y-range,x+range,y+range],1.45);
 }
 function visible(o,margin=9){
   const [l,b,r,t]=o.bounds;
   return r>=cx-(w/2+margin)/z&&l<=cx+(w/2+margin)/z&&t>=cy-(h/2+margin)/z&&b<=cy+(h/2+margin)/z;
 }
 const visibleRows=(k,margin=9)=>on.has(k)?groups[k].rows.filter(o=>visible(o,margin)):[];
 function brush(path,fill,stroke=null,width=1){
   if(fill){ctx.fillStyle=fill;ctx.fill(path,'evenodd');}
   if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width/z;ctx.stroke(path);}
 }
 function segment(a,b,color,width=1){
   ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.lineWidth=width/z;ctx.strokeStyle=color;ctx.stroke();
 }
 function dot(p,r,fill,stroke=null,line=1){
   ctx.beginPath();ctx.arc(p[0],p[1],r/z,0,2*Math.PI);
   if(fill){ctx.fillStyle=fill;ctx.fill();}
   if(stroke){ctx.lineWidth=line/z;ctx.strokeStyle=stroke;ctx.stroke();}
 }
 function block(x,y,width,height,fill,stroke=null,line=1){
   const path=new Path2D();path.rect(x-width/2,y-height/2,width,height);
   brush(path,fill,stroke,line);
 }
 function sports(){
   for(const p of field)brush(p,'#b2cab0','#f0f3de',.65);
   const pale='#ffffed',pen=clamp(.12*z,.55,2.4);
   for(const [game,x,y,a,b] of bg.courts){
     block(x,y,a,b,game==='basketball'?'#cf9278':game==='tennis'?'#75aba9':'#92b096',pale,pen);
     if(z<.8)continue;
     if(game==='tennis'){
       for(const sign of [-1,1])block(x+sign*a/4,y,10.97,23.77,null,pale,pen);
     }else if(game==='basketball'){
       for(const sign of [-1,1])block(x,y+sign*(b/2-2.9),4.9,5.8,'#91ad95',pale,pen);
       dot([x,y],1.8*z,'#91ad95',pale,pen);
     }
     segment([x-a/2,y],[x+a/2,y],pale,pen);
   }
   brush(track[0],'#cf876c','#be785f',.8);
   for(let j=1;j<track.length;j++)if(z>=1.4||j===8)brush(track[j],null,'#fff5e8cc',clamp(z*.06,.44,1));
   brush(turf,'#93b47d');
   const [x,y,a,b]=bg.football;
   block(x,y,a,b,null,pale,pen);
   segment([x-a/2,y],[x+a/2,y],pale,pen);
   dot([x,y],9.15*z,null,pale,pen);
   for(const sign of [-1,1])for(const [wa,hb]of [[40.32,16.5],[18.32,5.5]])block(x,y+sign*(b-hb)/2,wa,hb,null,pale,pen);
 }
 function drawSite(){
   ctx.fillStyle='#eff0e8';ctx.fillRect(cx-w/z,cy-h/z,w*2/z,h*2/z);
   if(on.has('a')){
     brush(boundary.draw,'#e0e9d5');
     for(const waterway of water)brush(waterway,'#aed2d6','#84b9be',1);
     brush(index.get('a2').draw,'#91c1c9','#63999f',1.1);
   }
   // The thin grid locates the local axes. It is never used for picking.
   const step=z>15?5:z>5?10:z>1.8?25:100;
   for(let x=step*Math.ceil((cx-w/(2*z))/step);x<cx+w/(2*z);x+=step)
     segment([x,cy-h/z],[x,cy+h/z],'#284a4413',.8);
   for(let y=step*Math.ceil((cy-h/(2*z))/step);y<cy+h/(2*z);y+=step)
     segment([cx-w/z,y],[cx+w/z,y],'#284a4413',.8);
   for(const o of visibleRows('p'))brush(o.draw,styles[o.p.分区],z>4?'#51614d39':null,.7);
   sports();
   if(on.has('a')){
     ctx.setLineDash([7/z,4/z]);brush(boundary.draw,null,'#2c6465',1.35);ctx.setLineDash([]);
   }
   for(const o of visibleRows('h'))brush(o.draw,null,'#93743d',z<1?.65:1.15);
   for(const o of visibleRows('r')){
     brush(o.draw,null,'#fff8db',3.1);brush(o.draw,null,'#ae6a0e',1.45);
   }
   for(const o of visibleRows('m')){
     const yellow=o.p.线色==='黄';
     brush(o.draw,yellow?'#ffd666':'#fffefa',yellow?'#9b7018':'#7e827d',clamp(z*.012,.24,.85));
   }
   for(const o of visibleRows('u')){
     const stud=o.p.类型==='道钉';
     if(z<5)dot(o.xy,clamp(.33*z,.75,2),colors.u);
     else brush(o.draw,stud?'#efab34':'#465760','#233b47',.72);
   }
   for(const o of visibleRows('b')){
     ctx.save();ctx.translate(1.25/z,-1.55/z);brush(o.draw,'#8156372e');ctx.restore();
     brush(o.draw,o.id==='b67'?'#d38a62':o.p.基准面_m2>380?'#dbb19a':'#dfc9b7','#965c42',clamp(.23*z,.85,2.2));
   }
   for(const o of visibleRows('t',16)){
     const p=o.p,tree=p.类型==='乔木',outer=!p.校界内;
     const radius=tree?clamp(1.44*z,1.22,5.4):clamp(.66*z,.76,3.75);
     const f=tree?outer?'#7195729c':'#4a7855bd':outer?'#8ea78499':'#84a565c9';
     dot(o.xy,radius,f,z>=2.4?'#436b4277':null,.65);
     if(z>4.5)dot(o.xy,1.15,'#224c35');
   }
   for(const o of visibleRows('f')){
     const [x,y]=o.xy,p=o.p,border=p.类型==='银杏树池';
     if(z>4)block(x,y,p.底座X跨度_m,p.底座Y跨度_m,border?null:'#547aa345','#41699b',.9);
     const unit=clamp(z*.64,2,4.5)/z;
     if(!border||z<4)block(x,y,unit*1.4,unit*1.4,border?null:'#2f5f96',border?'#24477a':'#fcfcff',z<1.4?.38:.75);
   }
   for(const o of visibleRows('d')){
     dot(o.xy,o.chosen?4.9:3.4,o.chosen?'#954a86':'#fefaf8','#813a76',1);
     if(o.chosen)dot(o.xy,1.65,'#fff');
   }
 }
 function highlight(o,stroke='#a13822',strong=false){
   const p=o.xy;
   if(o.kind==='t'&&o.p.本轮平移_m>.001&&strong){
     const from=o.old.slice(0,2);segment(from,p,'#96394f',2.3);dot(from,4,'#fff','#96394f',1.6);
   }
   if(o.path){
     brush(o.draw,null,'#ffffffd9',strong?5:3);
     brush(o.draw,'abpmu'.includes(o.kind)?'#f089403d':null,stroke,strong?2.7:1.8);
   }else{
     dot(p,strong?7:3.4,'#fff',stroke,strong?2.7:1.2);
     dot(p,strong?3.5:2,stroke);
   }
 }
 function lineOfSight(){
   const {origin,point}=ray;
   const end=point.xyz;
   segment(origin,end,'#ffffffd9',4);
   ctx.setLineDash([6/z,4/z]);segment(origin,end,'#0d5249',2.3);ctx.setLineDash([]);
   dot(origin,6.8,'#17594e','#fff',2);
   const alt=point.trace.alternate;
   if(alt){
     segment(origin,alt.xyz,'#bc527c',1.2);
     block(alt.xyz[0],alt.xyz[1],10/z,10/z,'#bc527c','#fff',1.9);
   }
   dot(end,6.35,'#b23f28','#fff',2);
 }
 function drawPair(){
   const {rec,p,images,ends}=cross;
   const ref=rec.工程坐标_m,mid=p.中点_m;
   images.forEach((r,j)=>{
     const a=r.机位原点_m,b=ends[j];
     segment(a,b,'#fffffff0',4.5);
     segment(a,b,beam[j],2.1);
     dot(a,6.2,beam[j],'#fff',1.8);
     dot(b,4,beam[j],'#fff',1.45);
   });
   if(mid){
     segment(...ends,'#2e3443',2.2);
     ctx.setLineDash([4/z,3/z]);segment(ref,mid,'#9f411e',2.3);ctx.setLineDash([]);
     block(mid[0],mid[1],11/z,11/z,'#192f40','#fff',1.8);
   }
   dot(ref,6,'#bd4127','#fff',2);
 }
 function callout(p,str,color='#2e4938',size=12,stroke='#fffef7',bold=600){
   const [u,v]=p;
   ctx.font=bold+' '+size+'px "Microsoft YaHei",sans-serif';
   ctx.textAlign='center';ctx.textBaseline='middle';
   if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=3.4;ctx.strokeText(str,u,v);}
   ctx.fillStyle=color;ctx.fillText(str,u,v);
 }
 function textLayer(){
   const taken=[];
   function label(xy,title,color,sz=12,dy=0,offset=0){
     const [x,y]=screen(xy),p=[x+offset,y+dy];
     ctx.font='600 '+sz+'px "Microsoft YaHei",sans-serif';
     const a=ctx.measureText(title).width/2+4,b=sz/2+4;
     if(p[0]<a||p[0]>w-a||p[1]<b||p[1]>h-b||taken.some(([u,v,l,r])=>Math.abs(u-p[0])<a+l&&Math.abs(v-p[1])<b+r))return;
     taken.push([...p,a,b]);callout(p,title,color,sz);
   }
   if(ray){
     label(ray.origin,'机位','#16594e',13,-15);
     label(ray.point.xyz,ray.point.id,'#a73826',13,-16);
     if(ray.point.trace.alternate)label(ray.point.trace.alternate.xyz,'备选','#9e3461',12,15);
   }
   if(cross){
     label(cross.rec.工程坐标_m,'模型点','#a73826',13,-16);
     if(cross.p.中点_m)label(cross.p.中点_m,'中点','#192f40',13,18);
     cross.images.forEach((r,j)=>label(r.机位原点_m,'机位 '+(j?'B':'A'),beam[j],13,-17));
   }
   if(section.current){
     const {a,b}=section.current;
     label(a,'A','#893148',14,-16);label(b,'B','#893148',14,-16);
   }
   if(active&&visible(active))label(active.xy,active.id+' '+active.name,'#9a3925',13,active.path?0:-16);
   if(hover&&hover!==active)label(hover.xy,hover.id+' '+hover.name,'#183f38',13,-15);
   const important=new Set(['b01','b66','b67','b04','b03','b09','b42','b47','b19','b59','b02','b34']);
   const bld=visibleRows('b').sort((a,b)=>(important.has(b.id)-important.has(a.id))||b.p.基准面_m2-a.p.基准面_m2);
   for(const o of bld){
     if(o===active)continue;
     const area=o.p.基准面_m2*z*z;
     const title=o.name.replace(/（.*$/,'').replace(' · 阳光服务大厅','');
     const name=(!title.startsWith('未命名')&&(important.has(o.id)||area>2200));
     if(area>340||important.has(o.id))label(o.xy,name?(z>2.05?o.p.编号+' ':'')+title:o.p.编号,'#543b2e',name?clamp(11+z*.75,11,14):11);
   }
   if(on.has('a'))label(index.get('a2').xy,'景观湖','#316d74',12);
   if(z>.5)label(bg.football,'田径场','#31543c',12);
   for(const o of visibleRows('r'))if(z>1.65||o.id==='r5')label(o.xy,o.name,'#83561e',12);
   if(z>1.4)for(const o of visibleRows('d'))label(o.xy,o.id,'#793d6c',11,13);
   if(z>5.2)for(const o of visibleRows('f'))label(o.xy,o.p.类型,'#2d5282',11,12);
   if(z>8.5)for(const o of visibleRows('h'))label(o.xy,'+'+fmt(o.p.相对Z_m),'#715832',11);
 }
 function paint(){
   if(w<=14||h<=18)return;
   view.dataset.frame=JSON.stringify([cx,cy,z,w,h]);
   ctx.setTransform(dpr*z,0,0,-dpr*z,(w/2-cx*z)*dpr,(h/2+cy*z)*dpr);
   ctx.lineJoin='round';ctx.lineCap='round';
   drawSite();
   if(emphasis&&matches)for(const o of matches)if(on.has(o.kind)&&visible(o))highlight(o,'#b03859');
   if(hover&&hover!==active&&on.has(hover.kind))highlight(hover,'#227160');
   if(active&&on.has(active.kind))highlight(active,'#b03b21',true);
   if(ray)lineOfSight();
   if(cross)drawPair();
   if(section.current){
     const {a,b,point}=section.current;
     segment(a,b,'#ffffffdb',5);segment(a,b,'#8c3050',2.4);
     for(const p of [a,b])dot(p,5,'#8c3050','#fff',1.8);
     if(point)dot(point,6,'#b9381e','#fff',2.2);
   }
   if(clearance&&!measure){
     const [a,b]=active.p.净距端点XY_m;
     highlight(clearance,'#136f65');
     segment(a,b,'white',4.2);segment(a,b,'#1c3443',1.8);
     for(const p of [a,b])dot(p,2.7,'#1c3443','#fff',1.1);
   }
   if(measure){
     const [a,b]=points;
     if(a&&(b||magnet)){
       const q=b||magnet;
       segment(a,q,'#ffffffd9',5);segment(a,q,'#9d3a57',2.6);
     }
     for(const q of points)dot(q,5.8,'#a33655','#fff',2);
     if(magnet&&points.length<2)dot(magnet,5,'#fff','#a33655',2);
   }
   ctx.setTransform(dpr,0,0,dpr,0,0);textLayer();
   if(clearance&&!measure){
     const [a,b]=active.p.净距端点XY_m;
     const [x,y]=screen([(a[0]+b[0])/2,(a[1]+b[1])/2]);
     callout([x,y-19],fmt(dist(a,b),4)+' m','#17394a',14);
   }
   const ideal=(w<425?70:115)/z,order=10**Math.floor(Math.log10(ideal));
   const len=order*[5,2,1].find(n=>n*order<=ideal+1e-9);
   $('Scale').firstElementChild.textContent=Number(len.toFixed(3))+' m';
   $('Scale').lastElementChild.style.width=len*z+'px';
   updateDistance();
 }
 function nearby(pos,extra=0){
   const [x,y]=pos,items=[];
   ctx.save();ctx.setTransform(1,0,0,1,0,0);
   for(const k of ['d','f','u','m','t','b','r','h','p','a']){
     if(!on.has(k))continue;
     const tolerance=(k==='d'?8:k==='f'?6.5:k==='t'?5.5:k==='r'?4:3)+extra;
     const radius=tolerance/z;
     ctx.lineWidth=2*radius;
     for(const o of groups[k].rows){
       const [l,b,r,t]=o.bounds;
       if(x<l-radius||x>r+radius||y<b-radius||y>t+radius)continue;
       let rank=null;
       if(!o.path){
         const d=dist(o.xy,pos)*z;
         if(d<=tolerance)rank=d+(k==='d'?-2:k==='f'?-1:0);
       }else if(k==='h'||k==='r'){
         if(ctx.isPointInStroke(o.draw,x,y))rank=k==='r'?3.3:4.6;
       }else if(ctx.isPointInPath(o.draw,x,y,'evenodd')){
         rank=k==='u'?1:k==='m'?1.5:k==='b'?2.75:k==='a'?(o.id==='a1'?100:15):12;
       }else if((k==='u'||k==='m')&&ctx.isPointInStroke(o.draw,x,y)){
         rank=k==='u'?4.4:5.4;
       }else if(k==='b'&&ctx.isPointInStroke(o.draw,x,y))rank=6;
       if(rank!=null)items.push({o,rank});
     }
   }
   ctx.restore();items.sort((a,b)=>a.rank-b.rank);
   return items.map(v=>v.o);
 }
 function nearest(pos){
   if(!$('Snap').checked)return pos;
   let best=10/z,found=null;
   function take(q){const d=dist(q,pos);if(d<best){best=d;found=q.slice(0,2);}}
   for(const k of on)for(const o of groups[k].rows){
     const [l,b,r,t]=o.bounds;
     if(pos[0]<l-best||pos[0]>r+best||pos[1]<b-best||pos[1]>t+best)continue;
     if(!o.path)take(o.xy);else for(const ring of o.path)for(const q of ring)take(q);
   }
   if(clearance)for(const pt of active.p.净距端点XY_m)take(pt);
   if(ray){take(ray.origin);take(ray.point.xyz);if(ray.point.trace.alternate)take(ray.point.trace.alternate.xyz);}
   if(cross)for(const p of pairPoints(true))take(p);
   return found||pos;
 }
 function updateDistance(){
   const box=$('MeasureTip');
   $('Slice').hidden=!measure||points.length!==2||dist(...points)<.00101;
   box.hidden=!measure;
   if(!measure){delete box.dataset.distance;delete box.dataset.xy;return;}
   const [a,b]=points;
   const last=b||magnet;
   const snapped=magnet&&magnet!==ptCursor?' · 已吸附':'';
   box.textContent=!a?'选择起点'+snapped:last?(b?'平距 ':'选择终点 · ')+fmt(dist(a,last))+' m'+
     (b?'　再点开始新测线':snapped):'选择终点';
   if(a&&b){
     box.dataset.distance=String(dist(a,b));box.dataset.xy=JSON.stringify(points);
     $('Hint').textContent='起点 '+coords(a)+'　终点 '+coords(b)+'。仅量取工程平面直线距离，不含高差。';
   }else{delete box.dataset.distance;delete box.dataset.xy;
     $('Hint').textContent='选择两点测平距。可吸附到可见图层的点或折点，按 Esc 退出。';}
 }
 const instructions=$('Hint').textContent;
 function ruler(enable){
   if(enable&&section.current)select(null);
   measure=enable;magnet=null;hover=null;points=[];pressed($('Ruler'),enable);
   view.style.cursor='';updateDistance();
   view.dataset.mode=enable?'distance':'pick';
   $('Clear').hidden=$('SnapBox').hidden=!enable;
   $('Hint').textContent=enable?'选择两点测平距。可吸附到可见图层的点或折点，按 Esc 退出。':instructions;
   redraw();
 }
 function current(key){
   const token='#layers'+(key?'/'+key:'');
   if(location.hash!==token)history.replaceState(null,'',token);
 }
 function select(o,focus=true,save=true,hits=[]){
   section.reset();
   cross=null;area.classList.remove('lmCrossing');
   $('Stereo').textContent='照片交会';$('Stereo').href='#layers/cross/C024/2';
   $('PairPhotos').hidden=true;$('PairPhotos').replaceChildren();
   if(!measure)$('Hint').textContent=instructions;
   active=o;stack=hits;hover=null;ray=null;clearance=null;
   if(o&&!on.has(o.kind)){on.add(o.kind);pressed(toggles[o.kind],true);}
   if(save)current(o?.id);
   if(focus&&o)locate(o);
   $('Focus').disabled=!o;
   $('Plan').href=o?.kind==='b'?'#map/'+o.p.编号:'#map';
   for(const el of $('List').querySelectorAll('.lmLine'))el.setAttribute('aria-current',String(el.dataset.id===o?.id));
   details();
   motion.animate?.($('Detail'),[{opacity:0,transform:'translate3d(0,8px,0)'},{opacity:1,transform:'none'}],{duration:260});
   redraw();
 }
 function toggleLayer(k){
   if(clearance?.kind===k)clearance=null;
   if(on.has(k)){
     on.delete(k);hover=null;
     if(active?.kind===k)select(null);
   }else on.add(k);
   stack=stack.filter(o=>on.has(o.kind));pressed(toggles[k],on.has(k));
   details();
   motion.animate?.($('Detail'),[{opacity:0,transform:'translate3d(0,8px,0)'},{opacity:1,transform:'none'}],{duration:220});
   redraw();
 }
 function details(){
   if(section.current)return;
   const box=$('Detail'),o=active,other=$('Overlap');
   other.hidden=stack.length<2;other.replaceChildren();
   if(stack.length>1){
     other.append(document.createTextNode('同处候选 '));
     for(const item of stack){
       const b=action(item.id,()=>select(item,false,true,stack));
       b.title=item.name;pressed(b,item===o);other.append(b);
     }
   }
   const title=node('h2'),refs=node('div','','lmRef');
   const say=(value,cls='')=>box.append(node('p',value,cls));
   const target=(msg,href)=>refs.append(link(msg,href));
   box.replaceChildren(title);
   box.dataset.id=o?.id||'';
   if(cross){pairDetails(box,title,say,refs,target);return;}
   if(ray){
     const {origin,point:q,row}=ray,t=q.trace;
     box.dataset.id='ray/'+row.id+'/'+q.id;
     title.append(node('code',q.id),document.createTextNode(q.name));
     say(row.name+'　·　相机至目标平距 '+fmt(dist(origin,q.xyz))+' m，斜距 '+fmt(t.range)+' m。','lmVal');
     say('机位 XYZ　'+pair(origin)+' m','lmMono');say('目标 XYZ　'+pair(q.xyz)+' m','lmMono');
     say('绿色为机位，砖红色为原参考点。虚线只表示模型平面投影。');
     if(t.alternate)say('粉色方块为'+t.alternate.name+'，与原点相距 '+fmt(t.alternate.offset)+' m（三维）。备选部位待核。');
     if(t.near)say('最近场景面　'+t.near[1]+'，面 '+t.near[2]+'。');
     else say('参考点附近 2 m 内未发现非 BOT_ 网格面。');
     if(q.id.startsWith('p'))target('查看照片点号','#photos/'+row.id+'/'+q.id);
     const companion=byMark.get(row.id+'/'+q.id);
     if(companion)target('同一位置的照片交会',companion);
     target('返回原片对照','#revision/'+row.id+'/'+q.id+'/photo');
     refs.append(action('清除视线',()=>select(null)));box.append(refs);return;
   }
   if(!o){
     title.textContent='模型范围';
     const stats=node('div','','lmStats');
     const grove=groups.t.rows,inside=grove.filter(o=>o.p.校界内);
     for(const [v,n]of [[groups.b.rows.length,'建筑要素'],[groups.f.rows.length,'设施底座'],[inside.length,'界内及界上植株'],[grove.length-inside.length,'界外植株']]){
       const cell=node('div');cell.append(node('strong',count(v)),node('small',n));stats.append(cell);
     }
     box.append(stats);
     say('选择轮廓或检索名称可查看参数。树木与设施有重叠时，可切换同处候选。');
     target('图书馆','#layers/b66');target('新 10 号公寓','#layers/b67');target('东广场树池','#layers/f'+groups.f.rows.find(v=>v.p.类型==='银杏树池').n);
     target('修业大道雨水口','#layers/u1');
     box.append(refs);return;
   }
   const k=o.kind,p=o.p;
   title.append(node('code',o.id),document.createTextNode(o.name));
   if(k==='b'){
     say(p.用途+'　·　主体约 '+p.层数+' 层，参考高 '+fmt(p.主体参考高_m)+' m','lmVal');
     say(p.投影依据+'，面积 '+fmt(p.基准面_m2)+' m²。'+p.位置依据+'。');
     say(p.对象,'lmMono');say(p.待核);
     target('查看楼栋资料','#map/'+p.编号);
     const record=atlas.buildings.find(v=>v.tag===p.编号);
     if(record?.references.length)target('查看相关实拍','#revision/'+record.references[0]+'/all/photo');
     if(o.id==='b67')target('公寓北立面','#precinct/B');
   }else if(k==='a'){
     say(p.性质);target('查阅总图依据','#survey/plan');
   }else if(k==='p'){
     const base=p.铺装面最低Z_m==null?'':fmt(p.铺装面最低Z_m,3)+' 至 ';
     say('面积 '+fmt(p.面积_m2,3)+' m²，面顶相对高 '+base+fmt(p.铺装面相对Z_m,3)+' m。','lmVal');
     if(p.高差依据){say(p.高差依据+'。');target('查看南门前坪','#precinct/M');}
     say('按存档顶面连片归组。分面可含内孔或延伸到校界外。');
     target('分区与连通','reports/道路分区与连通.json');
   }else if(k==='r'){
     say('校内段长 '+fmt(p.长度_m)+' m，底图编号 '+p.底图编号+'。','lmVal');say(p.性质+'。同一道路可能分段或含双向支路。');
     target('路网回读','reports/路网与公共设施实模.json');
   }else if(k==='m'||k==='u'){
     const stripe=k==='m',otherId=stripe?p.最近部件号:p.最近标线号;
     const next=index.get(otherId),gap=stripe?p.部件净距_m:p.标线净距_m;
     if(stripe){
       say(p.线色+'色标线，面积 '+fmt(p.面积_m2,4)+' m²，相对高 '+fmt(p.标线相对Z_m,3)+' m。','lmVal');
       say('连通面周长 '+fmt(p.周长_m,3)+' m，含 '+p.内孔数+' 个内孔。');
     }else{
       say('底面跨度 '+fmt(p.底面X跨度_m,3)+' × '+fmt(p.底面Y跨度_m,3)+' m，相对高 '+fmt(p.底面相对Z_m,3)+' m。','lmVal');
       say('支承面为'+p.支承面+'，底面实模贴合差最大 '+fmt(p.最大贴合差_mm,4)+' mm。');
     }
     say(p.对象,'lmMono');
     say('与'+otherId+' '+next.name+' 的边缘平距为 '+fmt(gap,4)+' m。仅比对图中这两类对象的投影。位置和尺寸为模型推估。');
     const gapBtn=action(clearance?'返回所选对象':'查看最短净距',()=>{
       ruler(false);
       if(clearance){clearance=null;locate(o);}
       else{
         if(!on.has(next.kind))toggleLayer(next.kind);
         clearance=next;fit(bounds(p.净距端点XY_m),1.64);
       }
       details();redraw();
     });
     gapBtn.dataset.gap=otherId;pressed(gapBtn,!!clearance);refs.append(gapBtn);
     target('定位 '+otherId,'#layers/'+otherId);
     target('四处路面修正对照','reports/路面修正对照.svg');
     target('标线与部件回读','reports/西门场地实模复核.json');
   }else if(k==='f'){
     say('底座跨度 X / Y　'+fmt(p.底座X跨度_m,3)+' / '+fmt(p.底座Y跨度_m,3)+' m','lmVal');
     say((p.校界内?'界内或界上':'界外')+'。按底座或支脚水平外接框中心定位。');
     if(p.承托检查点数){
       say('底面相对高 '+fmt(p.底座相对Z_m,3)+' m，复核 '+p.承托检查点数+' 个支承点。'+p.位置依据+'。');
       target('查看网格复核','reports/几何记录/entry_fixtures.json');
     }
     if(p.实模支脚数){
       say('底面相对高 '+fmt(p.底座相对Z_m,4)+' m，实模支脚 '+p.实模支脚数+' 处。','lmVal');
       say('支承面为'+p.支承面+'。按支脚底面的完整投影复查。');
       say('场景对象　'+p.对象);
       say('网格　'+p.共享网格);
       target('查看沿路设施承托','reports/沿路设施承托.json');
     }
     const near={'致广楼':'N','知新楼':'M','致美楼北入口':'O','致美楼南入口':'O','公寓':'A','沿路':p.类型==='五球环灯'?'Z':'Y'};
     target(p.位置==='致美楼南入口'?'查看北侧同型石球':'场地详图','#precinct/'+(near[p.位置]||'G'));
   }else if(k==='h'){
     target('查看十处地形断面','#layers/section/G08');
     say('模型相对高 +'+fmt(p.相对Z_m)+' m，线长 '+fmt(p.线长_m)+' m。','lmVal');
     say(p.性质+'。按模型草坡三角网等间距内插，不能代表现场高程。');
     target('草坡与接地','reports/草坡与接地.json');
   }else if(k==='d'){
     say(p.分组+'　·　'+p.可比维度+'　·　'+(o.chosen?'建议复测':'其他候选'),'lmVal');say(p.模型依据+'，相对 Z '+fmt(p.模型本地Z_m,4)+' m。'+p.状态+'。');
     if(o.chosen)target('布点建议','#survey/field/'+o.id);
     target('核对依据',o.ref);
   }else if(k==='t'){
     say((p.校界内?'界内或界上':'界外')+'　·　'+p.承托+'　·　相对 Z '+fmt(p.原点相对Z_m,3)+' m','lmVal');
     say(p.对象,'lmMono');say('承托　'+p.承托对象);
     say('受检硬质接触 '+p.调整前硬质接触对+' → '+p.调整后硬质接触对+' 对。本轮平移 '+fmt(p.本轮平移_m,3)+' m。');
     if(p.本轮平移_m>.001)say('首轮 XY　'+pair(o.old.slice(0,2))+' m。空心点为本轮调整前的工程位置。');
     say('对比本版内部首轮方案。树种和位置为模型布置。');
     target('逐株定位表','reports/植株位置与承托.csv');
   }
   say((o.path?'图上标注点':'模型点')+' XY　'+pair(o.xy)+' m','lmMono');
   say('WGS 84　'+pair(o.ll,7)+'°','lmMono');
   say('UTM 49N　'+pair(grid(o.xy))+' m','lmMono');
   refs.append(action('取消选择',()=>select(null)));box.append(refs);
 }
 function drawResults(){
   const list=$('List');list.replaceChildren();list.scrollTop=0;
   $('Total').textContent='匹配 '+count(results.length)+' / '+count(flat.length)+' 项';
   if(!results.length){list.append(node('p','没有匹配项。可以清除条件或切换图层。'));return;}
   for(const o of results.slice(0,maxShown)){
     const el=action(null,()=>{
       ruler(false);select(o);
       if(matchMedia('(max-width:960px)').matches)$('Wrap').scrollIntoView({block:'center'});
     },'lmLine');
     el.dataset.id=o.id;el.title=o.id+' '+o.name;tone(el,o.kind);
     el.setAttribute('aria-current',String(o===active));el.append(node('i'),node('code',o.id),node('span',o.name));
     el.onpointerenter=()=>{if(on.has(o.kind)){hover=o;redraw();}};
     el.onpointerleave=()=>{hover=null;redraw();};list.append(el);
   }
   if(results.length>maxShown){
     const more=action('再显示 '+Math.min(80,results.length-maxShown)+' 项',()=>{
       const y=list.scrollTop;maxShown+=80;drawResults();list.scrollTop=y;
      });more.id='lmMore';list.append(more);
   }
   motion.animate?.(list,[{opacity:0,transform:'translate3d(0,6px,0)'},{opacity:1,transform:'none'}],{duration:220});
 }
 function filter(){
   const term=normalize(pick.value),kind=category.value,state=limit.value;
   const exact=term.startsWith('d')?term.toUpperCase():term;
   const pass=o=>{
     if(kind&&o.kind!==kind)return false;
     if(term&&!(index.has(exact)?o.id===exact:o.search.includes(term)))return false;
     if(!state)return true;
     if(state==='chosen'||state==='other')return o.kind==='d'&&o.chosen===(state==='chosen');
     if(o.kind!=='t')return false;
     if(state==='move')return o.p.本轮平移_m>.001;
     if(state==='conflict')return o.p.调整前硬质接触对>0;
     return o.p.校界内===(state==='in');
   };
   results=flat.filter(pass);
   const score=o=>Number(term===normalize(o.id))*4+Number(term===o.p.编号)*3+Number(term===normalize(o.name))*2;
   if(term)results.sort((a,b)=>score(b)-score(a));
   matches=term||kind||state?results:null;
   maxShown=48;drawResults();hover=null;
   $('Only').disabled=!matches||!matches.length;
   if($('Only').disabled)emphasis=false;
   if(emphasis)for(const o of results)if(!on.has(o.kind))toggleLayer(o.kind);
   pressed($('Only'),emphasis);redraw();
 }
 pick.oninput=filter;
 pick.onkeydown=e=>{if(e.key==='Enter'&&results.length){e.preventDefault();$('List').querySelector('.lmLine').click();}};
 category.onchange=()=>{
   if(limit.value&&category.value&&category.value!==(['chosen','other'].includes(limit.value)?'d':'t'))limit.value='';
   filter();
 };
 limit.onchange=()=>{
   if(limit.value)category.value=['chosen','other'].includes(limit.value)?'d':'t';
   else category.value='';
   filter();
 };
 $('Only').onclick=()=>{emphasis=!emphasis;filter();};
 function reset(){
   ruler(false);pick.value=category.value=limit.value='';emphasis=false;
   for(const k of Object.keys(groups)){
     if(k==='d')on.delete(k);else on.add(k);pressed(toggles[k],on.has(k));
   }
   select(null,false,false);filter();fit(extent);$('Coord').textContent='工程平面　X 东 · Y 北';
 }
 $('Reset').onclick=()=>{current();reset();};
 $('Fit').onclick=$('North').onclick=()=>fit(extent);$('All').onclick=()=>fit(full,1.09);
 $('Focus').onclick=()=>{if(section.current)section.focus();else if(cross)frameCross(false);else if(ray)frameRay();else locate(active);};
 $('Plus').onclick=()=>zoom(z*1.65);$('Minus').onclick=()=>zoom(z/1.65);
 $('Ruler').onclick=()=>ruler(!measure);$('Clear').onclick=()=>ruler(true);
 $('Snap').onchange=()=>{magnet=null;redraw();};
 const relative=e=>{const b=view.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top];};
 function midPinch(){
   const [a,b]=Array.from(pointers.values());
   return {at:[(a[0]+b[0])/2,(a[1]+b[1])/2],length:Math.max(1,dist(a,b))};
 }
 function startGrip(dragging=false){
   if(pointers.size>1){
     const pair=midPinch();grip={pair,target:local(pair.at),z,dragging:true};
   }else if(pointers.size){
     const start=Array.from(pointers.values())[0];
     grip={start,cx,cy,dragging};
   }else grip=null;
 }
 view.onpointerdown=e=>{
   if(e.button!==0)return;
   view.focus({preventScroll:true});view.setPointerCapture(e.pointerId);
   pointers.set(e.pointerId,relative(e));hover=null;startGrip();
   view.dataset.motionDragging='true';redraw();
 };
 view.onpointermove=e=>{
   const xy=relative(e);
   if(pointers.has(e.pointerId)&&grip){
     pointers.set(e.pointerId,xy);
     if(grip.pair){
       const now=midPinch();zoom(grip.z*now.length/grip.pair.length,now.at,grip.target);
     }else if(grip.dragging||dist(xy,grip.start)>4){
       framed=null;grip.dragging=true;cx=grip.cx+(grip.start[0]-xy[0])/z;cy=grip.cy+(xy[1]-grip.start[1])/z;
       clampCentre();redraw();
     }
   }
   ptCursor=local(xy);
   magnet=measure&&points.length<2&&!grip?.dragging?nearest(ptCursor):null;
   $('Coord').textContent=coords(magnet||ptCursor);
   if(measure){redraw();return;}
   if(pointers.size)return;
   const hit=nearby(ptCursor)[0]||null;
   view.style.cursor=hit?'pointer':'grab';
   if(hit!==hover){hover=hit;redraw();}
 };
 function end(e,cancel){
   if(!pointers.has(e.pointerId))return;
   const tapped=pointers.size===1&&!grip?.dragging&&!cancel;
   pointers.delete(e.pointerId);startGrip(true);
   if(!pointers.size)delete view.dataset.motionDragging;
   if(!tapped)return;
   ptCursor=local(relative(e));
   if(measure){
     const p=nearest(ptCursor);
     if(points.length===2)points=[];
     points.push(p);
     magnet=null;redraw();
   }else{
     const hits=nearby(ptCursor,e.pointerType==='touch'?4:0);
     select(hits[0]||null,false,true,hits);
     if(matchMedia('(max-width:650px)').matches&&hits[0]){
       $('Hint').textContent=hits[0].id+'　'+hits[0].name+'。下方可查看参数与同处候选。';
     }else $('Hint').textContent=instructions;
   }
 }
 view.onpointerup=e=>end(e,false);view.onpointercancel=view.onlostpointercapture=e=>end(e,true);
 view.onpointerleave=()=>{hover=null;magnet=ptCursor=null;view.style.cursor='';redraw();};
 view.addEventListener('wheel',e=>{
   if(e.ctrlKey||e.metaKey)return;
   e.preventDefault();hover=null;magnet=null;
   zoom(z*Math.exp(clamp(-.0025*e.deltaY*(e.deltaMode===1?20:1),-.65,.65)),relative(e));
 },{passive:false});
 view.onkeydown=e=>{
   if(e.ctrlKey||e.altKey||e.metaKey)return;
   const dir={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];
   if(dir){
     framed=null;cx+=dir[0]*w*.12/z;cy+=dir[1]*h*.12/z;clampCentre();redraw();
   }else if(e.key==='0')fit(extent);
   else if(e.key==='+'||e.key==='=')zoom(z*1.65);
   else if(e.key==='-')zoom(z/1.65);
   else if(e.key==='Escape'){if(measure)ruler(false);else select(null);}
   else if(e.key==='Enter'){const hits=nearby([cx,cy]);select(hits[0]||null,false,true,hits);}
   else return;
   e.preventDefault();
 };
 function pairPoints(all){
   const pts=[cross.rec.工程坐标_m,...cross.ends];
   if(all)pts.push(...cross.images.map(r=>r.机位原点_m));
   if(cross.p.中点_m)pts.push(cross.p.中点_m);
   return pts;
 }
 function frameCross(detail){
   if(!cross)return;
   fit(bounds(pairPoints(!detail)),detail?1.66:1.45);
   const button=$('Detail').querySelector('[data-inspect]');
   if(button){
     button.textContent=detail?'查看两处机位':'放大目标附近';
     pressed(button,detail);
   }
   cross.detail=detail;
 }
 function openPair(rec,index,save=true){
   if(!rec.组合[index])index=rec.代表组合;
   const p=rec.组合[index],images=p.序.map(i=>rec.读数[i]);
   // In a shallow configuration the rays end at the model range.
   // We draw no hypothetical midpoint or depth for those pairs.
   const ends=p.两线最近点_m||images.map(r=>{
     const o=r.机位原点_m;
     const range=Math.hypot(...o.map((v,i)=>rec.工程坐标_m[i]-v));
     return o.map((v,i)=>v+range*r.读图单位向量[i]);
   });
   const id='cross/'+rec.号+'/'+(index+1);
   if(save)current(id);
   ruler(false);cross={rec,p,index,images,ends,id,detail:false};
   area.classList.add('lmCrossing');$('Focus').disabled=false;
   $('Stereo').textContent='返回要素检索';$('Stereo').href='#layers';
   size();details();frameCross(false);
 }
 function pairDetails(box,title,say,refs,target){
   const {rec,p,index,images,id}=cross,photos=$('PairPhotos'),pos=data.cross.indexOf(rec);
   box.dataset.id=id;
   title.append(node('code',rec.号),document.createTextNode('两张照片的视线交会'));
   const move=n=>openPair(data.cross[(pos+n+data.cross.length)%data.cross.length]);
   const select=node('select'),step=node('div','','lmCrossNav');
   select.setAttribute('aria-label','选择同坐标影像位置');select.id='lmMatch';
   for(const r of data.cross)select.add(new Option(r.号+'　'+r.读数[0].方向+' · '+r.读数[0].地物,r.号));
   select.value=rec.号;
   select.onchange=()=>{openPair(intersections.get(select.value));$('Match').focus({preventScroll:true});};
   step.append(action('上一处',()=>move(-1)),node('span',(pos+1)+' / '+data.cross.length),action('下一处',()=>move(1)));
   box.append(select,step);
   const pick=node('select');pick.id='lmPair';pick.setAttribute('aria-label','选择照片组合');
   for(const [n,item] of rec.组合.entries()){
     const [a,b]=item.序.map(i=>rec.读数[i]);
     const label=(n+1)+'　'+a.点号+' × '+b.点号+'　'+fmt(item.交会锐角_deg,1)+'°'+(n===rec.代表组合?'　·　代表组合':'');
     pick.add(new Option(label,n));
   }
   pick.value=String(index);pick.disabled=rec.组合.length===1;
   pick.onchange=()=>{openPair(rec,Number(pick.value));$('Pair').focus({preventScroll:true});};
   if(!pick.disabled)box.append(pick);
   photos.hidden=false;photos.replaceChildren();
   images.forEach((item,j)=>{
     const row=survey.get(item.机位),m=row.points.find(x=>x.id===item.点号);
     const letter=j?'B':'A',route='#revision/'+row.id+'/'+item.点号+'/photo';
     const ref=link(letter+'　'+item.方向+' / '+item.点号,route);
     ref.className='lmMarkLink';ref.style.setProperty('--beam',beam[j]);box.append(ref);
     say(item.地物+'，原片读数与模型投影相差 '+fmt(m.b)+' px。');
     const a=link('',route);a.style.setProperty('--beam',beam[j]);
     const crop=node('span','','lmCrop'),img=node('img');
     const [w,h]=row.px,[u,v]=item.照片_px;
     // Native photo pixels with CSS framing. Retain the true source
     // position, including when the crop reaches the image boundary.
     const span=Math.min(w,h*2.4,Math.max(160,w*.22,Math.abs(u-m.new[0])*3,Math.abs(v-m.new[1])*7.2));
     const high=span/2.4,x=clamp(u-span/2,0,w-span),y=clamp(v-high/2,0,h-high);
     function place(el,X,Y){
       el.style.left=(100*(X-x)/span)+'%';el.style.top=(100*(Y-y)/high)+'%';crop.append(el);
     }
     img.alt=letter+' · '+item.方向+'，'+item.地物;img.src=row.photo;
     img.style.width=100*w/span+'%';img.style.height=100*h/high+'%';place(img,0,0);
     place(node('i','','lmObserved'),u,v);
     place(node('i','','lmProjected'),...m.new);
     a.append(crop,node('strong',letter+'　'+item.方向+' / '+item.点号));photos.append(a);
   });
   photos.append(node('p','白圈为原片取点，橙色十字为模型投影。点击任一局部可打开原图对照。'));
   const line=node('dl','','lmCrossTable');
   const stat=(name,value)=>line.append(node('dt',name),node('dd',value));
   stat('机位间斜距',fmt(p.基线_m,2)+' m');
   stat('三维交会锐角',fmt(p.交会锐角_deg,2)+'°');
   if(p.中点_m){
     stat('两射线最近间距',fmt(p.视线错开_m,3)+' m');
     stat('中点距模型点',fmt(p.中点至模型_m,3)+' m');
     stat('单像素扰动最大位移',fmt(p.单像素扰动最大位移_m,3)+' m');
   }
   box.append(line);
   if(p.中点_m){
     say('中点减模型点，按东、北、高排列');
     say(pair(p.中点减模型_m)+' m','lmMono');
     say('红圆为模型点，深色方块为两射线最近点的中点。地图显示平面投影，上表按三维计算。');
   }else say('这组照片的'+p.判读+'，不推算深度。两条线按各自机位至模型点的斜距截取。红圆为模型点。');
   say('相机曾参与拟合。同坐标的标记可能指向不同部位，差值不能当作实测误差。');
   const inspect=action(cross.detail?'查看两处机位':'放大目标附近',()=>frameCross(!cross.detail));
   inspect.dataset.inspect='pair';pressed(inspect,cross.detail);refs.append(inspect);
   target('逐组数据','reports/照片视线交会.csv');target('计算说明','reports/照片视线交会.json');
   for(const d of groups.d.rows)if(images.some(r=>d.ref==='#revision/'+r.机位+'/'+r.点号+'/photo'))
     target('复测部位 '+d.id,'#layers/'+d.id);
   target('返回检索','#layers');box.append(refs);
   if(!measure)$('Hint').textContent='绿色和紫色分别表示由 A、B 两张照片的原片读数反算的视线。点选地图要素可转入要素详情。';
 }
 function frameRay(){
   const pts=[ray.origin,ray.point.xyz];
   if(ray.point.trace.alternate)pts.push(ray.point.trace.alternate.xyz);
   const b=bounds(pts);fit([b[0]-3,b[1]-3,b[2]+3,b[3]+3],1.4);
 }
 const section=window.campusSections(data.sections,{$,node,action,link,redraw,fit,bounds,area,
   go:key=>{current('section/'+key);section.show(key);},
   drawNew:()=>{ruler(true);$('Wrap').scrollIntoView({block:'center'});}});
 $('Slice').onclick=()=>{
   if(points.length!==2)return;
   const coords=points.flat().map(x=>fmt(x,8)).join(',');
   ruler(false);select(null,false,false);
   if(section.show('draw',coords))current('section/draw/'+coords);
 };
 return function openMap(id,key,ref){
   size();reset();
   if(id==='section')section.show(key,ref);
   else if(id==='ray'){
     const row=survey.get(key),point=row?.points.find(p=>p.id===ref);
     if(row?.origin&&point?.trace){
       ray={row,point,origin:row.origin};$('Focus').disabled=false;
       frameRay();details();redraw();
     }
   }else if(id==='cross'&&intersections.has(key)){
     openPair(intersections.get(key),Number(ref)-1,false);
   }else if(index.has(id))select(index.get(id),true,false);
 };
};

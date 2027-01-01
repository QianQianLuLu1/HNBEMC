'use strict';
// Horizontal stations and Z are local metres. A transect cuts individual
// triangles, including narrow curbs. No fixed grid or smoothing is applied.
window.campusSections=function(data,ui){
 const {$,node,action,link,redraw,fit,bounds,area,go,drawNew}=ui;
 const motion=window.campusMotion||{};
 const palette={land:'#87886a',rise:'#288157',asphalt:'#465568',roadedge:'#bb7130',walk:'#578eb2',
   avenue:'#476d90',east:'#b85846',pondwalk:'#458989',apron:'#b45239',link:'#c37837'};
 const layer=key=>data.labels[key];
 const presets=data.options,el=$('Section'),box=$('Detail'),plot=$('Profile');
 const selector=$('Preset'),readout=$('Height'),slider=$('Station');
 const num=(v,n=3)=>Number(v).toFixed(n),short=n=>String(Number(num(n,2)));
 let current=null;
 const code=x=>typeof x==='number'&&Number.isFinite(x)&&Math.abs(x)<=5000;
 const separation=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
 const along=([x,y],[u,v],t)=>[x+(u-x)*t,y+(v-y)*t];
 const ink='#203e3b',muted='#546b66',accent='#b33d2a';
 function reset(){
   current=null;el.hidden=true;area.classList.remove('lmSection');
   $('Sections').textContent='场地断面';$('Sections').href='#layers/section/G08';
 }
 // The clipping test uses barycentric coordinates at segment endpoints.
 // Their linear interpolation is valid in each planar triangle.
 function cut(a,b){
   const length=separation(a,b);
   if(length<.001)return [];
   const left=Math.min(a[0],b[0]),bottom=Math.min(a[1],b[1]);
   const right=Math.max(a[0],b[0]),top=Math.max(a[1],b[1]);
   const all=[],cuts=new Set();
   for(const [name,obj]of Object.entries(data.layers)){
     const v=obj.v;
     for(const f of obj.f){
       const p=v[f[0]],q=v[f[1]],r=v[f[2]];
       if(left>Math.max(p[0],q[0],r[0])||right<Math.min(p[0],q[0],r[0])||
          bottom>Math.max(p[1],q[1],r[1])||top<Math.min(p[1],q[1],r[1]))continue;
       const ux=q[0]-p[0],uy=q[1]-p[1],vx=r[0]-p[0],vy=r[1]-p[1],d=ux*vy-uy*vx;
       const weights=([x,y])=>[((q[0]-x)*(r[1]-y)-(q[1]-y)*(r[0]-x))/d,
         ((x-p[0])*vy-(y-p[1])*vx)/d,(ux*(y-p[1])-uy*(x-p[0]))/d];
       const w=weights(a),t=weights(b);
       let lo=0,hi=1;
       for(let j=0;j<3;j++){
         if(w[j]<0&&t[j]<0){hi=-1;break;}
         if(w[j]<0)lo=Math.max(lo,w[j]/(w[j]-t[j]));
         else if(t[j]<0)hi=Math.min(hi,w[j]/(w[j]-t[j]));
       }
       if((hi-lo)*length<1e-8)continue;
       const height=s=>p[2]+s[1]*(q[2]-p[2])+s[2]*(r[2]-p[2]);
       const key=name==='land'&&Math.max(p[2],q[2],r[2])>0?'rise':name;
       const z=height(w);
       all.push([key,lo,hi,z,height(t)-z]);cuts.add(lo);cuts.add(hi);
     }
   }
   const sorted=[...cuts].sort((a,b)=>a-b),runs=[];
   for(let i=1;i<sorted.length;i++){
     const l=sorted[i-1],h=sorted[i],mid=(l+h)*.5;
     if(length*(h-l)<1e-8)continue;
     let winner=null,height=-Infinity;
     for(const s of all)if(s[1]<=mid&&mid<=s[2]){
       const z=s[3]+mid*s[4];
       if(z>height+1e-9||(Math.abs(z-height)<=1e-9&&s[0]<winner[0])){height=z;winner=s;}
     }
     if(!winner)continue;
     const [k,,,z,m]=winner,q=[k,l*length,h*length,z+l*m,z+h*m],prev=runs.at(-1);
     if(prev&&prev[0]===k&&Math.abs(prev[2]-q[1])<1e-7&&Math.abs(prev[4]-q[3])<1e-8&&
         Math.abs((prev[4]-prev[3])/(prev[2]-prev[1])-m/length)<1e-8){
       prev[2]=q[2];prev[4]=q[4];
     }else runs.push(q);
   }
   return runs;
 }
 function sample(s){
   const item=current;
   if(!item)return;
   item.position=Math.max(0,Math.min(1,s));
   item.point=along(item.a,item.b,item.position);
   const station=item.length*item.position;
   const hit=item.runs.findLast(q=>station>=q[1]-1e-8&&station<=q[2]+1e-8);
   slider.value=String(item.position*100000);
   let info='距 A '+num(station)+' m';
   if(hit){
     const [k,a,b,y,z]=hit;
     const q=y+(z-y)*(station-a)/(b-a);
     item.z=q;item.tint=palette[k];
     info+='　'+layer(k)+'　相对高 '+num(q,4)+' m　沿线坡度 '+num(100*(z-y)/(b-a),2)+'%';
   }else{
     item.z=null;item.tint=muted;info+='　超出所查顶面';
   }
   slider.setAttribute('aria-valuetext',info);
   readout.textContent=info;
   graph();redraw();
 }
 function graph(){
   if(!current||el.hidden)return;
   const w=plot.clientWidth,h=plot.clientHeight;
   if(!w||!h)return;
   const dpr=Math.min(window.devicePixelRatio||1,3);
   plot.width=w*dpr;plot.height=h*dpr;
   const g=plot.getContext('2d');
   g.setTransform(dpr,0,0,dpr,0,0);
   const left=48,right=w-27,top=33,base=h-27,max=current.top,span=current.length;
   const X=n=>left+n/span*(right-left),Y=z=>base-(base-top)*z/max;
   function line(x,y,u,v,color,width=1){
     g.strokeStyle=color;g.lineWidth=width;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke();
   }
   function text(value,x,y,align='left',color=muted){
     g.textAlign=align;g.fillStyle=color;g.font='12px "Microsoft YaHei",sans-serif';g.fillText(value,x,y);
   }
   text('相对高（m）',6,17,'left',ink);
   text('沿线平距（m）　·　竖向放大',w-4,17,'right',muted);
   for(let i=0;i<=4;i++){
     const v=max*i/4;
     line(left,Y(v),right,Y(v),'#d4dfd9');text(num(v,3),left-7,Y(v)+4,'right');
   }
   const parts=w<440?3:6;
   for(let i=0;i<=parts;i++){
     const x=X(span*i/parts);
     line(x,base,x,top,'#e5eae6');text(i===0?'A  0':(i===parts?'B  ':'')+short(span*i/parts),x,base+19,'center');
   }
   let prev;
   for(const [k,a,b,y,z]of current.runs){
     const tone=palette[k];
     g.fillStyle=tone+'29';g.beginPath();
     g.moveTo(X(a),base);g.lineTo(X(a),Y(y));g.lineTo(X(b),Y(z));g.lineTo(X(b),base);g.fill();
     if(prev&&Math.abs(a-prev[2])<1e-7&&Math.abs(y-prev[4])>1e-6)line(X(a),Y(prev[4]),X(a),Y(y),muted,1.1);
     line(X(a),Y(y),X(b),Y(z),tone,2.7);prev=[k,a,b,y,z];
   }
   const x=X(current.position*span);
   g.setLineDash([4,3]);line(x,top-5,x,base+2,accent,1.4);g.setLineDash([]);
   if(current.z!==null){
     g.beginPath();g.arc(x,Y(current.z),5.1,0,Math.PI*2);g.fillStyle=accent;g.fill();
     g.lineWidth=1.8;g.strokeStyle='#fff';g.stroke();
   }
 }
 function exportCSV(){
   if(!current?.runs.length)return;
   const {a,b,id,runs,length}=current;
   const rows=['面类,起点距_m,终点距_m,起点X_m,起点Y_m,相对起点Z_m,终点X_m,终点Y_m,相对终点Z_m,沿线坡度百分数'];
   for(const [k,l,h,z,t]of runs){
     const values=[l,h,...along(a,b,l/length),z,...along(a,b,h/length),t,100*(t-z)/(h-l)];
     rows.push([layer(k),...values.map(n=>num(n,8))].join(','));
   }
   const aTag=document.createElement('a');
   const url=URL.createObjectURL(new Blob(['\ufeff',rows.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}));
   aTag.href=url;aTag.download='东湖_工程断面_'+id+'.csv';aTag.click();
   setTimeout(()=>URL.revokeObjectURL(url),5000);
 }
 function populate(){
   const {id,name,a,b,basis,runs,length,route}=current;
   box.dataset.id='section/'+route;
   const title=node('h2');title.append(node('code',id==='draw'?'AB':id),document.createTextNode(name));
   box.replaceChildren(title);
   const info=t=>box.append(node('p',t));
   const stats=node('dl','','lmCrossTable');
   const stat=(k,v)=>stats.append(node('dt',k),node('dd',v));
   const coords=p=>p.map(x=>num(x)).join(' / ')+' m';
   info(basis);
   stat('A 点 X / Y',coords(a));stat('B 点 X / Y',coords(b));
   stat('水平长度',num(length)+' m');
   if(runs.length){
     stat('所查顶面覆盖长度',num(runs.reduce((t,r)=>t+r[2]-r[1],0))+' m');
     stat('断面最低 / 最高',num(current.min,4)+' / '+num(current.max,4)+' m');
     if(current.peak!=null)stat('草坡峰值',num(current.peak,4)+' m');
     stat('最大沿线坡度',num(Math.max(...runs.map(q=>Math.abs(100*(q[4]-q[3])/(q[2]-q[1])))),3)+'%');
   }
   box.append(stats);
   if(!runs.length)info('该线未切到所查顶面。可另选校内两点。');
   info('仅显示地形、七类铺装与东广场通道的顶面。空白处不补值。平地可能延伸至建筑、球场、树池或局部铺石之下。');
   info('断线与各三角面求交，同处取较高面。坡度不含竖直突变，变坡点显示朝 B 一侧的读数。点选断面或拖动滑块查看高度。');
   info('草坡和接坡为建模估计。相对高不代表实地标高。');
   const refs=node('div','','lmRef');
   refs.append(action('另选两点',drawNew));
   if(runs.length)refs.append(action('导出本段 CSV',exportCSV));
   refs.append(link('三维 DXF','reports/地形与铺装_工程坐标.dxf'),
               link('全部预设断面','reports/地形与铺装断面.csv'),
               link('返回检索','#layers'));
   box.append(refs);
 }
 function show(id,ref){
   let rec=presets.find(q=>q.id===id);
   if(id==='draw'){
     const v=String(ref).split(',').map(Number);
     if(v.length===4&&v.every(code)&&separation(v,v.slice(2))>.001)
       rec={id,name:'自选断面',basis:'按地图上选取的两点，沿 A 至 B 的方向绘制。',a:v.slice(0,2),b:v.slice(2)};
   }
   if(!rec)return false;
   const {a,b}=rec,length=separation(a,b),runs=cut(a,b),vals=runs.flatMap(q=>q.slice(3));
   const max=Math.max(0,...vals),min=vals.length?Math.min(...vals):0;
   const top=Math.max(.02,Math.ceil((max+.001)/.02)*.02);
   current={...rec,route:id+(id==='draw'?'/'+ref:''),runs,length,max,min,top};
   area.classList.add('lmSection');el.hidden=false;selector.value=id;
   $('Sections').textContent='返回要素检索';$('Sections').href='#layers';
   $('Focus').disabled=false;$('Hint').textContent='A 至 B 为断面线，红色圆点和下图读数同步。折线按所查模型顶面绘制，竖向放大。';
   const key=$('ProfileKey');key.replaceChildren();
   for(const k of new Set(runs.map(t=>t[0]))){
     const tag=node('span',layer(k));tag.style.setProperty('--paint',palette[k]);key.append(tag);
   }
   populate();
   motion.animate?.(box,[{opacity:0,transform:'translate3d(0,8px,0)'},{opacity:1,transform:'none'}],{duration:260});
   focus();
   let s=.5;
   if(rec.peak!=null){
     const peak=runs.find(r=>r[0]==='rise'&&Math.abs(r[4]-rec.peak)<1e-7);
     if(peak)s=peak[2]/length;
   }
   sample(s);
   return true;
 }
 function focus(){
   if(current)fit(bounds([current.a,current.b]),1.61);
 }
 for(const rec of presets)selector.add(new Option(rec.id+'　'+rec.name,rec.id));
 selector.onchange=()=>{go(selector.value);selector.focus({preventScroll:true});};
 slider.oninput=()=>sample(+slider.value/100000);
 new ResizeObserver(graph).observe(plot);
 plot.onpointerdown=e=>{plot.setPointerCapture(e.pointerId);plot.dataset.motionDragging='true';inspect(e);};
 function inspect(e){const b=plot.getBoundingClientRect();sample((e.clientX-b.x-48)/(b.width-75));}
 plot.onpointermove=e=>{if(e.pointerType==='mouse'||plot.hasPointerCapture(e.pointerId))inspect(e);};
 plot.onpointerup=plot.onpointercancel=plot.onlostpointercapture=()=>{delete plot.dataset.motionDragging;};
 return {show,focus,reset,cut,get current(){return current;}};
};

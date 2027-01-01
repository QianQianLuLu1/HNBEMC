'use strict';
window.campusSite=function(data,jump){
 const $=id=>document.getElementById(id);
 const motion=window.campusMotion||{};
 const tag=(name,txt='')=>{const n=document.createElement(name);n.textContent=txt;return n;};
 const set=(node,active)=>active?node.setAttribute('aria-current','true'):node.removeAttribute('aria-current');
 const target=(node,ref)=>{
   node.href=ref;
   if(ref.startsWith('#'))node.removeAttribute('target');
   else{node.target='_blank';node.rel='noopener';}
 };
 const {plates,points}=data;
 $('plateTotal').textContent=plates.length+' 幅';
 $('plateIndexLink').textContent=plates.length+' 张场地详图';
 const plateAnchors=plates.map(r=>{
   const a=tag('a'),im=tag('img');
   im.alt='';im.loading='lazy';im.src=r.thumb;
   a.href='#precinct/'+r.id;a.append(im,tag('span',r.id+'　'+r.name));return a;
 });
 $('plateStrip').replaceChildren(...plateAnchors);
 let cur=0,s=1,x=0,y=0,drag=null;
 const board=$('plateBoard'),img=$('plateImage');
 const clamp=(v,t)=>Math.max(-t,Math.min(t,v));
 function zoom(next,u=0,v=0){
   const w=board.clientWidth,h=board.clientHeight;
   if(!w||!h)return;
   const [iw,ih]=plates[cur].px,fit=Math.min(w/iw,h/ih);
   next=Math.max(1,Math.min(6,next));
   x=clamp((x-u)*next/s+u,Math.max(0,(iw*fit*next-w)/2));
   y=clamp((y-v)*next/s+v,Math.max(0,(ih*fit*next-h)/2));
   s=next;
   img.style.transform='translate('+x+'px,'+y+'px) scale('+s+')';
   board.classList.toggle('enlarged',s>1);
   $('plateReset').textContent=s===1?'适应':Math.round(s*100)+'%';
   $('plateLess').disabled=s<=1;
   $('plateMore').disabled=s>=6;
 }
 function act(n){if(plates.length)jump('precinct',plates[(cur+n+plates.length)%plates.length].id,false);}
 $('plateLess').onclick=()=>zoom(s/1.5);
 $('plateMore').onclick=()=>zoom(s*1.5);
 $('plateReset').onclick=()=>zoom(1);
 $('platePrev').onclick=()=>act(-1);
 $('plateNext').onclick=()=>act(1);
 board.addEventListener('dblclick',e=>{
   if(e.target.closest('button'))return;
   const r=board.getBoundingClientRect();
   zoom(s===1?2.5:1,e.clientX-r.left-r.width/2,e.clientY-r.top-r.height/2);
 });
 board.addEventListener('dragstart',e=>e.preventDefault());
 board.addEventListener('pointerdown',e=>{
   if(s===1||!e.isPrimary||e.button!==0||e.target.closest('button'))return;
   e.preventDefault();board.setPointerCapture(e.pointerId);drag=[e.clientX-x,e.clientY-y];
   board.dataset.motionDragging='true';
 });
 board.addEventListener('pointermove',e=>{
   if(!drag||!board.hasPointerCapture(e.pointerId))return;
   x=e.clientX-drag[0];y=e.clientY-drag[1];zoom(s);
 });
 board.addEventListener('lostpointercapture',()=>{drag=null;delete board.dataset.motionDragging;});
 document.addEventListener('keydown',e=>{
   if($('precinct').hidden||e.ctrlKey||e.altKey||e.metaKey)return;
   if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();act(e.key==='ArrowLeft'?-1:1);}
   if(e.key==='Escape'||e.key==='0')zoom(1);
   if(e.key==='+'||e.key==='=')zoom(s*1.5);
   if(e.key==='-')zoom(s/1.5);
 });
 new ResizeObserver(()=>{if(plates.length&&board.clientWidth)zoom(s);}).observe(board);
 function plate(key){
   if(!plates.length){$('plateTitle').textContent='详图尚在生成';return;}
   if(key)cur=Math.max(0,plates.findIndex(r=>r.id===key));
   const r=plates[cur];
   $('plateNumber').textContent='场地详图　/　'+r.id+'　'+r.group;
   $('plateTitle').textContent=r.name;
   $('plateNote').textContent=r.note;
   $('plateFormat').textContent=r.px.join(' × ')+' px　/　'+(r.lens?'透视':'正投影');
   const alt=r.name+'，工程渲染';img.alt=alt;
   if(motion.swapImage)motion.swapImage(img,r.file,{alt,busyTarget:board,loadingLabel:'正在读取场地详图…'});
   else img.src=r.file;
   $('plateFull').href=r.file;target($('plateLink'),r.ref);
   plateAnchors.forEach((a,i)=>set(a,i===cur));
   if(motion.prefetch&&plates.length>1){
    motion.prefetch([plates[(cur+1)%plates.length].file,plates[(cur+plates.length-1)%plates.length].file]);
   }
   drag=null;zoom(1);
 }
 const [inside,rms,north,south,warning,total]=data.plan;
 const [campus,lake,dx,dy,dorm]=data.surface;
 const sheets={
   plan:{name:'规划总图对照',intro:'公寓、门房与湖岸',note:'以 2024 年批后图约束东南片区。图面坐标保留比例与轴向，仅按三个路口平移。紫色方点为底图路口。',
     rows:[['图内拟合 RMS',inside.toFixed(4)+' m'],['三个路口 RMS',rms.toFixed(4)+' m'],['西侧路口差',north.toFixed(2)+' / '+south.toFixed(2)+' m'],['待核坡段',warning+' / '+total]],
     links:[['查看公寓与东南片区','#precinct/A'],['规划图配准记录','reports/规划总图配准.json'],['竖向与地表复核','reports/竖向与地表复核.json']],
     tip:'图纸与底图分属不同时期。'},
   surface:{name:'地表采样示意',intro:'Copernicus GLO-30',note:'采用 WGS 84 格网位置与 EGM2008 高程，点色表示地表高度。树冠与建筑包含在内。仅用于整体对照，未据此调整道路或建筑高度。',
     rows:[['校内节点',campus],['东湖采样中位数',lake.toFixed(2)+' m'],['采样间距','约 '+Math.round(dx)+' × '+Math.round(dy)+' m'],['10 号公寓内',dorm+' 个节点']],
     links:[['查看湖岸与和实广场','#precinct/E'],['查看起伏区域','reports/草坡与接地.json'],['对读原始标高','reports/竖向与地表复核.json']],
     tip:'图面按原始格网绘制，没有高程插值。'},
   field:{name:'复测布点建议',intro:'48 个建议位置',note:'48 处可核对平面，其中 34 处也可核对高程。仅作复测预排，现场应先辨认同名构件。',
     rows:[],links:[],tip:'点击图上的点号或在列表内选择。'}
 };
 const diagram=$('sheetDiagram'),select=$('fieldSelect');
 let last='plan',point=0;
 const view=$('sheetViewport');
 let mag=1,left=0,up=0,grab=null,shifted=false;
 function position(){
   const b=view.getBoundingClientRect();
   if(!b.width)return;
   left=Math.min(0,Math.max(b.width*(1-mag),left));
   up=Math.min(0,Math.max(b.height*(1-mag),up));
   diagram.style.width=mag*100+'%';
   diagram.style.transform='translate('+left+'px,'+up+'px)';
   view.classList.toggle('enlarged',mag>1);
   $('sheetLess').disabled=mag===1;
   $('sheetMore').disabled=mag===6;
   $('sheetReset').textContent=mag===1?'适应':Math.round(mag*100)+'%';
 }
 function aim(p,force=false){
   if(mag===1)return;
   const b=view.getBoundingClientRect();
   const u=p.xy[0]*b.width*mag/1770,v=p.xy[1]*b.height*mag/1460;
   if(force||u+left<12||u+left>b.width-12||v+up<12||v+up>b.height-12){
     left=b.width/2-u;up=b.height/2-v;position();
   }
 }
 function magnify(next,event){
   const b=view.getBoundingClientRect();
   const u=event?event.clientX-b.left:b.width/2,v=event?event.clientY-b.top:b.height/2;
   next=Math.max(1,Math.min(6,next));
   left=u+(left-u)*next/mag;up=v+(up-v)*next/mag;
   mag=next;position();
   if(!event&&last==='field')aim(points[point],true);
 }
 $('sheetLess').onclick=()=>magnify(mag/1.6);
 $('sheetMore').onclick=()=>magnify(mag*1.6);
 $('sheetReset').onclick=()=>magnify(1);
 view.addEventListener('keydown',e=>{
   if(e.altKey||e.ctrlKey||e.metaKey)return;
   if(e.key==='+'||e.key==='=')magnify(mag*1.6);
   if(e.key==='-')magnify(mag/1.6);
   if(e.key==='0'||e.key==='Escape')magnify(1);
 });
 view.addEventListener('dblclick',e=>magnify(mag===1?3:1,e));
 view.addEventListener('dragstart',e=>e.preventDefault());
 view.addEventListener('pointerdown',e=>{
   if(!e.isPrimary||e.button!==0)return;
   shifted=false;
   if(mag===1)return;
   diagram.setPointerCapture(e.pointerId);grab=[e.clientX,e.clientY,left,up];
   view.dataset.motionDragging='true';
 });
 view.addEventListener('pointermove',e=>{
   if(!grab||!diagram.hasPointerCapture(e.pointerId))return;
   const dx=e.clientX-grab[0],dy=e.clientY-grab[1];
   if(Math.hypot(dx,dy)>3)shifted=true;
   if(shifted){left=grab[2]+dx;up=grab[3]+dy;position();}
 });
 view.addEventListener('lostpointercapture',()=>{grab=null;delete view.dataset.motionDragging;});
 new ResizeObserver(()=>{position();if(view.clientWidth&&last==='field')aim(points[point]);}).observe(view);
 for(const p of points)select.add(new Option(p.id+'　'+p.name+' · '+p.part,p.id));
 function choose(id){
   point=Math.max(0,points.findIndex(r=>r.id===id));
   const p=points[point];select.value=p.id;
   const suffix=p.mode==='仅平面'?'':('\nZ　'+p.xyz[2].toFixed(3));
   const detail=tag('code','X　'+p.xyz[0].toFixed(3)+'\nY　'+p.xyz[1].toFixed(3)+suffix);
   $('fieldDetail').replaceChildren(tag('h2',p.id+'　'+p.name),tag('p',p.part),tag('p',p.role+'　/　模型坐标，米'),detail);
   $('fieldDetail').append(tag('p',p.basis));
   target($('fieldRef'),p.ref);
   const hint=$('sheetCursor');
   hint.style.left=p.xy[0]/1770*100+'%';hint.style.top=p.xy[1]/1460*100+'%';
   aim(p);
 }
 function gotoPoint(id){jump('survey','field/'+id,false);}
 select.onchange=()=>gotoPoint(select.value);
 diagram.onclick=e=>{
   if(last!=='field'||shifted)return;
   const r=diagram.getBoundingClientRect();
   const x=(e.clientX-r.left)*1770/r.width,y=(e.clientY-r.top)*1460/r.height;
   const label=points.find(({box:b})=>x>=b[0]&&x<=b[2]&&y>=b[1]&&y<=b[3]);
   if(label){gotoPoint(label.id);return;}
   const hit=points.map(p=>[p,Math.hypot(p.xy[0]-x,p.xy[1]-y)]).sort((a,b)=>a[1]-b[1])[0];
   if(hit[1]<=25)gotoPoint(hit[0].id);
 };
 function sheet(key,id){
   if(key)last=Object.hasOwn(sheets,key)?key:'plan';
   const q=sheets[last],field=last==='field';
   document.querySelectorAll('#sheetTabs a').forEach(a=>set(a,a.hash==='#survey/'+last));
   $('sheetTitle').textContent=q.name;
   const file='reports/'+q.name+'.svg';
   if($('sheetImage').getAttribute('src')!==file){
     view.style.aspectRatio={plan:'1710 / 1320',surface:'1740 / 1190',field:'1770 / 1460'}[last];
     if(motion.swapImage)motion.swapImage($('sheetImage'),file,{alt:q.name,busyTarget:view,loadingLabel:'正在读取复核图纸…'});
     else $('sheetImage').src=file;
     magnify(1);
   }
   $('sheetImage').alt=q.name;$('sheetVector').href=file;
   $('sheetTip').textContent=q.tip;
   const info=$('sheetInfo');
   info.replaceChildren(tag('h2',q.intro),tag('p',q.note));
   if(q.rows.length){
     const list=tag('dl');info.append(list);
     for(const [k,v] of q.rows){
       const row=tag('div');row.append(tag('dt',k),tag('dd',v));list.append(row);
     }
   }
   $('sheetFiles').replaceChildren(...q.links.map(([txt,ref])=>{
     const a=tag('a',txt);target(a,ref);return a;
   }));
   $('fieldChoice').hidden=$('sheetCursor').hidden=!field;
   diagram.classList.toggle('picking',field);
   if(field)choose(id||points[point].id);
 }
 return {plate,sheet};
};

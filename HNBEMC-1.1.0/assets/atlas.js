'use strict';
(() => {
 const $ = s => document.querySelector(s);
 const $$ = s => Array.from(document.querySelectorAll(s));
 if('scrollRestoration' in history)history.scrollRestoration='manual';
 const DATA=window.CAMPUS, all=DATA.views;
 const photos=DATA.photos, records=DATA.buildings;
 const release=DATA.version;
 const motion=window.campusMotion||{};
 const pageSection=key=>document.getElementById(key==='compare'?'gallery':key);
 const focusTarget=section=>{
   const heading=section?.querySelector('h1,[aria-live="polite"]');
   if(heading&&!heading.hasAttribute('tabindex'))heading.tabIndex=-1;
   return heading;
 };
 const swapMedia=(target,source,options={})=>{
   if(!target||!source)return Promise.resolve(false);
   if(typeof motion.swapImage==='function')return motion.swapImage(target,source,options);
   target.src=source;
   if(options.alt!=null)target.alt=options.alt;
   return Promise.resolve(true);
 };
 const prefetchMedia=sources=>typeof motion.prefetch==='function'&&motion.prefetch(sources);
 document.title+=' · '+release;
 $$('[data-release]').forEach(node=>node.textContent=release);
 $('#modelDownload').href=DATA.model;
 $('#mainStage .scrubber').setAttribute('aria-label','拖动查看对照版和 '+release+' 的分界');
 $('.comparisonTable').setAttribute('aria-label','按方向比较对照版和 '+release+' 的平均偏差');
 const pad=n=>String(n).padStart(2,'0');
 const photosById=new Map(photos.map(p=>[p.id,p]));
 const modeButtons=$$('#modeControls button[data-mode]');
 const show=(el,visible)=>el.hidden=!visible;
 const active=(el,ok)=>ok ? el.setAttribute('aria-current','true') : el.removeAttribute('aria-current');
 const label=(s,v)=>$(s).textContent=v;
 const el=(tag,cls,txt)=>{
   const n=document.createElement(tag);
   if(cls)n.className=cls;
   if(txt!=null)n.textContent=txt;
   return n;
 };
 const picture=(src,title,thumb=false)=>{
   const im=new Image();im.alt=title;
   if(thumb){im.loading='lazy';im.decoding='async';}
   im.src=src;return im;
 };
 const arrow='<svg><use href="#arrow"/></svg>';
 const modal=$('#viewer'), content=$('#lightContent');
 let page='',prevPage='',currentId='',mode='both',cut=35,initialRender=true;
 let modalOpener=null;
 const revision=window.revisionInspector(DATA.revision,jump);
 const site=window.campusSite(DATA.site,jump);
 let layers;
 let memory={compare:'01',photos:'gate_east',map:'66'};
 const book=()=>page==='photos'?photos:all;
 const index=()=>Math.max(0,book().findIndex(q=>q.id===currentId));
 const move=(n)=>{const list=book();jump(page,list[(index()+n+list.length)%list.length].id,false);};
 function jump(which,id,top=true) {
   const token='#'+which+(id?'/'+id:'');
   if(location.hash!==token)history.pushState(null,'',token);
   render(top);
 }
 function render(top=true){
   let [p,id,target,model]=location.hash.slice(1).split('/');
   if(p==='more'){p='compare';id=id||'10';}
   prevPage=page;
   const nextPage=['revision','precinct','compare','measure','photos','map','layers','survey','notes'].includes(p)?p:'revision';
   const oldSection=pageSection(page);
   page=nextPage;
   const nextSection=pageSection(page);
   const pageChanged=Boolean(oldSection&&nextSection&&oldSection!==nextSection);
   const allowed=page==='map'?records.some(b=>b.tag===id):book().some(b=>b.id===id);
   currentId=allowed?id:memory[page];
   memory[page]=currentId;
   $$('nav a').forEach(a=>active(a,a.dataset.page===(page==='layers'?'map':page)));
   // Keep the destination mounted while its content is prepared. The motion
   // controller hides the previous page after its exit animation completes.
   ['photos','map','layers','measure','notes','revision','precinct','survey','gallery']
     .forEach(t=>{const section=$('#'+t);if(section&&section!==oldSection&&section!==nextSection)show(section,false);});
   if(nextSection)show(nextSection,true);
   if(page==='revision')revision(id,target,model);
   if(page==='precinct')site.plate(id);
   if(page==='survey')site.sheet(id,target);
   if(page==='compare')gallery();
   if(page==='measure')showDirections(id);
   if(page==='photos'){
     // Bookmarks from earlier atlases may use the former baseline suffix.
     if(target&&target!=='trio')version=(model==='baseline'||model==='v2')?'baseline':'current';
     reference();
     if(target&&/^p\d+$/.test(target))openPoint(Number(target.slice(1))-1);
   }
   if(page==='map')campusMap();
   if(page==='layers'){
     if(!layers)layers=window.layerInspector(window.CAMPUS_MAP,DATA);
     layers(id,target,model);
   }
   if(modal.open){motion.forgetDialogOpener?.(modal);modal.close();}
   if(page==='photos'&&target==='pan')openPanorama(currentId);
   if(page==='photos'&&target==='trio'&&photosById.get(currentId)?.prior)openTrio(currentId);
   if(pageChanged&&typeof motion.transitionPage==='function'){
     motion.transitionPage({from:oldSection,to:nextSection,focusTarget:focusTarget(nextSection),top});
   }else if(pageChanged){
     show(oldSection,false);
     nextSection.setAttribute('aria-hidden','false');
     focusTarget(nextSection)?.focus?.({preventScroll:true});
     if(top)window.scrollTo({top:0,behavior:'auto'});
   }else if(nextSection){
     nextSection.setAttribute('aria-hidden','false');
     if(!oldSection)focusTarget(nextSection)?.focus?.({preventScroll:true});
     if(top)window.scrollTo({top:0,behavior:!oldSection||typeof motion.reduced==='function'&&motion.reduced()?'auto':'smooth'});
   }
   if(initialRender){
     initialRender=false;
     window.setTimeout(()=>window.scrollTo({top:0,behavior:'auto'}),0);
   }
 }
 window.addEventListener('popstate',()=>render());
 document.addEventListener('click',e=>{
   const a=e.target.closest('a[href^="#"]');
   if(!a||e.ctrlKey||e.metaKey||e.altKey||e.shiftKey||e.button!==0)return;
   e.preventDefault();
   const [where,...path]=a.getAttribute('href').slice(1).split('/');
   jump(where,path.join('/'));
 });
 $$('[data-step]').forEach(b=>b.addEventListener('click',()=>move(+b.dataset.step)));
 document.addEventListener('keydown',e=>{
   if(modal.open||e.altKey||e.ctrlKey||e.metaKey||e.target.closest('#viewer,[contenteditable="true"]')||e.target.matches('input,select,textarea')||!['compare','photos'].includes(page))return;
   if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();move(e.key==='ArrowRight'?1:-1);}
 });
 function slide(v,photo=false){
   const value=+v;
   if(!photo)cut=value;
   $$('.stage').forEach(s=>{
     if(s.classList.contains('samePhoto')!==photo)return;
     s.style.setProperty('--cut',value+'%');
     const f=s.querySelector('input');f.value=value;
     const left=s.querySelector('.leftFlag'),right=s.querySelector('.rightFlag');
     f.setAttribute('aria-valuetext',left.textContent+' '+Math.round(value)+'%，'+right.textContent+' '+Math.round(100-value)+'%');
     left.style.visibility=value<17&&s.dataset.mode==='both'?'hidden':'visible';
     right.style.visibility=value>82&&s.dataset.mode==='both'?'hidden':'visible';
   });
 }
 document.addEventListener('input',e=>{if(e.target.classList.contains('scrubber'))slide(e.target.value,!!e.target.closest('.samePhoto'))});
 function setMode(n){
   mode=n;
   modeButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));
   $('#mainStage').dataset.mode=mode;
   if(mode==='both'&&(cut<1||cut>99))cut=35;
   slide(cut);
 }
 modeButtons.forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.mode)));
 function gallery(){
   const list=book(), no=index(), scene=list[no];
   label('#galleryKicker','同机位对照　/　CAM '+scene.id);
   label('#galleryTitle',scene.title);
   label('#galleryText',scene.caption);
   label('#galleryCount',pad(no+1)+' / '+pad(list.length));
   label('#indexTitle','展示机位');
   const stage=$('#mainStage');
   const nextSources=[scene.img,scene.old];
   swapMedia(stage.querySelector('.new'),scene.img,{alt:scene.title+' '+release,busyTarget:stage});
   const before=stage.querySelector('.old');
   swapMedia(before,scene.old,{alt:scene.title+' 对照版',busyTarget:stage});
   const next=list[(no+1)%list.length],prior=list[(no-1+list.length)%list.length];
   if(next)nextSources.push(next.img,next.old);
   if(prior)nextSources.push(prior.img,prior.old);
   prefetchMedia(nextSources);
   setMode(mode);
   $('#fullArt').href=scene.full;
   $('#fullArt').title='打开 '+release+' 的 3840 × 2160 PNG';
   $('#linkPhoto').href='#photos/'+scene.ref;
   $('#linkPhoto').innerHTML=(scene.id==='01'?'查看东门实拍':scene.id==='05'?'查看西门旧貌':scene.id==='07'?'查看看台实拍':'对照实拍')+arrow;
   label('#galleryHint','拖动分界线比较对照版和 '+release+'。方向键切换机位。09 号总图收录在“总图与楼栋”。　');
   const tour=el('a','textlink','八处同步环看');
   tour.href='#photos/guang_porch/pan';tour.insertAdjacentHTML('beforeend',arrow);
   $('#galleryHint').append(tour);
   const strip=$('#viewStrip');
   if(!strip.children.length){
     list.forEach(q=>{
       const b=el('button','thumb'),title=el('span');
       title.append(el('small','',q.id),document.createTextNode(q.title));
       b.append(picture('assets/views/s'+q.id+'.webp',''),title);
       b.addEventListener('click',()=>jump('compare',q.id,false));strip.append(b);
     });
   }
   Array.from(strip.children).forEach((b,k)=>active(b,k===no));
   const tab=strip.children[no];
   if(strip.scrollWidth>strip.clientWidth)strip.scrollLeft=tab.offsetLeft-strip.offsetLeft-(strip.clientWidth-tab.offsetWidth)/2;
   if(strip.scrollHeight>strip.clientHeight){
     if(tab.offsetTop<strip.scrollTop)strip.scrollTop=tab.offsetTop;
     else if(tab.offsetTop+tab.offsetHeight>strip.scrollTop+strip.clientHeight)strip.scrollTop=tab.offsetTop+tab.offsetHeight-strip.clientHeight;
   }
 }
 function enlarge(type) {
   const i=index(), record=book()[i];let node;
   if(type==='stage'||type==='pair'){
      node=$('#mainStage').cloneNode(true);
      node.removeAttribute('id');node.querySelector('.expand').remove();
      if(type==='pair'){
        node.classList.add('samePhoto');node.dataset.mode='both';
        const [w,h]=record.px;
        node.style.aspectRatio=w+'/'+h;
        node.style.width='min(100%, calc((100dvh - 112px) * '+(w/h)+'))';
        node.querySelector('.old').src=record.photo;
        node.querySelector('.old').alt='校方实拍';
        node.querySelector('.new').src=renderPath(record);
        node.querySelector('.new').alt=versionLabel()+' 实拍机位模型';
        node.querySelector('.leftFlag').textContent='实拍';
        node.querySelector('.rightFlag').textContent=versionLabel()+' 模型';
        node.querySelector('input').setAttribute('aria-label','拖动查看实拍和模型的分界');
        label('#lightTitle',record.title+'　·　实拍与 '+versionLabel());
      }else{
        label('#lightTitle',record.title+'　·　'+(mode==='both'?'同机位对照':versionLabel(mode)));
      }
   }else{
      const original=type==='photo';
      node=picture(original?record.photo:renderPath(record),record.title);
      label('#lightTitle',record.title+'　·　'+(original?record.source:versionLabel()+' 模型'));
   }
   content.replaceChildren(node);
   modalOpener=document.activeElement;
   if(typeof motion.openDialog==='function')motion.openDialog(modal,{opener:modalOpener,focus:type==='pair'?node.querySelector('input'):$('#dismiss')});
   else modal.showModal();
   if(type==='pair'){slide(50,true);node.querySelector('input').focus();}
   if(type==='stage'&&page==='compare'&&mode==='both')node.querySelector('input').focus();
 }
 $('#widen').onclick=()=>enlarge('stage');
 $('#photoZoom').onclick=()=>enlarge('photo');
 $('#modelZoom').onclick=()=>enlarge('model');
 $('#photoCompare').onclick=()=>enlarge('pair');
 const closeViewer=()=>{
   if(typeof motion.closeDialog==='function')motion.closeDialog(modal,{restoreFocus:true});
   else modal.close();
 };
 $('#dismiss').onclick=closeViewer;
 if(typeof motion.installDialog==='function')motion.installDialog(modal);
 modal.addEventListener('close',()=>{
   if(modal.open)return;
   const ended=modal.classList.contains('panOpen')?'pan':modal.classList.contains('trioOpen')?'trio':'';
   content.replaceChildren();modal.classList.remove('panOpen','trioOpen');
   modal.setAttribute('aria-label','放大查看');
   if(ended&&location.hash==='#photos/'+currentId+'/'+ended)history.replaceState(null,'','#photos/'+currentId);
 });
 function openTrio(id){
   label('#lightTitle','三图同看　/　实拍、对照版与 '+release);
   modal.classList.remove('panOpen');modal.classList.add('trioOpen');modal.setAttribute('aria-label','三图同看');
   window.campusTrio(photos.filter(q=>q.prior),id,modal,content,chosen=>{
     currentId=memory.photos=chosen;
     history.replaceState(null,'','#photos/'+chosen+'/trio');
     reference();
   });
 }
 function openPanorama(id){
   const rec=DATA.tours.find(t=>t.faces.includes(id));
   if(!rec)return;
   label('#lightTitle','同步环看　/　校方全景与 '+release);
   modal.classList.remove('trioOpen');modal.classList.add('panOpen');modal.setAttribute('aria-label','同步环看');
   window.campusPanorama(DATA.tours,photosById,id,modal,content);
 }
 modal.addEventListener('click',e=>{if(e.target===content)closeViewer()});
 photos.forEach((p,i)=>{
   const option=new Option(pad(i+1)+'　'+p.title,p.id);
   $('#photoSelect').append(option);
   const btn=el('button','reference');
   btn.append(picture(p.photo,'',true),el('span','',p.title));
   btn.onclick=()=>jump('photos',p.id);
   $('#photoStrip').append(btn);
 });
 $('#photoSelect').onchange=e=>jump('photos',e.target.value,false);
 const usage={legacy:'沿用读数',fit:'拟合相机',detail:'构件定位',check:'辅助核对',outline:'轮廓核查',mobile:'可移动物',verify:'独立检验'};
 const hasTest=q=>q.points.some(p=>p.role==='verify');
 let version='current',filter='all';
 const versionLabel=(role=version)=>role==='baseline'?'对照版':release;
 const renderPath=q=>version==='baseline'?q.prior:q.preview;
 function filterPhotos(value){
   filter=value;
   $$('#photoFilter button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.group===filter)));
   $$('.reference').forEach((b,k)=>show(b,filter==='all'||(filter==='added'?photos[k].added:hasTest(photos[k]))));
 }
 $$('#photoFilter button').forEach(b=>b.onclick=()=>filterPhotos(b.dataset.group));
 filterPhotos('all');
 $$('#versionControls button').forEach(b=>b.onclick=()=>{
   version=b.dataset.version;
   updateModel(photosById.get(currentId));
 });
 function updateModel(q){
   if(!q.prior)version='current';
   const prior=version==='baseline',src=renderPath(q);
   $$('#versionControls button').forEach(b=>{
     b.disabled=b.dataset.version==='baseline'&&!q.prior;
     b.setAttribute('aria-pressed',String(version===b.dataset.version));
     b.title=b.disabled?'早期对照版缺少该方向':'显示 '+versionLabel(b.dataset.version)+' 模型';
   });
   swapMedia($('#photoB'),src,{alt:q.title+' '+versionLabel()+' 模型',busyTarget:$('#pair')});
   $('#previewFull').href=src;
   const mean=q.points.reduce((s,r)=>s+(prior?r.old:r.delta),0)/q.points.length;
   const lens=prior?q.oldLens:q.lens;
   $('#photoMeta').replaceChildren(el('code','','REF_'+q.id),el('span','',prior?'对照版存档机位':q.kind),
      el('span','',q.projection==='CENTRAL_CYLINDRICAL'?'中心柱面投影':'模型焦距 '+Number(lens.toFixed(2))+' mm'),
      el('span','',q.px.join(' × ')+' px'));
   const report=el('a','textlink',prior?'查阅对照版机位':'查阅复核数据');
   report.href=prior?'data/baseline_poses.json':q.report;report.target='_blank';report.rel='noopener';
   report.insertAdjacentHTML('beforeend','<svg><use href="#out"/></svg>');
   $('#photoMeta').append(report);
   const stats=$('#photoStats');
   stats.replaceChildren(el('strong','',versionLabel()+' 全部 '+q.points.length+' 点平均偏差 '+mean.toFixed(2)+' px'));
   if(q.prior){
     const open=el('a','textlink','三图同看');
     open.id='trioOpen';open.href='#photos/'+q.id+'/trio';open.setAttribute('aria-haspopup','dialog');
     stats.append(open);
   }
   const ring=DATA.tours.find(t=>t.faces.includes(q.id));
   if(ring){
     const open=el('button','textlink','在这里同步环看');
     open.id='panoOpen';open.setAttribute('aria-haspopup','dialog');
     open.onclick=()=>openPanorama(q.id);stats.append(open);
   }
   if(q.added)stats.append(el('span','','早期对照版未收录此机位'));
   const used=q.points.filter(r=>r.role==='verify');
   if(used.length){
     const btn=el('button','textlink','查看 '+used.length+' 个独立检验点');
     btn.onclick=()=>openPoint(q.points.indexOf(used[0]));
     stats.append(btn);
   }
   label('#modelPoint',versionLabel()+' 投影');
   label('#pointSwap',prior?'查看 '+release:'查看对照版');
   refreshPoints();
 }
 function openPoint(i){
   if(i<0||i>=$('#pointSelect').length)return;
   $('#pointReview').open=true;
   $('#pointSelect').selectedIndex=i;
   refreshPoints();
   requestAnimationFrame(()=>$('#pointReview').scrollIntoView({block:$('#pointSite').hidden?'center':'start'}));
 }
 function reference(){
   const q=photosById.get(currentId);
   $('#photoSelect').value=q.id;
   label('#photoTitle',q.title);
   label('#photos .kicker','实拍参照　/　'+pad(index()+1)+' · '+photos.length);
   label('#sourceType',q.source+(q.taken?'　'+q.taken:''));
   label('#photoText',q.note);
   swapMedia($('#photoA'),q.photo,{alt:q.title+'实拍参照',busyTarget:$('#pair')});
   prefetchMedia([q.photo,q.preview,q.prior]);
   $('#pair').style.setProperty('--ratio',q.px.join('/'));
   $('#online').href=q.url;
   $('#sourceFull').href=q.photo;
   const points=q.points;
   show($('#pointReview'),points.length>0);
   show($('#pointSwap'),!!q.prior);
   $('#pointSelect').replaceChildren(...points.map((r,i)=>{
     const item=el('option','',pad(i+1)+'　'+r.name+' · '+usage[r.role]);
     item.value=String(i);
     return item;
   }));
   label('#pointTotal',points.length+' 处　·　同步放大');
   updateModel(q);
   $$('.reference').forEach((b,k)=>active(b,k===index()));
   if($('.reference[aria-current]').hidden)filterPhotos('all');
 }

 // The plan and both versions share the project's local XYZ frame.
 // Draw the selected 3D point, rather than a ray at an assumed ground level.
 let extent='near';
 function locate(rec,chosen,xyz,old){
   const pane=$('#pointSite');
   if(pane.hidden)return;
   const camera=old?rec.oldCamera:rec.camera;
   const [ox,oy,factor]=DATA.planAxes;
   const pixel=p=>[ox+p[0]*factor,oy-p[1]*factor];
   const [x,y]=pixel(camera),[u,v]=pixel(xyz);
   const map=$('#pointPlan'),paper=$('#sitePaper');
   if(!paper.hasAttribute('href'))paper.setAttribute('href','renders/09_校园总平面.svg');
   const [left,top,w,h]=bounds;
   const width=extent==='all'?w:Math.min(w,Math.max(226,1.42*Math.abs(u-x),1.42*Math.abs(v-y)*w/h));
   const height=width*h/w;
   const l=clip((x+u-width)*.5,left,left+w-width),t=clip((y+v-height)*.5,top,top+h-height);
   map.setAttribute('viewBox',[l,t,width,height].join(' '));
   map.dataset.version=version;
   map.dataset.extent=extent;
   map.dataset.point=rec.id+'-'+$('#pointSelect').selectedIndex;
   const unit=width/Math.max(240,map.clientWidth);
   const segment='M'+x+' '+y+'L'+u+' '+v;
   for(const line of [$('#siteLine'),$('#siteHalo')])line.setAttribute('d',segment);
   $('#siteEye').setAttribute('transform','translate('+x+' '+y+') scale('+unit+')');
   $('#siteTarget').setAttribute('transform','translate('+u+' '+v+') scale('+unit+')');
   const position=p=>p.map(a=>a.toFixed(3)).join(' , ');
   label('#siteCamera',position(camera));
   label('#sitePoint',position(xyz));
   label('#siteVersion',versionLabel()+' 机位与特征点');
   label('#pointSite dt:first-of-type','机位 · '+rec.title);
   label('#pointSite dt:last-of-type','特征点 · '+chosen.name);
   const d=Math.hypot(xyz[0]-camera[0],xyz[1]-camera[1]),dz=xyz[2]-camera[2];
   label('#siteSpan','水平距离 '+d.toFixed(2)+' 米　高差 '+(dz>=0?'+':'')+dz.toFixed(2)+' 米');
   const cursor=!old&&rec.projection==='PERSP',part=cursor&&chosen.part;
   show($('#modelInspect'),cursor);
   show($('#storedRelation'),!!part);
   label('#storedCamera',cursor?'REF_'+rec.id+' · '+pad($('#pointSelect').selectedIndex+1)+' 号点':'');
   label('#storedHint',cursor?'在“东湖”面板叠放该机位的实拍，按点号选择后，点“定位 3D 游标”。':'');
   label('#storedObject',part?part.name:'');
   label('#storedMember',part?part.kind+' · '+(part.face==null?'“'+part.char+'”字原点':'最近面序号 '+part.face):'');
   map.setAttribute('aria-label',versionLabel()+' 模型，'+rec.title+'机位至'+chosen.name+'，水平距离 '+d.toFixed(2)+' 米');
 }
 $('#pointLocate').onclick=()=>{
   const opening=$('#pointSite').hidden;
   show($('#pointSite'),opening);
   $('#pointLocate').setAttribute('aria-expanded',String(opening));
   label('#pointLocate',opening?'收起定位图':'在总图中查看');
   refreshPoints();
   if(opening)$('#pointSite').scrollIntoView({block:'nearest'});
 };
 $$('[data-extent]').forEach(btn=>btn.onclick=()=>{
    extent=btn.dataset.extent;
    $$('[data-extent]').forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));
    refreshPoints();
 });

 // Both insets use one window in original pixel coordinates. A point can
 // legitimately fall just beyond the image edge, so allow a neutral gutter.
 function refreshPoints(){
   if(page!=='photos'||!$('#pointReview').open)return;
   const rec=photosById.get(currentId);
   if(!rec?.points?.length)return;
   const chosen=rec.points[$('#pointSelect').selectedIndex];
   if(!chosen)return;
   const old=version==='baseline';
   const [a,b]=[chosen.measured,old?chosen.prevPixel:chosen.projected];
   const xyz=old?chosen.prevXYZ:chosen.xyz;
   locate(rec,chosen,xyz,old);
   $('#pointLink').href='#photos/'+rec.id+'/p'+(1+$('#pointSelect').selectedIndex)+(old?'/baseline':'');
   const scale=Number($('#pointScale').value);
   const size=rec.px;
   const dims=[$('#pointA').clientWidth,$('#pointA').clientHeight];
   const fmt=arr=>arr.map(c=>Number(c.toFixed(2))).join(', ');
   const beyond=b.some((n,i)=>n<0||n>size[i]);
   label('#pointRead',fmt(a)+' px');
   label('#pointFit',fmt(b)+' px');
   label('#pointDelta',(chosen.old==null?'':'对照版 '+chosen.old.toFixed(2)+'　')+release+' '+chosen.delta.toFixed(2)+' px');
   label('#pointUse',usage[chosen.role]+' · '+chosen.role+'　'+(1000*(old?chosen.old:chosen.delta)/Math.hypot(...rec.px)).toFixed(3)+'‰');
   label('#pointXYZ',versionLabel()+' XYZ　'+xyz.map(c=>c.toFixed(3)).join(' , ')+' m');
   label('#pointType',chosen.kind+(beyond?'　·　投影在画幅外':''));
   const photos=[$('#photoA'),$('#photoB')];
   const ready=photos.every(im=>im.complete&&im.naturalWidth);
   if(!dims[0]||!dims[1])return;
   // Reduce magnification only if necessary to keep both marks visible.
   const zoom=Math.min(scale,...dims.map((l,i)=>(l-40)/Math.max(1,Math.abs(a[i]-b[i]))));
   const origin=dims.map((l,i)=>{
     const target=l/2-zoom*(a[i]+b[i])/2;
     const start=18-zoom*Math.min(a[i],b[i],0);
     const end=l-18-zoom*Math.max(a[i],b[i],size[i]);
     return Math.max(end,Math.min(start,target));
   });
   const ratio=Math.min(3,window.devicePixelRatio||1);
   [a,b].forEach((p,j)=>{
     const canvas=j?$('#pointB'):$('#pointA');
     canvas.width=Math.round(dims[0]*ratio);
     canvas.height=Math.round(dims[1]*ratio);
     delete canvas.dataset.point;
     if(!ready)return;
     const ctx=canvas.getContext('2d');
     ctx.scale(ratio,ratio);
     ctx.drawImage(photos[j],origin[0],origin[1],size[0]*zoom,size[1]*zoom);
     const x=origin[0]+zoom*p[0],y=origin[1]+zoom*p[1];
     ctx.translate(x,y);
     ctx.beginPath();
     if(!j)ctx.arc(0,0,9,0,Math.PI*2);
     else for(let k=0;k<4;k++){
       ctx.moveTo(4,0);ctx.lineTo(13,0);ctx.rotate(Math.PI/2);
     }
     ctx.lineWidth=4;ctx.strokeStyle='rgba(17,33,27,.85)';ctx.stroke();
     ctx.lineWidth=2;ctx.strokeStyle=j?'#71ffec':'#ffcf66';ctx.stroke();
     canvas.dataset.point=rec.id+'-'+$('#pointSelect').selectedIndex;
     canvas.dataset.scale=String(zoom);
     canvas.dataset.version=version;
   });
 }
 function nextPoint(inc){
   const s=$('#pointSelect');
   s.selectedIndex=(s.selectedIndex+inc+s.length)%s.length;
   refreshPoints();
 }
 $('#pointSwap').onclick=()=>{
   const q=photosById.get(currentId);
   if(!q?.prior)return;
   version=version==='baseline'?'current':'baseline';
   updateModel(q);
 };
 $('#pointReview').ontoggle=refreshPoints;
 $('#prevPoint').onclick=()=>nextPoint(-1);
 $('#nextPoint').onclick=()=>nextPoint(1);
 $('#pointScale').onchange=$('#pointSelect').onchange=refreshPoints;
 for(const im of $$('#pair img'))im.addEventListener('load',refreshPoints);
 const observers=new ResizeObserver(refreshPoints);
 observers.observe($('#pointA'));

 // The independent set is kept separate from camera fitting and detail placement.
 function measurements(){
   const data=DATA.measure,summary=data.overall,rest=data.other,base=data.legacy;
   const val=v=>v.toFixed(3)+'‰';
   const trend=v=>v===0?'持平':(v<0?'增加 ':'下降 ')+Math.abs(v).toFixed(2)+'%';
   const fmt=s=>val(s.a)+' → '+val(s.b);
   const value=$('#measureValue');
   value.append(el('span','',fmt(summary)),el('strong','',trend(summary.drop)));
   label('#resultTitle',summary.views+' 个方向 · '+summary.n+' 个同片留出点');
   label('#sampleNote',summary.n+' 个读数对应 '+DATA.pointLocations+' 处空间位置，未用于拟合相机或调整构件。同片和相邻读数可能相关，不能换算为现场尺寸精度。');
   label('#measureDetail',summary.better+' 个点偏差减小，'+summary.worse+' 个点偏差增大。各方向按相同权重计入结果。');
   label('#withoutCourt',rest.views+' 个方向、'+rest.n+' 个点，'+fmt(rest)+'，'+trend(rest.drop)+'。该项用于检查对照版球场错位对整体结果的影响。');
   label('#originalReadings',base.views+' 个方向、'+base.n+' 个沿用读数，'+fmt(base)+'，'+trend(base.drop)+'。其中包含用于拟合的点。');
   label('#commonReadings',data.common.views+' 个方向、'+data.common.n+' 个读数，'+fmt(data.common)+'，'+trend(data.common.drop)+'。包含沿用读数和补充的定位、拟合与检验点。');
   label('#coverage',photos.length+' 个方向共有 '+data.total+' 处完整读数，已补齐先前缺少双向像素读数的 '+data.covered.length+' 个方向。'+data.fresh.length+' 个方向在早期对照版中未收录，未纳入本页比较。');
   for(const item of data.directions){
     const q=photosById.get(item.id);
     for(const i of item.indices){
       const r=q.points[i];
       if((r.delta-r.old)*1000/Math.hypot(...q.px)<=.001)continue;
       const a=el('a','regression');
       a.href='#photos/'+q.id+'/p'+(i+1);
       a.append(el('span','',q.title+' · '+r.name),el('code','',r.old.toFixed(2)+' → '+r.delta.toFixed(2)+' px'));
       a.insertAdjacentHTML('beforeend',arrow);
       $('#regressions').append(a);
     }
   }
 }
 function showDirections(id){
   const data=DATA.measure,group=['legacy','common'].includes(id)?id:'verify';
   const rows=group==='verify'?data.directions:group==='legacy'?data.baseline:data.shared;
   const summary=group==='verify'?data.overall:data[group];
   const control=$('#measureGroup'),table=$('#measureRows');
   control.value=group;
   if(table.dataset.group===group)return;
   table.dataset.group=group;
   const note=group==='verify'?'选择一行查看对应实拍、模型和留出点。':
     '含拟合点，按 '+release+' 平均偏差从大到小排列。选择一行查看该方向偏差最大的点。';
   label('#measureHint',summary.views+' 个方向，'+summary.n+' 个点。'+note+'每行以两版中的较大值为满格，跨行请看数值。');
   table.replaceChildren();
   for(const item of rows){
     const bar=el('a','compareRow'),col=el('span','dirName');
     bar.href='#photos/'+item.id+'/p'+(item.indices[0]+1);
     bar.setAttribute('role','row');
     col.append(el('strong','',item.tag),el('small','',item.n+' 点'));
     bar.append(col);
     for(const [k,t] of [[item.a,'barOld'],[item.b,'barNew']]){
        const track=el('span','number '+t,k.toFixed(3));
        track.style.setProperty('--percent',(100*k/Math.max(item.a,item.b,1e-9)).toFixed(3)+'%');
        bar.append(track);
     }
     const steady=Math.abs(item.a-item.b)<=.001;
     const trend=steady?'持平':(item.drop<0?'↑ ':'↓ ')+Math.abs(item.drop).toFixed(2)+'%';
     bar.append(el('span',steady?'flat':item.drop<0?'increase':'decrease',trend));
     for(const s of bar.children)s.setAttribute('role','cell');
     table.append(bar);
   }
   table.scrollTop=0;
 }
 $('#measureGroup').addEventListener('change',e=>jump('measure',e.target.value==='verify'?'':e.target.value,false));
 function studies(){
   const selectStage=row=>{
     const strip=$('#studyStrip');
     strip.replaceChildren();
     for(const part of row.parts){
       const link=el('a','study');
       link.href=part.img;link.target='_blank';link.rel='noopener';
       link.append(picture(part.img,row.title+' · '+part.title),el('strong','',part.title));
       strip.append(link);
     }
     $$('#studyControls button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.shot===row.shot)));
   };
   for(const row of DATA.stages){
     const button=el('button','',row.title);button.dataset.shot=row.shot;
     button.onclick=()=>selectStage(row);
     $('#studyControls').append(button);
   }
   selectStage(DATA.stages[0]);
   for(const pic of DATA.recent){
     const item=el('article','sourcePic'),a=el('a'),source=el('a','textlink','校方报道');
     a.target=source.target='_blank';a.rel=source.rel='noopener';source.href=pic.page;
     a.href=pic.img;a.append(picture(pic.img,pic.caption,true));
     source.insertAdjacentHTML('beforeend','<svg><use href="#out"/></svg>');
     const links=el('div','sources');links.append(source);
     if(pic.ref){
       const ref=el('a','textlink','对照模型');ref.href='#photos/'+pic.ref;ref.insertAdjacentHTML('beforeend',arrow);
       links.append(ref);
     }
     item.append(a,el('small','',pic.time),el('p','',pic.caption),links);
     $('#recentStrip').append(item);
   }
 }
 measurements();
 studies();

 const plan=$('#plan'), slot=$('#buildList'), search=$('#query');
 const svgNS='http://www.w3.org/2000/svg';
 const bounds=[957,68,3295,2384];
 const centre=[bounds[0]+bounds[2]/2,bounds[1]+bounds[3]/2];
 let layer='site', zoom=1, pos=[...centre], press=null, dragged=false;
 const clip=(n,a,b)=>Math.min(Math.max(a,n),b);
 function frame(){
   const wh=bounds.slice(2).map(x=>x/zoom);
   pos=pos.map((p,i)=>clip(p,bounds[i]+wh[i]/2,bounds[i]+bounds[i+2]-wh[i]/2));
   plan.setAttribute('viewBox',[pos[0]-wh[0]/2,pos[1]-wh[1]/2,...wh].join(' '));
   plan.classList.toggle('zoomed',zoom>1);
   $('[data-zoom="-1"]').disabled=zoom===1;
   $('[data-zoom="1"]').disabled=zoom>=6;
 }
 function scale(amount){
   const row=records.find(b=>b.tag===currentId);
   if(zoom===1&&amount>0)pos=[row.x,row.y];
   zoom=clip(zoom*1.55**amount,1,6);frame();
 }
 function mapLayer(type){
   layer=type;
   const base=layer==='mono'?'reports/白模编号对照':'renders/09_校园总平面';
   $('#mapSvg').href=base+'.svg';
   $('#mapPng').href=base+'.png';
   $('#planBg').setAttribute('href',base+'.png');
   $$('[data-layer]').forEach(b=>b.setAttribute('aria-pressed',String(layer===b.dataset.layer)));
 }
 function campusMap(){
   if(prevPage!=='map'){search.value='';zoom=1;pos=[...centre];}
   mapLayer(layer);choose(currentId,false);
 }
 function choose(tag,recordHash=true){
   const row=records.find(b=>b.tag===tag);
   if(!row)return;
   currentId=tag;memory.map=tag;
   $('#toLayers').href='#layers/b'+tag;
   if(recordHash&&location.hash!=='#map/'+tag)history.replaceState(null,'','#map/'+tag);
   $$('#outlines path').forEach(p=>p.classList.toggle('active',p.dataset.tag===tag));
   const box=$('#record'), heading=el('h2');
   heading.append(el('span','',row.tag),document.createTextNode(row.title));
   const source=el('a','textlink',row.id<0?'批后总图依据':'OSM '+row.id);
   source.insertAdjacentHTML('beforeend','<svg><use href="#out"/></svg>');
   source.target='_blank';source.rel='noopener';source.href=row.src;
   box.replaceChildren(heading,
     el('p','',row.cat+'　·　约 '+row.levels+' 层　·　主体约 '+row.height+' 米'),
     el('p','',row.base+(row.base.endsWith('投影')?'约 ':'投影约 ')+Number(row.area).toLocaleString('zh-CN',{maximumFractionDigits:1})+' 平方米'),
     el('code','',row.obj),el('p','basis',row.basis),el('p','',row.note+'。'),source);
   if(row.references.length){
     const links=el('div','related');
     row.references.forEach(key=>{
       const ref=photosById.get(key);
       const a=el('a','textlink',ref.title);
       a.href='#photos/'+key;a.insertAdjacentHTML('beforeend',arrow);links.append(a);
     });
     box.append(links);
   }
   if(zoom>1)pos=[row.x,row.y];
   frame();matches(true);
 }
 function matches(follow=false){
   const q=search.value.toLowerCase().replace(/\s/g,'');
   const results=records.filter(b=>!q||b.tag===q||String(b.id).includes(q)||
     [b.title,b.cat,b.obj].some(v=>v.toLowerCase().includes(q)));
   results.sort((a,b)=>Number(b.tag===q||q===String(b.id))-Number(a.tag===q||q===String(a.id)));
   slot.replaceChildren();
   label('#resultLabel','匹配 '+results.length+' / '+records.length+' 项');
   for(const row of results){
      const b=el('button','entry');
      b.append(el('small','',row.tag),document.createTextNode(row.title),el('em','',row.cat));
      active(b,row.tag===currentId);
      b.onclick=()=>{choose(row.tag);if(matchMedia('(max-width:960px)').matches)$('#map .heading').scrollIntoView({block:'start'});};
      slot.append(b);
   }
   if(!results.length)slot.append(el('p','','没有找到匹配楼栋，请检查名称或编号。'));
   const mark=slot.querySelector('[aria-current]');
   if(follow&&mark)slot.scrollTop+=mark.getBoundingClientRect().top-slot.getBoundingClientRect().top-(slot.clientHeight-mark.offsetHeight)/2;
   else slot.scrollTop=0;
 }
 for(const b of records){
   const path=document.createElementNS(svgNS,'path'), name=document.createElementNS(svgNS,'title');
   path.setAttribute('d',b.plan);path.dataset.tag=b.tag;
   name.textContent=b.tag+' '+b.title;path.append(name);
   $('#outlines').append(path);
 }
 $$('[data-layer]').forEach(b=>b.onclick=()=>mapLayer(b.dataset.layer));
 $$('[data-zoom]').forEach(b=>b.onclick=()=>scale(+b.dataset.zoom));
 $('#fitMap').onclick=()=>{zoom=1;pos=[...centre];frame();};
 search.oninput=()=>matches();
 search.onkeydown=e=>{if(!e.isComposing&&e.key==='Enter')slot.querySelector('button')?.click()};
 $('#resetFilter').onclick=()=>{search.value='';matches(true);search.focus()};
 plan.addEventListener('pointerdown',e=>{
   if(e.button!==0)return;
   press=[e.clientX,e.clientY,...pos,e.target.dataset.tag];dragged=false;
   plan.setPointerCapture(e.pointerId);
 });
 plan.addEventListener('pointermove',e=>{
   if(!press)return;
   const [x,y,x0,y0]=press,dx=e.clientX-x,dy=e.clientY-y;
   if(Math.hypot(dx,dy)>5)dragged=true;
   if(zoom>1&&dragged){
    const k=bounds[2]/zoom/plan.clientWidth;
    pos=[x0-dx*k,y0-dy*k];frame();
   }
 });
 plan.addEventListener('pointercancel',()=>press=null);
 plan.addEventListener('pointerup',()=>{
    if(press&&!dragged&&press[4]){search.value='';choose(press[4]);}
    press=null;
 });
 render();
})();

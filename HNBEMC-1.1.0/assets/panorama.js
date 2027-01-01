'use strict';
// Draw the four side faces as a perspective view, without fetching or reading
// pixel data. Local images can be drawn safely even under file://. Two layers
// use the identical rays; adjusting the separator needs no new projection.
window.campusPanorama = (groups,photos,start,dialog,container) => {
 const pane=document.createElement('div');
 pane.className='panorama';
 pane.innerHTML=`
   <div class="panTools">
     <select id="panPlace" aria-label="选择全景站点"></select>
     <div class="panModes" aria-label="环看对照方式">
       <button data-cut="100">实拍</button><button data-cut="50">对照</button><button data-cut="0" data-release></button>
     </div>
     <div class="panZoom"><button id="panMinus" aria-label="缩小环看图像">−</button>
       <button id="panReset" title="回到起始方向和缩放">复位</button><button id="panPlus" aria-label="放大环看图像">＋</button></div>
   </div>
   <div class="panField" id="panField" tabindex="0" role="group" aria-label="拖动环看校园，左右键旋转，按加减键缩放">
      <div class="panLayer panRender"><div class="panCube" hidden></div><canvas aria-hidden="true"></canvas></div>
      <div class="panLayer panSource"><div class="panCube" hidden></div><canvas aria-hidden="true"></canvas></div>
      <span class="panTag panL">校方全景</span><span class="panTag panR"><span data-release></span> 模型</span>
      <div class="panDivider"><i><svg><use href="#compare"/></svg></i></div>
      <div class="panWait" aria-live="polite">正在读取四个方向…</div>
   </div>
   <div class="panRow">
     <div class="panTurn"><button id="panPrev" aria-label="向左转九十度"><svg><use href="#back"/></svg></button>
       <a id="panPhoto" class="panPhoto" title="退出环看，核对此方向的照片和读数"></a>
       <button id="panNext" aria-label="向右转九十度"><svg><use href="#next"/></svg></button>
     </div>
     <label class="panRange">实拍占比<input type="range" id="panShare" min="0" max="100" step=".5" value="50"></label>
   </div>
   <p class="panHint">左右拖动画面转向，拖动中线对照。点击下方方向名可查看对应照片和读数。<span>各面曝光、植被和拍摄年代可能不同。</span></p>`;
 const $=s=>pane.querySelector(s),all=s=>Array.from(pane.querySelectorAll(s));
 const motion=window.campusMotion||{};
 const release=window.CAMPUS.version;
 all('[data-release]').forEach(node=>node.textContent=release);
 const field=$('#panField'),select=$('#panPlace'),share=$('#panShare');
 const faces=all('.panCube'),direction=$('#panPhoto'),hint=$('.panWait');
 const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
 let station,angle=0,scale=1,turn=0,shift=0,split=50,focal=400,drag,serial=0;
 const handle=$('.panDivider');
 const surfaces=all('.panLayer canvas').map(node=>node.getContext('2d',{alpha:false}));
 let loadedStation=null,pending=0;
 function paint(){
   pending=0;
   const w=field.clientWidth,h=field.clientHeight;
   if(!w||!h||loadedStation!==station||!dialog.open)return;
   const ratio=Math.min(devicePixelRatio||1,2,3200/Math.max(w,h));
   const width=Math.round(w*ratio),height=Math.round(h*ratio),f=focal*ratio;
   const cx=width/2,cy=height/2+f*Math.tan(shift*Math.PI/180);
   const ca=Math.cos(angle*Math.PI/180),sa=Math.sin(angle*Math.PI/180);
   const tiles=faces.map(c=>Array.from(c.children));
   for(const ctx of surfaces){
     if(ctx.canvas.width!==width)ctx.canvas.width=width;
     if(ctx.canvas.height!==height)ctx.canvas.height=height;
   }
   // For an upright eye, an output column always hits a single side.
   // Shift the projection centre vertically and keep all rays on the
   // actual side images. No interpolation of the unobserved poles.
   for(let col=0;col<width;col++){
     const dx=col+.5-cx,x=ca*dx+sa*f,z=ca*f-sa*dx;
     const front=Math.abs(z)>=Math.abs(x);
     const side=front?(z>=0?0:2):(x>=0?1:3);
     const depth=Math.max(Math.abs(x),Math.abs(z));
     const local=front?Math.sign(z)*x:-Math.sign(x)*z;
     const u=.5+.5*local/depth,du=.5*f/(depth*depth);
     for(let layer=0;layer<2;layer++){
       const img=tiles[layer][side],size=img.naturalWidth;
       const sw=du*size,sx=clamp(u*size-sw*.5,0,size-sw);
       surfaces[layer].drawImage(img,sx,0,sw,img.naturalHeight,col,cy-depth,1,depth*2);
     }
   }
   hint.hidden=true;field.dataset.ready=String(station.station);
 }
 const renderAngle=()=>{
   const w=field.clientWidth,h=field.clientHeight;
   if(!w||!h)return;
   // Extreme top/bottom corners remain on the photographed side faces,
   // including at a 45 degree crossing. No invented ground or sky.
   focal=Math.max(h*.762,w*.433)*scale;
   const pitchLimit=Math.atan(Math.max(0,Math.SQRT1_2-(.5*h+1)/focal))*180/Math.PI;
   shift=clamp(shift,-pitchLimit,pitchLimit);
   field.dataset.pitch=String(shift);
   if(loadedStation===station&&!pending)pending=requestAnimationFrame(paint);
   field.dataset.yaw=String(angle);
   field.dataset.zoom=String(scale);
   const key=station.faces[(Math.round(angle/90)%4+4)%4];
   direction.textContent=photos.get(key).title;
   direction.setAttribute('href','#photos/'+key);
   $('#panMinus').disabled=scale<=1;
   $('#panPlus').disabled=scale>=2.6;
 };
 const setSplit=n=>{
   split=clamp(n,0,100);
   field.style.setProperty('--edge',split+'%');
   share.value=split;
   share.setAttribute('aria-valuetext',Math.round(split)+'% 实拍');
   handle.hidden=split<=0||split>=100;
   $('.panL').hidden=field.clientWidth*split/100<100;
   $('.panR').hidden=field.clientWidth*(100-split)/100<88;
   all('[data-cut]').forEach(b=>b.setAttribute('aria-pressed',
     String(+b.dataset.cut===(split>0&&split<100?50:split))));
 };
 const reset=()=>{angle=turn;shift=0;scale=1;renderAngle();setSplit(50)};
 const pick=(row,k)=>{
   station=row;select.value=String(row.station);turn=90*row.faces.indexOf(k||row.start);
   const id=++serial,loaded=[];
   loadedStation=null;delete field.dataset.ready;
   hint.hidden=false;hint.textContent='正在读取四个方向…';
   motion.busy?.(field,true,'正在读取四个方向…');
   faces.forEach((cube,n)=>{
     cube.replaceChildren();
     row.faces.forEach((face,i)=>{
       const p=photos.get(face),im=new Image();
       im.alt=(n?'实拍':release+' 模型')+' · '+p.title;
       im.draggable=false;im.dataset.face=String(i);
       loaded.push(new Promise((resolve,reject)=>{im.onload=resolve;im.onerror=reject}));
       im.src=n?p.photo:p.preview;cube.append(im);
     });
   });
   Promise.all(loaded).then(()=>{
     if(id!==serial){motion.busy?.(field,false);return;}
     loadedStation=row;renderAngle();motion.busy?.(field,false);
   },()=>{if(id===serial){hint.textContent='无法读取照片，请完整解压工程后再打开。';motion.busy?.(field,false);}else motion.busy?.(field,false);});
   reset();
 };
 for(const row of groups)select.add(new Option(row.title,String(row.station)));
 select.onchange=()=>pick(groups.find(t=>t.station===Number(select.value)));
 $('#panReset').onclick=reset;
 const spin=n=>{angle=90*(Math.round(angle/90)+n);shift=0;renderAngle()};
 const zoom=step=>{scale=clamp(Math.round((scale+step)*100)/100,1,2.6);renderAngle()};
 $('#panPrev').onclick=()=>spin(-1);$('#panNext').onclick=()=>spin(1);
 $('#panMinus').onclick=()=>zoom(-.25);$('#panPlus').onclick=()=>zoom(.25);
 share.oninput=()=>setSplit(+share.value);
 all('[data-cut]').forEach(b=>b.onclick=()=>setSplit(+b.dataset.cut));
 field.onpointerdown=e=>{
   if(!e.isPrimary||e.button!==0)return;
   field.focus({preventScroll:true});
   drag={x:e.clientX,y:e.clientY,uid:e.pointerId,angle,shift,cut:!!e.target.closest('.panDivider')};
   field.setPointerCapture(e.pointerId);
   field.classList.toggle('panDragging',!drag.cut);
   field.dataset.motionDragging='true';
 };
 field.onpointermove=e=>{
   if(!drag||drag.uid!==e.pointerId)return;
   const rect=field.getBoundingClientRect();
   if(drag.cut){setSplit((e.clientX-rect.left)*100/rect.width);return}
   angle=drag.angle-(e.clientX-drag.x)*57.29578/focal;
   shift=drag.shift+(e.clientY-drag.y)*57.29578/focal;
   renderAngle();
 };
 field.onlostpointercapture=()=>{drag=null;field.classList.remove('panDragging');delete field.dataset.motionDragging};
 field.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY>0?-.125:.125)},{passive:false});
 pane.onkeydown=e=>{
   if(e.altKey||e.metaKey||e.ctrlKey||e.target.matches('select,input'))return;
   const actions={ArrowLeft:()=>{angle-=8},ArrowRight:()=>{angle+=8},ArrowUp:()=>{shift+=4},ArrowDown:()=>{shift-=4},
     Home:reset,'+':()=>zoom(.25),'=':()=>zoom(.25),'-':()=>zoom(-.25)};
   if(Object.hasOwn(actions,e.key)){e.preventDefault();actions[e.key]();renderAngle()}
 };
 container.replaceChildren(pane);
 const opener=document.activeElement;
 if(motion.openDialog)motion.openDialog(dialog,{opener,focus:field});
 else dialog.showModal();
 pick(groups.find(g=>g.faces.includes(start)),start);
 const watcher=new ResizeObserver(()=>{renderAngle();setSplit(split)});
 watcher.observe(field);
 // A close event from the previous viewer can arrive after this one opens.
 const dispose=()=>{
   if(dialog.open&&pane.isConnected)return;
   dialog.removeEventListener('close',dispose);
   serial++;watcher.disconnect();
   if(pending)cancelAnimationFrame(pending);
 };
 dialog.addEventListener('close',dispose);
 field.focus({preventScroll:true});
};

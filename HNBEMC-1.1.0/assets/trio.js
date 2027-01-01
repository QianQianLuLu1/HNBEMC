'use strict';
// Every frame uses the same normalized source window. The two cameras can
// differ, but the underlying images always have the source photograph's size.
window.campusTrio = function (records, start, dialog, content, onPick) {
 const pane=document.querySelector('#trioTemplate').content.firstElementChild.cloneNode(true);
 const q=s=>pane.querySelector(s), views=q('.trioViews'), select=q('#trioSelect');
 const motion=window.campusMotion||{};
 q('[data-release]').textContent=window.CAMPUS.version;
 const area=views.querySelector('figure');
 const frames=Array.from(pane.querySelectorAll('.trioImage'));
 const clip=(v,a,b)=>Math.min(b,Math.max(a,v));
 let idx=records.findIndex(r=>r.id===start),width=1,height=1;
 let mag=1,cx=.5,cy=.5,iw=1,ih=1,dw=1,dh=1,drag=null,pickSerial=0;

 function paint(){
   const mw=area.clientWidth,mh=area.clientHeight-area.querySelector('figcaption').offsetHeight;
   if(mw<1||mh<1)return;
   const fit=Math.min(mw/width,mh/height);
   iw=width*fit*mag;ih=height*fit*mag;
   dw=Math.min(iw,mw);dh=Math.min(ih,mh);
   const u=dw/(2*iw),v=dh/(2*ih);
   cx=clip(cx,u,1-u);cy=clip(cy,v,1-v);
   const x=dw*.5-cx*iw,y=dh*.5-cy*ih;
   for(const f of frames){
     f.style.width=dw+'px';f.style.height=dh+'px';
     const im=f.firstElementChild;
     im.style.width=iw+'px';im.style.height=ih+'px';
     im.style.transform='translate('+x+'px,'+y+'px)';
   }
   q('#trioScale').textContent=Number(mag.toFixed(2))+'×';
   q('[data-by="-1"]').disabled=mag<=1;
   q('[data-by="1"]').disabled=mag>=8;
   views.dataset.zoom=String(mag);
   views.dataset.crop=[cx-u,cy-v,2*u,2*v].map(n=>n.toFixed(7)).join(',');
 }
 function reset(){
   mag=1;cx=cy=.5;drag=null;paint();
 }
 function zoom(factor,dx=0,dy=0,center=false){
   const next=clip(mag*factor,1,8);
   if(next===mag)return;
   const step=center?1:1-mag/next;
   cx+=dx*step/iw;cy+=dy*step/ih;
   mag=next;paint();
 }
 function pick(i,notify=true){
   idx=(i+records.length)%records.length;
   const row=records[idx];
   [width,height]=row.px;
   select.value=row.id;
   const sources=[row.photo,row.prior,row.preview];
   const pending=frames.map((f,k)=>{
     const im=f.firstElementChild;
     im.alt=row.title+' · '+f.nextElementSibling.textContent;
     if(motion.swapImage)return motion.swapImage(im,sources[k],{alt:im.alt,busyTarget:views,loadingLabel:'正在读取三图…'});
     im.src=sources[k];
     return true;
   });
   views.dataset.photo=row.id;
   views.setAttribute('aria-label',row.title+'三图同看，加减键缩放，方向键平移，0 复位');
   reset();
   if(notify)onPick(row.id);
   const serial=++pickSerial;
   Promise.all(pending).then(()=>{
     if(serial!==pickSerial)return;
     motion.busy?.(views,false);
   });
 }
 records.forEach((r,i)=>select.append(new Option(String(i+1).padStart(2,'0')+'　'+r.title,r.id)));
 select.onchange=()=>pick(select.selectedIndex);
 pane.querySelectorAll('[data-move]').forEach(b=>b.onclick=()=>pick(idx+Number(b.dataset.move)));
 pane.querySelectorAll('[data-by]').forEach(b=>b.onclick=()=>zoom(2**Number(b.dataset.by)));
 q('#trioReset').onclick=reset;
 for(const frame of frames){
   const offset=e=>{
     const b=frame.getBoundingClientRect();
     return [e.clientX-b.x-b.width*.5,e.clientY-b.y-b.height*.5];
   };
   frame.addEventListener('wheel',e=>{
     if(e.ctrlKey||e.metaKey)return;
     e.preventDefault();
     zoom(e.deltaY>0?.8:1.25,...offset(e));
   },{passive:false});
   frame.onpointerdown=e=>{
     if(!e.isPrimary||e.button!==0)return;
     e.preventDefault();views.focus({preventScroll:true});
     drag={x:e.clientX,y:e.clientY,uid:e.pointerId,cx,cy,shifted:false};
     frame.setPointerCapture(e.pointerId);
     views.dataset.motionDragging='true';
   };
   frame.onpointermove=e=>{
     if(!drag||e.pointerId!==drag.uid)return;
     const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
     if(!drag.shifted&&Math.hypot(dx,dy)<4)return;
     drag.shifted=true;
     cx=drag.cx-dx/iw;cy=drag.cy-dy/ih;paint();
   };
   frame.onpointerup=e=>{
     if(!drag||e.pointerId!==drag.uid)return;
     const click=!drag.shifted;
     drag=null;
     if(click){
       if(mag===8)reset();
       else zoom(2,...offset(e),true);
     }
   };
   frame.onlostpointercapture=frame.onpointercancel=e=>{if(e.pointerId===drag?.uid){drag=null;delete views.dataset.motionDragging;}};
 }
 pane.onkeydown=e=>{
   if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('select,input'))return;
   if(e.key==='+'||e.key==='=')zoom(2);
   else if(e.key==='-')zoom(.5);
   else if(e.key==='0'||e.key==='Home')reset();
   else if(e.key==='PageDown'||e.key==='PageUp')pick(idx+(e.key==='PageDown'?1:-1));
   else if(e.key.startsWith('Arrow')){
     const x=Number(e.key==='ArrowRight')-Number(e.key==='ArrowLeft');
     const y=Number(e.key==='ArrowDown')-Number(e.key==='ArrowUp');
     if(mag===1&&x)pick(idx+x);
     else{cx+=.12*x*dw/iw;cy+=.12*y*dh/ih;paint();}
   }else return;
   e.preventDefault();
 };
 content.replaceChildren(pane);
 const opener=document.activeElement;
 if(motion.openDialog)motion.openDialog(dialog,{opener,focus:views});
 else dialog.showModal();
 pick(idx,false);
 const resize=new ResizeObserver(paint);
 resize.observe(area);
 const dispose=()=>{
   if(dialog.open&&pane.isConnected)return;
   dialog.removeEventListener('close',dispose);
   resize.disconnect();
 };
 dialog.addEventListener('close',dispose);
 views.focus({preventScroll:true});
};

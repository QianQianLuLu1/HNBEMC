'use strict';
// All images in a row share width and height. Keep a single visible window
// in original pixels. Even old cameras with a different pose are never warped.
window.revisionInspector=function(data,jump){
 const box=document.getElementById('revision');
 const motion=window.campusMotion||{};
 const $=key=>document.getElementById('rev'+key),list=s=>Array.from(box.querySelectorAll(s));
 const text=(tag,s,cn='')=>{const e=document.createElement(tag);e.textContent=s;e.className=cn;return e;};
 const show=(e,b)=>e.hidden=!b, pressed=(e,b)=>e.setAttribute('aria-pressed',String(b));
 const clamp=(x,l,h)=>Math.max(l,Math.min(x,h)),pad=n=>String(n).padStart(2,'0');
 const f=(x,k=2)=>x===null?'—':Number(x).toFixed(k);
 const unchanged=(q,r)=>Math.abs(q.a-q.b)<=tolerance(q,r);
 const tolerance=(q,r)=>q.id[0]==='p'?Math.hypot(...r.px)*.000001:q.id[0]==='s'?.01:0;
 const root=$('Frame'),sheet=$('Sheet'),canvas=$('Canvas'),split=$('Split'),select=$('Select'),pick=$('Pick');
 const a=$('Left'),b=$('Right'),v=data.pair,all=data.rows;
 const preferred=['library_west','library_east','gate_east','stand_bays','gate_crest','shixin','avenue','gym','court','zhiguang','air_north','air_west'];
 const order=k=>preferred.indexOf(k)<0?preferred.length:preferred.indexOf(k);
 all.sort((a,b)=>order(a.id)-order(b.id));
 const rows=new Map(all.map(r=>[r.id,r])),labels={old:v[0],new:v[1],photo:'实拍原片'};
 const roles={fit:'相机拟合',verify:'同片留出',legacy:'沿用读数',outline:'轮廓复核',mobile:'可移动物',check:'辅助检查',detail:'构件定位'};
 const byGroup=new Map();
 for(const r of all){
   if(!byGroup.has(r.group)){const g=document.createElement('optgroup');g.label=r.group;select.append(g);byGroup.set(r.group,g);}
   byGroup.get(r.group).append(new Option((r.photo?(r.station?r.id+'  ':''):r.id+'  ')+r.name,r.id));
 }
 const idx=id=>all.findIndex(r=>r.id===id);
 const first=all[0];
 let row=first,mode='old',solo=false,category='point',measure=null;
 let mag=1,cx=.5,cy=.5,w=1,h=1,iw=1,ih=1,ox=0,oy=0,drag=null;
 function paint(){
   if(!row||box.hidden||!root.clientWidth)return;
   const [rw,rh]=row.px;
   const fit=Math.min(root.clientWidth/rw,root.clientHeight/rh);
   iw=mag*fit*rw;ih=mag*fit*rh;
   w=Math.min(iw,root.clientWidth);h=Math.min(ih,root.clientHeight);
   cx=clamp(cx,w/(2*iw),1-w/(2*iw));cy=clamp(cy,h/(2*ih),1-h/(2*ih));
   ox=w/2-cx*iw;oy=h/2-cy*ih;
   sheet.style.width=w+'px';sheet.style.height=h+'px';
   Object.assign(canvas.style,{width:iw+'px',height:ih+'px',left:ox+'px',top:oy+'px'});
   sheet.style.setProperty('--cut',split.value+'%');
   canvas.style.setProperty('--right',100*(1-(w*Number(split.value)/100-ox)/iw)+'%');
   sheet.dataset.zoom=mag>1?'yes':'no';
   sheet.dataset.solo=solo?'yes':'no';
   $('Factor').textContent=Number(f(mag))+'×';
   $('Plus').disabled=mag>=12;$('Minus').disabled=mag<=1;
   // Fixed display pixel marker sizes keep the centre visible when panning.
   const mark=(id,p)=>{
     const item=$(id);
     show(item,Boolean(p));
     if(p){item.style.left=p[0]/rw*100+'%';item.style.top=p[1]/rh*100+'%';}
   };
   const q=measure;
   mark('Actual',q?.source);mark('Before',q?.old);mark('After',q?.new);
   mark('Corner',q?.trace?.alternate?.point);
   const crop=$('Patch');show(crop,Boolean(q?.box));
   if(q?.box){
     const [x,y,s,t]=q.box;
     Object.assign(crop.style,{left:x/rw*100+'%',top:y/rh*100+'%',width:(s-x)/rw*100+'%',height:(t-y)/rh*100+'%'});
   }
 }
 function reset(){cx=cy=.5;mag=1;drag=null;paint();}
 function zoom(value,x=0,y=0){
   const next=clamp(value,1,12);
   const scale=1-mag/next;
   cx+=x*scale/iw;cy+=y*scale/ih;mag=next;paint();
 }
 function focus(q){
   const [rw,rh]=row.px;
   const area=q?.box;
   if(!q){reset();return;}
   if(area){
     cx=(area[0]+area[2])*.5/rw;cy=(area[1]+area[3])*.5/rh;
     mag=category==='grid'?6:clamp(.48/Math.max((area[2]-area[0])/rw,(area[3]-area[1])/rh),1.5,9);
   }else{
     cx=q.source[0]/rw;cy=q.source[1]/rh;
     const gap=Math.max(q.b,q.a||0,q.trace?.alternate?.error||0);
     mag=clamp(.26*Math.min(rw,rh)/Math.max(1,gap),2,6);
   }
   split.value='32';paint();
 }
 function change(pair){
   if(!row.photo)pair='old';
   mode=pair;
   list('[data-pair]').forEach(c=>{
     pressed(c,c.dataset.pair===mode);
     c.disabled=!row.photo&&c.dataset.pair!=='old';
   });
   const l=mode==='old'?'old':'photo',r=mode==='prior'?'old':'new';
   for(const [el,k,side]of [[a,l,'left'],[b,r,'right']]){
     const alt=row.name+' · '+labels[k];
     el.alt=alt;
     if(motion.swapImage)motion.swapImage(el,row[k],{alt,busyTarget:root,loadingLabel:'正在读取对照图像…'});
     else if(el.getAttribute('src')!==row[k])el.src=row[k];
     document.getElementById(side+'Tag').textContent=labels[k];
   }
   split.setAttribute('aria-label','拖动'+labels[l]+'和'+labels[r]+'的分界线');
   $('Solo').textContent=solo?'恢复对照':'仅看右图';
   pressed($('Solo'),solo);paint();
 }
 function values(title,x,y,d=2){
   const top=text('div','','revMeasure');
   [x,y].forEach((n,j)=>{
     const eps=measure?tolerance(measure,row):title==='像素'?Math.hypot(...row.px)*.000001:0;
     const col=text('div','',j&&x!=null&&y>x+eps?'revWorse':'');
     col.append(text('small',v[j]+' · '+title),text('strong',f(n,d)));
     top.append(col);
   });
   return top;
 }
 // The 20 × 20 audit uses the source pixel boundaries, including
 // odd-sized frames. Never resize or recolour either comparison image.
 const heat=$('Heat');
 function cell(i){
   const g=row.grid,col=i%20,r=Math.floor(i/20);
   return {id:'g'+(i+1),i,box:[g.x[col],g.y[r],g.x[col+1],g.y[r+1]],
     a:g.a[i]/10000,b:g.b[i]/10000};
 }
 function gridEntry(){
   return measure?.id||({grid:'cells',point:'all',tone:'colors'})[category];
 }
 function cellName(q){
   return '第 '+(Math.floor(q.i/20)+1)+' 行 · 第 '+(q.i%20+1)+' 列';
 }
 function paintHeat(){
   const grid=row.grid,[rw,rh]=row.px;
   const ratio=rw/rh;
   heat.style.setProperty('--heat-limit',(222*ratio)+'px');
   heat.width=Math.round(640*Math.min(1,ratio));
   heat.height=Math.round(640*Math.min(1,1/ratio));
   const ctx=heat.getContext('2d');
   const xs=grid.x.map(x=>Math.round(x/rw*heat.width)),ys=grid.y.map(y=>Math.round(y/rh*heat.height));
   const diff=grid.a.map((v,i)=>(grid.b[i]-v)/10000);
   for(let i=0;i<diff.length;i++){
     const col=i%20,r=Math.floor(i/20);
     const d=diff[i],weight=Math.min(Math.abs(d)/12,1);
     const limit=d>0?[186,68,36]:[16,107,96];
     const rgb=[244,241,232].map((a,j)=>Math.round(a+weight*(limit[j]-a)));
     ctx.fillStyle='rgb('+rgb.join(',')+')';
     ctx.fillRect(xs[col],ys[r],xs[col+1]-xs[col],ys[r+1]-ys[r]);
   }
   const q=measure;
   if(q){
     const c=q.i%20,r=Math.floor(q.i/20);
     const x=xs[c],y=ys[r],w=xs[c+1]-x,h=ys[r+1]-y;
     ctx.strokeStyle='#102a25';ctx.lineWidth=7;ctx.strokeRect(x+3.5,y+3.5,w-7,h-7);
     ctx.strokeStyle='white';ctx.lineWidth=3;ctx.strokeRect(x+3.5,y+3.5,w-7,h-7);
   }
   heat.setAttribute('aria-label','整幅色差变化 · '+(q?cellName(q):'每幅 20 行 20 列')+'。点选或用方向键移动，按 0 返回全图。');
   for(const [key,best,enabled] of [['Lower',Math.min(...diff),n=>n<0],['Higher',Math.max(...diff),n=>n>0]]){
     const button=$(key);
     button.disabled=!enabled(best);
     button.onclick=()=>pickCell(diff.indexOf(best));
   }
   $('Average').disabled=!q;
 }
 function pickCell(index){
   if(category!=='grid'||!row.grid)return;
   measure=index<0?null:cell(index);
   history.replaceState(null,'','#revision/'+row.id+'/'+gridEntry()+'/'+mode);
   paintHeat();results();focus(measure);
 }
 $('Average').onclick=()=>pickCell(-1);
 function underPointer(e){
   const rect=heat.getBoundingClientRect();
   const coord=(fraction,edges)=>clamp(edges.findIndex(v=>v>fraction*edges[20])-1,0,19);
   const xy=(v,left,width)=>clamp((v-left)/width,0,.999999);
   return coord(xy(e.clientX,rect.left,rect.width),row.grid.x)+20*coord(xy(e.clientY,rect.top,rect.height),row.grid.y);
 }
 heat.addEventListener('click',e=>pickCell(underPointer(e)));
 heat.addEventListener('pointermove',e=>{
   const q=cell(underPointer(e));
   heat.title=cellName(q)+' · ΔE₀₀  '+f(q.a)+' → '+f(q.b);
 });
 heat.addEventListener('keydown',e=>{
   if(e.altKey||e.metaKey||e.ctrlKey)return;
   const i=measure?.i??0;
   const to={ArrowLeft:i%20?i-1:i,ArrowRight:i%20<19?i+1:i,ArrowUp:i<20?i:i-20,
     ArrowDown:i>=380?i:i+20,Home:0,End:399,'0':-1,Enter:i};
   if(!Object.hasOwn(to,e.key))return;
   e.preventDefault();e.stopPropagation();pickCell(to[e.key]);
 });
 // Use the same source rectangle for all three images. Independent img
 // elements allow local files to be displayed without canvas readback.
 function cellStrip(q){
   const [x,y,x2,y2]=q.box,[w,h]=row.px;
   const strip=text('div','','revSamples');
   for(const key of ['photo','old','new']){
     const panel=text('div','','revSample');
     const mask=text('div','','revMask');
     mask.style.aspectRatio=(x2-x)+' / '+(y2-y);
     const image=new Image();
     image.alt=labels[key]+' · '+cellName(q);
     Object.assign(image.style,{width:w*100/(x2-x)+'%',height:h*100/(y2-y)+'%',
       left:-x*100/(x2-x)+'%',top:-y*100/(y2-y)+'%'});
     image.src=row[key];mask.append(image);
     panel.append(mask,text('span',labels[key]));strip.append(panel);
   }
   return strip;
 }
 function sampleFaces(out,q){
   const d=text('details','','revTrace faceProbe'),cells=text('div','','probeCells');
   const {groups,hits}=q.surface,tag=$('Probe');
   const [x0,y0,x1,y1]=q.box;
   const [rw,rh]=row.px;
   const line=text('p','','probeReport');
   // The main comparison may have scrolled off a phone screen. Keep a
   // matched crop of the original and the new frame beside the controls.
   const views=text('div','','probePair');
   const markers=[];
   const cw=Math.min(rw,rh*4/3,Math.max(x1-x0,(y1-y0)*4/3,38)*1.3),ch=cw*3/4;
   const xMin=clamp((x0+x1-cw)/2,0,rw-cw),yMin=clamp((y0+y1-ch)/2,0,rh-ch);
   for (const key of ['photo','new']){
     const panel=text('div','','revSample'),cut=text('div','','revMask'),im=new Image();
     im.alt=labels[key]+' · '+q.name+'附近';
     Object.assign(im.style,{width:100*rw/cw+'%',height:100*rh/ch+'%',
        left:-100*xMin/cw+'%',top:-100*yMin/ch+'%'});
     im.src=row[key];
     const marker=text('i','','probePin');
     markers.push(marker);
     cut.append(im,marker);panel.append(cut,text('span',labels[key]));views.append(panel);
   }
   let active=24;
   const coord=i=>[x0+(i%7+.5)*(x1-x0)/7,y0+(Math.floor(i/7)+.5)*(y1-y0)/7];
   const position=i=>'第 '+(Math.floor(i/7)+1)+' 行 · 第 '+(i%7+1)+' 列';
   function update(i){
     active=i;
     const [group,face,depth]=hits[i],[name,material,count]=groups[group];
     const [x,y]=coord(i);
     for(const [j,el] of Array.from(cells.children).entries()){
       el.tabIndex=j===i?0:-1;pressed(el,j===i);
     }
     Object.assign(tag.style,{left:x/rw*100+'%',top:y/rh*100+'%'});
     for(const pin of markers)Object.assign(pin.style,{left:(x-xMin)/cw*100+'%',top:(y-yMin)/ch*100+'%'});
     show(tag,d.open);
     line.replaceChildren(text('b',position(i)+'　'+f(x,1)+' / '+f(y,1)+' px'),
       text('span',name||'视线范围内没有网格面'));
     if(name)line.append(text('span',material+' · 面 '+face+' · '+f(depth,3)+' m'));
     line.append(text('span','第 '+(group+1)+' 组　'+count+' / 49 个格心'));
   }
   d.append(text('summary','本版表面 · '+groups.length+' 组 · 49 个格心'),
     text('p','点选格心或按方向键查看射线最先遇到的对象和材质。编号相同表示同一组，青色圆圈标出格心。'));
   cells.setAttribute('role','group');cells.setAttribute('aria-label','取色框内的网格表面');
   hits.forEach(([g],i)=>{
     const btn=text('button',String(g+1));btn.type='button';
     btn.title=position(i)+' · '+(groups[g][0]||'无交点')+' '+groups[g][1];
     btn.setAttribute('aria-label',btn.title);btn.dataset.group=g;
     btn.onclick=()=>update(i);
     btn.onkeydown=e=>{
       const move={ArrowUp:-7,ArrowDown:7,ArrowLeft:-1,ArrowRight:1}[e.key];
       if(!move)return;
       e.preventDefault();e.stopPropagation();
       const j=active+move;
       if(j<0||j>48||(Math.abs(move)===1&&Math.floor(j/7)!==Math.floor(active/7)))return;
       update(j);cells.children[j].focus({preventScroll:true});
     };
     cells.append(btn);
   });
   d.append(cells,views,line,text('p','视线按存档网格计算，未计透光、反射、曲线文字和修改器。区域名称沿用原片标注。色差计算仍使用框内全部像素。'));
   const link=text('a','下载全部格心记录 ↗');
   link.href='reports/取色区域与存档表面.json';link.download='取色区域与存档表面.json';d.append(link);
   d.ontoggle=()=>{if(d.isConnected)update(active);};
   out.append(d);update(active);
 }
 function results(){
   const out=$('Result'),q=measure;
   show($('Probe'),false);
   out.replaceChildren();
   const line=s=>out.append(text('p',s,'revRead'));
   if(category==='grid'){
     const g=row.grid;
     const mean=arr=>arr.reduce((s,t)=>s+t,0)/4000000;
     out.append(values('ΔE₀₀',q?q.a:mean(g.a),q?q.b:mean(g.b)));
     if(q){
       out.append(cellStrip(q));
       line(cellName(q)+' · '+(q.b===q.a?'两版持平':(q.b>q.a?'增大 ':'减小 ')+f(Math.abs(q.b-q.a),3)));
       line('像素范围　['+q.box.slice(0,2).join(', ')+'] 至 ['+q.box.slice(2).join(', ')+']，不含右、下边。');
     }else{
       const lower=g.a.filter((a,i)=>g.b[i]<a).length,higher=g.a.filter((a,i)=>g.b[i]>a).length;
       line('全图 400 格均值。色差下降 '+lower+' 格，升高 '+higher+' 格，持平 '+(400-lower-higher)+' 格。');
     }
     return;
   }
   if(!q){
     if(category==='tone'){
       const avg=k=>row.areas.reduce((s,t)=>s+t[k],0)/row.areas.length;
       out.append(values('ΔE₀₀',avg('a'),avg('b')));
       line(row.areas.length+' 个固定矩形的平均色差。选择区域可查看三组中位色。');
     }else if(row.a!=null){
       out.append(values('像素',row.a,row.b));
       const n=row.points.filter(t=>t.id[0]==='p').length;
       line('本方向 '+n+' 处原读数的平均偏差。'+(row.moved?'两版相机参数有调整。':'两版使用相同机位。'));
       if(n!==row.points.length)line('另列 '+(row.points.length-n)+' 处补读，未计入均值。');
     }else{
       const matched=row.points.filter(p=>p.old);
       if(matched.length){
         const avg=k=>matched.reduce((s,q)=>s+q[k],0)/matched.length;
         out.append(values('像素',avg('a'),avg('b')));
       }
       line('共 '+row.points.length+' 处补读，'+matched.length+' 处可配对。'+(matched.length?'均值只计配对点。':'前版无可确认的对应点。'));
     }
     return;
   }
   if(q.box){
     out.append(values('ΔE₀₀',q.a,q.b));
     const swatches=text('div','','revTints');
     q.rgb.forEach((arr,j)=>{
       const item=text('span',''),chip=text('i','');
       chip.style.background='rgb('+arr.join(',')+')';
       const hex=arr.map(a=>Math.round(a).toString(16).padStart(2,'0')).join('');
       item.append(chip,document.createTextNode(['原片',...v][j]),text('br',''),document.createTextNode('#'+hex));
       swatches.append(item);
     });
     out.append(swatches);
     line('平均亮度梯度依次为 '+q.gradient.map(n=>f(n)).join(' / ')+'。');
     line('ΔE₀₀ 越低，取样颜色越接近原片。光照和遮挡也会影响结果。');
     if(q.surface)sampleFaces(out,q);
   }else{
     out.append(values('像素',q.a,q.b));
     line((roles[q.use]||q.use)+' · '+(q.a===null?'前版无同名点':unchanged(q,row)?'两版基本持平':(q.a>q.b?'减少 ':'增加 ')+f(Math.abs(q.a-q.b),3)+' px'));
     line(q.id+' · 本版 XYZ  '+q.xyz.map(x=>f(x,3)).join(' / ')+' m');
     line('原图坐标  '+q.source.map(x=>Number(f(x))).join(' / ')+' px');
     const dots=text('div','','revDots');
     for(const tag of ['○ 原片',...(q.old?['◇ 前版']:[]),'+ 本版']){
       const cell=text('span','');cell.append(text('i',tag[0]),document.createTextNode(tag.slice(2)));dots.append(cell);
     }
     out.append(dots);
     if(q.trace)trace(out,q.trace);
   }
 }

 function trace(out,t){
   const u=t.alternate;
   if(u){
     out.append(text('p','□ 备选部位 · '+u.name+'，投影差 '+f(u.error)+' px。粉色方框标出它的位置，未替换原读数。','revAlternative'));
   }
   const d=text('details','','revTrace');
   const flagged=!t.near||t.near[0]>.2||t.scene?.[0]>.5||t.plant?.[0]>.5;
   const label=t.near?'近邻面距 '+f(t.near[0],3)+' m':'2 m 内无近邻面';
   d.append(text('summary','存档视线 · '+label,flagged?'revFlag':''));
   const object=p=>p[1]+'，面 '+p[2]+(p[3]?'，'+p[3]:'');
   if(t.near)d.append(text('p','最近网格　'+object(t.near)));
   d.append(text('p','相机至模型参考点 '+f(t.range)+' m。'));
   for(const [name,q] of [['场景',t.scene],['植物原型',t.plant]]){
     d.append(text('p',name+(q?'首次相交比参考点提前 '+f(q[0],3)+' m。'+object(q):'在这条线段上无交点。')));
   }
   if(u)d.append(text('p',u.object+'，顶点 '+u.id+'。备选 XYZ '+u.xyz.map(x=>f(x,3)).join(' / ')+' m，距原模型参考点 '+f(u.offset,3)+' m。'));
   d.append(text('p','场景组不含 BOT_ 植物原型和文字曲线。近邻不一定是同名构件，三角面相交也不能判定实际遮挡。'));
   out.append(d);
 }
 function nav(k,u='',pair=mode){
   const part=u||(category==='grid'&&rows.get(k)?.grid?'cells':'all');
   jump('revision',k+'/'+part+'/'+pair,false);
 }
 function pickView(k,t,pair){
   const next=rows.get(k)||(!k?row:first);
   const switched=next!==row;
   const request=t||(!k?measure?.id:null);
   if(switched)solo=false;
   row=next;
   if(switched||!k||!t)split.value='43';
   const gridIndex=/^g[1-9]\d{0,2}$/.test(request)?Number(request.slice(1))-1:-1;
   const hasCell=gridIndex>=0&&gridIndex<400;
   category=row.grid&&(hasCell||request==='cells'||!row.points.length)?'grid':
     row.areas.length&&request?.startsWith('c')?'tone':'point';
   const entries=category==='grid'?[]:category==='tone'?row.areas:row.points;
   measure=category==='grid'&&hasCell?cell(gridIndex):entries.find(p=>p.id===request)||null;
   select.value=row.id;
   $('Count').textContent=pad(idx(row.id)+1)+' / '+all.length;
   $('Title').textContent=row.name;
   $('Place').textContent=row.group+'　/　'+(row.station?'EX_'+row.id:row.photo?'REF_'+row.id:'CAM_'+row.id)+'　/　'+row.px.join(' × ');
   $('Note').textContent=row.note;
   $('Old').href=row.old;$('New').href=row.new;
   $('Photo').hidden=!row.photo;if(row.photo)$('Photo').href=row.photo;
   const peer=$('Peer');
   show($('Ray'),Boolean(measure?.trace));
   if(measure?.trace)$('Ray').href='#layers/ray/'+row.id+'/'+measure.id;
   peer.href=row.peer||row.station?'#revision/'+(row.peer||row.station):'#photos/'+row.id+(measure?.id.startsWith('p')?'/'+measure.id:'');
   peer.firstChild.textContent=row.peer?'查看关联实拍':row.station?'回到同站机位':measure?.id.startsWith('p')?'在总图定位此点':'查阅实拍与来源';
   show($('Marks'),Boolean(entries.length||row.grid));
   show($('Switch'),Boolean(row.points.length&&(row.areas.length||row.grid)));
   show($('Pick'),category!=='grid');
   show($('Cells'),category==='grid');
   show(list('[data-check="tone"]')[0],Boolean(row.areas.length));
   show(list('[data-check="grid"]')[0],Boolean(row.grid));
   if(category==='grid')paintHeat();
   list('[data-check]').forEach(el=>pressed(el,category===el.dataset.check));
   pick.replaceChildren(new Option(category==='point'?'查看全部 · 选择定位点':'查看均值 · 选择取色区',category==='point'?'all':'colors'));
   let detail=null;
   for(const q of entries){
     const extra=q.id[0]==='s';
     if(extra&&!detail){
       detail=document.createElement('optgroup');detail.label='补充读数';pick.append(detail);
     }
     const lab=q.box?'':q.id+'  ';
     const alert=q.a!=null&&q.b-q.a>tolerance(q,row)?' ↑':'';
     (extra?detail:pick).append(new Option(lab+q.name+alert,q.id));
   }
   if(measure&&category!=='grid')pick.value=measure.id;
   const msg=$('Observations');
   let hint='拖动竖线切换两图。滚轮或加减按钮缩放，放大后可拖动平移。';
   if(measure&&measure.id[0]==='s')hint='补充读数不计入原 820 点。标记随原图坐标同步显示。';
   if(measure?.source)hint+=' 圆圈、菱形和十字同时标出测读和投影位置。';
   if(['54_f','49_b','air_west','air_north'].includes(row.id)){
     hint={ '54_f':'西门背面与原片仍有较大偏移，未按这一方向平移门楼。',
       '49_b':'近树根部回投与车道冲突，模型保留车道和池边净距。',
       'air_west':'二教两处檐口对应关系存疑。实验楼三个补读点未参与拟合，仍列出残差。',
       'air_north':'原表“图书馆西南角”坐标在西北侧，保留原始名称。立达楼檐口体量待核。'}[row.id];
   }
   if(category==='grid')hint='点选色格或用方向键定位，按 0 看全图。每格表示本版与前版相对原片的色差变化，色标在 ±12 饱和。光照、遮挡和位置变化都会影响结果。'+(row.moved?'该方向调整过相机。':'');
   msg.textContent=hint;
   change(['photo','prior','old'].includes(pair)?pair:mode);
   if(motion.prefetch){
     const near=[all[(idx(row.id)+1)%all.length],all[(idx(row.id)+all.length-1)%all.length]];
     motion.prefetch(near.flatMap(q=>[q.old,q.new,q.photo]));
   }
   results();focus(measure);
 }
 select.onchange=()=>nav(select.value);
 pick.onchange=()=>nav(row.id,pick.value);
 const move=n=>nav(all[(idx(row.id)+n+all.length)%all.length].id);
 $('Back').onclick=()=>move(-1);$('Next').onclick=()=>move(1);
 list('[data-pair]').forEach(el=>el.onclick=()=>{
   solo=false;change(el.dataset.pair);
   history.replaceState(null,'','#revision/'+row.id+'/'+gridEntry()+'/'+mode);
 });
 list('[data-check]').forEach(el=>el.onclick=()=>nav(row.id,({tone:'colors',point:'all',grid:'cells'})[el.dataset.check]));
 $('Solo').onclick=()=>{solo=!solo;change(mode);};
 $('Plus').onclick=()=>zoom(mag*1.6);$('Minus').onclick=()=>zoom(mag/1.6);$('Reset').onclick=()=>{
   solo=false;split.value='43';change(mode);reset();
 };
 split.oninput=paint;
 function ratio(e){const b=sheet.getBoundingClientRect();return (e.clientX-b.left)/b.width;}
 sheet.onpointerdown=e=>{
   if(e.button!==0||!e.isPrimary)return;
   e.preventDefault();
   const p=ratio(e),handle=!solo&&(e.target===split||mag<=1);
   (handle?split:sheet).focus({preventScroll:true});
   drag={id:e.pointerId,cx,cy,x:e.clientX,y:e.clientY,handle};
   sheet.setPointerCapture(e.pointerId);
   sheet.dataset.motionDragging='true';
   if(handle){split.value=clamp(p*100,0,100);paint();}
 };
 sheet.onpointermove=e=>{
   if(!drag||e.pointerId!==drag.id)return;
   if(drag.handle)split.value=clamp(ratio(e)*100,0,100);
   else{cx=drag.cx-(e.clientX-drag.x)/iw;cy=drag.cy-(e.clientY-drag.y)/ih;}
   paint();
 };
 sheet.onpointerup=sheet.onpointercancel=sheet.onlostpointercapture=()=>{drag=null;delete sheet.dataset.motionDragging;};
 sheet.ondblclick=e=>{if(e.target!==split){if(mag>1)reset();else zoom(2,e.offsetX-w/2,e.offsetY-h/2);}};
 sheet.addEventListener('wheel',e=>{
   if(e.ctrlKey||e.metaKey)return;
   e.preventDefault();
   const g=sheet.getBoundingClientRect();
   zoom(mag*(e.deltaY>0?.8:1.25),e.clientX-g.left-w*.5,e.clientY-g.top-h*.5);
 },{passive:false});
 sheet.addEventListener('keydown',e=>{
   if(e.target===split||e.altKey||e.metaKey||e.ctrlKey)return;
   const dir={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowDown:[0,1],ArrowUp:[0,-1]}[e.key];
   if(e.key==='0')$('Reset').click();
   else if(['+','='].includes(e.key))$('Plus').click();
   else if(e.key==='-')$('Minus').click();
   else if(dir&&mag>1){cx+=dir[0]*w*.12/iw;cy+=dir[1]*h*.12/ih;paint();}
   else if(dir?.[0])move(dir[0]);
   else return;
   e.preventDefault();
 });
 new ResizeObserver(paint).observe(root);
 function totals(){
   const metric=(name,amount,hint)=>{
     const c=text('div','','revMetric');
     c.append(text('small',name),text('strong',amount),text('span',hint));
     $('Totals').append(c);
   };
   const val=(o)=>f(o['前版‰'],3)+' → '+f(o['本版‰'],3)+'‰';
   const overall=data.summary['全部'],held=data.summary['留出'];
   metric('60 个方向 · 820 点',val(overall),'方向等权偏差下降 '+f(overall['下降%'])+'%');
   metric('10 个方向 · 40 个同片留出点',val(held),data.held[0]+' 改善，'+data.held[1]+' 持平，'+data.held[2]+' 增加');
   metric('固定前版相机 · 820 点',f(overall['旧形旧位‰'],3)+' → '+f(overall['新形旧位‰'],3)+'‰','只替换三维特征坐标');
   if(data.tones){
     const c=data.tones;
     metric(all.filter(r=>r.areas.length).length+' 张原片 · '+c['区域数']+' 个取样区',f(c['前版CIEDE2000均值'])+' → '+f(c['本版CIEDE2000均值']),'校色区平均色差 ΔE₀₀');
   }
   const [up,tie,down]=data.counts;
   const fixed=data.summary['机位未改'];
   const a=data.whole;
   $('Terms').textContent=(a?data.same[0]+' 个机位保持不变，'+data.same[1]+' 处读数的方向等权偏差由 '+f(fixed['前版‰'],3)+'‰ 降至 '+f(fixed['本版‰'],3)+'‰。77 个方向整幅色差均值 '+f(a['1.0.0'])+' → '+f(a['1.1.0'])+'，其中 '+a['下降持平升高'][2]+' 个方向升高。':'')+'图像偏差按原片对角线归一化，再按方向等权平均。820 处原读数中，'+up+' 处偏差下降、'+tie+' 处持平、'+down+' 处增加。变化在 ±0.001‰ 以内计为持平。同片检验不能推算现场平面或高程误差。';
   let issues=[];
   for(const r of all){
     for(const p of r.points)if(p.id[0]==='p'&&p.a!==null&&p.b-p.a>tolerance(p,r)){
       const link=text('a','','revIssue');link.href='#revision/'+r.id+'/'+p.id+'/old';
       link.append(text('span',r.name+' · '+p.name),text('code',f(p.a)+' → '+f(p.b)+' px'));
       issues.push({link,d:(p.b-p.a)/Math.hypot(...r.px)});
     }
   }
   $('Rows').replaceChildren(...issues.sort((a,b)=>b.d-a.d).map(q=>q.link));
   const frames=all.filter(r=>r.grid).map(r=>{
     const delta=r.grid.b.map((v,i)=>v-r.grid.a[i]);
     const n=delta.indexOf(Math.max(...delta));
     const d=delta.reduce((v,u)=>v+u,0)/4000000;
     const link=text('a','','revIssue');
     link.href='#revision/'+r.id+'/g'+(n+1)+'/photo';
     link.append(text('span',r.name),text('code','+'+f(d,3)+'  ΔE₀₀'));
     return {d,link};
   }).filter(q=>q.d>0).sort((l,r)=>r.d-l.d);
   show($('FrameIssues'),Boolean(frames.length));
   $('FrameIssues').querySelector('summary').textContent='查看整幅色差增加的 '+frames.length+' 个方向';
   $('FrameRows').replaceChildren(...frames.map(q=>q.link));
 }
 totals();
 return pickView;
};

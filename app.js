(function(){
var D=window.D6, IMG=window.IMG||{};
document.querySelectorAll('img[data-img]').forEach(function(im){var k=im.getAttribute('data-img');var fb={hero:'assets/hero-ledger.jpg',site:'assets/site-inspection-sm.jpg',war:'assets/launch-war-room-sm.jpg'}[k];im.src=IMG[k]||fb;});
var KIND={'合同':'#1f4a3a','现场':'#6f8a5f','验收':'#2f6450','资金':'#b3341f','风险':'#8c4a2f','材料':'#9a8f6c'};
var sceneKey=Object.keys(D.scenes)[0], plat='feishu_bitable', done={};
var fmt=function(n){return '¥'+n.toLocaleString('zh-CN');};
function key(i){return sceneKey+':'+i;}
function rows(){return D.scenes[sceneKey].items.map(function(it,i){return {i:i,stage:it[0],item:it[1],kind:it[2],cost:it[3],why:it[4],done:!!done[key(i)]};});}
function tabs(){var t=document.getElementById('sceneTabs');t.innerHTML='';Object.keys(D.scenes).forEach(function(k){var b=document.createElement('button');b.textContent=D.scenes[k].label;b.className=k===sceneKey?'on':'';b.onclick=function(){sceneKey=k;tabs();draw();};t.appendChild(b);});}
function draw(){
 var R=rows(), ul=document.getElementById('checks'); ul.innerHTML='';
 var miss=R.filter(function(r){return !r.done;}).sort(function(a,b){return b.cost-a.cost;});
 var bigSet={}; miss.slice(0,3).forEach(function(r){bigSet[r.i]=1;});
 R.forEach(function(r){var li=document.createElement('li');li.className=(r.done?'done':'miss')+(bigSet[r.i]?' top':'');
  li.innerHTML='<input type="checkbox" aria-label="'+r.item+'" '+(r.done?'checked':'')+'><span class="stg">'+r.stage+' · '+r.kind+'</span><span class="itm">'+r.item+'<span class="why">漏了：'+r.why+'</span></span><span class="cost">'+fmt(r.cost)+'</span>';
  li.querySelector('input').onchange=function(e){done[key(r.i)]=e.target.checked;draw();};ul.appendChild(li);});
 var sum=miss.reduce(function(s,r){return s+r.cost;},0), tot=R.reduce(function(s,r){return s+r.cost;},0);
 var el=document.getElementById('riskSum'); el.textContent=fmt(sum); el.className='big'+(sum===0?' zero':'');
 document.getElementById('doneTxt').textContent='已完成 '+(R.length-miss.length)+' / '+R.length+' 项 · 已化解 '+Math.round((tot-sum)/tot*100)+'% 风险成本';
 var by={}; miss.forEach(function(r){by[r.kind]=(by[r.kind]||0)+r.cost;});
 var st=document.getElementById('stack'); st.innerHTML=''; var lg=document.getElementById('legend'); lg.innerHTML='';
 Object.keys(by).forEach(function(k){var i=document.createElement('i');i.style.width=(by[k]/tot*100)+'%';i.style.background=KIND[k];i.title=k+' '+fmt(by[k]);st.appendChild(i);lg.insertAdjacentHTML('beforeend','<span><b style="background:'+KIND[k]+'"></b>'+k+' '+fmt(by[k])+'</span>');});
 var t3=document.getElementById('top3'); t3.innerHTML=miss.length?miss.slice(0,3).map(function(r){return '<li>'+r.item+' <span class="small">'+fmt(r.cost)+'</span></li>';}).join(''):'<li>全部完成。记得给每一项补上证据（照片/签字）。</li>';
 fields();
}
function fields(){
 var M=D.mapping[plat], base=[['id','主键 / 文本'],['stage','阶段'],['item','检查项'],['kind',M.kind||'单选'],['status',M.status],['risk_cost_cny',M.risk_cost_cny],['evidence',M.evidence||'文本/附件'],['due',M.due],['遗漏风险',M['遗漏风险']]];
 if(M['条件格式'])base.push(['条件格式',M['条件格式']]);
 var h='<thead><tr><th class="n">#</th><th>字段</th><th>类型 / 公式（'+({feishu_bitable:'飞书多维表格',notion:'Notion',excel:'Excel'})[plat]+'）</th></tr></thead><tbody>';
 base.forEach(function(f,i){h+='<tr><td class="n">'+('0'+(i+1)).slice(-2)+'</td><td class="mono">'+f[0]+'</td><td>'+f[1]+'</td></tr>';});
 document.getElementById('fieldTable').innerHTML=h+'</tbody>';
}
document.querySelectorAll('#platTabs button').forEach(function(b){b.onclick=function(){plat=b.getAttribute('data-p');document.querySelectorAll('#platTabs button').forEach(function(x){x.className=x===b?'on':'';});fields();};});
document.getElementById('dl').onclick=function(){
 var pre={renovation:'RN',wedding:'WD',launch:'LC',visa:'VS'}[sceneKey]||'XX';
 var lines=['id,stage,item,kind,status,risk_cost_cny,evidence,due,why'];
 rows().forEach(function(r){lines.push([pre+'-'+('0'+(r.i+1)).slice(-2),r.stage,r.item,r.kind,r.done?'已完成':'未开始',r.cost,'','',r.why].map(function(c){c=String(c);return /[",]/.test(c)?'"'+c.replace(/"/g,'""')+'"':c;}).join(','));});
 var blob=new Blob(['\ufeff'+lines.join('\n')],{type:'text/csv;charset=utf-8'});var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='d06-'+sceneKey+'.csv';a.click();setTimeout(function(){URL.revokeObjectURL(a.href);},1000);
};
tabs(); draw();
// 三分支
var PATHS={n:['in','parse','gen','val','gate','out'],t:['in','parse','gen','local','val','gate','out'],r:['in','parse','gen','val','gate','regen','val','gate','out']};
var NOTE={n:'正常执行：条款解析 → 远程模型生成字段 → Table Schema 校验 → 人工闸门批准 → 导出三平台模板包。',
 t:'模型超时：远程模型无响应时切到本地模型继续生成，日志记录 remote_timeout->fallback_local，流程不中断（实测日志第 3 行）。',
 r:'人工退回：审核人退回 C2（瓷砖进场/闭水试验），只重跑 C2，C1、C3 保持原值；checkpoint 共 7 个（实测）。'};
var svg=document.querySelector('.branch-svg'), cur='n', timer=null;
function lit(b,upto){
 var p=PATHS[b], n=upto==null?p.length:upto;
 svg.querySelectorAll('.e').forEach(function(e){e.setAttribute('class',e.getAttribute('class').replace(/ lit-\w/g,''));});
 svg.querySelectorAll('.nd').forEach(function(g){g.setAttribute('class','nd');});
 for(var i=0;i<n;i++){var g=svg.querySelector('.nd[data-n="'+p[i]+'"]');if(g)g.setAttribute('class','nd lit'+((p[i]==='local'||p[i]==='regen')?' warn':'')+(i===n-1&&upto!=null?' cur':''));
  if(i>0){var e=svg.querySelector('.e[data-a="'+p[i-1]+'"][data-b="'+p[i]+'"]');if(e)e.setAttribute('class',e.getAttribute('class')+' lit-'+b);}}
 document.getElementById('branchNote').textContent=NOTE[b];
}
document.querySelectorAll('#branch .tabs button[data-b]').forEach(function(btn){btn.onclick=function(){clearInterval(timer);cur=btn.getAttribute('data-b');document.querySelectorAll('#branch .tabs button[data-b]').forEach(function(x){x.className=x===btn?'on':'';});lit(cur);};});
document.getElementById('stepBtn').onclick=function(){clearInterval(timer);var k=1;lit(cur,k);timer=setInterval(function(){k++;if(k>PATHS[cur].length){clearInterval(timer);lit(cur);return;}lit(cur,k);},700);};
lit('n');
})();

'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const ns = 'http://www.w3.org/2000/svg';
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const params = new URLSearchParams(location.hash.slice(1).replace(/^day-/, 'day='));
  let day = Math.max(0, Math.min(11, Math.trunc(Number(params.get('day')) || 1) - 1));
  let scenario = 0;
  let variant = 0;
  let step = 0;
  let playing = false;
  let timer;
  let historyChange = false;
  const current = () => {
    const base = CHAPTERS[day].scenes[scenario];
    return base.variants ? {...base,steps:base.variants[variant].steps} : base;
  };
  const escape = value => String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));

  function svgElement(tag, attributes = {}, text) {
    const element = document.createElementNS(ns, tag);
    Object.entries(attributes).forEach(([key,value]) => element.setAttribute(key, value));
    if (text !== undefined) element.textContent = text;
    return element;
  }

  function menu(open) {
    document.body.classList.toggle('menu-open', open);
    $('menu').setAttribute('aria-expanded', String(open));
    $('menu').setAttribute('aria-label', open ? 'Close chapters' : 'Open chapters');
    $('backdrop').hidden = !open;
    $('sidebar').inert = !open && window.innerWidth <= 820;
    if (open) $('close-menu').focus();
  }

  function navigation() {
    const groups = [...new Set(CHAPTERS.map(chapter=>chapter.group))];
    $('chapters').innerHTML = groups.map(group => `<div class="nav-group"><h2>${escape(group.toUpperCase())}</h2>${CHAPTERS.filter(c=>c.group===group).map(c=>`<a class="chapter-link" href="#day-${c.day}" ${c.day===day+1?'aria-current="page"':''}><span class="day-number">${String(c.day).padStart(2,'0')}</span><span>${escape(c.short)}</span></a>`).join('')}</div>`).join('');
  }

  function stop() {
    playing = false;
    clearTimeout(timer);
    updatePlay();
  }

  function updatePlay() {
    $('play').innerHTML = `<span aria-hidden="true">${playing ? 'Ⅱ' : '▶'}</span><span>${playing ? 'Pause' : step===current().steps.length-1 ? 'Replay flow' : 'Play flow'}</span>`;
    $('play').setAttribute('aria-label', playing ? 'Pause animation' : step===current().steps.length-1 ? 'Replay animation' : 'Play animation');
    $('play').setAttribute('aria-pressed', String(playing));
  }

  function schedule() {
    clearTimeout(timer);
    if (!playing) return;
    timer = setTimeout(() => {
      if (step < current().steps.length - 1) {
        step++;
        renderStep();
        if (step === current().steps.length - 1) stop();
        else schedule();
      } else stop();
    }, Number($('speed').value));
  }

  function togglePlay() {
    if (playing) { stop(); return; }
    if (step === current().steps.length - 1) { step = 0; renderStep(); }
    playing = true;
    updatePlay();
    schedule();
  }

  function selectStep(index) {
    stop();
    step = Math.max(0, Math.min(current().steps.length - 1, index));
    renderStep();
  }

  function selectScenario(index) {
    stop(); scenario = index; variant = 0; step = 0;
    renderChapter();
  }

  function selectDay(index) {
    stop(); day = Math.max(0, Math.min(CHAPTERS.length - 1, index)); scenario = 0; variant = 0; step = 0;
    if (location.hash !== `#day-${day+1}`) {
      historyChange = true;
      location.hash = `day-${day+1}`;
    }
    menu(false);
    renderChapter();
    $('chapter-title').setAttribute('tabindex','-1');
    $('chapter-title').focus({preventScroll:true});
  }

  function pathFor(a, b) {
    const width=180, height=86;
    if (a.id===b.id) {
      return {d:`M ${a.x+width*.72} ${a.y} C ${a.x+width+60} ${a.y-80}, ${a.x-60} ${a.y-80}, ${a.x+width*.28} ${a.y}`,x:a.x+width/2,y:a.y-53};
    }
    const dx=b.x-a.x, dy=b.y-a.y;
    let sx,sy,tx,ty,c1x,c1y,c2x,c2y;
    if (Math.abs(dx)>Math.abs(dy)) {
      sx=a.x+(dx>0?width:0);sy=a.y+height/2;tx=b.x+(dx>0?0:width);ty=b.y+height/2;
      const bend=Math.max(38,Math.abs(tx-sx)*.48);
      c1x=sx+(dx>0?bend:-bend);c1y=sy;c2x=tx+(dx>0?-bend:bend);c2y=ty;
    } else {
      sx=a.x+width/2;sy=a.y+(dy>0?height:0);tx=b.x+width/2;ty=b.y+(dy>0?0:height);
      const bend=Math.max(35,Math.abs(ty-sy)*.4);
      c1x=sx;c1y=sy+(dy>0?bend:-bend);c2x=tx;c2y=ty+(dy>0?-bend:bend);
    }
    // Long return edges travel outside the node row rather than through it.
    if (Math.abs(dx)>400 && Math.abs(dy)<20) {
      const lane=a.y+height+65;
      return {d:`M ${a.x+90} ${a.y+height} C ${a.x+90} ${lane}, ${b.x+90} ${lane}, ${b.x+90} ${b.y+height}`,x:(a.x+b.x)/2+90,y:lane-4};
    }
    return {d:`M ${sx} ${sy} C ${c1x} ${c1y}, ${c2x} ${c2y}, ${tx} ${ty}`,x:(sx+tx)/2,y:(sy+ty)/2-12};
  }

  function renderDiagram() {
    const flow=current(), frame=flow.steps[step], svg=$('diagram');
    const singleRow = flow.nodes.every(node=>node.y===170);
    svg.setAttribute('viewBox',singleRow?'0 90 1040 240':'0 0 1040 440');
    svg.classList.toggle('single-row',singleRow);
    svg.replaceChildren(svgElement('title',{id:'diagram-title'},flow.title),svgElement('desc',{id:'diagram-desc'},`${frame.title}. ${frame.body}`));
    const defs=svgElement('defs');
    ['muted','active'].forEach((kind)=>{
      const marker=svgElement('marker',{id:`arrow-${kind}`,viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:5,markerHeight:5,orient:'auto-start-reverse'});
      marker.append(svgElement('path',{d:'M 0 1 L 9 5 L 0 9 Z',fill:kind==='active'?'#64ded0':'#365063'}));
      defs.append(marker);
    });
    svg.append(defs);
    const completed=new Set(flow.steps.slice(0,step).flatMap(s=>s.focus));
    flow.edges.forEach((edge,index)=>{
      const a=flow.nodes.find(n=>n.id===edge.from), b=flow.nodes.find(n=>n.id===edge.to);
      const path=pathFor(a,b), active=frame.links.includes(`${a.id}>${b.id}`);
      svg.append(svgElement('path',{d:path.d,class:`edge${active?' active':''}`,'marker-end':`url(#arrow-${active?'active':'muted'})`}));
      if(edge.label) svg.append(svgElement('text',{x:path.x,y:path.y,'text-anchor':'middle',class:'edge-label'},edge.label));
      if(active && !reducedMotion.matches) {
        const particle=svgElement('circle',{r:3.5,fill:'#9ef9ed'});
        particle.append(svgElement('animateMotion',{dur:'2.2s',repeatCount:'indefinite',path:path.d,begin:`${index*.13}s`}));
        svg.append(particle);
      }
    });
    flow.nodes.forEach(node=>{
      const active=frame.focus.includes(node.id);
      const target=flow.steps.findIndex(s=>s.focus.includes(node.id));
      const group=svgElement('g',{class:`node${active?' active':completed.has(node.id)?' completed':''}`,transform:`translate(${node.x} ${node.y})`,role:'button',tabindex:0,'aria-label':`${node.label}: ${node.type}. Inspect related step.`});
      group.append(svgElement('rect',{width:180,height:86,rx:10}));
      group.append(svgElement('text',{x:15,y:21,class:'node-badge'},active?'●  CURRENT':completed.has(node.id)?'✓  VISITED':'○  COMPONENT'));
      const multiline=node.label.length>19;
      const label=svgElement('text',{x:15,y:multiline?39:46,class:'node-label'});
      if(multiline) {
        const words=node.label.split(' ');
        let first=words.shift();
        while(words.length>1 && (first+' '+words[0]).length<15) first+=' '+words.shift();
        label.append(svgElement('tspan',{x:15},first),svgElement('tspan',{x:15,dy:17},words.join(' ')));
      } else label.textContent=node.label;
      group.append(label);
      group.append(svgElement('text',{x:15,y:multiline?75:67,class:'node-type'},node.type));
      const inspect=()=>{
        if(target>=0) {selectStep(target);return;}
        // Inspecting a node on the other path also selects that path.
        const variants=CHAPTERS[day].scenes[scenario].variants||[];
        const alternative=variants.findIndex(v=>v.steps.some(s=>s.focus.includes(node.id)));
        if(alternative>=0) {
          stop();variant=alternative;
          step=variants[alternative].steps.findIndex(s=>s.focus.includes(node.id));
          renderChapter();
        }
      };
      group.addEventListener('click',inspect);
      group.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();inspect();}});
      svg.append(group);
    });
  }

  function renderStep() {
    const flow=current(), frame=flow.steps[step];
    $('step-counter').textContent=`STEP ${String(step+1).padStart(2,'0')} / ${String(flow.steps.length).padStart(2,'0')}`;
    $('step-title').textContent=frame.title;
    $('step-body').textContent=frame.body;
    $('input').textContent=frame.input;
    $('output').textContent=frame.output;
    $('state').textContent=frame.state;
    $('insight').textContent=flow.insight;
    $('previous').disabled=step===0;
    $('next').disabled=step===flow.steps.length-1;
    $('timeline').replaceChildren(...flow.steps.map((s,i)=>{
      const button=document.createElement('button');
      button.className=i<step?'past':'';
      button.title=`Step ${i+1}: ${s.title}`;
      button.setAttribute('aria-label',button.title);
      button.setAttribute('aria-pressed',String(i===step));
      button.addEventListener('click',()=>selectStep(i));
      return button;
    }));
    renderDiagram();
    const wrapper=document.querySelector('.diagram-wrap');
    if(window.innerWidth <= 570) {
      const node=flow.nodes.find(n=>frame.focus.includes(n.id));
      if(node) wrapper.scrollTo({left:Math.max(0,(node.x+90)*710/1040-wrapper.clientWidth/2),behavior:reducedMotion.matches?'instant':'smooth'});
    }
    updatePlay();
    const narrative=document.querySelector('.narrative');
    narrative.classList.remove('reveal');
    void narrative.offsetWidth;
    narrative.classList.add('reveal');
  }

  function renderChapter() {
    const chapter=CHAPTERS[day], flow=current();
    document.title=`${chapter.short} · Flow Atlas`;
    $('phase-label').textContent=chapter.group;
    $('day-label').textContent=`DAY ${String(chapter.day).padStart(2,'0')} · ${chapter.group.toUpperCase()}`;
    $('chapter-title').textContent=chapter.title;
    $('chapter-description').textContent=chapter.description;
    $('chapter-count').textContent=`${String(day+1).padStart(2,'0')} / 12 CHAPTERS`;
    $('scenario-title').textContent=flow.title;
    $('diagram-caption').textContent=flow.caption;
    const variants=CHAPTERS[day].scenes[scenario].variants;
    $('variants').hidden=!variants;
    $('variants').replaceChildren(...(variants||[]).map((v,i)=>{
      const button=document.createElement('button');
      button.textContent=v.name;
      button.setAttribute('aria-pressed',String(variant===i));
      button.addEventListener('click',()=>{stop();variant=i;step=0;renderChapter();});
      return button;
    }));
    $('scenarios').replaceChildren(...chapter.scenes.map((s,i)=>{
      const button=document.createElement('button');
      button.textContent=s.name;
      button.setAttribute('aria-pressed',String(i===scenario));
      button.addEventListener('click',()=>selectScenario(i));
      return button;
    }));
    $('prev-chapter').disabled=day===0;
    $('next-chapter').disabled=day===CHAPTERS.length-1;
    navigation();
    renderStep();
  }

  $('play').addEventListener('click',togglePlay);
  $('previous').addEventListener('click',()=>selectStep(step-1));
  $('next').addEventListener('click',()=>selectStep(step+1));
  $('restart').addEventListener('click',()=>selectStep(0));
  $('speed').addEventListener('change',schedule);
  $('prev-chapter').addEventListener('click',()=>selectDay(day-1));
  $('next-chapter').addEventListener('click',()=>selectDay(day+1));
  $('menu').addEventListener('click',()=>menu(!document.body.classList.contains('menu-open')));
  $('backdrop').addEventListener('click',()=>menu(false));
  $('close-menu').addEventListener('click',()=>{menu(false);$('menu').focus();});
  $('chapters').addEventListener('click',event=>{
    const link=event.target.closest('a');
    if(link){event.preventDefault();selectDay(Number(link.getAttribute('href').replace('#day-',''))-1);}
  });
  window.addEventListener('hashchange',()=>{
    if(historyChange){historyChange=false;return;}
    const match=location.hash.match(/^#day-(\d+)$/);
    if(match) selectDay(Number(match[1])-1);
  });
  document.addEventListener('keydown',event=>{
    if(event.key==='Tab' && document.body.classList.contains('menu-open')) {
      const controls=[...$('sidebar').querySelectorAll('button,a')];
      const first=controls[0],last=controls[controls.length-1];
      if(event.shiftKey && document.activeElement===first){event.preventDefault();last.focus();}
      else if(!event.shiftKey && document.activeElement===last){event.preventDefault();first.focus();}
    }
    const interactive=event.target.closest('button,a,select,input,textarea,[role=button]');
    if(event.key==='Escape' && document.body.classList.contains('menu-open')){menu(false);$('menu').focus();return;}
    if(interactive || event.ctrlKey || event.metaKey || event.altKey) return;
    if(event.code==='Space'){event.preventDefault();togglePlay();}
    if(event.key==='ArrowRight'){event.preventDefault();selectStep(step+1);}
    if(event.key==='ArrowLeft'){event.preventDefault();selectStep(step-1);}
  });
  // Returning to a background tab must not silently advance past unread steps.
  document.addEventListener('visibilitychange',()=>{if(document.hidden) stop();});
  reducedMotion.addEventListener('change',renderDiagram);
  window.addEventListener('resize',()=>{
    if(window.innerWidth>820) menu(false);
    else $('sidebar').inert=!document.body.classList.contains('menu-open');
  });
  menu(false);
  renderChapter();
})();

'use strict';
/* Authored visual explanations of the Python project. No model or backend calls. */
const $ = (id) => document.getElementById(id);
const text = (id, value) => { $(id).textContent = value; };
const ABSTAIN = 'I do not have supported documentation.';
const modules = [
 {id:'entry',name:'Entry points',short:'Choose the job',role:'APPLICATION BOUNDARY',title:'Start one kind of work.',
 description:'main.py answers a user. offline.py measures a configuration. online.py demonstrates requests and later quality checks. Each entry point owns one operating mode.',
 why:'Answering a question should not also upload a dataset or decide a release.',
 input:'A user request, an evaluation dataset, or a stream of request events.',
 output:'A response, evaluation report, or monitoring metrics — depending on the job.',
 file:'main.py · offline.py · online.py · release_gate.py',analogy:'Think of separate application commands, not one command with every responsibility.'},
 {id:'runner',name:'Shared runner',short:'Execute a request',role:'APPLICATION ORCHESTRATION',title:'One way to run the application.',
 description:'run_graph accepts the question and product, opens the checkpoint store, executes the graph and returns its response.',
 why:'The application and evaluators must execute the same workflow. Otherwise your tests can measure something different from what users receive.',
 input:'A dictionary containing question and product, plus optional Settings.',
 output:'The response, citations, diagnostics and a thread ID.',
 file:'support_app/workflow/runner.py',analogy:'The runner contains no evaluate() call. It does not know whether its caller is a user-facing command or a test experiment.'},
 {id:'graph',name:'Graph + state',short:'Order and route',role:'WORKFLOW STRUCTURE',title:'Describe the path through the work.',
 description:'StateGraph registers nodes and edges. SupportState names the values that survive between steps: question, evidence, candidate, verdict and response.',
 why:'Execution order and branch decisions should be visible without reading the business logic inside every step.',
 input:'The initial question and product; later, partial state updates.',
 output:'The next node to execute and the accumulated workflow state.',
 file:'support_app/workflow/graph.py · workflow/state.py',analogy:'The graph is the route map. State is the request’s shared working record.'},
 {id:'nodes',name:'Nodes',short:'Adapt the state',role:'THIN ADAPTERS',title:'Read state. Call a service. Add results.',
 description:'Retrieve, generate, validate and finalize each do one main job. A small abstention adapter records the rejected path before finalization.',
 why:'Business rules remain independently testable. Changing a rule does not require hiding it inside graph wiring.',
 input:'Current SupportState; generation and validation also receive runtime Settings.',
 output:'Only the fields that changed, such as evidence, candidate or validation.',
 file:'support_app/workflow/nodes/',analogy:'Similar to a thin controller or adapter in a PHP application: translate the input, call the service, map the result.'},
 {id:'services',name:'Services',short:'Business behavior',role:'THE RULES OF THE DOMAIN',title:'Keep the actual behavior testable.',
 description:'Retrieval finds synthetic documents. Generation produces a Candidate. Validation checks the evidence. An optional local Ollama judge can add a support decision.',
 why:'You can test an invalid citation without executing a graph, opening SQLite or contacting LangSmith.',
 input:'Ordinary arguments: a question, evidence, a Candidate and a product.',
 output:'Evidence lists, Pydantic Candidates or structured Verdicts.',
 file:'support_app/services/retrieval.py · generation.py · judge.py',analogy:'These are ordinary business services. Pydantic checks output structure; it does not prove that an answer is supported.'},
 {id:'tools',name:'Tools',short:'Reusable invocation',role:'A LANGCHAIN INTERFACE',title:'Expose an operation with a schema.',
 description:'The @tool-decorated lookup wraps the retrieval service with an argument schema, name and description. The retrieve node calls it directly.',
 why:'Tool metadata and invocation conventions stay separate from the underlying retrieval rule.',
 input:'question and product, validated against the generated tool schema.',
 output:'Documents with IDs, text, product and synthetic source metadata.',
 file:'support_app/tools/lookup.py',analogy:'@tool creates a callable tool interface. @traceable(run_type="tool") only records a function as a tool-shaped trace; the two are different.'},
 {id:'persistence',name:'Persistence',short:'Keep workflow progress',role:'DURABLE STATE',title:'Resume the right work after a restart.',
 description:'The runner owns a SQLite checkpointer connection. A thread ID separates one workflow from another. A generation task saves its completed result inside the node.',
 why:'State must survive process exit, and an expensive completed model request should not be repeated just because its node later failed.',
 input:'Thread-scoped state updates, checkpoints and successful task results.',
 output:'Saved state, pending nodes and a result that can be reused during replay.',
 file:'support_app/persistence/checkpointer.py · workflow/nodes/generate.py',analogy:'SQLite is workflow storage. It is not the evaluation dataset, nor a tracing dashboard.'},
 {id:'quality',name:'Evaluation + telemetry',short:'Measure and observe',role:'AROUND THE APPLICATION',title:'Keep quality checks outside the runner.',
 description:'Offline evaluators compare against references. The Release Gate applies thresholds. Online workers assess delivered responses. Monitoring aggregates operational and quality signals.',
 why:'A measurement, a release policy and a user-facing guardrail are different decisions with different timing.',
 input:'Run outputs and references, or recorded request events.',
 output:'Scores, pass/fail decisions, metrics and alerts.',
 file:'support_app/evaluation/ · observability/',analogy:'LangSmith traces record what happened. Evaluators measure a contract. Neither is a substitute for the application’s own validation.'}
];
function renderModule(id) {
 const module = modules.find((item) => item.id === id);
 document.querySelectorAll('[data-module]').forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.module === id)));
 text('module-role',module.role); text('module-title',module.title);
 text('module-description',module.description); text('module-why',module.why);
 text('module-input',module.input); text('module-output',module.output);
 text('module-file',module.file); text('module-analogy',module.analogy);
}
modules.forEach((module) => {
 const button=document.createElement('button');
 button.type='button'; button.dataset.module=module.id;
 button.setAttribute('aria-pressed','false');
 const name=document.createElement('strong'); name.textContent=module.name;
 const description=document.createElement('span'); description.textContent=module.short;
 button.append(name,description);
 button.addEventListener('click',()=>renderModule(module.id));
 $('module-list').append(button);
});
renderModule('runner');

document.querySelectorAll('[data-layout]').forEach((button) => button.addEventListener('click',()=> {
 const separated=button.dataset.layout==='separated';
 document.querySelectorAll('[data-layout]').forEach((item)=> {
   const selected=item===button;
   item.classList.toggle('selected',selected); item.setAttribute('aria-pressed',String(selected));
 });
 $('coupling-board').classList.toggle('separated',separated);
 text('script-spine',separated?'shared run_graph':'one_script.py');
 text('problem-insight',separated
  ? 'Each entry point chooses one job. Application execution and evaluation reuse the runner, while their responsibilities stay separate.'
  : 'A single execution path does unrelated jobs. You cannot run one job without bringing the others along.');
}));

const scenarios={
 alpha:{question:'How do I export Alpha?',product:'alpha',source:'alpha-guide',evidence:'Choose Export, then CSV.',candidate:'Choose Export, then CSV.',citation:'alpha-guide',supported:true},
 beta:{question:'Export Beta',product:'beta',source:'beta-guide',evidence:'Choose Reports, then Download.',candidate:'Choose Reports, then Download.',citation:'beta-guide',supported:true},
 regressed:{question:'Export Beta',product:'beta',source:'beta-guide',evidence:'Choose Reports, then Download.',candidate:'Choose Export, then CSV.',citation:'alpha-guide',supported:false},
 price:{question:'What is the price?',product:'alpha',source:null,evidence:null,candidate:ABSTAIN,citation:null,supported:true}
};
let flowIndex=0,flowTimer=null;
function currentSteps(){
 const scenario=scenarios[$('scenario').value];
 const hasEvidence=!!scenario.source, rejected=!scenario.supported;
 const steps=[
  {node:'input',label:'APPLICATION INPUT',title:'Keep the original question.',
   body:'The entry point calls the shared run_graph function with the question and product. A unique thread ID will identify this workflow.',
   why:'The runner executes the graph. It does not create a dataset or call evaluate().',
   input:scenario.question+' · product: '+scenario.product,output:'Initial state: question + product.',
   file:'main.py → support_app/workflow/runner.py'},
  {node:'retrieve',label:'NODE: RETRIEVE',title:hasEvidence?'Find the supporting document.':'No supported document matches.',
   body:hasEvidence?'The node invokes the reusable lookup tool. The retrieval service returns the matching synthetic document with its source metadata.':'The lookup service recognizes export questions for known products. It finds no evidence for this price question.',
   why:'Retrieval returns evidence. It does not invent an answer to fill a gap.',
   input:scenario.question+' · product: '+scenario.product,
   output:hasEvidence?scenario.source+': “'+scenario.evidence+'”':'Evidence: empty list · tool label: none.',
   file:'workflow/nodes/retrieve.py → tools/lookup.py → services/retrieval.py'},
  {node:'generate',label:'NODE: GENERATE',title:rejected?'The candidate uses the wrong product.':hasEvidence?'Create a candidate with a citation.':'Create an abstention candidate.',
   body:rejected?'The deliberately regressed generator returns Alpha instructions for Beta. Its Pydantic Candidate has the right structure, but its content is wrong.':hasEvidence?'The deterministic generator copies the document text and includes its source ID and exact quote. Optional Ollama generation returns the same Candidate structure.':'With no evidence, the deterministic generator produces the authored abstention response and no citations.',
   why:'Candidate means “not yet approved.” Generation is a durable @task because a real model call can be costly to repeat.',
   input:hasEvidence?'Question + retrieved '+scenario.source+' evidence.':'Question + no retrieved evidence.',
   output:'“'+scenario.candidate+'”'+(scenario.citation?' · citation: '+scenario.citation:' · no citations.'),
   file:'workflow/nodes/generate.py → services/generation.py'},
  {node:'validate',label:'NODE: VALIDATE',title:rejected?'Reject the unsupported candidate.':hasEvidence?'The evidence supports this answer.':'A justified abstention passes.',
   body:rejected?'The citation points to alpha-guide, but the request is for Beta and only beta-guide was retrieved. The quote cannot support this request.':hasEvidence?'The validator checks the canonical document, retrieved ID, product, quote and exact answer equality. The candidate passes this narrow extractive contract.':'No supporting evidence was found, and the candidate is exactly the expected abstention with no citations. The validator accepts this safe behavior.',
   why:rejected?'A real source ID is not enough. It must be the correct, retrieved source for this question.':'Structured output validates shape. This service separately validates the evidence contract.',
   input:'Candidate + citations + retrieved evidence + product.',
   output:rejected?'supported: false · reason: foreign or unretrieved citation.':'supported: true · reason: '+(hasEvidence?'all extractive citations match.':'no evidence; exact abstention.'),
   file:'workflow/nodes/validate.py → services/judge.py'}
 ];
 if(rejected)steps.push({node:'abstain',label:'REJECTED BRANCH',title:'Record the rejection without losing the draft.',
  body:'The conditional edge routes through a small abstention adapter. It marks the decision as abstained and retains the rejected candidate for inspection.',
  why:'Diagnostics remain available for debugging, while the unsupported answer stays away from the user.',
  input:'Validation says supported: false.',output:'decision: abstained · original candidate retained.',
  file:'workflow/graph.py → workflow/nodes/finalize.py'});
 steps.push({node:'finalize',label:'NODE: FINALIZE',title:rejected?'Deliver abstention, never the wrong answer.':hasEvidence?'Deliver the answer and its citation.':'Deliver an honest abstention.',
  body:rejected?'Finalize replaces the rejected answer with abstention and removes its citations from the delivered response. The application request still completed successfully.':hasEvidence?'Finalize prepares the response using the validated candidate. The runner returns it together with its thread ID.':'Finalize returns the safe abstention. A user can receive a completed response even when the application has no supported answer.',
  why:'The response is complete before any separate post-response monitoring assessment needs to finish.',
  input:'Candidate + validation + decision.',
  output:'“'+(rejected?ABSTAIN:scenario.candidate)+'” · '+(hasEvidence&&!rejected?'citation: '+scenario.citation:'no citations.'),
  file:'workflow/nodes/finalize.py → workflow/runner.py'});
 return steps;
}
function stopFlow(){clearInterval(flowTimer);flowTimer=null;text('flow-play','Play slowly');$('flow-play').setAttribute('aria-pressed','false');}
function renderFlow(){
 const steps=currentSteps(),step=steps[flowIndex],scenario=scenarios[$('scenario').value];
 text('step-label',step.label);text('step-title',step.title);text('step-body',step.body);
 text('step-why',step.why);text('step-input',step.input);text('step-output',step.output);text('step-file',step.file);
 text('step-delivery',step.node==='finalize'?(!scenario.supported?ABSTAIN:scenario.candidate):'Nothing yet. This request is still being processed.');
 text('flow-count','Step '+(flowIndex+1)+' of '+steps.length);
 $('flow-previous').disabled=flowIndex===0;$('flow-next').disabled=flowIndex===steps.length-1;
 document.querySelectorAll('.flow-node').forEach((node)=>{
  const index=steps.findIndex((entry)=>entry.node===node.dataset.node);
  node.classList.toggle('active',index===flowIndex);
  node.classList.toggle('done',index>=0&&index<flowIndex);
 });
 document.querySelectorAll('.connections path').forEach((path)=>path.classList.remove('traveled'));
 for(let index=1;index<=flowIndex;index++){
  const edge=$('edge-'+steps[index-1].node+'-'+steps[index].node);
  if(edge)edge.classList.add('traveled');
 }
 const canvas=document.querySelector('.flow-canvas');
 const focus=$('node-'+step.node).querySelector('rect');
 const scale=$('request-diagram').getBoundingClientRect().width/1120;
 const center=(Number(focus.getAttribute('x'))+Number(focus.getAttribute('width'))/2)*scale;
 canvas.scrollLeft=Math.max(0,center-canvas.clientWidth/2);
 if(flowIndex===steps.length-1)stopFlow();
}
$('flow-next').addEventListener('click',()=>{stopFlow();flowIndex=Math.min(flowIndex+1,currentSteps().length-1);renderFlow();});
$('flow-previous').addEventListener('click',()=>{stopFlow();flowIndex=Math.max(flowIndex-1,0);renderFlow();});
$('flow-reset').addEventListener('click',()=>{stopFlow();flowIndex=0;renderFlow();});
$('scenario').addEventListener('change',()=>{stopFlow();flowIndex=0;renderFlow();});
$('flow-play').addEventListener('click',()=>{
 if(flowTimer){stopFlow();return;}
 if(flowIndex===currentSteps().length-1)flowIndex=0;
 text('flow-play','Pause');$('flow-play').setAttribute('aria-pressed','true');renderFlow();
 flowTimer=setInterval(()=>{flowIndex++;renderFlow();},4200);
});
renderFlow();

const paths={
 application:{title:'Execute the application.',description:'The entry point calls run_graph with a request. The runner invokes the graph and returns a response. It does not run an experiment as a side effect.',
 file:'main.py → workflow/runner.py',nodes:[['Application entry','One question'],['run_graph','Shared runner','shared'],['Support graph','Retrieve, generate, validate, finalize'],['Response','Answer or abstention','delivered']]},
 offline:{title:'Measure it against trusted references.',description:'The evaluator takes dataset examples, calls the same runner and compares delivered outputs with reference answers. Scores become a report; a separate gate applies release criteria.',
 file:'offline.py → evaluation/offline.py → evaluation/release_gate.py',nodes:[['Dataset','Inputs + expected outputs'],['evaluate','Calls the application'],['run_graph','Same runner, same behavior','shared'],['Scores','Measured quality'],['Release Gate','Apply acceptance policy']]},
 online:{title:'Observe after delivery.',description:'The async handler calls the runner off the event loop. After the response is produced, it queues a separate assessment. The user does not wait for that worker; shutdown drains pending jobs.',
 file:'online.py → evaluation/online.py → observability/monitoring.py',nodes:[['Request handler','Run blocking work in a thread'],['run_graph','Same runner','shared'],['Response','Returned to caller','delivered'],['Queue + worker','Independent assessment'],['Metrics','Errors, latency and quality']]}
};
function renderPath(id){
 const path=paths[id];
 document.querySelectorAll('[data-path]').forEach((button)=>{
  const selected=button.dataset.path===id;
  button.setAttribute('aria-selected',String(selected));button.tabIndex=selected?0:-1;
 });
 $('path-panel').setAttribute('aria-labelledby','tab-'+id);
 $('path-diagram').replaceChildren();
 path.nodes.forEach((item)=>{
  const node=document.createElement('div');node.className='path-item '+(item[2]||'');
  const title=document.createElement('strong');title.textContent=item[0];
  const detail=document.createElement('span');detail.textContent=item[1];
  node.append(title,detail);$('path-diagram').append(node);
 });
 text('path-title',path.title);text('path-description',path.description);text('path-file',path.file);
}
document.querySelectorAll('[data-path]').forEach((button)=>{
 button.addEventListener('click',()=>renderPath(button.dataset.path));
 button.addEventListener('keydown',(event)=>{
  const buttons=Array.from(document.querySelectorAll('[data-path]'));
  const index=buttons.indexOf(button);
  let next=index;
  if(event.key==='ArrowRight')next=(index+1)%buttons.length;
  else if(event.key==='ArrowLeft')next=(index+buttons.length-1)%buttons.length;
  else if(event.key==='Home')next=0;
  else if(event.key==='End')next=buttons.length-1;
  else return;
  event.preventDefault();renderPath(buttons[next].dataset.path);buttons[next].focus();
 });
});
renderPath('application');

let recoveryPhase=0;
function renderRecovery(){
 const failed=recoveryPhase>=1,resumed=recoveryPhase===2;
 text('generation-count',failed?'1':'0');
 text('generation-state',failed?'Executed once':'Not run yet');
 text('checkpoint-state',failed?'Successful task result saved':'No saved result');
 text('failure-state',failed?'Node failed after its task completed':'No failure yet');
 text('resume-state',resumed?'Node restarted; saved result reused':'Waiting');
 document.querySelectorAll('[data-recovery]').forEach((step)=>{
  const stage=Number(step.dataset.recovery);
  step.classList.toggle('done',stage<3?failed:resumed);
 });
 text('recovery-description',resumed
  ? 'The workflow finishes with the saved candidate. The node ran again, but the generation function stayed at one execution.'
  :failed?'The task succeeded and was saved. The node failed before returning. Resume the same thread in a new process.':'Start the demonstration. We will pause after a successful generation task and a controlled failure.');
 text('recovery-run',resumed?'Recovery finished':failed?'Resume the same thread':'Generate, save, then fail');
 $('recovery-run').disabled=resumed;
}
$('recovery-run').addEventListener('click',()=>{recoveryPhase=Math.min(recoveryPhase+1,2);renderRecovery();});
$('recovery-reset').addEventListener('click',()=>{recoveryPhase=0;renderRecovery();});renderRecovery();

const metricData=[
 {id:'exact_answer',label:'Exact Match',base:1,bad:5/6},
 {id:'retrieval_recall',label:'Retrieval Recall',base:1,bad:1},
 {id:'citation_accuracy',label:'Citation Accuracy',base:1,bad:2/3},
 {id:'extractive_groundedness',label:'Extractive Groundedness',base:1,bad:5/6},
 {id:'source_set_match',label:'Source Set Match',base:1,bad:5/6},
 {id:'tool_selection',label:'Tool Selection',base:1,bad:1}
];
metricData.forEach((metric)=>{
 const row=document.createElement('tr');
 const name=document.createElement('th');name.scope='row';name.textContent=metric.label;
 const baseline=document.createElement('td');baseline.textContent=metric.base.toFixed(4);
 const candidate=document.createElement('td');candidate.textContent=metric.bad.toFixed(4);
 if(metric.bad<1)candidate.className='needs-work';
 row.append(name,baseline,candidate);$('metric-rows').append(row);
});
function renderGate(){
 const regressed=$('gate-candidate').value==='regressed';
 const threshold=Number($('gate-threshold').value);
 text('threshold-value',threshold.toFixed(2));
 const failed=metricData.filter((metric)=>(regressed?metric.bad:metric.base)<threshold)
   .map((metric)=>metric.label+' is below '+threshold.toFixed(2)+'.');
 if(regressed&&$('gate-critical').checked)failed.push('Critical case beta-export does not pass exact match.');
 text('gate-result',failed.length?'Release rejected · exit 1':'Release approved · exit 0');
 $('gate-verdict').classList.toggle('approved',!failed.length);
 $('gate-reasons').replaceChildren();
 const reasons=failed.length?failed:['All selected criteria pass.'];
 reasons.forEach((reason)=>{const item=document.createElement('li');item.textContent=reason;$('gate-reasons').append(item);});
}
['gate-candidate','gate-threshold','gate-critical'].forEach((id)=>$(id).addEventListener('input',renderGate));
renderGate();

let events=[],trafficTimers=new Set(),trafficGeneration=0;
function renderMonitoring(){
 const successes=events.filter((event)=>event.status==='ok');
 const assessed=successes.filter((event)=>event.grounding!==null);
 const pending=successes.length-assessed.length;
 const percentage=(value)=>value===null?'Unavailable':(value*100).toFixed(0)+'%';
 text('monitor-requests',String(events.length));
 text('monitor-errors',percentage(events.length?events.filter((event)=>event.status==='error').length/events.length:null));
 text('monitor-coverage',percentage(successes.length?assessed.length/successes.length:null));
 text('monitor-grounding',percentage(assessed.length?assessed.filter((event)=>event.grounding).length/assessed.length:null));
 const latencies=events.map((event)=>event.latency).sort((a,b)=>a-b);
 text('monitor-latency',latencies.length?latencies[Math.ceil(.95*latencies.length)-1]+' ms':'Unavailable');
 text('traffic-queue',pending?pending+' assessment'+(pending===1?'':'s')+' pending. Responses have already been delivered.':'No assessments pending.');
}
$('traffic-success').addEventListener('click',()=>{
 const event={status:'ok',grounding:null,latency:80};
 const generation=trafficGeneration;events.push(event);
 text('traffic-message','Response delivered: “Choose Export, then CSV.”');
 renderMonitoring();
 const timer=setTimeout(()=>{
  trafficTimers.delete(timer);if(generation!==trafficGeneration)return;
  event.grounding=true;renderMonitoring();
  text('traffic-message','The worker assessed the delivered answer: supported.');
 },2000);
 trafficTimers.add(timer);
});
$('traffic-error').addEventListener('click',()=>{
 events.push({status:'error',grounding:null,latency:120});
 text('traffic-message','The request failed. This is an operational error, not an answer-quality verdict.');
 renderMonitoring();
});
$('traffic-reset').addEventListener('click',()=>{
 trafficGeneration++;trafficTimers.forEach(clearTimeout);trafficTimers.clear();events=[];
 text('traffic-message','Send a request to watch coverage change.');renderMonitoring();
});
renderMonitoring();

$('copy-command').addEventListener('click',async()=>{
 const command='rtk proxy .venv/bin/python 05-langsmith/day-15/main.py';
 try{await navigator.clipboard.writeText(command);text('copy-status','Command copied.');}
 catch(error){text('copy-status','Select and copy the command shown above.');}
});

const chapterLinks=Array.from(document.querySelectorAll('.chapter-links a'));
const chapters=chapterLinks.map((link)=>document.querySelector(link.getAttribute('href')));
let scrollPending=false;
function updateReading(){
 const target=chapters.filter((chapter)=>chapter.getBoundingClientRect().top<=140).pop()||chapters[0];
 chapterLinks.forEach((link)=>{
  if(link.hash==='#'+target.id)link.setAttribute('aria-current','location');
  else link.removeAttribute('aria-current');
 });
 const max=document.documentElement.scrollHeight-window.innerHeight;
 $('reading-progress').style.width=Math.min(100,Math.max(0,window.scrollY/max*100))+'%';
 scrollPending=false;
}
window.addEventListener('scroll',()=>{
 if(!scrollPending){scrollPending=true;requestAnimationFrame(updateReading);}
},{passive:true});
window.addEventListener('resize',()=>{updateReading();renderFlow();});
updateReading();
if('IntersectionObserver' in window){
 const observer=new IntersectionObserver((entries)=>{
  entries.forEach((entry)=>{if(entry.isIntersecting){entry.target.classList.add('in-view');observer.unobserve(entry.target);}});
 },{threshold:.1});
 document.querySelectorAll('.section-intro').forEach((item)=>observer.observe(item));
 const flowObserver=new IntersectionObserver((entries)=>{if(!entries[0].isIntersecting)stopFlow();},{threshold:0});
 flowObserver.observe($('request'));
}
window.addEventListener('pagehide',()=>{stopFlow();trafficTimers.forEach(clearTimeout);});

/* Repository-grounded folder guide. Explanations only; no Python execution. */
'use strict';
const folderGuide = [
  {
    "path": "",
    "name": "Entry points and configuration",
    "why": "Choose an operating mode without mixing application work with evaluation work.",
    "outside": "Business rules and graph wiring stay in support_app.",
    "connection": "Entry point → shared runner, evaluation command, or monitoring demo.",
    "files": [
      {
        "name": "main.py",
        "purpose": "Runs one support request. It selects deterministic or optional Ollama generation, judging and cloud tracing.",
        "caller": "You run this command; main() calls configured() and run_graph().",
        "example": "The Alpha export question becomes an answered response with a citation."
      },
      {
        "name": "offline.py",
        "purpose": "Runs baseline and regressed offline experiments, saves reports and prints their comparison.",
        "caller": "You run it before deciding whether a change is safe.",
        "example": "The same six examples produce exact-match means of 1.0 and 5/6."
      },
      {
        "name": "release_gate.py",
        "purpose": "Accepts a report or runs an evaluation, applies configured thresholds and exits 0 or 1.",
        "caller": "A developer or CI job runs it; it calls evaluation.release_gate.assess().",
        "example": "The regressed Beta case rejects the release with exit code 1."
      },
      {
        "name": "online.py",
        "purpose": "Demonstrates asynchronous requests and independent post-response assessment, then drains the queue.",
        "caller": "You run it to understand monitoring timing.",
        "example": "Five requests include four delivered responses and one controlled input error."
      },
      {
        "name": "recovery.py",
        "purpose": "Runs start, inspect and resume in separate processes sharing one SQLite database.",
        "caller": "You run the recovery demonstration.",
        "example": "The generation node restarts, but its saved task result avoids a second generation."
      },
      {
        "name": "cloud.py",
        "purpose": "Optionally uploads the synthetic dataset and compares two hosted experiments.",
        "caller": "Only an explicit --cloud flag enables the upload path.",
        "example": "Both hosted experiments use one dataset and the same scoring rules."
      },
      {
        "name": "thresholds.example.json",
        "purpose": "Shows release-policy configuration as data rather than hidden conditions inside an evaluator.",
        "caller": "release_gate.py reads it when supplied through --thresholds.",
        "example": "Require mean exact match 1.0 and an exact answer for beta-export."
      }
    ]
  },
  {
    "path": "support_app/",
    "name": "support_app/",
    "why": "One application package prevents generic names such as services from colliding with other lessons.",
    "outside": "Entry-point scripts, authored datasets and demonstration documents have separate homes.",
    "connection": "Entry points → support_app imports → configured workflow behavior.",
    "files": [
      {
        "name": "config.py",
        "purpose": "Defines immutable Settings and resolves environment-backed model settings. configured() loads private .env configuration.",
        "caller": "main.py and cloud.py call configured(); nodes receive Settings through runtime context.",
        "example": "Settings(generator='ollama', judge='deterministic') changes generation without replacing graph wiring."
      },
      {
        "name": "__init__.py",
        "purpose": "Identifies the application as a regular Python package. It contains only a short package description.",
        "caller": "Python resolves imports such as support_app.config.",
        "example": "Importing the package does not execute main.py or begin a workflow."
      }
    ]
  },
  {
    "path": "support_app/workflow/",
    "name": "workflow/",
    "why": "Keep execution structure visible independently of the rules implemented by services.",
    "outside": "Do not put dataset scoring, release thresholds or document text in graph.py.",
    "connection": "run_graph → build_graph → node functions → partial state updates.",
    "files": [
      {
        "name": "state.py",
        "purpose": "Names the serializable fields shared between nodes using SupportState, a TypedDict.",
        "caller": "The graph uses the state schema; node functions read and update those fields.",
        "example": "After retrieval, state adds evidence and retrieved_ids while retaining the original question."
      },
      {
        "name": "graph.py",
        "purpose": "Registers nodes, edges and the validation branch, then compiles with the supplied checkpointer.",
        "caller": "runner.py calls build_graph(saver).",
        "example": "Supported output goes to finalize; rejected output passes through the small abstain adapter."
      },
      {
        "name": "runner.py",
        "purpose": "Executes the application and owns request-scoped SQLite resources. It also exposes inspection and resume helpers.",
        "caller": "main.py, offline evaluation and the asynchronous request handler reuse run_graph().",
        "example": "A unique thread ID identifies saved progress. resume_graph invokes the graph with None to continue pending work."
      },
      {
        "name": "__init__.py",
        "purpose": "Marks workflow as an importable package; it does not build or execute a graph.",
        "caller": "Python import machinery.",
        "example": "Import workflow modules without starting a request."
      }
    ]
  },
  {
    "path": "support_app/workflow/nodes/",
    "name": "workflow/nodes/",
    "why": "Thin adapters translate shared graph state into service calls and return partial updates.",
    "outside": "Keep reusable validation and generation rules out of the graph definition.",
    "connection": "Node reads state → invokes service/tool → returns changed fields.",
    "files": [
      {
        "name": "retrieve.py",
        "purpose": "Calls the LangChain lookup tool and maps returned documents into evidence and retrieval labels.",
        "caller": "The graph executes retrieve after START.",
        "example": "The Alpha request adds alpha-guide to retrieved_ids."
      },
      {
        "name": "generate.py",
        "purpose": "Wraps generation in a durable @task, waits for its result and returns the candidate update.",
        "caller": "The graph executes generate_node after retrieval.",
        "example": "A controlled failure after future.result() demonstrates reuse of a completed generation result."
      },
      {
        "name": "validate.py",
        "purpose": "Calls deterministic validation, optionally adds a model veto and exposes route_validation().",
        "caller": "The graph executes validate_node; its conditional edge calls route_validation.",
        "example": "A citation to alpha-guide for a Beta request produces supported=false."
      },
      {
        "name": "finalize.py",
        "purpose": "Builds the delivered response. Its small mark_abstention adapter records rejection without erasing the candidate.",
        "caller": "The accepted and rejected graph paths converge on finalize().",
        "example": "Rejected output becomes honest abstention with no delivered citations, while diagnostics retain the rejected draft."
      },
      {
        "name": "__init__.py",
        "purpose": "Identifies the node package without registering nodes automatically.",
        "caller": "Python import machinery.",
        "example": "graph.py explicitly imports and registers each node."
      }
    ]
  },
  {
    "path": "support_app/services/",
    "name": "services/",
    "why": "Business behavior can be tested directly without a graph, checkpointer or hosted trace.",
    "outside": "Services do not decide graph routes, open SQLite checkpoints or run evaluation experiments.",
    "connection": "Node → ordinary service function → typed result returned to node.",
    "files": [
      {
        "name": "retrieval.py",
        "purpose": "Holds the synthetic DOCUMENTS dictionary, ABSTAIN text and lookup_document(). This is where application documents come from.",
        "caller": "tools/lookup.py calls lookup_document(question, product).",
        "example": "alpha-guide contains 'Choose Export, then CSV.' No JSON dataset is read to answer the request."
      },
      {
        "name": "generation.py",
        "purpose": "Defines Candidate/Citation Pydantic models and produces a deterministic or local Ollama candidate.",
        "caller": "The durable generation task calls generate().",
        "example": "With evidence, return answer plus exact citation; with no evidence, return abstention."
      },
      {
        "name": "judge.py",
        "purpose": "Defines Verdict, deterministic evidence checks and optional structured Ollama judging.",
        "caller": "The validate node and post-response evaluator call these functions.",
        "example": "A valid source ID still fails if it was not retrieved or belongs to another product."
      },
      {
        "name": "__init__.py",
        "purpose": "Marks services as a package, without constructing model clients.",
        "caller": "Python import machinery.",
        "example": "Only the requested optional model path creates a ChatOllama instance."
      }
    ]
  },
  {
    "path": "support_app/tools/",
    "name": "tools/",
    "why": "Separate LangChain invocation metadata from the underlying retrieval business rule.",
    "outside": "Tool definitions should not own the graph, persistence or release decision.",
    "connection": "Retrieve node → lookup.invoke() → lookup_document() service.",
    "files": [
      {
        "name": "lookup.py",
        "purpose": "Uses @tool to expose question/product arguments and invoke the retrieval service.",
        "caller": "The retrieve node explicitly calls lookup.invoke(...).",
        "example": "graph.invoke() runs the whole workflow; lookup.invoke() runs just this tool. Neither implies an LLM call."
      },
      {
        "name": "__init__.py",
        "purpose": "Makes the tool module importable without executing a lookup.",
        "caller": "Python import machinery.",
        "example": "The graph decides when to invoke a tool; importing tools does not invoke them."
      }
    ]
  },
  {
    "path": "support_app/persistence/",
    "name": "persistence/",
    "why": "Own database connection lifetime in one place so the graph can accept a checkpointer.",
    "outside": "Checkpoint storage is not the source dataset, and not a LangSmith trace store.",
    "connection": "Runner opens checkpoint_store → supplies saver to graph → closes connection.",
    "files": [
      {
        "name": "checkpointer.py",
        "purpose": "Creates the SQLite parent directory and manages SqliteSaver through a context manager.",
        "caller": "run_graph(), inspect_thread() and resume_graph() open checkpoint_store().",
        "example": "Saved state and completed task results survive process exit in .local/langgraph/day15.sqlite."
      },
      {
        "name": "__init__.py",
        "purpose": "Identifies the persistence package; opening a database is explicit.",
        "caller": "Python import machinery.",
        "example": "Importing persistence does not create a SQLite connection."
      }
    ]
  },
  {
    "path": "support_app/evaluation/",
    "name": "evaluation/",
    "why": "Measure application behavior independently of how a response is generated.",
    "outside": "Never call evaluate() from the shared application runner. Keep release criteria separate from metric arithmetic.",
    "connection": "Dataset + runner → evaluators → report → independent release policy.",
    "files": [
      {
        "name": "evaluators.py",
        "purpose": "Implements exact match and the Day 14 evidence metrics, plus an optional local model evaluator.",
        "caller": "Offline and optional hosted experiments supply these evaluator functions to LangSmith.",
        "example": "Exact match compares actual answer to reference; retrieval recall compares retrieved and expected IDs."
      },
      {
        "name": "offline.py",
        "purpose": "Loads the JSON examples, constructs SDK Example objects, calls the shared runner through evaluate() and builds comparable reports.",
        "caller": "The top-level offline.py command and release gate call run_evaluation().",
        "example": "load_examples() is the function that reads datasets/support-v1.json."
      },
      {
        "name": "online.py",
        "purpose": "Owns the post-response evaluation queue, managed worker and async serve() handler.",
        "caller": "The top-level online.py demonstration creates OnlineEvaluator and calls serve().",
        "example": "serve returns without awaiting the quality judge; the context drains queued work on shutdown."
      },
      {
        "name": "release_gate.py",
        "purpose": "Defines Thresholds and assess(report), independently of scoring logic.",
        "caller": "The root release_gate.py command or a CI process calls assess().",
        "example": "A mean below policy or a failed critical Beta case rejects a release."
      },
      {
        "name": "__init__.py",
        "purpose": "Groups evaluator/report/policy code under a unique package.",
        "caller": "Python import machinery.",
        "example": "Importing evaluation does not automatically create an experiment."
      }
    ]
  },
  {
    "path": "support_app/observability/",
    "name": "observability/",
    "why": "Centralize execution-recording policy and request-event aggregation without changing business services.",
    "outside": "A trace is not a correctness score. Operational errors and answer-quality failures must remain separate.",
    "connection": "Execution creates traces; request events become metrics; thresholds become alerts.",
    "files": [
      {
        "name": "tracing.py",
        "purpose": "Controls local/cloud tracing scope and a transport-suppressed local SDK client.",
        "caller": "Runner and entry points use trace_scope(); offline evaluation uses offline_client().",
        "example": "--cloud enables hosted traces. Local defaults do not upload even when another lesson's .env enables tracing."
      },
      {
        "name": "monitoring.py",
        "purpose": "Calculates error rate, nearest-rank P95, quality coverage and grounding pass rate.",
        "caller": "online.py calls summarize(events) after the evaluator queue drains.",
        "example": "An unassessed successful request lowers coverage; it is not automatically a failed grounding assessment."
      },
      {
        "name": "alerts.py",
        "purpose": "Defines configurable alert thresholds and compares available aggregate metrics against them.",
        "caller": "online.py calls alerts(metrics).",
        "example": "An error rate of 0.2 exceeds the default 0.1 limit."
      },
      {
        "name": "__init__.py",
        "purpose": "Marks the observability package; it does not send telemetry.",
        "caller": "Python import machinery.",
        "example": "Actual tracing scope is chosen explicitly for a workflow execution."
      }
    ]
  },
  {
    "path": "datasets/",
    "name": "datasets/",
    "why": "Trusted expected results must be authored independently of the application being measured.",
    "outside": "The application does not load this dataset to generate answers. Never generate the reference by copying the candidate's output.",
    "connection": "load_examples() → JSON records → LangSmith Examples → offline evaluation.",
    "files": [
      {
        "name": "support-v1.json",
        "purpose": "Contains the six synthetic Day 14 inputs, expected outputs, IDs and split labels.",
        "caller": "support_app/evaluation/offline.py reads this file in load_examples().",
        "example": "beta-export expects Reports → Download; unsupported-price expects abstention."
      }
    ]
  },
  {
    "path": "tests/",
    "name": "tests/",
    "why": "Exercise failure cases and boundaries locally before relying on a live model or cloud dashboard.",
    "outside": "Tests should not require Ollama or LangSmith Cloud. Scripted model fixtures are not evidence of real model quality.",
    "connection": "Test input → service or graph → assert behavior, isolation and no-network contract.",
    "files": [
      {
        "name": "common.py",
        "purpose": "Provides isolated temporary SQLite storage and forbids HTTP, DNS and sockets for local tests.",
        "caller": "Day 15 test classes inherit OfflineCase.",
        "example": "Any attempted network call fails the local test."
      },
      {
        "name": "test_nodes.py",
        "purpose": "Checks services, tool schema, evidence validation, node adaptation and the optional model adapter using a fixture.",
        "caller": "Local unittest discovery.",
        "example": "A made-up source or foreign product citation must fail."
      },
      {
        "name": "test_graph.py",
        "purpose": "Checks actual graph routes, threads, local trace trees, persisted state and restart recovery.",
        "caller": "Local unittest discovery.",
        "example": "A generation node can restart with exactly one successful task execution."
      },
      {
        "name": "test_evaluators.py",
        "purpose": "Checks SDK scoring, N/A denominators and matching experiment contracts.",
        "caller": "Local unittest discovery.",
        "example": "Refuse comparison if the dataset hash or evaluator configuration differs."
      },
      {
        "name": "test_release_gate.py",
        "purpose": "Checks threshold policy, incomplete scores and actual CLI exit codes.",
        "caller": "Local unittest discovery or CI.",
        "example": "Baseline exits 0; regressed candidate exits 1."
      },
      {
        "name": "test_monitoring.py",
        "purpose": "Checks percentile arithmetic, empty windows, queue overflow, draining and nonblocking response delivery.",
        "caller": "Local unittest discovery.",
        "example": "A judge failure reduces quality coverage without changing a successful request into an operational error."
      }
    ]
  },
  {
    "path": "visual-guide/",
    "name": "visual-guide/",
    "why": "Keep the learning interface separate from executable application behavior.",
    "outside": "The browser guide must not contain .env keys, private runtime files or claim to run the Python graph.",
    "connection": "Static HTML + CSS + JavaScript → authored interactive explanation.",
    "files": [
      {
        "name": "dist/index.html",
        "purpose": "Defines the reading sections, diagrams, navigation and interactive containers.",
        "caller": "A browser opens the local file or hosted guide.",
        "example": "The Folder map section helps you locate the Python responsibility."
      },
      {
        "name": "dist/app.js",
        "purpose": "Drives the authored request scenarios, recovery explanation, thresholds and monitoring animation.",
        "caller": "The guide's HTML loads this script.",
        "example": "A wrong-product scenario animates abstention; it does not call Python."
      },
      {
        "name": "dist/folders.js",
        "purpose": "Contains this detailed folder/file explanation and renders the selectable explorer.",
        "caller": "The guide's HTML loads this script.",
        "example": "Select evaluation/offline.py to see who loads the JSON dataset."
      },
      {
        "name": "dist/style.css",
        "purpose": "Controls typography, responsive layout, focus states and reduced-motion behavior.",
        "caller": "The browser's stylesheet loader.",
        "example": "The folder inspector stacks below the tree on narrow screens."
      },
      {
        "name": ".openai/hosting.json",
        "purpose": "Identifies the existing private Site and the static dist directory.",
        "caller": "The Sites packaging and deployment tools.",
        "example": "Only the static guide is packaged, not the Python repository or private configuration."
      }
    ]
  }
];
const folderEl = (id) => document.getElementById(id);
function inspectFolder(folder, file) {
 document.querySelectorAll('[data-inspect]').forEach(button => button.setAttribute('aria-pressed',
  String(button.dataset.inspect === folder.path + (file ? file.name : ''))));
 folderEl('folder-kind').textContent = file ? 'FILE RESPONSIBILITY' : 'FOLDER RESPONSIBILITY';
 folderEl('folder-heading').textContent = file ? file.name : folder.name;
 folderEl('folder-path').textContent = 'day-15/' + folder.path + (file ? file.name : '');
 folderEl('folder-purpose').textContent = file ? file.purpose : folder.why;
 folderEl('folder-why').textContent = folder.why;
 folderEl('folder-caller').textContent = file ? file.caller : 'Select a file below this folder to see the exact caller and function.';
 folderEl('folder-example').textContent = file ? file.example : folder.files[0].example;
 folderEl('folder-outside').textContent = folder.outside;
 folderEl('folder-connection').textContent = folder.connection;
 renderSource(folder.path + (file ? file.name : ''), Boolean(file));
}
const sourceViewer = document.createElement('section');
sourceViewer.className = 'source-viewer wrap-code';
sourceViewer.setAttribute('aria-live', 'off');
sourceViewer.innerHTML = '<div class="source-toolbar"><h4>Actual repository code</h4><div class="source-actions"><button type="button" class="secondary-button" id="wrap-source" aria-pressed="true">Wrap lines</button><button type="button" class="secondary-button" id="enlarge-source" aria-pressed="false" aria-label="Use larger code text">A+</button><button type="button" class="secondary-button" id="copy-source">Copy code</button></div></div><p id="source-meta" class="quiet"></p><p class="source-reading-note quiet">Long lines wrap. Line numbers refer to the original file; copying preserves its formatting.</p><pre id="source-pre" tabindex="0" aria-label="Selected file source code"><code id="source-content"></code></pre><p id="source-status" class="quiet" role="status"></p>';
document.querySelector('.folder-inspector').append(sourceViewer);
const returnToFiles = document.createElement('button');
returnToFiles.type = 'button';
returnToFiles.className = 'secondary-button return-to-files';
returnToFiles.textContent = 'Choose another file';
returnToFiles.addEventListener('click', () => {
 document.querySelector('.folder-browser').scrollIntoView({block: 'start'});
 const selected = document.querySelector('.folder-browser button[aria-pressed="true"]');
 if (selected) selected.focus({preventScroll: true});
});
document.querySelector('.folder-inspector').prepend(returnToFiles);
folderEl('wrap-source').addEventListener('click', () => {
 const wrapped = sourceViewer.classList.toggle('wrap-code');
 folderEl('wrap-source').setAttribute('aria-pressed', String(wrapped));
 document.querySelector('.source-reading-note').textContent = wrapped
  ? 'Long lines wrap. Line numbers refer to the original file; copying preserves its formatting.'
  : 'Original line layout. Scroll horizontally to read long lines.';
});
folderEl('enlarge-source').addEventListener('click', () => {
 const enlarged = sourceViewer.classList.toggle('large-code');
 folderEl('enlarge-source').setAttribute('aria-pressed', String(enlarged));
 folderEl('enlarge-source').textContent = enlarged ? 'A−' : 'A+';
});
function syntaxLines(source, path) {
 const python = path.endsWith('.py');
 const markup = path.endsWith('.html');
 const comments = python ? '#[^\\n]*' : '\\/\\/[^\\n]*|\\/\\*[\\s\\S]*?\\*\\/';
 const strings = '"""[\\s\\S]*?"""|\\x27\\x27\\x27[\\s\\S]*?\\x27\\x27\\x27|"(?:\\\\.|[^"\\\\])*"|\\x27(?:\\\\.|[^\\x27\\\\])*\\x27';
 const keywords = '\\b(?:def|class|from|import|return|if|else|elif|for|in|with|as|async|await|raise|try|except|finally|assert|not|and|or|is|lambda|yield|pass|None|True|False|const|let|var|function|new|throw|catch|of|true|false|null|undefined|export)\\b';
 const rules = [
  '(?<comment>' + comments + ')',
  '(?<string>' + strings + ')',
  ...(markup ? ['(?<markup><\\/?[A-Za-z][^>]*>)'] : []),
  '(?<decorator>@[A-Za-z_][\\w.]*)',
  '(?<keyword>' + keywords + ')',
  '(?<type>\\b[A-Z][A-Za-z0-9_]*\\b)',
  '(?<function>\\b[A-Za-z_]\\w*(?=\\s*\\())',
  '(?<number>\\b\\d+(?:\\.\\d+)?\\b)',
  '(?<operator>=>|==|!=|<=|>=|->|[=+*\\/%<>!&|?:-])'
 ];
 const expression = new RegExp(rules.join('|'), 'g');
 const lines = [[]];
 function append(value, kind) {
  value.split('\n').forEach((part, index) => {
   if (index) lines.push([]);
   if (part) lines[lines.length - 1].push({value: part, kind});
  });
 }
 let cursor = 0;
 for (const match of source.matchAll(expression)) {
  append(source.slice(cursor, match.index), null);
  const kind = Object.keys(match.groups).find(key => match.groups[key] !== undefined);
  append(match[0], kind);
  cursor = match.index + match[0].length;
 }
 append(source.slice(cursor), null);
 return lines;
}

let selectedSource = '';
function renderSource(path, isFile) {
 const source = isFile ? guideSources[path] : null;
 selectedSource = source ? source.content : '';
 folderEl('copy-source').disabled = !source;
 folderEl('source-pre').hidden = !source;
 folderEl('source-status').textContent = '';
 folderEl('source-content').replaceChildren();
 folderEl('source-meta').textContent = source
  ? path + ' · ' + source.content.trimEnd().split('\n').length + ' lines · snapshot ' + source.sha256.slice(0, 8)
  : 'Select a file in the tree to read its actual source.';
 if (!source) return;
 syntaxLines(source.content.trimEnd(), path).forEach((tokens, index) => {
  const span = document.createElement('span');
  span.className = 'source-line';
  span.dataset.line = String(index + 1);
  if (!tokens.length) span.textContent = ' ';
  tokens.forEach(token => {
   const part = document.createElement('span');
   if (token.kind) part.className = 'syntax-' + token.kind;
   part.textContent = token.value;
   span.append(part);
  });
  folderEl('source-content').append(span);
 });
 folderEl('source-pre').scrollTop = 0;
}
folderEl('copy-source').addEventListener('click', async () => {
 try {
  await navigator.clipboard.writeText(selectedSource);
  folderEl('source-status').textContent = 'Code copied without line numbers.';
 } catch (error) {
  folderEl('source-status').textContent = 'Select the source text to copy it manually.';
 }
});
folderGuide.forEach((folder, index) => {
 const group = document.createElement('details');
 group.open = index === 2;
 const summary = document.createElement('summary');
 summary.textContent = folder.path || 'Entry points at the project root';
 group.append(summary);
 const folderButton = document.createElement('button');
 folderButton.type = 'button'; folderButton.className = 'folder-overview';
 folderButton.textContent = 'Why this ' + (folder.path ? 'folder' : 'group') + '?';
 folderButton.dataset.inspect = folder.path;
 folderButton.addEventListener('click', () => inspectFolder(folder));
 group.append(folderButton);
 folder.files.forEach(file => {
  const button = document.createElement('button');
  button.type='button'; button.className='file-button';
  button.dataset.inspect=folder.path+file.name; button.textContent=file.name;
  button.addEventListener('click', () => {
   inspectFolder(folder, file);
   if (window.matchMedia('(max-width:850px)').matches) {
    document.querySelector('.folder-inspector').scrollIntoView({block: 'start'});
   }
  });
  group.append(button);
 });
 summary.addEventListener('click', () => inspectFolder(folder));
 folderEl('folder-tree').append(group);
});
inspectFolder(folderGuide[2], folderGuide[2].files.find(file => file.name === 'runner.py'));


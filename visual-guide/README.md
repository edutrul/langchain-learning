# Flow Atlas — visual companion

Open [Flow-Atlas.html](Flow-Atlas.html) directly in your browser. This is a single
portable file: it works offline with no installation, server, account, model
call or external asset. You can copy or share that HTML file on its own.
The separate [index.html](index.html), CSS and JavaScript files are the editable
source; keep those source files together when using that version.

The guide covers LangChain and LangGraph Days 1–12 with 24 visual scenarios.
Each chapter has two flows, animated component connections, a narrated step
view and plain-English descriptions of inputs, outputs and current state.
There are no quizzes or code panels. LangSmith is reserved for another day.

- Choose a chapter and a flow.
- Press **Play flow**, pause whenever needed, or use the step controls.
- Click a component or timeline segment to inspect its related step.
- Compare supported/unsupported routing and approval/rejection using the path
  switches in those flows. These are illustrations, not quizzes or real actions.
- Adjust the pace or replay a flow. Playback stops at the final step.
- Use Space to play/pause and Left/Right to step when a control is not focused.
- On narrow screens, open the chapter menu and scroll the diagram horizontally.

Animations are authored conceptual simulations, not executions of the Python
scripts. Model outputs, rank lists and routing choices are illustrative. The
guide labels important boundaries: schema validation versus truth, citations
versus support, tool requests versus execution, thread state versus shared
stores, and checkpoints versus exactly-once external effects. Some flows
combine adjacent lesson concepts to show their relationship.

Reduced-motion preferences disable animated connections and transitions.
Playback is opt-in, and backgrounding the page pauses it. Navigating the guide
does not record learner completion or change PROGRESS.md.

The Python lesson READMEs remain the detailed source for implementation and
official references. Start with [the repository overview](../README.md) or
[the roadmap](../ROADMAP.md) to find them.

## Updating the guide

After editing the source, rebuild and check the portable file:

```bash
rtk proxy node visual-guide/build.mjs
rtk proxy node visual-guide/check.mjs
```

Checks validate chapter coverage, node/edge references, every narrated path and
embedded-asset freshness. Visual and interaction checks also require a browser.

Concept references: [parallel components](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableParallel),
[structured responses](https://docs.langchain.com/oss/python/langchain/structured-output),
[interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) and
[persistence scopes](https://docs.langchain.com/oss/python/langgraph/persistence).

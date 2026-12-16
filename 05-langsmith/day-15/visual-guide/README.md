# Day 15 visual field guide

A top-to-bottom conceptual companion to the Day 15 application. Open
[dist/index.html](dist/index.html) directly in a browser; no build or dependency
installation is required. The browser interactions are authored explanations,
not executions of Python, a model, the SDK, or a release pipeline.

The guide covers the problem, responsibilities, request/state flow, execution
versus evaluation, durable recovery, release criteria and online monitoring.
File paths and behavior are grounded in the sibling Day 15 source.

Selecting a file in Folder map displays its actual source snapshot with line
numbers and a copy button. After changing a listed source file, refresh the
explicit snapshots before republishing:

```bash
rtk proxy node 05-langsmith/day-15/visual-guide/refresh-sources.mjs
```

The generator reads only the 47 files explicitly listed in folders.js, rejects
private .env paths and possible credential strings, and records content hashes.
Source is displayed as text, never executed by the browser. Runtime files are
not included.

Visual direction: dark ink, clear off-white reading sections and a restrained
orange accent; diagrams and moving data are the visual material.

Content progression: problem, architecture, one request, three operating paths,
persistence, evaluation, monitoring, and a suggested code-reading order.

Interaction approach: scroll-linked chapter navigation, a controllable request
walkthrough, checkpoint replay and an editable release policy. Respect reduced
motion. Keep the text readable and all controls keyboard accessible.

Only this static guide is published. No private .env, key, SQLite database,
evaluation report, legal source or other repository file is included.

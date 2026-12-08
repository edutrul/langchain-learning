// Check teaching-data integrity and the offline artifact without dependencies.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
const read = name => readFile(new URL(name,import.meta.url),'utf8');
const content=await read('content.js');
const context=vm.createContext({});
vm.runInContext(content,context);
const chapters=vm.runInContext('CHAPTERS',context);
assert.equal(chapters.length,12);
let scenarios=0,paths=0,steps=0;
for(const [index,chapter] of chapters.entries()) {
  assert.equal(chapter.day,index+1);
  assert.equal(chapter.scenes.length,2);
  for(const scene of chapter.scenes) {
    scenarios++;
    const ids=new Set(scene.nodes.map(node=>node.id));
    assert.equal(ids.size,scene.nodes.length,`Repeated node: ${scene.title}`);
    const edges=new Set(scene.edges.map(edge=>`${edge.from}>${edge.to}`));
    for(const edge of scene.edges) assert(ids.has(edge.from)&&ids.has(edge.to),`Invalid edge: ${scene.title}`);
    for(const node of scene.nodes) assert(node.x>=0&&node.x+180<=1040&&node.y>=0&&node.y+86<=440,`Out-of-bounds node: ${node.label}`);
    const variants=scene.variants||[{steps:scene.steps}];
    for(const variant of variants) {
      paths++;
      for(const step of variant.steps) {
        steps++;
        for(const id of step.focus) assert(ids.has(id),`Invalid focus: ${id}`);
        for(const edge of step.links) assert(edges.has(edge),`Invalid active edge: ${edge}`);
        for(const key of ['title','body','input','output','state']) assert(typeof step[key]==='string'&&step[key].length,`Missing ${key}`);
      }
    }
  }
}
new vm.Script(await read('app.js'));
const standalone=await read('Flow-Atlas.html');
assert(!/<(?:script|link)[^>]+(?:src|href)=/i.test(standalone),'Standalone artifact references external assets');
assert(!/https?:\/\//.test(await read('style.css')),'Styles request remote assets');
assert(standalone.includes(content),'Standalone content is stale; run build.mjs');
assert(standalone.includes(await read('app.js')),'Standalone application is stale; run build.mjs');
assert(standalone.includes(await read('style.css')),'Standalone styles are stale; run build.mjs');
console.log(`Validated 12 chapters, ${scenarios} scenarios, ${paths} paths and ${steps} narrated steps.`);
console.log('Every node, connection and active step is consistent; standalone assets are current and embedded.');

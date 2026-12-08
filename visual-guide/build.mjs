// Produce a portable, single-file copy; no packages or bundler required.
import {readFile, writeFile} from 'node:fs/promises';
const read = name => readFile(new URL(name, import.meta.url), 'utf8');
const [html,css,content,app] = await Promise.all(['index.html','style.css','content.js','app.js'].map(read));
const safe = source => source.replace(/<\/script/gi, '<\\/script');
const standalone = html
  .replace('<link rel="stylesheet" href="style.css">', `<style>\n${css}\n</style>`)
  .replace(/  <script src="(?:content|app)\.js" defer><\/script>\n/g,'')
  .replace('</body>', `<script>\n${safe(content)}\n</script>\n<script>\n${safe(app)}\n</script>\n</body>`);
await writeFile(new URL('Flow-Atlas.html',import.meta.url),standalone);
console.log('Built visual-guide/Flow-Atlas.html — standalone, offline, no external assets.');

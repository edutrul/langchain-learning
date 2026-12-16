/** Refresh only the explicitly listed, non-secret source files for the guide. */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const directory = path.dirname(fileURLToPath(import.meta.url));
const appRoot = path.resolve(directory, '..');
const definitions = fs.readFileSync(path.join(directory, 'dist/folders.js'), 'utf8');
const start = definitions.indexOf('const folderGuide = ') + 'const folderGuide = '.length;
const end = definitions.indexOf(';\nconst folderEl', start);
const groups = JSON.parse(definitions.slice(start, end));
const sources = {};
for (const group of groups) {
  for (const file of group.files) {
    const relative = group.path + file.name;
    const absolute = fs.realpathSync(path.resolve(appRoot, relative));
    if (!absolute.startsWith(appRoot + path.sep) || path.basename(absolute).startsWith('.env')) {
      throw new Error('Excluded private or out-of-scope file: ' + relative);
    }
    const content = fs.readFileSync(absolute, 'utf8');
    if (/lsv2_[A-Za-z0-9_]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|-----BEGIN .*PRIVATE KEY-----/.test(content)) {
      throw new Error('Possible credential in source file: ' + relative);
    }
    sources[relative] = {content, sha256: crypto.createHash('sha256').update(content).digest('hex')};
  }
}
const output = '/* Explicit source snapshots; never loaded from private .env or runtime data. */\nconst guideSources = '
  + JSON.stringify(sources).replaceAll('<', '\\u003c') + ';\n';
fs.writeFileSync(path.join(directory, 'dist/source-code.js'), output);
console.log('Refreshed ' + Object.keys(sources).length + ' explicit source snapshots.');

'use strict';

const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const htmlName = '电力电子工作台.html';
const loaderName = 'src/topologies/check_phil_ripple.cjs';

function inspect(studio) {
  const html = fs.readFileSync(path.join(studio, htmlName), 'utf8');
  const loader = fs.readFileSync(path.join(studio, loaderName));
  const sourceList = loader.toString().match(/for\s*\(const f of \[([^\]]+)\]\)/);
  if (!sourceList) throw Error('The workbench changed how it loads simulation sources.');
  const files = new Map([[loaderName, loader]]);
  const names = [...sourceList[1].matchAll(/'([^']+)'/g)].map(match => match[1]);
  for (const name of [...names, 'app']) {
    const filename = 'src/' + name + '.js';
    files.set(filename, fs.readFileSync(path.join(studio, filename)));
  }
  const wasm = {};
  const declarations = [];
  for (const name of ['wasm64', 'emtWasm64']) {
    const match = html.match(new RegExp("const " + name + "='([^']+)'"));
    if (!match) throw Error('Missing simulation kernel ' + name);
    wasm[name] = sha(Buffer.from(match[1], 'base64'));
    declarations.push(match[0]);
  }
  const sources = Object.fromEntries([...files].map(([key, value]) => [key, sha(value)]));
  const fingerprint = sha(JSON.stringify({wasm, sources}));
  files.set(htmlName, declarations.join(';\n'));
  return {lock: {fingerprint, wasm, sources}, files};
}

if (require.main === module) {
  const root = path.resolve(__dirname, '../..');
  const studio = process.env.REBUILDIEEE_EMT_STUDIO || path.join(root, '../PHIL/outputs/15-电力电子工作台');
  const {lock, files} = inspect(studio);
  const frozen = path.join(root, '.cache/workbench-review-runtime', lock.fingerprint);
  for (const [file, data] of files) {
    const dest = path.join(frozen, file);
    fs.mkdirSync(path.dirname(dest), {recursive: true});
    fs.writeFileSync(dest, data);
  }
  if (inspect(frozen).lock.fingerprint !== lock.fingerprint) throw Error('Frozen runtime differs.');
  fs.writeFileSync(path.join(__dirname, 'runtime-lock.json'), JSON.stringify(lock, null, 2) + '\n');
  console.log(lock.fingerprint);
}

module.exports = {inspect};

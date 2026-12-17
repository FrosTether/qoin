import {readFileSync,writeFileSync} from 'node:fs';
const read = name=>readFileSync(new URL(name,import.meta.url),'utf8');
const files={'/':read('index.html'),'/studio.js':read('studio.js'),'/codec.js':read('codec.js')};
writeFileSync(new URL('worker.mjs',import.meta.url),'const files='+JSON.stringify(files)+';\n'+read('handler.mjs'));

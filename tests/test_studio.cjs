const assert=require('node:assert/strict');
const fs=require('node:fs');
const code=fs.readFileSync('site/studio.js','utf8');
const track=Function(code.slice(code.indexOf('function publicTrack'),code.indexOf("$('listen').onclick"))+';return publicTrack')();
assert.equal(track('https://soundcloud.com/a/b'),'https://soundcloud.com/a/b');
for(const bad of ['javascript:alert(1)','https://soundcloud.com.example.org/a/b','https://soundcloud.com/a/b/s-private','https://soundcloud.com/a/b?secret_token=x','https://soundcloud.com/upload/foo']) assert.throws(()=>track(bad));

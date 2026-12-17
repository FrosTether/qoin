"use strict";
const $=id=>document.getElementById(id),audio=new Audio();
const hex=bytes=>Array.from(bytes,n=>n.toString(16).padStart(2,'0')).join('');
const current=()=>recipe($('bid').value,$('height').value);
const info=text=>$('message').textContent=text;
function profileName(value){
  const name=value.trim().toLowerCase().replace(/\.qoin\.me$/,'');
  if(!value.trim())return '';
  if(!/^[a-z0-9](?:[a-z0-9-]{0,30}[a-z0-9])?$/.test(name))throw Error('Use 1–32 letters, numbers or internal hyphens.');
  return name+'.qoin.me';
}
function updateName(){
  try{
    const label=profileName($('handle').value);
    $('filename').textContent=(label?label+'.wav · ':'')+'Public label only. No registration or proof of ownership.';
  }catch(e){$('filename').textContent=e.message}
}
function fromWallet(){
  const fragment=location.hash.slice(1);
  if(!fragment.startsWith('name='))return;
  try{
    const label=profileName(new URLSearchParams(fragment).get('name'));
    $('handle').value=label;
    history.replaceState(null,'','#studio');
    $('studio').scrollIntoView();
  }catch(e){info(e.message)}
  updateName();
}
const urls=[];
let preview;
function url(data,type){
  const result=URL.createObjectURL(new Blob([data],{type}));
  urls.push(result);
  return result;
}
function reset(){
  clearAnnouncement();
  audio.pause();
  audio.removeAttribute("src");audio.load();
  preview=null;
  while(urls.length)URL.revokeObjectURL(urls.pop());
  $('save').replaceChildren();info('');
  $('progress').style.width='0%';$('time').textContent='0:00 / 0:10';
  try{
    const [l,r]=tones(current());
    $('notes').textContent='Opening tones  ·  '+l+' Hz left  /  '+r+' Hz right';
  }catch(e){$('notes').textContent=e.message}
}
function link(href,name,text){
  const a=document.createElement('a');
  a.href=href;a.download=name;a.className='download';a.textContent=text;
  $('save').append(a);
}
audio.volume=.15;
audio.onplay=()=>{$('play').textContent='Ⅱ';$('play').ariaLabel='Pause preview'};
audio.onpause=()=>{$('play').textContent='▶';$('play').ariaLabel='Play preview'};
audio.ontimeupdate=()=>{
  if(!preview)return;
  const t=Math.floor(audio.currentTime);
  $('progress').style.width=(10*audio.currentTime)+'%';
  $('time').textContent='0:'+String(t).padStart(2,'0')+' / 0:10';
};
$('play').onclick=async()=>{
  try{
    if(!audio.paused){audio.pause();return}
    if(!preview){preview=url(render(current(),10),'audio/wav');audio.src=preview}
    await audio.play();
  }catch(e){info(e.message)}
};
$('random').onclick=()=>{$('bid').value=hex(crypto.getRandomValues(new Uint8Array(32)));reset()};
$('bid').oninput=$('height').oninput=reset;
$('import').onclick=()=>$('file').click();
$('file').onchange=async e=>{
  const f=e.target.files[0];if(!f)return;
  e.target.value='';
  try{
    if(f.size!==48)throw Error("Choose a 48-byte QLC2 recipe.");
    const buf=await f.arrayBuffer(),raw=new Uint8Array(buf);
    const id=hex(raw.slice(12,44)),height=new DataView(buf).getBigUint64(4,true).toString();
    if(hex(recipe(id,height))!==hex(raw))throw Error("Damaged or unsupported recipe.");
    $('bid').value=id;$('height').value=height;reset();info("Recipe loaded. Weave to restore your track.");
  }catch(err){info(err.message)}
};
$('weave').onclick=()=>{
  reset();
  try{
    const raw=current(),name=profileName($('handle').value)||'QoinWave-'+$('height').value+'-'+hex(raw.slice(12,18));
    link(url(raw,'application/octet-stream'),name+'.qlc','Save QLC2 · 48 B');
    const wav=render(raw);
    link(url(wav,'audio/wav'),name+'.wav','Save '+name+'.wav · 57.6 MB');
    if(navigator.canShare && typeof File!=='undefined'){
      const file=new File([wav],name+'.wav',{type:"audio/wav"});
      if(navigator.canShare({files:[file]})){
        const share=document.createElement("button");share.textContent="Share WAV…";
        share.onclick=async()=>{try{await navigator.share({files:[file]})}catch(e){if(e.name!=='AbortError')info(e.message)}};
        $('save').append(share);
      }
    }
    link("#soundcloud","","SoundCloud ↓");
    $('save').lastElementChild.removeAttribute('download');
    info("Track ready. Your WAV includes the test ID and height. Share only public data.");
  }catch(e){info(e.message)}
};
$('handle').oninput=()=>{reset();updateName()};
window.addEventListener('hashchange',()=>{if(location.hash.startsWith('#name=')){reset();fromWallet()}});
reset();fromWallet();

function publicTrack(value){
  const m=/^https:\/\/(?:www\.)?soundcloud\.com\/([a-z0-9_-]+)\/([a-z0-9_-]+)\/?$/i.exec(value.trim());
  if(!m||/^(sets|discover|upload|you|search|settings|stream|pages|stations|charts)$/i.test(m[1])||/^s-/i.test(m[2]))
    throw Error("Use a public soundcloud.com/artist/track link without query parameters or secret tokens.");
  return 'https://soundcloud.com/'+m[1]+'/'+m[2];
}
$('listen').onclick=()=>{
  try{
    const url=publicTrack($('scurl').value);
    const frame=document.createElement('iframe');
    frame.title="SoundCloud track player";frame.referrerPolicy="no-referrer";
    frame.src="https://w.soundcloud.com/player/?url="+encodeURIComponent(url)+"&auto_play=false&show_user=true&color=%2300a28c";
    audio.pause();$('player').replaceChildren(frame);
    $('scstatus').textContent="If the player is unavailable, check the track’s embedding permissions.";
  }catch(e){$('player').replaceChildren();$('scstatus').textContent=e.message}
};
$('unload').onclick=()=>{$('player').replaceChildren();$('scurl').value='';$('scstatus').textContent=''};

function clearAnnouncement(){
  $('announcement').hidden=true;$('broadcast').value='';$('keymsg').textContent='';
}
function identityBytes(text){
  const pem=/^-----BEGIN PUBLIC KEY-----\r?\n([a-zA-Z0-9+/=\r\n]+)\r?\n-----END PUBLIC KEY-----$/.exec(text.trim());
  if(!pem)throw Error("Choose a PUBLIC KEY PEM. Private keys are never accepted.");
  const body=pem[1].replace(/[\r\n]/g,'');
  const der=Uint8Array.from(atob(body),c=>c.charCodeAt(0));
  if(der.length!==1974||hex(der.slice(0,22))!=='308207b2300b0609608648016503040312038207a100')
    throw Error("Only ML-DSA-65 public identity keys in SPKI format are supported.");
  return der;
}
$('pubfile').onchange=clearAnnouncement;
$('prepare').onclick=async()=>{
  clearAnnouncement();
  try{
    const label=profileName($('handle').value),raw=current(),f=$('pubfile').files[0];
    if(!label)throw Error('Set your public username in Studio first.');
    if(!f||f.size>3500)throw Error('Select an ML-DSA-65 public key PEM.');
    const der=identityBytes(await f.text());
    const fingerprint=hex(new Uint8Array(await crypto.subtle.digest('SHA-256',der)));
    if(f!==$('pubfile').files[0]||profileName($('handle').value)!==label||hex(raw)!==hex(current()))return;
    const key=btoa(String.fromCharCode(...der));
    $('broadcast').value=['My.Qoin public identity v1 (unverified)',label,'ML-DSA-65 SPKI SHA-256 '+fingerprint,'QLC2 '+hex(raw),'Public key (SPKI Base64) '+key].join('\n');
    $('announcement').hidden=false;
    $('keymsg').textContent='Review the public fields. Copy and paste into your SoundCloud track description to publish.';
  }catch(e){$('keymsg').textContent=e.message}
};
$('copy').onclick=async()=>{
  if($('announcement').hidden)return;
  try{
    await navigator.clipboard.writeText($('broadcast').value);
    $('keymsg').textContent='Copied. Nothing was posted.';
  }catch(e){$('broadcast').select();$('keymsg').textContent='Copy the selected description manually.'}
};

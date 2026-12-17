"use strict";
const $=id=>document.getElementById(id),audio=new Audio();
const hex=bytes=>Array.from(bytes,n=>n.toString(16).padStart(2,'0')).join('');
const hz=()=>Number($('carrier').value);
const current=()=>recipe($('bid').value,$('height').value,hz());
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
    const params=new URLSearchParams(fragment);
    const label=profileName(params.get('name'));
    const carrier=Number(params.get('hz'));
    if(carriers.includes(carrier))$('carrier').value=String(carrier);
    if(/^[0-9a-f]{64}$/.test(params.get('profile')||'')){
      $('bid').value=params.get('profile');$('height').value='0';
    }else{
      $('bid').value=hex(crypto.getRandomValues(new Uint8Array(32)));$('height').value='0';
    }
    reset();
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
    $('phases').hidden=hz()===0;
    if(hz()){
      $('notes').textContent='Delta preview · '+hz()+' Hz left / '+(hz()+4)+' Hz right';
      return;
    }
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
    if(![48,49].includes(f.size))throw Error("Choose a QLC2 or QLC3 recipe.");
    const buf=await f.arrayBuffer(),raw=new Uint8Array(buf);
    const id=hex(raw.slice(12,44)),height=new DataView(buf).getBigUint64(4,true).toString();
    const frequency=raw.length===49?carriers[raw[44]]:0;
    if(frequency===undefined||hex(recipe(id,height,frequency))!==hex(raw))throw Error("Damaged or unsupported recipe.");
    $('carrier').value=String(frequency);$('bid').value=id;$('height').value=height;reset();info("Recipe loaded. Weave to restore your track.");
  }catch(err){info(err.message)}
};
$('weave').onclick=()=>{
  reset();
  try{
    const raw=current(),name=profileName($('handle').value)||'QoinWave-'+$('height').value+'-'+hex(raw.slice(12,18));
    link(url(raw,'application/octet-stream'),name+'.qlc',hz()?'Save QLC3 · 49 B':'Save QLC2 · 48 B');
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
$('carrier').onchange=reset;
const storageName='qoin-studio-public-profile-v1';
function applyProfile(p){
  if(!p||p.format!=='my.qoin-local-genesis-v1'||p.network!=='offline-preview'||
     typeof p.handle!=='string'||!p.handle||profileName(p.handle)!==p.handle||
     !carriers.includes(p.carrier_hz)||typeof p.profile_id!=='string'||
     !/^[0-9a-f]{64}$/.test(p.profile_id)||p.height!==0||p.spending_enabled!==false)
    throw Error('Choose a public Qoin.me preview profile.');
  $('bid').value=p.profile_id;$('height').value='0';$('handle').value=p.handle;
  $('carrier').value=String(p.carrier_hz);
  updateName();reset();
  $('account').textContent=p.handle+' · '+p.carrier_hz+' Hz · Offline genesis preview · 0 QOIN · Spending disabled';
}
$('saveprofile').onclick=()=>{
  try{
    const handle=profileName($('handle').value);
    if(!handle||!hz())throw Error('Choose a name and Solfeggio carrier.');
    const last=JSON.parse(localStorage.getItem(storageName)||'null');
    if(last&&last.handle!==handle&&!confirm('Replace the public profile saved in this browser?'))return;
    const id=$('height').value==='0'?$('bid').value.toLowerCase():
      (last?.handle===handle?last.profile_id:hex(crypto.getRandomValues(new Uint8Array(32))));
    const p={format:'my.qoin-local-genesis-v1',handle,carrier_hz:hz(),profile_id:id,
      network:'offline-preview',height:0,balance_atoms:'0',spending_enabled:false};
    applyProfile(p);
    localStorage.setItem(storageName,JSON.stringify(p));
    info("Saved in this browser. No keys were created.");
  }catch(e){info(e.message)}
};
$('openprofile').onclick=()=>$('profilefile').click();
$('profilefile').onchange=async e=>{
  const f=e.target.files[0];e.target.value='';if(!f)return;
  try{
    if(f.size>2048)throw Error();
    applyProfile(JSON.parse(await f.text()));
    info('Profile loaded. Save locally to reuse it.');
  }catch(e){info('Choose a public Qoin.me preview profile JSON file.')}
};
try{
  const p=localStorage.getItem(storageName);
  if(p&&!location.hash.startsWith('#name='))applyProfile(JSON.parse(p));
}catch(e){/* Storage may be unavailable in a private tab. */}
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
    $('broadcast').value=['My.Qoin public identity v1 (unverified)',label,'ML-DSA-65 SPKI SHA-256 '+fingerprint,(hz()?'QLC3 ':'QLC2 ')+hex(raw),'Public key (SPKI Base64) '+key].join('\n');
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

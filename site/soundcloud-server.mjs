// Server-side adapter only. Never bundle in the studio or Android client.
// The host must keep each state-bound session private, expiring and single-use.
const secure = 'https://secure.soundcloud.com/';
const base64url = bytes => btoa(String.fromCharCode(...bytes)).replaceAll('+','-')
  .replaceAll('/','_').replace(/=+$/,'');
const random = () => base64url(crypto.getRandomValues(new Uint8Array(32)));

export async function begin(clientId, callback) {
  if (!clientId || new URL(callback).protocol !== 'https:') throw Error('Missing registration');
  const verifier = random(), state = random();
  const digest = await crypto.subtle.digest('SHA-256',new TextEncoder().encode(verifier));
  const query = new URLSearchParams({client_id:clientId,redirect_uri:callback,
    response_type:'code',code_challenge:base64url(new Uint8Array(digest)),code_challenge_method:'S256',state});
  return {location:secure+'authorize?'+query,session:{clientId,callback,verifier,state,expires:Date.now()+300000}};
}

export async function exchange(session, query, secret, request=fetch) {
  if (!secret || !session || session.used || session.expires<=Date.now() ||
      query.get('state')!==session.state || !query.get('code')) throw Error('Rejected callback');
  session.used=true;
  const body = new URLSearchParams({grant_type:'authorization_code',client_id:session.clientId,
    client_secret:secret,redirect_uri:session.callback,code_verifier:session.verifier,code:query.get('code')});
  const response=await request(secure+'oauth/token',{method:'POST',body,redirect:'error'});
  if(!response.ok)throw Error('SoundCloud authorization failed');
  const token=(await response.json()).access_token;
  if(typeof token!=='string'||!token)throw Error('Missing authorization');
  return token;
}

// Only invoke from an authenticated, CSRF-protected per-track confirmation.
// Take the name from the confirmed public label, never from a wallet keyring.
export async function uploadPrivate(token, handle, wav, confirmed, request=fetch) {
  if(!token || confirmed!==true || !/^[a-z0-9](?:[a-z0-9-]{0,30}[a-z0-9])?$/.test(handle))
    throw Error('Missing upload consent or invalid handle');
  if(!(wav instanceof Blob) || wav.size!==57600044 || wav.type!=='audio/wav')
    throw Error('Expected five-minute studio WAV');
  const title=handle+'.qoin.me';
  const body=new FormData();
  body.set('track[title]',title);
  body.set('track[sharing]','private');
  body.set('track[asset_data]',wav,title+'.wav');
  const response=await request('https://api.soundcloud.com/tracks',{method:'POST',
    headers:{Authorization:'OAuth '+token},body,redirect:'error'});
  if(!response.ok)throw Error('Upload failed. Check your account before retrying.');
  const {urn,id}=await response.json();
  return {urn,id};
}

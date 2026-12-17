import assert from 'node:assert/strict';
import {begin,exchange,uploadPrivate} from '../site/soundcloud-server.mjs';
import codec from '../site/codec.js';
const {location,session}=await begin('test','https://example.invalid/cb');
const query=new URL(location).searchParams;
assert.equal(query.get('code_challenge_method'),'S256');
const callback=new URLSearchParams({code:'test',state:'incorrect'});
const tokenMock=async(url,init)=>{
  assert.equal(url,'https://secure.soundcloud.com/oauth/token');
  assert.equal(init.body.get('code_verifier'),session.verifier);
  return Response.json({access_token:'fake'});
};
await assert.rejects(exchange(session,callback,'test',tokenMock));
callback.set('state',session.state);
const token=await exchange(session,callback,'test',tokenMock);
await assert.rejects(exchange(session,callback,'test',tokenMock));
const wav=new Blob([codec.render(codec.recipe('0'.repeat(64),'1'))],{type:'audio/wav'});
await assert.rejects(uploadPrivate(token,'sample',wav,false,tokenMock));
await uploadPrivate(token,'sample',wav,true,async(url,{body,headers})=>{
  assert.equal(url,'https://api.soundcloud.com/tracks');
  assert.equal(headers.Authorization,'OAuth fake');
  assert.equal(body.get('track[asset_data]').name,'sample.qoin.me.wav');
  assert.equal(body.get('track[sharing]'),'private');
  assert.equal(body.get('track[title]'),'sample.qoin.me');
  assert.equal([...body.keys()].length,3);
  return Response.json({id:1});
});

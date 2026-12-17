// Standalone, public audio only. No keys or signatures.
const ascii=s=>Uint8Array.from(s,c=>c.charCodeAt(0));
function shake(raw){
  const input=new Uint8Array(136),domain=ascii("FINUX-QOIN-WAVE-v1");
  input.set(domain);input.set(raw.slice(0,44),domain.length);
  input[domain.length+44]=31;input[135]=128;
  const view=new DataView(input.buffer);
  const a=Array.from({length:25},(_,i)=>i<17?view.getBigUint64(i*8,true):0n);
  const rot=(x,n)=>BigInt.asUintN(64,(x<<BigInt(n))|(x>>BigInt(64-n)));
  const shift=[0,1,62,28,27,36,44,6,55,20,3,10,43,25,39,41,45,15,21,8,18,2,61,56,14];
  for(const rc of "1 8082 800000000000808a 8000000080008000 808b 80000001 8000000080008081 8000000000008009 8a 88 80008009 8000000a 8000808b 800000000000008b 8000000000008089 8000000000008003 8000000000008002 8000000000000080 800a 800000008000000a 8000000080008081 8000000000008080 80000001 8000000080008008".split(" ")){
    const c=Array.from({length:5},(_,i)=>a[i]^a[i+5]^a[i+10]^a[i+15]^a[i+20]);
    const b=[];
    for(let i=0;i<25;i++){
      const x=i%5,y=Math.floor(i/5);
      b[y+5*((2*x+3*y)%5)]=rot(a[i]^c[(x+4)%5]^rot(c[(x+1)%5],1),shift[i]);
    }
    for(let i=0;i<25;i++){
      const j=i-i%5;
      a[i]=b[i]^((~b[j+(i+1)%5])&b[j+(i+2)%5]);
    }
    a[0]^=BigInt('0x'+rc);
  }
  for(let i=0;i<17;i++)view.setBigUint64(8*i,a[i],true);
  return input;
}
const carriers=[174,285,396,417,528,639,741,852,963];
function recipe(id,height,hz=0){
  if(hz!==0&&!carriers.includes(hz))throw Error("Unknown Solfeggio frequency");
  if(!/^[a-f0-9]{64}$/i.test(id)||!/^\d{1,20}$/.test(height)||BigInt(height)>=2n**64n)
    throw Error("Use 64 hexadecimal digits and an unsigned 64-bit height.");
  const raw=new Uint8Array(hz?49:48),v=new DataView(raw.buffer);
  raw.set(ascii(hz?'QLC3':'QLC2')); if(hz)raw[44]=carriers.indexOf(hz); v.setBigUint64(4,BigInt(height),true);
  raw.set(id.match(/../g).map(s=>parseInt(s,16)),12);
  let crc=-1;
  for(const byte of raw.slice(0,-4)){
    crc^=byte;
    for(let j=0;j<8;j++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);
  }
  v.setUint32(raw.length-4,~crc,true);
  return raw;
}
function tones(raw){
  const hz=[174,285,396,417,528,639,741,852,963];
  const list=Array.from(shake(raw)).filter(n=>n<252).slice(0,20).map(n=>hz[n%9]);
  if(list.length!==20)throw Error('Insufficient tone stream');
  return list;
}
function render(raw,seconds=300){
  const q=[0,50,101,151,201,251,302,352,402,452,502,553,603,653,703,753,803,853,903,953,1003,1053,1102,1152,1202,1252,1301,1351,1401,1450,1499,1549,1598,1647,1697,1746,1795,1844,1893,1942,1990,2039,2088,2136,2185,2233,2282,2330,2378,2426,2474,2522,2570,2617,2665,2712,2760,2807,2854,2901,2948,2995,3042,3088,3135,3181,3228,3274,3320,3366,3411,3457,3503,3548,3593,3638,3683,3728,3773,3817,3862,3906,3950,3994,4038,4081,4125,4168,4212,4255,4297,4340,4383,4425,4467,4509,4551,4593,4634,4676,4717,4758,4799,4840,4880,4920,4960,5000,5040,5080,5119,5158,5197,5236,5274,5313,5351,5389,5427,5464,5501,5539,5575,5612,5649,5685,5721,5757,5793,5828,5863,5898,5933,5968,6002,6036,6070,6104,6137,6170,6203,6236,6268,6300,6333,6364,6396,6427,6458,6489,6519,6550,6580,6610,6639,6669,6698,6726,6755,6783,6811,6839,6867,6894,6921,6948,6974,7001,7027,7052,7078,7103,7128,7152,7177,7201,7225,7248,7272,7295,7317,7340,7362,7384,7405,7427,7448,7469,7489,7509,7529,7549,7568,7588,7606,7625,7643,7661,7679,7696,7713,7730,7746,7763,7779,7794,7809,7825,7839,7854,7868,7882,7895,7909,7921,7934,7946,7959,7970,7982,7993,8004,8014,8025,8035,8044,8054,8063,8071,8080,8088,8096,8103,8111,8117,8124,8130,8136,8142,8147,8153,8157,8162,8166,8170,8173,8177,8180,8182,8184,8186,8188,8190,8191,8191,8192,8192];
  const half=q.slice(0,-1).concat(q.slice(1).reverse());
  const sine=half.concat(half.map(x=>-x));
  const buf=new Uint8Array(44+192000*seconds),v=new DataView(buf.buffer);
  buf.set(ascii('RIFF'));buf.set(ascii('WAVEfmt '),8);buf.set(ascii('data'),36);
  for(const [off,val] of [[4,buf.length-8],[16,16],[24,48000],[28,192000],[40,buf.length-44]])v.setUint32(off,val,true);
  for(const [off,val] of [[20,1],[22,2],[32,4],[34,16]])v.setUint16(off,val,true);
  if(raw.length===49){
    const carrier=carriers[raw[44]];
    if(!carrier)throw Error("Invalid carrier");
    const lut=new Int16Array(262144);
    for(let j=0;j<lut.length;j++){
      const i=j>>>8,k=j&255;
      lut[j]=(sine[i]*(256-k)+sine[(i+1)&1023]*k)>>8;
    }
    const left=new Int16Array(48000);
    for(let i=0;i<48000;i++)left[i]=lut[Math.floor(i*carrier*262144/48000)%262144];
    for(let s=0;s<seconds;s++){
      const step=(carrier*100+[400,1111,783][Math.floor(s/100)])*262144;
      const start=(s%100)*48000;
      for(let i=0;i<48000;i++){
        let l=left[i],r=lut[Math.floor((start+i)*step/4800000)%262144];
        if(s===0||s===seconds-1){
          const gain=s===0?i:47999-i;
          l=Math.floor(l*gain/48000);r=Math.floor(r*gain/48000);
        }
        const pos=44+4*(s*48000+i);
        v.setInt16(pos,l,true);v.setInt16(pos+2,r,true);
      }
    }
  }else{
  const notes=tones(raw);
  for(let s=0;s<seconds;s+=30){
    const at=44+192000*s,left=notes[s/15],right=notes[s/15+1];
    for(let i=0;i<48000;i++){
      v.setInt16(at+i*4,sine[Math.floor(i*left*1024/48000)%1024],true);
      v.setInt16(at+i*4+2,sine[Math.floor(i*right*1024/48000)%1024],true);
    }
    for(let t=1;t<30&&s+t<seconds;t++)buf.copyWithin(at+192000*t,at,at+192000);
  }
  }
  for(let i=0;i<raw.length*24;i++){
    const bit=raw[Math.floor(i/24)]>>(Math.floor(i/3)%8)&1;
    buf[44+4*i]=(buf[44+4*i]&254)|bit;
  }
  return buf;
}
if(typeof module!=='undefined')module.exports={recipe,tones,render,shake};
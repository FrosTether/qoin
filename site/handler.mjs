export default {fetch(request){
  const p=new URL(request.url).pathname;
  if(!['GET','HEAD'].includes(request.method))return new Response(null,{status:405,headers:{Allow:'GET, HEAD'}});
  const path=p==='/index.html'?'/':p;
  if(!Object.hasOwn(files,path))return new Response('Not found',{status:404});
  return new Response(request.method==='HEAD'?null:files[path],{headers:{
    'Content-Type':path==='/'?'text/html; charset=utf-8':'text/javascript; charset=utf-8',
    'Cache-Control':'no-cache','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY',
    'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; media-src blob:; frame-src https://w.soundcloud.com; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    'Referrer-Policy':'no-referrer','Permissions-Policy':'camera=(), microphone=(), geolocation=()'
  }});
}};
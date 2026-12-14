import {spawn} from 'node:child_process';
const python=process.env.COIN_PYTHON ?? "python3";
let active=0;
export async function voucherAPI(req,res,body) {
  const fail=code=>{res.writeHead(code);res.end();};
  if(req.method!=='POST'||req.headers.origin!=='http://'+req.headers.host||req.headers['content-type']!=='application/json') return fail(403);
  let data;
  try { data=JSON.parse(body); } catch { return fail(400); }
  const {records,preview,page=0}=data||{};
  if(!Array.isArray(records)||!records.length||records.length>2000||
    !records.every(r=>r&&Number.isSafeInteger(r.coin)&&r.coin>0&&
      Number.isSafeInteger(r.count)&&r.count>0&&typeof r.name==='string'&&r.name.trim()&&r.name.length<=200))return fail(400);
  const total=records.reduce((n,r)=>n+r.count,0);
  if(total>2000||!Number.isInteger(page)||page<0||page>=Math.ceil(total/8))return fail(400);
  if(active>=2) return fail(503);
  active++;
  const child=spawn(python,['tickets.py'],{timeout:60000});
  const output=[];
  child.stdout.on('data',chunk=>output.push(chunk));
  child.stderr.resume();
  child.on('error',console.error);
  child.stdin.on('error',()=>{});
  child.stdin.end(JSON.stringify({records,preview,page}));
  child.on('close',code=>{
    active--;
    if(code!==0||!output.length) return fail(500);
    res.setHeader('Content-Type',preview?'image/png':'application/pdf');
    res.setHeader('Cache-Control','no-store');
    res.end(Buffer.concat(output));
  });
}

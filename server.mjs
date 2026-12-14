import {voucherAPI} from "./voucher-api.mjs";
import http from 'node:http';
import fs from 'node:fs';
import worker from './dist/server/index.js';
import {openDB} from './database.mjs';
const hosted=process.env.RENDER==='true';
const dir=process.env.DATA_DIR || './data';
if(hosted && (dir!=='/var/data' || !fs.readFileSync('/proc/self/mountinfo','utf8').split('\n').some(line=>line.split(' ')[4]===dir))) {
  throw new Error('Mount a persistent disk at /var/data and set DATA_DIR=/var/data');
}
const DB=openDB(dir);
http.createServer(async(req,res)=>{
  try{
    if(req.url==='/healthz'){ DB.prepare('SELECT 1').all(); return res.end('ok'); }
    const url=new URL((hosted?'https':'http')+'://'+req.headers.host+req.url);
    const chunks=[];
    let size=0;
    for await(const chunk of req){
      if((size+=chunk.length)>524288){res.writeHead(413);return res.end();}
      chunks.push(chunk);
    }
    if(url.pathname==="/api/vouchers") return voucherAPI(req,res,Buffer.concat(chunks));
    const response=await worker.fetch(new Request(url,{method:req.method,headers:req.headers,
      body:req.method==='POST'?Buffer.concat(chunks):undefined}),{DB});
    res.writeHead(response.status,{'X-Frame-Options':'DENY',...Object.fromEntries(response.headers)});
    res.end(Buffer.from(await response.arrayBuffer()));
  }catch(e){console.error(e.message);res.writeHead(500);res.end();}
}).listen(Number(process.env.PORT||10000),hosted?'0.0.0.0':'127.0.0.1');

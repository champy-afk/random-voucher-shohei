import {DatabaseSync} from 'node:sqlite';
import fs from 'node:fs';
import path from 'node:path';
export function openDB(dir){
  fs.mkdirSync(dir,{recursive:true});
  const db=new DatabaseSync(path.join(dir,'shohei.sqlite'));
  const atomic=fn=>{
    db.exec('BEGIN IMMEDIATE');
    try {const result=fn(); db.exec('COMMIT'); return result;}
    catch(e){db.exec('ROLLBACK'); throw e;}
  };
  atomic(()=>{
    if(db.prepare('PRAGMA user_version').get().user_version) return;
    db.exec(fs.readFileSync('drizzle/0000_manual_rules.sql','utf8'));
    const insert=db.prepare('INSERT INTO manual_rules(card_key,name,active) VALUES(?,?,?)');
    for(const row of JSON.parse(fs.readFileSync('seed.json','utf8'))) insert.run(row.card_key,row.name,row.active);
    db.exec('PRAGMA user_version=1');
  });
  return {
    prepare(sql){
      const q=db.prepare(sql);
      return {all:()=>({results:q.all()}),bind:value=>({all:()=>q.run(value)})};
    },
    batch:queries=>atomic(()=>queries.map(q=>q.all())),
    close:()=>db.close()
  };
}

#!/usr/bin/env node
'use strict';
const {spawnSync}=require('child_process');
const path=require('path');
function emit(o,c=1){process.stdout.write(JSON.stringify(o)+'\n');process.exit(c)}
const backend=path.resolve(__dirname,'../lib/workbook-backend.py');
const r=spawnSync('python3',[backend,...process.argv.slice(2)],{encoding:'utf8',stdio:['ignore','pipe','pipe']});
if(r.error) emit({ok:false,code:'BACKEND_START_FAILED',message:r.error.message,errors:[{code:'BACKEND_START_FAILED'}]});
const lines=String(r.stdout||'').trim().split(/\r?\n/).filter(Boolean);
if(lines.length!==1){emit({ok:false,code:'BACKEND_PROTOCOL_ERROR',message:'backend must emit exactly one JSON value',errors:[{code:'BACKEND_PROTOCOL_ERROR'}]});}
try{JSON.parse(lines[0]);}catch(e){emit({ok:false,code:'BACKEND_PROTOCOL_ERROR',message:'backend emitted invalid JSON',errors:[{code:'BACKEND_PROTOCOL_ERROR'}]});}
process.stdout.write(lines[0]+'\n');process.exit(Number.isInteger(r.status)?r.status:1);

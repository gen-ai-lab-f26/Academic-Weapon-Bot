import test from 'node:test';
import assert from 'node:assert/strict';
import {BlobStore,mutate} from '../lib/store.mjs';
test('private blob conditional writes request uncompressed fresh object ETags',async()=>{
 let value={counter:0},version=1,requests=0;
 const store=new BlobStore(async(path,options)=>{requests++;assert.equal(options.useCache,false);assert.equal(options.headers['accept-encoding'],'identity');return {stream:new Response(JSON.stringify(value)).body,blob:{etag:'"v'+version+'"'}};},async(path,body,options)=>{assert.equal(options.ifMatch,'"v'+version+'"');assert.equal(options.allowOverwrite,true);value=JSON.parse(body);version++;return {etag:'"v'+version+'"'};});
 await mutate(store,'fixture.json',row=>({...row,counter:row.counter+1}));
 await mutate(store,'fixture.json',row=>({...row,counter:row.counter+1}));assert.equal(value.counter,2);assert.equal(requests,2);
 const weak=new BlobStore(async()=>({stream:new Response('{}').body,blob:{etag:'W/"compressed"'}}));await assert.rejects(()=>weak.read('fixture.json'),/non-writeable version/);
});

import {get,put,BlobPreconditionFailedError} from '@vercel/blob';
import {AppError} from './core.mjs';
export class BlobStore{
 constructor(readBlob=get,writeBlob=put){this.readBlob=readBlob;this.writeBlob=writeBlob;}
 async read(path){const r=await this.readBlob(path,{access:'private',useCache:false,headers:{'accept-encoding':'identity','cache-control':'no-cache'}});if(!r)return null;if(!r.blob.etag||r.blob.etag.startsWith('W/'))throw new AppError('Storage returned a non-writeable version. Retry status before changing reminders.',503);return {data:JSON.parse(await new Response(r.stream).text()),etag:r.blob.etag};}
 async write(path,data,etag){try{const r=await this.writeBlob(path,JSON.stringify(data),{access:'private',addRandomSuffix:false,allowOverwrite:!!etag,...(etag?{ifMatch:etag}:{}),contentType:'application/json',cacheControlMaxAge:60});return r.etag;}catch(e){if(e instanceof BlobPreconditionFailedError||(!etag&&await this.read(path)))throw new AppError('Concurrent update; retry safely.',409);throw e;}}
}
export async function mutate(store,path,fn){for(let n=0;n<4;n++){const row=await store.read(path);const data=fn(row?.data?structuredClone(row.data):null);try{await store.write(path,data,row?.etag);return data;}catch(e){if(e.status!==409||n===3)throw e;await new Promise(resolve=>setTimeout(resolve,50*(n+1)));}}}

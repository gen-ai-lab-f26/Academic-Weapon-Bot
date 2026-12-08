import {get,put,BlobPreconditionFailedError} from '@vercel/blob';
import {AppError} from './core.mjs';
export class BlobStore{
 async read(path){const r=await get(path,{access:'private',useCache:false});if(!r)return null;return {data:JSON.parse(await new Response(r.stream).text()),etag:r.blob.etag};}
 async write(path,data,etag){try{const r=await put(path,JSON.stringify(data),{access:'private',addRandomSuffix:false,allowOverwrite:!!etag,...(etag?{ifMatch:etag}:{}),contentType:'application/json',cacheControlMaxAge:60});return r.etag;}catch(e){if(e instanceof BlobPreconditionFailedError||(!etag&&await this.read(path)))throw new AppError('Concurrent update; retry safely.',409);throw e;}}
}
export async function mutate(store,path,fn){for(let n=0;n<4;n++){const row=await store.read(path);const data=fn(row?.data?structuredClone(row.data):null);try{await store.write(path,data,row?.etag);return data;}catch(e){if(e.status!==409||n===3)throw e;}}}

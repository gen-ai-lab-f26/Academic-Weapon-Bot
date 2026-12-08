import {ready} from '../../../lib/provider.mjs';
export const dynamic='force-dynamic';
export function GET(){return Response.json({service:'Academic Weapon reminders',sender_configured:ready(),storage_configured:!!(process.env.BLOB_READ_WRITE_TOKEN||process.env.BLOB_STORE_ID),scheduler:'durable_workflow'},{headers:{'Cache-Control':'no-store'}});}

import {BlobStore} from './store.mjs';
import {MailProvider} from './provider.mjs';
import {ReminderService} from './service.mjs';
export const service=()=>new ReminderService(new BlobStore(),new MailProvider());

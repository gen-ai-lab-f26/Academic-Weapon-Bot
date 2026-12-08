import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const manifest=JSON.parse(readFileSync('app/.well-known/workflow/v1/manifest.json','utf8'));
const steps=Object.values(manifest.steps).flatMap(group=>Object.values(group).map(s=>s.stepId));
for(const name of ['plan','send','recordRun','receipt'])assert(steps.includes('step//./workflows/reminders//'+name),'Missing deployed workflow step: '+name);
for(const name of ['reminders','delayedTest'])assert(manifest.workflows['workflows/reminders.js']?.[name],'Missing workflow: '+name);
console.log('Workflow build check: both workflows and all four application steps registered.');

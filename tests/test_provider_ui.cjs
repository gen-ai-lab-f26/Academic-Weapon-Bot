// Exercise provider readiness UI without a browser or external API calls.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('academic_assistant/static/app.js','utf8');
const start=source.indexOf('function renderProviderConnection(){');
const end=source.indexOf('function openClassInfo(',start);
const nodes={};
const node=id=>nodes[id]||(nodes[id]={value:'openai',textContent:'',disabled:false,classList:{toggle(){}}});
const context={state:{providers:{openai:false,claude:false},provider_connections:{}},$:node};
vm.createContext(context);vm.runInContext(source.slice(start,end),context);
context.renderProviderConnection();
assert.equal(node('chat-send').disabled,false);
assert.equal(node('open-web-search').disabled,true);
assert.equal(node('chat-send').textContent,'Set up AI →');
assert.match(node('chat-connection').textContent,/not connected on this Mac/);
assert.match(node('provider-account-status').textContent,/masked field may be browser autofill/);
context.state.providers.openai=true;
context.state.provider_connections.openai={key_present:true,configured:true,billing_label:'Team demo account'};
context.renderProviderConnection();
assert.equal(node('chat-send').disabled,false);
assert.match(node('chat-connection').textContent,/owner not verified/);
assert.match(node('chat-consent-label').textContent,/OpenAI/);
assert.match(node('provider-account-status').textContent,/never displays the saved key/);
node('chat-provider').value='claude';
context.state.provider_connections.claude={key_present:true,dependency_ready:false};
context.renderProviderConnection();
assert.equal(node('chat-send').disabled,false);
assert.match(node('chat-connection').textContent,/library is missing/);
console.log('Provider readiness UI checks passed.');

context.state.ai_preferences={enabled:false};context.renderProviderConnection();assert.equal(node('chat-send').textContent,'Turn on AI →');assert.equal(node('open-web-search').disabled,true);

node('chat-access').value='sources';context.renderProviderConnection();assert.equal(node('chat-send').textContent,'Find sources ↑');assert.equal(node('chat-consent').disabled,true);assert.equal(node('open-web-search').disabled,true);assert.match(node('chat-connection').textContent,/No key, no AI generation/);
node('chat-access').value='ai';context.renderProviderConnection();assert.equal(node('chat-consent').disabled,false);

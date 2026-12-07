// richText renders **bold** as <strong> using text nodes only.
const fs = require('fs');
const src = fs.readFileSync('academic_assistant/static/app.js', 'utf8');
const start = src.indexOf('function richText(');
const end = src.indexOf('function renderMessages(');
const body = src.slice(start, end);
class Node { constructor(tag){ this.tag=tag; this.children=[]; this.textContent=''; } append(...c){ this.children.push(...c); } replaceChildren(){ this.children=[]; } }
global.document = { createElement: t => new Node(t), createTextNode: t => ({ tag: '#text', text: t }) };
const el = (tag, cls, text) => { const n = new Node(tag); n.textContent = text; return n; };
const richText = new Function('el', 'document', body + '; return richText;')(el, global.document);
const p = richText('Due **December 7 at 11 PM**, not <b>x</b>.');
const kinds = p.children.map(c => c.tag);
if (JSON.stringify(kinds) !== JSON.stringify(['#text', 'strong', '#text'])) throw new Error('bad structure ' + kinds);
if (p.children[1].textContent !== 'December 7 at 11 PM') throw new Error('bad bold text');
if (!p.children[2].text.includes('<b>x</b>')) throw new Error('HTML must stay literal text');
console.log('Rich text checks passed.');

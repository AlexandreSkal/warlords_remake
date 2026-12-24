#!/usr/bin/env node
// A stand-in for the Orca command in tests: writes down each call beside itself
// and answers from state.json.
const fs = require('node:fs');
const args = process.argv.slice(2);
const file = __dirname + '/state.json';
fs.appendFileSync(__dirname + '/calls.jsonl', JSON.stringify(args) + '\n');
const state = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : { agents: [] };
if (state.down) process.exit(1);
let result = {};
if (args[1] === 'launch') {
  const id = 'chat-' + (state.agents.length + 1);
  state.agents.push({ orcaSessionId: id, state: 'working', lastAssistantMessage: 'Working on it' });
  fs.writeFileSync(file, JSON.stringify(state));
  result = { outcome: { kind: 'structured', sessionId: id } };
} else if (args[1] === 'list') result = { agents: state.agents };
else if (args[1] === 'read') {
  result = { entries: [{ kind: 'message', role: 'user', text: 'prompt' }, { kind: 'message', role: 'assistant', text: 'All of it' }] };
}
console.log(JSON.stringify({ ok: true, result }));

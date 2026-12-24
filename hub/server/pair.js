#!/usr/bin/env node
// Prints a code that lets one phone or notebook start Claude runs from the Hub.
const origin = 'http://127.0.0.1:' + (process.env.HUB_PORT ?? 5173);
const response = await fetch(origin + '/api/devices/code', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
const answer = await response.json();
if (!response.ok) {
  console.error(answer.error);
  process.exitCode = 1;
} else console.log('Code: ' + answer.code.replace(/(\d{4})(\d{4})/, '$1 $2') + '\nType it in the Hub, Art > Flow. It works once, for ' + answer.minutes + ' minutes.');

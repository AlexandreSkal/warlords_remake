#!/usr/bin/env node
// Stands in for Blender in tests: writes a one-dot PNG and what it was asked (T534).
const { appendFileSync, readFileSync, writeFileSync } = require('node:fs');
const job = JSON.parse(readFileSync(process.argv[process.argv.indexOf('--job') + 1], 'utf8'));
readFileSync(job.source);
if (process.env.FAKE_BLENDER_LOG) appendFileSync(process.env.FAKE_BLENDER_LOG, JSON.stringify(job) + '\n');
writeFileSync(job.out, Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64'));

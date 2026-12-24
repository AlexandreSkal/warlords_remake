#!/usr/bin/env node
// Stands in for the Python voice tool in tests: copies each line (T267).
const { copyFileSync, readFileSync } = require('node:fs');
const job = JSON.parse(readFileSync(process.argv[3], 'utf8'));
if (job.recipe.throat !== .96) throw new Error('No recipe');
for (const line of job.lines) copyFileSync(line.from, line.to);

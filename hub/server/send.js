// Sends files, JSON and pages so the browser keeps what it has (T174): an ETag
// answers 304 when nothing changed, and text goes out compressed.
import { createHash } from 'node:crypto';
import { readFile, stat } from 'node:fs/promises';
import { promisify } from 'node:util';
import { brotliCompress, constants, gzip } from 'node:zlib';

const brotli = promisify(brotliCompress);
const gzipped = promisify(gzip);
const smallest = 1024;
const isText = type => /^(?:text\/|application\/(?:json|manifest\+json)|image\/svg)/.test(type);
const packed = new Map(); // file + encoding -> { tag, data }

export const revalidate = 'no-cache';
export const forever = 'public, max-age=31536000, immutable';
export const oneDay = 'public, max-age=86400';

export const statTag = ({ size, mtimeMs }) => '"' + size.toString(36) + '-' + Math.round(mtimeMs).toString(36) + '"';

// Proxies may weaken a tag, so W/ is ignored when comparing.
export function notModified(request, tag) {
  const known = request?.headers?.['if-none-match'];
  return Boolean(known) && known.split(',').some(entry => entry.trim().replace(/^W\//, '') === tag);
}

function encodingFor(request, type, size) {
  if (size < smallest || !isText(type)) return null;
  const accepted = request?.headers?.['accept-encoding'] ?? '';
  return /\bbr\b/.test(accepted) ? 'br' : /\bgzip\b/.test(accepted) ? 'gzip' : null;
}

const pack = (data, encoding, quality) => (encoding === 'br'
  ? brotli(data, { params: { [constants.BROTLI_PARAM_QUALITY]: quality } }) : gzipped(data));

function start(response, status, type, tag, cache, extra = {}) {
  response.writeHead(status, { 'Content-Type': type, 'X-Content-Type-Options': 'nosniff',
    'Cache-Control': cache, ETag: tag, ...(isText(type) ? { Vary: 'Accept-Encoding' } : {}), ...extra });
}

// For answers built in memory: JSON and pages.
export async function sendBody(response, status, type, text) {
  const request = response.req;
  const data = Buffer.from(text);
  const tag = '"' + createHash('sha1').update(data).digest('base64url') + '"';
  if (status === 200 && request?.method === 'GET' && notModified(request, tag)) {
    start(response, 304, type, tag, revalidate);
    return response.end();
  }
  const encoding = encodingFor(request, type, data.length);
  const body = encoding ? await pack(data, encoding, 4) : data;
  start(response, status, type, tag, revalidate, { 'Content-Length': body.length, ...(encoding ? { 'Content-Encoding': encoding } : {}) });
  response.end(body);
}

export async function sendFile(response, file, type, { status = 200, cache = revalidate } = {}) {
  const request = response.req;
  const tag = statTag(await stat(file));
  if (status === 200 && notModified(request, tag)) {
    start(response, 304, type, tag, cache);
    return response.end();
  }
  let data = await readFile(file);
  const encoding = encodingFor(request, type, data.length);
  if (encoding) {
    const key = encoding + ' ' + file;
    if (packed.get(key)?.tag !== tag) packed.set(key, { tag, data: await pack(data, encoding, 9) });
    ({ data } = packed.get(key));
  }
  start(response, status, type, tag, cache, { 'Content-Length': data.length, ...(encoding ? { 'Content-Encoding': encoding } : {}) });
  response.end(data);
}

'use strict';

// BLAKE3 (hash, 32-byte output) in pure JavaScript, so the bridge reader can name row digests the
// family way (`blake3:<64 hex>`) with no package install and no external binary.
//
// Implemented from the BLAKE3 specification: 64-byte blocks, 1024-byte chunks, a binary tree of
// chunk CVs (left subtree = largest power of two below the chunk count), 7 rounds per compression,
// flags CHUNK_START, CHUNK_END, PARENT, ROOT. Unkeyed hash mode only.
//
// Checked against the published vectors (empty string, "abc") and against the devkit's own
// `devkit-example hash` over inputs longer than one chunk (see pwa-reader.test.mjs and the run note).

const IV = new Uint32Array([
  0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
  0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
]);
const CHUNK_START = 1;
const CHUNK_END = 2;
const PARENT = 4;
const ROOT = 8;
const BLOCK_LEN = 64;
const CHUNK_LEN = 1024;
const PERMUTATION = [2, 6, 3, 10, 7, 0, 4, 13, 1, 11, 12, 5, 9, 14, 15, 8];

function rotr(x, n) {
  return (x >>> n) | (x << (32 - n));
}

function g(state, a, b, c, d, mx, my) {
  state[a] = (state[a] + state[b] + mx) >>> 0;
  state[d] = rotr(state[d] ^ state[a], 16);
  state[c] = (state[c] + state[d]) >>> 0;
  state[b] = rotr(state[b] ^ state[c], 12);
  state[a] = (state[a] + state[b] + my) >>> 0;
  state[d] = rotr(state[d] ^ state[a], 8);
  state[c] = (state[c] + state[d]) >>> 0;
  state[b] = rotr(state[b] ^ state[c], 7);
}

function round(state, m) {
  g(state, 0, 4, 8, 12, m[0], m[1]);
  g(state, 1, 5, 9, 13, m[2], m[3]);
  g(state, 2, 6, 10, 14, m[4], m[5]);
  g(state, 3, 7, 11, 15, m[6], m[7]);
  g(state, 0, 5, 10, 15, m[8], m[9]);
  g(state, 1, 6, 11, 12, m[10], m[11]);
  g(state, 2, 7, 8, 13, m[12], m[13]);
  g(state, 3, 4, 9, 14, m[14], m[15]);
}

function permute(m) {
  const out = new Array(16);
  for (let i = 0; i < 16; i += 1) out[i] = m[PERMUTATION[i]];
  return out;
}

// Returns 16 words: the first 8 are the new chaining value, the next 8 are the extended output for ROOT.
function compress(cv, blockWords, counter, blockLen, flags) {
  const state = new Uint32Array(16);
  for (let i = 0; i < 8; i += 1) state[i] = cv[i];
  state[8] = IV[0];
  state[9] = IV[1];
  state[10] = IV[2];
  state[11] = IV[3];
  state[12] = counter >>> 0;
  state[13] = Math.floor(counter / 0x100000000) >>> 0;
  state[14] = blockLen >>> 0;
  state[15] = flags >>> 0;
  let m = blockWords;
  for (let r = 0; r < 7; r += 1) {
    round(state, m);
    if (r < 6) m = permute(m);
  }
  const out = new Uint32Array(16);
  for (let i = 0; i < 8; i += 1) {
    out[i] = (state[i] ^ state[i + 8]) >>> 0;
    out[i + 8] = (state[i + 8] ^ cv[i]) >>> 0;
  }
  return out;
}

function wordsFromBytes(bytes, offset, length) {
  // Little-endian words of a block; bytes past `length` inside the block are ignored (zero).
  const words = new Array(16).fill(0);
  for (let i = 0; i < 16; i += 1) {
    let w = 0;
    for (let j = 3; j >= 0; j -= 1) {
      const at = offset + i * 4 + j;
      const value = at < offset + length ? bytes[at] : 0;
      w = (w << 8) | value;
    }
    words[i] = w >>> 0;
  }
  return words;
}

function chunkCV(chunk, chunkCounter, isRoot) {
  let cv = IV;
  const blocks = Math.max(1, Math.ceil(chunk.length / BLOCK_LEN));
  for (let b = 0; b < blocks; b += 1) {
    const start = b * BLOCK_LEN;
    const len = Math.min(BLOCK_LEN, chunk.length - start);
    let flags = 0;
    if (b === 0) flags |= CHUNK_START;
    if (b === blocks - 1) flags |= CHUNK_END;
    if (isRoot && b === blocks - 1) flags |= ROOT;
    const words = wordsFromBytes(chunk, start, len);
    const out = compress(cv, words, chunkCounter, len, flags);
    cv = out.subarray(0, 8);
  }
  return cv;
}

function parentCV(left, right, isRoot) {
  const words = new Array(16);
  for (let i = 0; i < 8; i += 1) {
    words[i] = left[i];
    words[i + 8] = right[i];
  }
  const out = compress(IV, words, 0, BLOCK_LEN, PARENT | (isRoot ? ROOT : 0));
  return out;
}

function bytesToHex(bytes) {
  let hex = '';
  for (let i = 0; i < bytes.length; i += 1) hex += bytes[i].toString(16).padStart(2, '0');
  return hex;
}

/** Raw 32-byte BLAKE3 digest of a Uint8Array. */
export function blake3Bytes(input) {
  const bytes = input instanceof Uint8Array ? input : new Uint8Array(Buffer.from(String(input), 'utf8'));
  const chunkCount = Math.max(1, Math.ceil(bytes.length / CHUNK_LEN));
  const chunkAt = (index) => bytes.subarray(index * CHUNK_LEN, Math.min(bytes.length, (index + 1) * CHUNK_LEN));
  const subtree = (start, count, isRoot) => {
    if (count === 1) {
      return chunkCV(chunkAt(start), start, isRoot);
    }
    let left = 1;
    while (left * 2 < count) left *= 2;
    const l = subtree(start, left, false);
    const r = subtree(start + left, count - left, false);
    return parentCV(l, r, isRoot);
  };
  const cv = subtree(0, chunkCount, true);
  const out = new Uint8Array(32);
  for (let i = 0; i < 8; i += 1) {
    out[i * 4] = cv[i] & 0xff;
    out[i * 4 + 1] = (cv[i] >>> 8) & 0xff;
    out[i * 4 + 2] = (cv[i] >>> 16) & 0xff;
    out[i * 4 + 3] = (cv[i] >>> 24) & 0xff;
  }
  return out;
}

/** Hex BLAKE3 digest (64 lowercase hex characters) of a string (UTF-8) or bytes. */
export function blake3Hex(input) {
  return bytesToHex(blake3Bytes(input));
}

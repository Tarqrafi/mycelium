#!/usr/bin/env node
// 统计 DSH 会话的 token 消耗与动作量。
// 用法: node shared/tools/session_usage.mjs <session 目录或 session.v4.jsonl.zstd>
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";

const target = process.argv[2];
if (!target) { console.error("用法: node session_usage.mjs <session 目录|session.v4.jsonl.zstd>"); process.exit(2); }
const file = fs.statSync(target).isDirectory() ? path.join(target, "session.v4.jsonl.zstd") : target;
const buf = fs.readFileSync(file);
const magic = Buffer.from([0x28, 0xb5, 0x2f, 0xfd]);
const offs = []; let i = -1;
while ((i = buf.indexOf(magic, i + 1)) !== -1) offs.push(i);
let text = "";
for (let k = 0; k < offs.length; k++) {
  const s = offs[k], e = k + 1 < offs.length ? offs[k + 1] : buf.length;
  try { text += zlib.zstdDecompressSync(buf.subarray(s, e)).toString("utf8"); } catch { /* skip bad frame */ }
}
const sum = { inputTokens: 0, outputTokens: 0, cacheReadTokens: 0, cacheWriteTokens: 0, totalTokens: 0 };
let turns = 0, toolCalls = 0, firstTime = null, lastTime = null;
for (const ln of text.split("\n")) {
  if (!ln.trim()) continue;
  let d; try { d = JSON.parse(ln); } catch { continue; }
  if (typeof d.time === "number") { if (firstTime === null) firstTime = d.time; lastTime = d.time; }
  if (d.type === "turn/start") turns++;
  if (d.type === "tool/call") toolCalls++;
  const u = d?.data?.usage;
  if (u && typeof u.totalTokens === "number") for (const k of Object.keys(sum)) if (typeof u[k] === "number") sum[k] += u[k];
}
const seconds = firstTime && lastTime ? Math.round((lastTime - firstTime) / 1000) : null;
console.log(JSON.stringify({ file, frames: offs.length, turns, toolCalls, durationSeconds: seconds, usage: sum }, null, 2));

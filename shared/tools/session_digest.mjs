#!/usr/bin/env node
// 提取会话素材：轮次、工具使用、触碰的文件、提交、错误、用户话题。
// 用法: node shared/tools/session_digest.mjs <session 目录|session.v4.jsonl.zstd>
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";

const target = process.argv[2];
if (!target) { console.error("用法: node session_digest.mjs <session 目录|session.v4.jsonl.zstd>"); process.exit(2); }
const file = fs.statSync(target).isDirectory() ? path.join(target, "session.v4.jsonl.zstd") : target;
const buf = fs.readFileSync(file);
const magic = Buffer.from([0x28, 0xb5, 0x2f, 0xfd]);
const offs = []; let i = -1;
while ((i = buf.indexOf(magic, i + 1)) !== -1) offs.push(i);
let text = "";
for (let k = 0; k < offs.length; k++) {
  const s = offs[k], e = k + 1 < offs.length ? offs[k + 1] : buf.length;
  try { text += zlib.zstdDecompressSync(buf.subarray(s, e)).toString("utf8"); } catch { /* skip */ }
}
const tools = {}, files = new Set(), commits = [], errors = [], users = [];
let turns = 0, firstTime = null, lastTime = null, toolCalls = 0;
const parseArgs = (d) => {
  let a = d?.data?.arguments ?? d?.data?.call?.args;
  if (typeof a === "string") { try { a = JSON.parse(a); } catch { a = {}; } }
  return a && typeof a === "object" ? a : {};
};

for (const ln of text.split("\n")) {
  if (!ln.trim()) continue;
  let d; try { d = JSON.parse(ln); } catch { continue; }
  if (typeof d.time === "number") { if (firstTime === null) firstTime = d.time; lastTime = d.time; }
  if (d.type === "turn/start") turns++;
  if (d.type === "user/message") {
    const c = d?.data?.content;
    const txt = Array.isArray(c) ? c.map((x) => x.text || "").join(" ") : "";
    const clean = txt.replace(/<system-reminder>[\s\S]*?<\/system-reminder>/g, " ").trim();
    if (clean && !clean.startsWith("Time sampled while preparing") && (d?.data?.source?.kind === "user" || !clean.startsWith("<"))) users.push(clean.replace(/\s+/g, " ").slice(0, 120));
  }
  if (d.type === "tool/call") {
    toolCalls++;
    const name = d?.data?.name || d?.data?.call?.name || "?";
    tools[name] = (tools[name] || 0) + 1;
    const args = parseArgs(d);
    for (const key of ["path", "file_path", "filePath", "target"]) {
      if (typeof args[key] === "string") files.add(args[key]);
    }
    if (typeof args.command === "string" && /git\s+commit/.test(args.command)) commits.push(args.command.slice(0, 100));
  }
  if (d.type === "tool/result") {
    const r = JSON.stringify(d?.data ?? {});
    if (/"isError":true|"error":|失败|拒绝|denied/.test(r)) errors.push(r.slice(0, 120));
  }
}
const secs = firstTime && lastTime ? Math.round((lastTime - firstTime) / 1000) : null;
console.log(JSON.stringify({
  file, turns, toolCalls, durationSeconds: secs,
  tools, filesTouched: [...files].slice(0, 30), commits: commits.slice(0, 10),
  errorCount: errors.length, errorsSample: errors.slice(0, 5), userTopics: users.slice(-8),
}, null, 2));

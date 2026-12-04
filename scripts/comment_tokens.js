"use strict";

// 复用站点的 C++ 语法词法器，避免把字符串、原始字符串里的 // 或 /* 误当注释。
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const context = {};
vm.runInNewContext(
  fs.readFileSync(path.join(__dirname, "../assets/prism.js"), "utf8"),
  context
);
const Prism = context.Prism;

function plainText(token) {
  if (typeof token === "string") return token;
  if (Array.isArray(token)) return token.map(plainText).join("");
  return plainText(token.content);
}

function collectComments(tokens, start = 0, result = []) {
  for (const token of Array.isArray(tokens) ? tokens : [tokens]) {
    const text = plainText(token);
    // Python 按 Unicode 码点切片，不能直接采用 JavaScript 的 UTF-16 长度。
    const length = Array.from(text).length;
    if (typeof token !== "string") {
      if (token.type === "comment") {
        result.push({ start, end: start + length, en: text });
      } else {
        collectComments(token.content, start, result);
      }
    }
    start += length;
  }
  return result;
}

const sources = JSON.parse(fs.readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(sources.map(source =>
  collectComments(Prism.tokenize(source, Prism.languages.cpp))
)));

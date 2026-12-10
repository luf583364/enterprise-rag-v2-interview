import { copyFileSync, mkdirSync, readFileSync } from "node:fs";

const runtime = new URL("../node_modules/pyodide/", import.meta.url);
const { version } = JSON.parse(readFileSync(new URL("package.json", runtime), "utf8"));
const target = new URL(`../public/assets/pyodide-${version}/`, import.meta.url);
mkdirSync(target, { recursive: true });
for (const name of ["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"])
  copyFileSync(new URL(name, runtime), new URL(name, target));
copyFileSync(new URL("knowledge-worker.js", import.meta.url), new URL("knowledge-worker.js", target));

import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { fixtureFor } from "../../../scripts/fixtures/theme-suite-api.mjs";

const local = (path) => fileURLToPath(new URL(path, import.meta.url));
const read = (path) => readFileSync(local(path), "utf8");
const capabilities = [
  ...read("../src/types/identity.ts").matchAll(/^\s*\| "([a-z_]+\.[a-z_.]+)"/gm),
].map((m) => m[1]);
const { records, template } = JSON.parse(read("./presentation-samples.json"));
const templateKb = (id) =>
  fixtureFor("/api/admin/knowledge-base-operations/kb/example-product/" + id);
const seed = {
  capabilities,
  records,
  template,
  catalog: templateKb("documents"),
  readiness: templateKb("publish-readiness"),
};
const sha = (file) => createHash("sha256").update(read(file)).digest("hex");
seed.sampleHash = sha("./trade-sample.json");
seed.tradeRuleHash = sha("./businessData.js");
const pythonOrigin = process.env.SHOWCASE_PYTHON_ORIGIN || "";
if (pythonOrigin && !/^https:\/\/[a-z0-9-]+\.(?:onrender\.com|hf\.space)$/.test(pythonOrigin))
  throw new Error("Expected an HTTPS origin for the hosted Python API");
const policy =
  `default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src ${pythonOrigin || "'self'"}; frame-src 'self' blob:; worker-src 'self' blob:; base-uri 'none'; form-action 'none'`;
export default defineConfig(({ command }) => ({
  root: local("../"),
  envDir: false,
  server: { host: "127.0.0.1", proxy: { "^/api/chat$": "http://127.0.0.1:8000" } },
  resolve: {
    alias: {
      "@/modules/console/api/mock/observability": "virtual:unused-console-fixtures",
      "@": local("../src"),
      "@shared": local("../../../packages/shared-types/src"),
    },
  },
  define: {
    "import.meta.env.VITE_SHOWCASE_PYTHON_ORIGIN": JSON.stringify(pythonOrigin),
    "import.meta.env.VITE_SHOWCASE_VISITOR": JSON.stringify("visitor"),
    "import.meta.env.VITE_SHOWCASE_PASSPHRASE": JSON.stringify("TradeDemo26"),
    "import.meta.env.VITE_SHOWCASE_BUSINESS_DAY": JSON.stringify("2025-12-22"),
  },
  plugins: [
    vue(),
    {
      name: "public-offline-data",
      resolveId(id) {
        if (["virtual:showcase-seed", "virtual:unused-console-fixtures"].includes(id))
          return "\0" + id;
      },
      load(id) {
        if (id === "\0virtual:showcase-seed") return "export default " + JSON.stringify(seed);
        // The original console eagerly initializes test-only arrays even in a release build.
        if (id === "\0virtual:unused-console-fixtures")
          return "export const queryLogsMock=[],auditLogsMock=[],badCasesMock=[],badCandidatesMock=[];";
      },
      transformIndexHtml: {
        order: "pre",
        handler(html) {
          return html
            .replace("/src/main.ts", "/showcase/main.js")
            .replace(
              "<title>enterprise-rag-v2</title>",
              (command === 'serve' ? '' : '<meta http-equiv="Content-Security-Policy" content="' +
                policy + '\">') +
                '<title>RAG 企业知识中枢 · 只读演示</title>',
            );
        },
      },
    },
  ],
  build: { outDir: local("./dist"), emptyOutDir: true, sourcemap: false },
}));

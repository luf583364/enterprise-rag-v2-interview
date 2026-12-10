// Only trusted, bundled Python source is executed. Questions are passed as data.
let ready;
self.onmessage = async ({ data, ports: [reply] }) => {
  try {
    ready ??= (async () => {
      const indexURL = new URL("./", self.location.href).href;
      importScripts(indexURL + "pyodide.js");
      const runtime = await loadPyodide({ indexURL });
      runtime.runPython(data.lexicalSource);
      return {
        score: runtime.globals.get("lexical_scores"),
        passages: runtime.toPy(data.passages),
      };
    })();
    const { score, passages } = await ready;
    const result = score(data.message, passages);
    try {
      reply.postMessage({ scores: result.toJs() });
    } finally {
      result.destroy();
    }
  } catch {
    ready = undefined;
    reply.postMessage({ error: true });
  } finally {
    reply.close();
  }
};

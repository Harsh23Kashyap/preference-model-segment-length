import { defineConfig, type Plugin } from "vite";
import { readFileSync } from "node:fs";

// Claim text is written into the HTML at build time from claims.json, so the first screen does not shift when data.json arrives.
function claimsIntoHtml(): Plugin {
  return {
    name: "claims-into-html",
    transformIndexHtml(html) {
      const claims: { id: string; text: string; display_values: string[] }[] = JSON.parse(readFileSync(new URL("../claims.json", import.meta.url), "utf8")).claims;
      const byId = new Map(claims.map((c) => [c.id, c]));
      return html
        .replace(/\{\{(C\d+)\.(\d+)\}\}/g, (_, id, i) => byId.get(id)!.display_values[Number(i)])
        .replace(/\{\{(C\d+)\}\}/g, (_, id) => byId.get(id)!.text);
    },
  };
}

// SITE_BASE is the path the host serves the site under; Codex sets it at deploy time.
export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [claimsIntoHtml()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});

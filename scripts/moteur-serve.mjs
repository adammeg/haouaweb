// Lance le moteur clinique Python (moteur/) à côté de Next.js, avec le même jeton de service que l'application.
// Usage : npm run moteur            (développement : règles non signées étiquetées, écoute 127.0.0.1:8766)
//         npm run moteur -- --strict (production : règles signées seulement ; jeton obligatoire)
// Le jeton est lu dans l'environnement, sinon dans .env.local puis .env (HAWAEMD_ENGINE_TOKEN), comme le fait Next.js.
import { spawn } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";

const root = fileURLToPath(new URL("../", import.meta.url));

function lireEnv(nom) {
  if (process.env[nom]) return process.env[nom];
  for (const f of [".env.local", ".env"]) {
    const p = resolve(root, f);
    if (!existsSync(p)) continue;
    const m = readFileSync(p, "utf8").match(new RegExp(`^\\s*${nom}\\s*=\\s*["']?([^"'\\r\\n]*)`, "m"));
    if (m) return m[1].trim();
  }
  return "";
}

const url = new URL(lireEnv("HAWAEMD_ENGINE_URL") || "http://127.0.0.1:8766");
const env = {
  ...process.env,
  PYTHONPATH: resolve(root, "moteur", "src"),
  HAWAEMD_ENGINE_TOKEN: lireEnv("HAWAEMD_ENGINE_TOKEN"),
  HAWAEMD_AUDIT_KEY: lireEnv("HAWAEMD_AUDIT_KEY"),
};
const python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
const args = ["-m", "hawaemd_rag.engine", "serve", "--port", url.port || "8766", ...process.argv.slice(2)];
const p = spawn(python, args, { cwd: resolve(root, "moteur"), env, stdio: "inherit" });
for (const s of ["SIGINT", "SIGTERM"]) process.on(s, () => p.kill(s));
p.on("exit", (code) => process.exit(code ?? 1));

import { spawn } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "..");

const pythonExe =
  process.platform === "win32"
    ? path.join(rootDir, ".venv", "Scripts", "python.exe")
    : path.join(rootDir, ".venv", "bin", "python");

const backend = spawn(
  pythonExe,
  ["-m", "uvicorn", "backend.main:app", "--reload", "--port", "8000"],
  { cwd: rootDir, stdio: "inherit" }
);

const frontend =
  process.platform === "win32"
    ? spawn("cmd.exe", ["/c", "npm", "--prefix", "frontend", "run", "dev"], {
        cwd: rootDir,
        stdio: "inherit",
      })
    : spawn("npm", ["--prefix", "frontend", "run", "dev"], {
        cwd: rootDir,
        stdio: "inherit",
      });

function shutdown(signal) {
  backend.kill(signal);
  frontend.kill(signal);
  process.exit(0);
}

process.on("SIGINT", () => shutdown("SIGINT"));
process.on("SIGTERM", () => shutdown("SIGTERM"));

backend.on("exit", (code) => {
  if (code && code !== 0) {
    console.error(`[FoodWise] Backend exited with code ${code}`);
    frontend.kill();
    process.exit(code);
  }
});

frontend.on("exit", (code) => {
  if (code && code !== 0) {
    console.error(`[FoodWise] Frontend exited with code ${code}`);
    backend.kill();
    process.exit(code);
  }
});

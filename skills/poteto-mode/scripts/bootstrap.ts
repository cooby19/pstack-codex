import { existsSync } from "node:fs";
import { join } from "node:path";
export function ensureDependenciesInstalled(): void {
  if (!existsSync(join(import.meta.dir, "node_modules", "commander", "package.json"))) {
    throw new Error("Dependency missing. Ask user to approve bun install --frozen-lockfile in scripts directory. No auto-install.");
  }
}

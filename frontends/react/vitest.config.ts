// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { defineConfig, mergeConfig } from "vitest/config";
import viteConfig from "./vite.config";

// Read by vitest only; `vite` and `vite build` never load this file.
// vitest 4 runs its own vite 8, whose default `server.fs.deny` ends in "**/.git/**". Vite matches it
// against absolute paths, so a checkout under any `.git/` directory (agent_merge.py's
// `.git/agent-gate/`) cannot load its happy-dom suites. This keeps vite 8's other defaults and
// anchors the `.git` rule to this project.
const here = __dirname.replace(/\\/g, "/").replace(/[()[\]{}*?!+@|]/g, "\\$&");

export default mergeConfig(
  viteConfig,
  defineConfig({
    server: {
      fs: {
        deny: [
          ".env",
          ".env.*",
          "*.{crt,pem,key,p12,pfx,cer,der}",
          ".npmrc",
          ".yarnrc.yml",
          `${here}/**/.git/**`,
        ],
      },
    },
  }),
);

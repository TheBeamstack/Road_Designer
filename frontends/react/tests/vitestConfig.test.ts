// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { describe, expect, it } from "vitest";
import config from "../vitest.config";

describe("vitest.config server.fs.deny", () => {
  const deny = config.server?.fs?.deny ?? [];

  it("keeps vite's secret-file defaults", () => {
    expect(deny).toEqual(expect.arrayContaining([".env", ".env.*", ".npmrc"]));
  });

  it("does not deny a checkout that sits under a .git/ directory", () => {
    expect(deny).not.toContain("**/.git/**");
    expect(deny.filter((p) => p.endsWith("/.git/**"))).toHaveLength(1);
  });
});

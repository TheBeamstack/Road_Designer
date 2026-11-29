// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { describe, expect, it } from "vitest";
import * as config from "../src/config";

describe("§16.6 configuration", () => {
  it("pins the five values", () => {
    expect({ ...config }).toEqual({
      CONSENT_VERSION: 1,
      CONSENT_MAX_AGE_DAYS: 395,
      VISIT_GAP_MINUTES: 30,
      NEWSLETTER_ASK_MAX_SHOWS: 1,
      NEWSLETTER_SIGNUP_URL: "https://beam-stack.com/#subscribe-form",
    });
  });
});

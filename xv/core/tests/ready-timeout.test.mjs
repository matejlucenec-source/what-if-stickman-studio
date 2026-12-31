import assert from "node:assert/strict";
import test from "node:test";
import { readyTimeoutMs } from "../render/browser.mjs";

test("READY waits retain finite per-stage defaults unless explicitly extended", () => {
  for (const ms of [12000, 15000]) {
    for (const raw of ["", " ", "0", "-1", "10000", "18000.5", "30s", "3e4", "Infinity", "60001"]) {
      assert.equal(readyTimeoutMs(ms, raw), ms, raw);
    }
    assert.equal(readyTimeoutMs(ms, " 30000 "), 30000);
    assert.equal(readyTimeoutMs(ms, "60000"), 60000);
  }
});

test("the environment is read at invocation time", (t) => {
  const saved = process.env.EXPLAINER_READY_TIMEOUT_MS;
  t.after(() => {
    if (saved === undefined) delete process.env.EXPLAINER_READY_TIMEOUT_MS;
    else process.env.EXPLAINER_READY_TIMEOUT_MS = saved;
  });
  delete process.env.EXPLAINER_READY_TIMEOUT_MS;
  assert.equal(readyTimeoutMs(12000), 12000);
  process.env.EXPLAINER_READY_TIMEOUT_MS = "14000";
  assert.equal(readyTimeoutMs(12000), 14000);
  assert.equal(readyTimeoutMs(15000), 15000);
});

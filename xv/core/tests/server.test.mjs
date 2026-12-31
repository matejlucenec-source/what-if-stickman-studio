import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { startStaticServer } from "../render/server.mjs";

test("only files inside the served folders are reachable", async t => {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), "server-"));
  for (const dir of ["site", "site-other", "mount", "mount-other"]) {
    fs.mkdirSync(path.join(base, dir));
    fs.writeFileSync(path.join(base, dir, "file.txt"), dir);
  }
  fs.writeFileSync(path.join(base, "site", "..notes.txt"), "dots");
  const srv = await startStaticServer({ rootDir: path.join(base, "site"), extraMount: path.join(base, "mount") });
  t.after(async () => {
    await srv.close();
    fs.rmSync(base, { recursive: true, force: true });
  });
  const status = async url => (await fetch(srv.baseUrl + url)).status;
  assert.equal(await status("/file.txt"), 200);
  assert.equal(await status("/..notes.txt"), 200);
  assert.equal(await status("/external/file.txt"), 200);
  assert.equal(await status("/..%2Fsite-other/file.txt"), 403);
  assert.equal(await status("/external/..%2Fmount-other/file.txt"), 403);
});

import assert from "node:assert/strict";
import path from "node:path";
import test from "node:test";
import { captionsPath, withSuffix } from "../output-path.mjs";

test("each aspect ratio gets its own file whatever the extension", () => {
  assert.equal(withSuffix("film.mp4", "16x9"), "film-16x9.mp4");
  assert.equal(withSuffix("film.mov", "9x16"), "film-9x16.mov");
  assert.equal(withSuffix("preview.webp", "9x16"), "preview-9x16.webp");
  assert.equal(withSuffix(path.join("out.v2", "my.film.mp4"), "9x16"), path.join("out.v2", "my.film-9x16.mp4"));
});

test("captions never share the video's path", () => {
  assert.equal(captionsPath("film.mp4"), "film.srt");
  assert.equal(captionsPath(path.join("out", "film.mov")), path.join("out", "film.srt"));
});

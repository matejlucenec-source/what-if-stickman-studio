/**
 * explainer-video · core/output-path.mjs
 * Derives sibling output names without assuming the file ends in `.mp4`.
 */

import path from "node:path";

export function withSuffix(file, suffix) {
  const { dir, name, ext } = path.parse(file);
  return path.join(dir, `${name}-${suffix}${ext}`);
}

export function captionsPath(videoFile) {
  const { dir, name } = path.parse(videoFile);
  return path.join(dir, `${name}.srt`);
}

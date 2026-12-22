import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { N8AOPass } from 'n8ao';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

const TiltShift = {
  uniforms: { tDiffuse: { value: null }, res: { value: new THREE.Vector2() }, dir: { value: new THREE.Vector2(1, 0) }, focusY: { value: 0.5 }, band: { value: 0.18 }, maxBlur: { value: 6 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 res; uniform vec2 dir; uniform float focusY, band, maxBlur; varying vec2 vUv;
  void main(){ float d = abs(vUv.y - focusY); float r = maxBlur * smoothstep(band, band + 0.3, d);
    vec4 acc = vec4(0.0); float wsum = 0.0;
    for (int i = -6; i <= 6; i++) { float fi = float(i); float w = exp(-fi*fi/18.0); acc += texture2D(tDiffuse, vUv + dir * fi * r / 6.0 / res) * w; wsum += w; }
    gl_FragColor = acc / wsum; }`
};
const Grade = {
  uniforms: { tDiffuse: { value: null }, strength: { value: 0.35 }, seed: { value: 0 }, tint: { value: new THREE.Vector3(1, 1, 1) } },
  vertexShader: TiltShift.vertexShader,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float strength, seed; uniform vec3 tint; varying vec2 vUv;
  float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + seed) * 43758.5453); }
  void main(){ vec4 c = texture2D(tDiffuse, vUv); vec2 q = vUv - 0.5; q.x *= 0.62;
    float v = 1.0 - strength * smoothstep(0.18, 0.62, length(q)); c.rgb *= v * tint;
    c.rgb += (h(vUv * 1000.0) - 0.5) * 0.012; gl_FragColor = c; }`
};

export function makePost(renderer, scene, camera, w, h, o = {}) {
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 }));
  let ao = null;
  if (o.ao !== false) {
    ao = new N8AOPass(scene, camera, w, h);
    Object.assign(ao.configuration, { aoRadius: o.aoRadius ?? 1.2, distanceFalloff: 0.6, intensity: o.aoIntensity ?? 2.2, gammaCorrection: false, aoSamples: o.fast ? 8 : 16, denoiseSamples: o.fast ? 4 : 8, denoiseRadius: 10, halfRes: !!o.fast, color: new THREE.Color(o.aoColor ?? '#1a1410') });
    composer.addPass(ao);
  } else composer.addPass(new RenderPass(scene, camera));
  const t1 = new ShaderPass(TiltShift), t2 = new ShaderPass(TiltShift);
  if (o.dof) { composer.addPass(new BokehPass(scene, camera, { focus: o.dof.focus, aperture: o.dof.aperture, maxblur: o.dof.maxblur })); }
  else for (const [p, d] of [[t1, [1, 0]], [t2, [0, 1]]]) { p.uniforms.res.value.set(w, h); p.uniforms.dir.value.set(...d); p.uniforms.focusY.value = o.focusY ?? 0.5; p.uniforms.band.value = o.band ?? 0.16; p.uniforms.maxBlur.value = o.blur ?? 7; composer.addPass(p); }
  if (o.bloom) composer.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), 0.55, 0.3, 2.6));
  const grade = new ShaderPass(Grade); grade.uniforms.strength.value = o.vignette ?? 0.35; if (o.tint) grade.uniforms.tint.value.set(...o.tint); composer.addPass(grade);
  composer.addPass(new OutputPass());
  composer.addPass(new SMAAPass(w, h));
  return { composer, ao, tilt: [t1, t2] };
}

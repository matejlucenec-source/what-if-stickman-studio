// "60 SEKÚND" in Remotion (prototype 2026-12-17): AI illustrations per beat with slow camera moves, flash cuts,
// ONE big word caption at a time (Kernwerte style), live clock, gauges, red tag pops, comic onomatopoeia.
import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

export type Beat = {start: number; end: number; img: string; move: 'in' | 'out' | 'left' | 'right' | 'up'};
export type Word = {s: number; e: number; w: string; hit?: boolean};
export type Gauge = {label: string; unit: string; max: number; color: string; kf: [number, number][]; pct?: boolean};
export type Tag = {at: number; text: string};
export type Boom = {at: number; text: string};
export type Data = {fps: number; duration: number; lang: string; audio: string; hook: string; series: string; seconds: number;
  beats: Beat[]; words: Word[]; gauges: Gauge[]; tags: Tag[]; booms: Boom[]};

const FONT = 'Montserrat, Poppins, Arial Black, sans-serif';
const kf = (keys: [number, number][], t: number) => {
  if (!keys.length) return 0;
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i], [t1, v1] = keys[i + 1];
    if (t <= t1) return interpolate(t, [t0, t1], [v0, v1], {easing: Easing.inOut(Easing.cubic)});
  }
  return keys[keys.length - 1][1];
};
const stroke = (w: number) => ({WebkitTextStroke: `${w}px #000`, paintOrder: 'stroke fill' as const, textShadow: '0 8px 18px rgba(0,0,0,.55)'});

const Scene: React.FC<{b: Beat; t: number}> = ({b, t}) => {
  const u = Math.min(1, Math.max(0, (t - b.start) / Math.max(0.5, b.end - b.start)));
  const z = b.move === 'out' ? 1.32 - 0.22 * u : 1.1 + 0.22 * u;
  const dx = b.move === 'left' ? 60 - 120 * u : b.move === 'right' ? -60 + 120 * u : 0;
  const dy = b.move === 'up' ? 70 - 140 * u : 0;
  const shake = t - b.start < 0.25 ? Math.sin(t * 90) * 14 * (1 - (t - b.start) / 0.25) : 0;   // impact on every cut
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Img src={staticFile(b.img)} style={{width: '100%', height: '100%', objectFit: 'cover',
        transform: `translate(${dx + shake}px, ${dy}px) scale(${z})`, filter: 'saturate(1.15) contrast(1.08)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 62%, rgba(0,0,0,.6) 100%)'}} />
    </AbsoluteFill>
  );
};

export const Main: React.FC<Data> = (d) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const t = frame / fps;
  const sec = Math.min(t, d.seconds);
  const beat = [...d.beats].reverse().find((b) => t >= b.start) || d.beats[0];
  const cut = beat ? t - beat.start : 9;
  const word = d.words.find((w) => t >= w.s - 0.03 && t < w.e + 0.12);
  const wPop = word ? spring({frame: Math.round((t - word.s) * fps), fps, config: {damping: 11, stiffness: 220}}) : 0;
  const tag = [...d.tags].reverse().find((x) => t >= x.at && t < x.at + 2.4);
  const boom = [...d.booms].reverse().find((x) => t >= x.at && t < x.at + 0.9);
  const clockPulse = 1 + 0.06 * Math.max(0, 1 - (sec % 1) * 6);
  const fr = Math.min(1, sec / d.seconds);
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: FONT}}>
      {beat && <Scene b={beat} t={t} />}
      {cut < 0.12 && <AbsoluteFill style={{background: '#fff', opacity: 1 - cut / 0.12}} />}
      {t > d.seconds && <AbsoluteFill style={{background: '#000', opacity: Math.min(0.6, (t - d.seconds) * 0.9)}} />}

      {/* clock */}
      <div style={{position: 'absolute', top: 150, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{width: 250, height: 250, borderRadius: 125, transform: `scale(${clockPulse})`, display: 'flex', alignItems: 'center', justifyContent: 'center',
          background: `conic-gradient(#ffd400 ${fr * 360}deg, rgba(255,255,255,.18) 0deg)`, boxShadow: '0 10px 30px rgba(0,0,0,.5)'}}>
          <div style={{width: 214, height: 214, borderRadius: 107, background: 'rgba(10,12,18,.82)', display: 'flex', alignItems: 'center', justifyContent: 'center',
            color: '#fff', fontSize: 92, fontWeight: 900}}>{`${Math.floor(sec / 60)}:${String(Math.floor(sec) % 60).padStart(2, '0')}`}</div>
        </div>
        <div style={{marginTop: 14, background: '#ffd400', color: '#111', fontWeight: 900, fontSize: 34, padding: '6px 20px', borderRadius: 12}}>{d.series}</div>
      </div>

      {/* hook text on frame 0 */}
      {t < 2.6 && d.hook && <div style={{position: 'absolute', top: 560, left: 40, right: 40, textAlign: 'center', color: '#ffd400', fontWeight: 900,
        fontSize: 96, lineHeight: 1.0, opacity: interpolate(t, [2.2, 2.6], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), ...stroke(14)}}>{d.hook.toUpperCase()}</div>}

      {/* ONE word caption (Kernwerte style) */}
      {word && t >= 2.4 && <div style={{position: 'absolute', top: 640, left: 0, right: 0, textAlign: 'center',
        color: word.hit ? '#ffd400' : '#fff', fontWeight: 900, fontSize: 118, transform: `scale(${0.6 + 0.4 * wPop})`, ...stroke(16)}}>{word.w}</div>}

      {/* tag pop */}
      {tag && <div style={{position: 'absolute', top: 1210, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <div style={{background: '#e0262c', color: '#fff', fontWeight: 900, fontSize: 58, padding: '10px 30px', borderRadius: 18, boxShadow: '0 10px 24px rgba(0,0,0,.45)',
          transform: `scale(${spring({frame: Math.round((t - tag.at) * fps), fps, config: {damping: 9}})}) rotate(-2deg)`}}>{tag.text.toUpperCase()}</div></div>}

      {/* comic hit word */}
      {boom && <div style={{position: 'absolute', top: 960, left: 0, right: 0, textAlign: 'center', color: '#ff3b30', fontWeight: 900, fontSize: 170,
        transform: `rotate(-8deg) scale(${spring({frame: Math.round((t - boom.at) * fps), fps, config: {damping: 7, stiffness: 260}})})`,
        opacity: interpolate(t - boom.at, [0.6, 0.9], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), ...stroke(14)}}>{boom.text}</div>}

      {/* gauges */}
      <div style={{position: 'absolute', bottom: 210, left: 40, right: 40, display: 'flex', justifyContent: 'space-between'}}>
        {d.gauges.map((g, i) => {
          const v = kf(g.kf, sec);
          return (<div key={i} style={{width: 440, background: 'rgba(8,10,16,.72)', borderRadius: 22, padding: '16px 22px'}}>
            <div style={{color: 'rgba(255,255,255,.85)', fontSize: 30, fontWeight: 800}}>{g.label}</div>
            <div style={{color: g.color, fontSize: 64, fontWeight: 900}}>{g.pct ? `${Math.round(v * 100)} %` : `${Math.round(v)}${g.unit}`}</div>
            <div style={{height: 14, borderRadius: 7, background: 'rgba(255,255,255,.18)'}}>
              <div style={{height: 14, borderRadius: 7, background: g.color, width: `${Math.min(100, (v / g.max) * 100)}%`}} /></div>
          </div>);
        })}
      </div>
      <Audio src={staticFile(d.audio)} />
    </AbsoluteFill>
  );
};

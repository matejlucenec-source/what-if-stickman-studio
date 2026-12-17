import React from 'react';
import {Composition} from 'remotion';
import {Main, Data} from './Main';

const defaults: Data = {fps: 30, duration: 10, lang: 'sk', audio: 'sk/audio.wav', hook: '', series: '60 SEKÚND', seconds: 60,
  beats: [], words: [], gauges: [], tags: [], booms: []};

export const Root: React.FC = () => (
  <Composition id="Main" component={Main} width={1080} height={1920} fps={30} durationInFrames={300} defaultProps={defaults}
    calculateMetadata={({props}) => ({durationInFrames: Math.ceil((props as Data).duration * (props as Data).fps)})} />
);

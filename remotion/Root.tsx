import React from "react";
import { Composition } from "remotion";
import { PaperLoop } from "./PaperLoop";

export const Root: React.FC = () => (
  <Composition id="PaperLoop" component={PaperLoop} durationInFrames={96} fps={24} width={1080} height={1080} />
);

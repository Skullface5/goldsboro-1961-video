import React from "react";
import { Composition } from "remotion";
import { GoldsboroVideo } from "./videos/goldsboro-1961/Video";
import CH from "./videos/goldsboro-1961/chapters.json";
const DUR = (CH as unknown as { duration: number }).duration;
export const Root: React.FC = () => (
  <Composition id="Goldsboro61" component={GoldsboroVideo} width={1920} height={1080}
    fps={30} durationInFrames={Math.ceil(DUR * 30)} />
);

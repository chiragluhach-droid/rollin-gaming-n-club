/** One film in three formats, the lightest first. The browser takes the first one it can play. */
export default function Sources({ src, media }: { src: string; media?: string }) {
  return (
    <>
      <source media={media} src={`${src}-av1.mp4`} type='video/mp4; codecs="av01.0.08M.08"' />
      <source media={media} src={`${src}-hevc.mp4`} type='video/mp4; codecs="hvc1.1.6.L120.B0"' />
      <source media={media} src={`${src}.mp4`} type="video/mp4" />
    </>
  );
}

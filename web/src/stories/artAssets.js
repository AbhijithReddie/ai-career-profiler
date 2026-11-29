import previews from "./artPreviews.json";

const widths = [400, 720];
const warmedPreviews = new Map();

export const QUIZ_ART_SIZES = "(max-width: 650px) calc(100vw - 58px), (max-width: 980px) 43vw, 430px";
export const HERO_ART_SIZES = "(max-width: 760px) min(calc(100vw - 40px), 580px), (max-width: 1600px) 52vw, 830px";

export function artSources(group, id, sizes) {
  return {
    src: `/art/${group}/${id}.webp`,
    srcSet: widths.map((width) => `/art/fast-v1/${group}/${id}-${width}.webp ${width}w`).join(", "),
    sizes,
  };
}

export function previewBackground(group, id) {
  const preview = previews[group]?.[id];
  return preview ? { backgroundImage: `url("${preview}")` } : undefined;
}

export function warmQuizPreviews() {
  if (typeof Image === "undefined" || warmedPreviews.size) return;
  for (const [id, src] of Object.entries(previews.storybook)) {
    const image = new Image();
    image.src = src;
    warmedPreviews.set(id, image);
    image.decode?.().catch(() => {});
  }
}

export function revealDecodedArtwork(event) {
  const image = event.currentTarget;
  const source = image.currentSrc;
  const reveal = () => {
    if (image.currentSrc === source && image.naturalWidth) image.dataset.artReady = "true";
  };
  if (image.decode) image.decode().then(reveal, reveal);
  else reveal();
}

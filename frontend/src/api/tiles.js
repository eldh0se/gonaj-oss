// Tile provider configuration (005-route-map FR-009).
//
// Public OSM tiles only for the small MVP, with required attribution.
// The browser Referer satisfies the OSMF Tile Usage Policy's
// self-identification rule; there is no server-side tile fetching
// anywhere in this app, so no custom User-Agent is needed.
export const copyrightUrl = "https://www.openstreetmap.org/copyright";

// Linked Produced-Work credit (FR-005): visible text with the official
// OSM copyright page opening in a new tab. The text stays overridable
// via VITE_TILE_ATTRIBUTION; the copyright URL is constant.
export function attributionHtml(text) {
  const label = text ?? "© OpenStreetMap contributors";
  return (
    `<a href="${copyrightUrl}" target="_blank" ` +
    `rel="noopener noreferrer" ` +
    `aria-label="OpenStreetMap copyright, external link opens in new tab">` +
    `${label}</a>`
  );
}

export const tileConfig = {
  url:
    import.meta.env.VITE_TILE_URL ??
    "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
  attribution:
    import.meta.env.VITE_TILE_ATTRIBUTION ??
    "© OpenStreetMap contributors",
};

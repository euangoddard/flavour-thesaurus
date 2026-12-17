import type { DocumentMeta } from "@qwik.dev/router";

export const SITE = "What goes with what";
export const DESCRIPTION = "Find flavours that pair with what's in the cupboard.";

/** The description, and the Open Graph and Twitter tags that make a shared link a card. */
export const shareMeta = (url: URL, title: string, description = DESCRIPTION): DocumentMeta[] => [
  { name: "description", content: description },
  { property: "og:type", content: "website" },
  { property: "og:site_name", content: SITE },
  { property: "og:title", content: title },
  { property: "og:description", content: description },
  { property: "og:url", content: url.href },
  { property: "og:image", content: new URL("/og.png", url).href },
  { property: "og:image:width", content: "1200" },
  { property: "og:image:height", content: "630" },
  {
    property: "og:image:alt",
    content: "What goes with what: a plate ringed with flavour families, with strings from lamb and mint to what goes with them.",
  },
  { name: "twitter:card", content: "summary_large_image" },
];

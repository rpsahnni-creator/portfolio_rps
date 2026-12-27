import { me, projectPath } from "../data";

export const SITE = "https://rpsahnni.dev";

const clip = (s, max) => (s.length <= max ? s : `${s.slice(0, s.lastIndexOf(" ", max - 1)).replace(/[\s,;:.—-]+$/, "")}…`);

// <title>, description, canonical URL and structured data of a project page.
export function projectSeo(p) {
  const url = `${SITE}${projectPath(p)}`;
  const description = clip(p.d, 158);
  return {
    url,
    title: `${p.t} | ${me.name}`,
    description,
    jsonLd: {
      "@context": "https://schema.org",
      "@graph": [
        {
          "@type": "CreativeWork",
          name: p.t,
          description,
          url,
          image: p.img ? new URL(p.img, SITE).href : undefined,
          keywords: (p.k || []).join(", "),
          creator: { "@type": "Person", name: me.name, url: `${SITE}/` },
          ...(p.live ? { sameAs: p.live } : {}),
        },
        {
          "@type": "BreadcrumbList",
          itemListElement: [
            { "@type": "ListItem", position: 1, name: "Home", item: `${SITE}/` },
            { "@type": "ListItem", position: 2, name: p.t, item: url },
          ],
        },
      ],
    },
  };
}

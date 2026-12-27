import { ArrowUpRight, Quote } from "lucide-react";
import { testimonials as builtIn } from "../data";
import { useContent } from "../content";
import { Block, Head, Reveal } from "./Section";

const extras = new Map(builtIn.map(({ name, photo, slug, live }) => [name, { photo, slug, live }]));

// `clone`: a repeat that only keeps the loop seamless; hidden from screen readers and the Tab key.
function TestimonialCard({ t, clone }) {
  const { photo, slug, live } = extras.get(t.name) || {};
  return (
    // Spacing is padding, not a flex gap, so half the track is exactly one full loop.
    <div className={`w-[310px] shrink-0 pr-5 sm:w-[400px] ${clone ? "motion-reduce:hidden" : ""}`} aria-hidden={clone || undefined}>
      <figure className="flex h-full flex-col gap-5 rounded-2xl border border-white/10 bg-panel p-6" data-testid="testimonial-card">
        <Quote size={26} className="text-emerald-400" aria-hidden="true" />
        <blockquote className="flex-1 text-base leading-relaxed text-slate-100">"{t.text}"</blockquote>
        <figcaption className="flex items-center gap-4 border-t border-white/5 pt-5">
          {photo ? (
            <img src={photo} alt={t.name} width={64} height={64} loading="lazy"
              className="h-16 w-16 shrink-0 rounded-full border border-emerald-400/30 object-cover" />
          ) : (
            <span className="grid h-16 w-16 shrink-0 place-items-center rounded-full border border-emerald-400/30 bg-emerald-400/10 font-display text-lg font-extrabold text-emerald-400">
              {t.name.charAt(0)}
            </span>
          )}
          <span>
            <span className="block font-display text-base font-bold text-slate-100">{t.name}</span>
            <span className="mt-1 block text-sm text-slate-300">{t.role}</span>
          </span>
        </figcaption>
        {(live || slug) && (
          <div className="flex flex-wrap items-center gap-5 text-xs font-bold">
            {live && (
              <a href={live} target="_blank" rel="noopener noreferrer" tabIndex={clone ? -1 : undefined} className="inline-flex items-center gap-1 text-emerald-400 hover:text-emerald-300">
                Visit live site <ArrowUpRight size={13} />
              </a>
            )}
            {slug && <a href={`/projects/${slug}`} tabIndex={clone ? -1 : undefined} className="text-slate-300 hover:text-emerald-300">Read case study</a>}
          </div>
        )}
      </figure>
    </div>
  );
}

export default function Testimonials() {
  const { testimonials } = useContent();
  // One loop must be wider than the visible row, so a short list is repeated to at least 4 cards.
  const repeats = Math.max(1, Math.ceil(4 / testimonials.length));
  const copies = Array.from({ length: repeats * 2 }, (_, n) => n);
  return (
    <Block id="testimonials" className="max-w-none bg-panel/40">
      <div className="mx-auto max-w-6xl" data-testid="testimonials-section">
        <Head eyebrow="06 · Testimonials" title="What clients say." />
        <Reveal>
          {/* One row sliding right to left; stops under the mouse or keyboard focus. */}
          <div className="overflow-hidden [mask-image:linear-gradient(to_right,transparent,black_4%,black_96%,transparent)] motion-reduce:overflow-x-auto">
            <div className="flex w-max animate-marquee focus-within:[animation-play-state:paused] hover:[animation-play-state:paused] motion-reduce:animate-none">
              {copies.flatMap((n) =>
                testimonials.map((t) => <TestimonialCard key={`${n}-${t.name}`} t={t} clone={n > 0} />)
              )}
            </div>
          </div>
        </Reveal>
      </div>
    </Block>
  );
}

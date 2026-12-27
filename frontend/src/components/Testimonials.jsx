import { ArrowUpRight, Quote } from "lucide-react";
import { testimonials as builtIn } from "../data";
import { useContent } from "../content";
import { Block, Head, Reveal } from "./Section";

const extras = new Map(builtIn.map(({ name, photo, slug, live }) => [name, { photo, slug, live }]));

function TestimonialCard({ t }) {
  const { photo, slug, live } = extras.get(t.name) || {};
  return (
    <Reveal className="h-full">
      <figure className="flex h-full flex-col gap-5 rounded-2xl border border-white/10 bg-panel p-6 sm:p-8" data-testid="testimonial-card">
        <Quote size={26} className="text-emerald-400" aria-hidden="true" />
        <blockquote className="flex-1 text-base leading-relaxed text-slate-100 sm:text-lg">"{t.text}"</blockquote>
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
              <a href={live} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 text-emerald-400 hover:text-emerald-300">
                Visit live site <ArrowUpRight size={13} />
              </a>
            )}
            {slug && <a href={`/projects/${slug}`} className="text-slate-300 hover:text-emerald-300">Read case study</a>}
          </div>
        )}
      </figure>
    </Reveal>
  );
}

export default function Testimonials() {
  const { testimonials } = useContent();
  return (
    <Block id="testimonials" className="max-w-none bg-panel/40">
      <div className="mx-auto max-w-6xl" data-testid="testimonials-section">
        <Head eyebrow="06 · Testimonials" title="What clients say." />
        <div className="grid gap-5 md:grid-cols-2">
          {testimonials.map((t) => <TestimonialCard key={t.name} t={t} />)}
        </div>
      </div>
    </Block>
  );
}

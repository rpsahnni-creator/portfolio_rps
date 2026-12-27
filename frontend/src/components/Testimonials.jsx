import { useEffect, useRef } from "react";
import useEmblaCarousel from "embla-carousel-react";
import { ArrowUpRight, ChevronLeft, ChevronRight, Quote } from "lucide-react";
import { testimonials as builtIn } from "../data";
import { useContent } from "../content";
import { Block, Head, Reveal } from "./Section";

const extras = new Map(builtIn.map(({ name, photo, slug, live }) => [name, { photo, slug, live }]));

function TestimonialCard({ t }) {
  const { photo, slug, live } = extras.get(t.name) || {};
  return (
    <div className="min-w-0 shrink-0 grow-0 basis-full pl-5 md:basis-1/2">
      <figure className="flex h-full flex-col gap-6 rounded-2xl border border-white/10 bg-panel p-8 sm:p-10" data-testid="testimonial-card">
        <Quote size={34} className="text-emerald-400" aria-hidden="true" />
        <blockquote className="flex-1 text-lg leading-relaxed text-slate-100 sm:text-xl sm:leading-relaxed">"{t.text}"</blockquote>
        <figcaption className="flex items-center gap-4 border-t border-white/5 pt-6">
          {photo ? (
            <img src={photo} alt={t.name} width={80} height={80} loading="lazy"
              className="h-20 w-20 shrink-0 rounded-full border border-emerald-400/30 object-cover" />
          ) : (
            <span className="grid h-20 w-20 shrink-0 place-items-center rounded-full border border-emerald-400/30 bg-emerald-400/10 font-display text-lg font-extrabold text-emerald-400">
              {t.name.charAt(0)}
            </span>
          )}
          <span>
            <span className="block font-display text-lg font-bold text-slate-100">{t.name}</span>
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
    </div>
  );
}

const AUTOPLAY_MS = 4500;

const arrow =
  "absolute top-1/2 z-10 grid h-11 w-11 -translate-y-1/2 place-items-center rounded-full border border-emerald-400/40 bg-night text-emerald-400 shadow-lg transition-colors duration-200 hover:bg-emerald-500 hover:text-onacc sm:h-12 sm:w-12";

export default function Testimonials() {
  const { testimonials } = useContent();
  const [viewport, slider] = useEmblaCarousel({ loop: true, align: "start" });
  const paused = useRef(false);

  // Slides right to left on its own; every move (arrow, swipe or automatic) restarts the wait.
  useEffect(() => {
    if (!slider || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return undefined;
    let timer;
    const restart = () => {
      clearInterval(timer);
      timer = setInterval(() => paused.current || slider.scrollNext(), AUTOPLAY_MS);
    };
    restart();
    slider.on("select", restart);
    return () => {
      clearInterval(timer);
      slider.off("select", restart);
    };
  }, [slider]);

  const setPaused = (value) => {
    paused.current = value;
  };

  return (
    <Block id="testimonials" className="max-w-none bg-panel/40">
      <div className="mx-auto max-w-6xl" data-testid="testimonials-section">
        <Head eyebrow="06 · Testimonials" title="What clients say." />
        <Reveal>
          <div
            className="relative"
            role="group"
            aria-roledescription="carousel"
            aria-label="Client testimonials"
            // Mouse only: a tap fires "enter" but may never fire "leave".
            onPointerEnter={(e) => e.pointerType === "mouse" && setPaused(true)}
            onPointerLeave={() => setPaused(false)}
            onFocus={(e) => e.target.matches(":focus-visible") && setPaused(true)}
            onBlur={() => setPaused(false)}
          >
            <div className="overflow-hidden" ref={viewport}>
              <div className="-ml-5 flex">
                {testimonials.map((t) => <TestimonialCard key={t.name} t={t} />)}
              </div>
            </div>
            <button type="button" onClick={() => slider?.scrollPrev()} aria-label="Previous testimonial"
              data-testid="testimonial-prev-button" className={`${arrow} -left-5 sm:-left-6`}>
              <ChevronLeft size={22} />
            </button>
            <button type="button" onClick={() => slider?.scrollNext()} aria-label="Next testimonial"
              data-testid="testimonial-next-button" className={`${arrow} -right-5 sm:-right-6`}>
              <ChevronRight size={22} />
            </button>
          </div>
        </Reveal>
      </div>
    </Block>
  );
}

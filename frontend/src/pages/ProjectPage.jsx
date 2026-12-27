import { useEffect } from "react";
import { useParams } from "react-router-dom";
import { ArrowLeft, ArrowUpRight, Check, Github } from "lucide-react";
import { useContent } from "../content";
import { projectPath, projects as builtIn, projectSlug } from "../data";
import { projectSeo } from "../lib/seo";
import NotFound from "./NotFound";

const h2 = "font-display text-2xl font-bold tracking-tight text-slate-50";
const outlineBtn =
  "inline-flex items-center gap-2 rounded-full border border-white/15 px-6 py-3 text-sm font-bold text-slate-100 transition-colors hover:border-emerald-400/60 hover:text-emerald-300";

export default function ProjectPage() {
  const { slug } = useParams();
  const { projects } = useContent();
  const bySlug = (p) => projectSlug(p) === slug;
  // A project renamed in the admin panel no longer matches by title; its page keeps the built-in copy.
  const p = projects.find(bySlug) || builtIn.find(bySlug);

  const title = p && projectSeo(p).title;
  useEffect(() => {
    if (title) document.title = title;
  }, [title]);

  if (!p) return <NotFound />;

  const others = projects.filter((x) => x.t !== p.t);
  const sameKind = others.filter((x) => x.c === p.c);
  const more = [...sameKind, ...others.filter((x) => x.c !== p.c)].slice(0, 3);

  return (
    <article className="mx-auto max-w-4xl px-5 pb-24 pt-28 sm:px-8" data-testid="project-page">
      <a href="/#projects" className="inline-flex items-center gap-2 text-sm text-slate-400 hover:text-emerald-300">
        <ArrowLeft size={15} /> All projects
      </a>
      <p className="mt-8 font-mono text-xs uppercase tracking-[0.2em] text-emerald-400">{p.cl}</p>
      <h1 className="mt-3 font-display text-3xl font-extrabold tracking-tight text-slate-50 sm:text-5xl sm:leading-[1.08]">{p.t}</h1>
      {p.hi && <p className="mt-5 font-mono text-sm text-amber-400/90">{p.hi}</p>}

      <div className="mt-8 flex flex-wrap gap-3">
        {p.live && (
          <a href={p.live} target="_blank" rel="noopener noreferrer" data-testid="project-page-live-link"
            className="inline-flex items-center gap-2 rounded-full bg-emerald-500 px-6 py-3 text-sm font-bold text-onacc transition-colors hover:bg-emerald-400">
            Open live demo <ArrowUpRight size={15} />
          </a>
        )}
        {p.gh && (
          <a href={p.gh} target="_blank" rel="noopener noreferrer" data-testid="project-page-github-link" className={outlineBtn}>
            <Github size={15} /> GitHub
          </a>
        )}
        <a href="/#contact" data-testid="project-page-contact-cta" className={outlineBtn}>
          Start a similar project
        </a>
      </div>

      {p.img && (
        <img src={p.img} alt={`Screenshot of ${p.t}`} className="mt-10 w-full rounded-2xl border border-white/10" />
      )}

      <h2 className={`mt-12 ${h2}`}>Overview</h2>
      <p className="mt-4 text-base leading-relaxed text-slate-300">{p.d}</p>

      {p.outcome && (
        <>
          <h2 className={`mt-12 ${h2}`}>Outcome</h2>
          <p className="mt-4 border-l-2 border-emerald-400/50 pl-4 text-base leading-relaxed text-slate-300">{p.outcome}</p>
        </>
      )}

      {p.features?.length > 0 && (
        <>
          <h2 className={`mt-12 ${h2}`}>What was built</h2>
          <ul className="mt-5 grid gap-3">
            {p.features.map((f) => (
              <li key={f} className="flex items-start gap-3 text-base leading-relaxed text-slate-300">
                <Check size={17} className="mt-1 shrink-0 text-emerald-400" />
                {f}
              </li>
            ))}
          </ul>
        </>
      )}

      <h2 className={`mt-12 ${h2}`}>Tech stack</h2>
      <div className="mt-5 flex flex-wrap gap-2">
        {(p.k || []).map((x) => (
          <span key={x} className="rounded-full border border-white/10 bg-white/[0.03] px-3 py-1 font-mono text-xs text-slate-300">{x}</span>
        ))}
      </div>

      <h2 className={`mt-16 ${h2}`}>More projects</h2>
      <ul className="mt-5 grid gap-4 sm:grid-cols-3">
        {more.map((x) => (
          <li key={x.t}>
            <a href={projectPath(x)} className="block h-full rounded-xl border border-white/10 bg-panel p-5 text-sm font-bold text-slate-100 transition-colors hover:border-emerald-400/50 hover:text-emerald-300">
              {x.t}
            </a>
          </li>
        ))}
      </ul>
    </article>
  );
}

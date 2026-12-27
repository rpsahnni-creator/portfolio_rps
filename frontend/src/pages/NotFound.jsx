import { useEffect } from "react";

export default function NotFound() {
  useEffect(() => {
    document.title = "Page not found | rpsahnni.dev";
  }, []);
  return (
    <section className="mx-auto max-w-3xl px-5 pb-32 pt-40 sm:px-8" data-testid="not-found">
      <h1 className="font-display text-4xl font-extrabold tracking-tight text-slate-50">Page not found.</h1>
      <p className="mt-4 text-slate-400">This link is wrong or the page has moved.</p>
      <a href="/#projects" className="mt-8 inline-block rounded-full bg-emerald-500 px-6 py-3 text-sm font-bold text-onacc hover:bg-emerald-400">
        See all projects
      </a>
    </section>
  );
}

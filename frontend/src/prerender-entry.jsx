// Bundled for Node by prerender.js after the normal build; never shipped to the browser.
import { StrictMode } from "react";
import { renderToString } from "react-dom/server";
import { StaticRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import App from "./App";
import { projectPath, projects } from "./data";
import { projectSeo } from "./lib/seo";

export { SITE } from "./lib/seo";

export const pages = [{ path: "/" }, ...projects.map((p) => ({ path: projectPath(p), seo: projectSeo(p) }))];

// Same tree as index.js, so the browser can hydrate this markup.
export const render = (path) =>
  renderToString(
    <StrictMode>
      <QueryClientProvider client={new QueryClient()}>
        <StaticRouter location={path}>
          <App />
        </StaticRouter>
      </QueryClientProvider>
    </StrictMode>,
  );

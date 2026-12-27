// Runs after `craco build`. Writes real HTML for "/" and every /projects/<slug> page, plus
// sitemap.xml and app.html (the empty shell used for /admin and unknown URLs).
process.env.NODE_ENV = "production";
process.env.BABEL_ENV = "production";
require("dotenv").config();

const fs = require("fs");
const os = require("os");
const path = require("path");
const webpack = require("webpack");

const BUILD = path.join(__dirname, "build");
const SRC = path.join(__dirname, "src");

function bundle(outDir) {
  const compiler = webpack({
    mode: "production",
    target: "node",
    entry: path.join(SRC, "prerender-entry.jsx"),
    output: { path: outDir, filename: "entry.js", library: { type: "commonjs2" } },
    optimization: { minimize: false },
    performance: false,
    resolve: { extensions: [".js", ".jsx", ".mjs", ".json"], alias: { "@": SRC } },
    module: {
      rules: [
        {
          test: /\.jsx?$/,
          include: SRC,
          loader: require.resolve("babel-loader"),
          options: { babelrc: false, configFile: false, presets: [[require.resolve("babel-preset-react-app"), { runtime: "automatic" }]] },
        },
      ],
    },
    plugins: [
      new webpack.DefinePlugin({
        "process.env.REACT_APP_BACKEND_URL": JSON.stringify(process.env.REACT_APP_BACKEND_URL || ""),
      }),
      // React.lazy chunks (the admin panel) are not rendered here; keep everything in one file.
      new webpack.optimize.LimitChunkCountPlugin({ maxChunks: 1 }),
    ],
  });
  return new Promise((resolve, reject) => {
    compiler.run((err, stats) => {
      if (err) return reject(err);
      if (stats.hasErrors()) return reject(new Error(stats.toString("errors-only")));
      compiler.close(() => resolve());
    });
  });
}

const esc = (s) => s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// Replaces exactly one match, and fails the build if index.html no longer has the expected tag.
function swap(html, pattern, replacement) {
  if (!pattern.test(html)) throw new Error(`prerender: ${pattern} not found in build/index.html`);
  return html.replace(pattern, () => replacement);
}

const metaTag = (attr, name) => new RegExp(`<meta ${attr}="${name}" content="[^"]*"\\s*/?>`);

function withSeo(html, { title, description, url, jsonLd }) {
  let out = swap(html, /<title>[^<]*<\/title>/, `<title>${esc(title)}</title>`);
  out = swap(out, /<link rel="canonical" href="[^"]*"\s*\/?>/, `<link rel="canonical" href="${esc(url)}"/>`);
  const tags = [
    ["name", "description", description],
    ["property", "og:title", title],
    ["property", "og:description", description],
    ["property", "og:type", "article"],
    ["property", "og:url", url],
    ["name", "twitter:title", title],
    ["name", "twitter:description", description],
  ];
  for (const [attr, name, value] of tags) {
    out = swap(out, metaTag(attr, name), `<meta ${attr}="${name}" content="${esc(value)}"/>`);
  }
  const json = JSON.stringify(jsonLd).replace(/</g, "\\u003c");
  return swap(out, /<\/head>/, `<script type="application/ld+json">${json}</script></head>`);
}

async function main() {
  const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "prerender-"));
  try {
    await bundle(outDir);
    const { pages, render, SITE } = require(path.join(outDir, "entry.js"));
    const template = fs.readFileSync(path.join(BUILD, "index.html"), "utf8");

    // Shell for client-only URLs. noindex keeps mistyped URLs (served with status 200) out of Google.
    fs.writeFileSync(
      path.join(BUILD, "app.html"),
      swap(swap(template, metaTag("name", "robots"), '<meta name="robots" content="noindex"/>'), /<link rel="canonical"[^>]*>/, ""),
    );

    for (const { path: url, seo } of pages) {
      const page = swap(seo ? withSeo(template, seo) : template, /<div id="root"><\/div>/, `<div id="root">${render(url)}</div>`);
      const dir = path.join(BUILD, url);
      fs.mkdirSync(dir, { recursive: true });
      fs.writeFileSync(path.join(dir, "index.html"), page);
    }

    const urls = pages.map(({ path: url }) => `  <url><loc>${SITE}${url}</loc></url>`).join("\n");
    fs.writeFileSync(
      path.join(BUILD, "sitemap.xml"),
      `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`,
    );
    console.log(`Prerendered ${pages.length} pages.`);
  } finally {
    fs.rmSync(outDir, { recursive: true, force: true });
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});

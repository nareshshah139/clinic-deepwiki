(function () {
  const slug = (s) => s.toLowerCase().trim().replace(/<[^>]+>/g, "").replace(/[^\w\s-]/g, "").replace(/\s+/g, "-");
  const diagrams = [];
  const renderer = new marked.Renderer();
  renderer.heading = (text, level) => `<h${level} id="${slug(text)}">${text}</h${level}>`;
  renderer.code = (code, lang) => {
    const esc = code.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    if (lang === "mermaid") { diagrams.push(code); return `<pre class="mermaid" data-i="${diagrams.length - 1}"></pre>`; }
    return `<pre><code class="language-${lang || ""}">${esc}</code></pre>`;
  };
  const md = JSON.parse(document.getElementById("source").textContent);
  const el = document.getElementById("content");
  el.innerHTML = DOMPurify.sanitize(marked.parse(md, { renderer, gfm: true }), { ADD_TAGS: ["details", "summary"] });
  el.querySelectorAll("pre.mermaid").forEach((pre) => { pre.textContent = diagrams[+pre.dataset.i]; });
  el.querySelectorAll('a[href^="http"]').forEach((a) => { a.target = "_blank"; a.rel = "noopener"; });
  mermaid.initialize({ startOnLoad: false, theme: "neutral", securityLevel: "strict" });
  mermaid.run({ nodes: el.querySelectorAll("pre.mermaid") }).catch((e) => console.warn(e));
  if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
  document.querySelector(".nav-toggle").addEventListener("click", () => document.body.classList.toggle("nav-open"));
})();

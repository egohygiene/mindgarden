/* Copyright 2026 Ego Hygiene. SPDX-License-Identifier: MIT. */
(() => {
  if (window.mindgardenGraphInstalled) return;
  window.mindgardenGraphInstalled = true;
  const base = new URL("../../", document.currentScript.src);
  const namespace = "http://www.w3.org/2000/svg";
  // A fresh Explorer 0.1.0 otherwise scrolls its active link into view and
  // moves Chromium's sequential focus start past the page's skip link.
  try {
    if (sessionStorage.getItem("explorerScrollTop") === null) sessionStorage.setItem("explorerScrollTop", "0");
  } catch (_) {
    // Storage can be disabled. The static skip link and reading remain usable.
  }
  // Native Quartz plugins use full slugs ending in /index. Keep their IDs and
  // backlink metadata while translating owned URLs to ordinary static routes.
  function canonicalLocation(value) {
    let url;
    try { url = new URL(value, location.href); } catch (_) { return null; }
    if (url.origin !== base.origin || !url.pathname.startsWith(base.pathname)) return null;
    const previous = url.pathname;
    if (/\/index(?:\.html)?$/.test(previous)) url.pathname = previous.replace(/index(?:\.html)?$/, "");
    else if (previous === new URL("relationships", base).pathname) url.pathname += ".html";
    return url.pathname === previous ? null : url.href;
  }
  function canonicalLinks(root) {
    if (!(root instanceof Element)) return;
    const anchors = root.matches("a[href]") ? [root] : [];
    anchors.push(...root.querySelectorAll("a[href]"));
    for (const anchor of anchors) {
      if (anchor.getAttribute("href").startsWith("#")) continue;
      const next = canonicalLocation(anchor.href);
      if (next) anchor.href = next;
    }
  }
  const navigation = new MutationObserver(records => {
    for (const record of records) {
      if (record.type === "attributes") canonicalLinks(record.target);
      else for (const node of record.addedNodes) canonicalLinks(node);
    }
  });
  navigation.observe(document.documentElement, {subtree: true, childList: true, attributes: true, attributeFilter: ["href"]});
  canonicalLinks(document.documentElement);
  const originalFetch = window.fetch.bind(window);
  window.fetch = (input, options) => {
    const method = options?.method || (input instanceof Request ? input.method : "GET");
    const next = /^(GET|HEAD)$/i.test(method) ? canonicalLocation(input instanceof Request ? input.url : input) : null;
    return originalFetch(next ? (input instanceof Request ? new Request(next, input) : next) : input, options);
  };
  function prepareThemeNavigation() {
    const dark = document.documentElement.getAttribute("saved-theme") === "dark";
    for (const button of document.querySelectorAll("button.darkmode")) {
      const icon = button.querySelector(dark ? ".nightIcon" : ".dayIcon");
      const label = icon?.getAttribute("aria-label") || icon?.querySelector("title")?.textContent;
      if (label && button.getAttribute("aria-label") !== label) button.setAttribute("aria-label", label);
    }
  }
  new MutationObserver(prepareThemeNavigation).observe(document.documentElement, {attributes: true, attributeFilter: ["saved-theme"]});
  const explorers = new Map();
  function prepareExplorerNavigation() {
    for (const [panel, observer] of explorers) {
      if (!panel.isConnected) { observer.disconnect(); explorers.delete(panel); }
    }
    for (const panel of document.querySelectorAll(".explorer")) {
      if (explorers.has(panel)) continue;
      const update = () => {
        const content = panel.querySelector(".explorer-content");
        if (!content || !content.id) return;
        const expanded = String(!panel.classList.contains("collapsed"));
        for (const button of panel.querySelectorAll("button.explorer-toggle")) {
          button.setAttribute("aria-expanded", expanded);
          button.setAttribute("aria-controls", content.id);
        }
        // The native controls own disclosure state; these are ordinary groups.
        panel.removeAttribute("aria-expanded");
        content.removeAttribute("aria-expanded");
      };
      const observer = new MutationObserver(update);
      observer.observe(panel, {attributes: true, attributeFilter: ["class", "aria-expanded"]});
      explorers.set(panel, observer);
      update();
    }
  }
  function element(name, attributes, text) {
    const node = document.createElementNS(namespace, name);
    for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, String(value));
    if (text !== undefined) node.textContent = text;
    return node;
  }
  async function render() {
    prepareThemeNavigation();
    prepareExplorerNavigation();
    const skip = document.querySelector(".mindgarden-skip-link");
    if (skip && !skip.dataset.bound) {
      skip.dataset.bound = "true";
      skip.addEventListener("click", event => {
        const target = document.getElementById("mindgarden-main");
        if (!target) return;
        event.preventDefault();
        event.stopPropagation();
        target.focus({preventScroll: true});
        target.scrollIntoView({block: "start", behavior: "instant"});
      });
    }
    const host = document.getElementById("mindgarden-graph");
    if (!host || host.dataset.rendered) return;
    host.dataset.rendered = "true";
    const status = host.querySelector("[role=status]");
    const controls = [...host.querySelectorAll("button")];
    controls.forEach(button => { button.disabled = true; });
    try {
      const [graph, index] = await Promise.all(["graph.json", "index.json"].map(async name => {
        const response = await fetch(new URL(name, base), {credentials: "omit"});
        if (!response.ok) throw new Error("Unavailable graph");
        return response.json();
      }));
      if (graph.schema !== "mindgarden.federation-graph/v1" || index.schema !== "mindgarden.federation-index/v1") throw new Error("Unsupported graph");
      if (graph.nodes.length > 200) {
        status.textContent = "This selection exceeds the 200-node interactive preview budget. The complete relationship list remains below.";
        return;
      }
      const records = new Map(index.records.map(record => [record.reference.id, record]));
      const nodes = graph.nodes.filter(node => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(node.id) && records.has(node.id));
      const svg = host.querySelector("svg");
      svg.replaceChildren();
      const positions = new Map(nodes.map((node, i) => [node.id, {x: 400 + 265 * Math.cos(2 * Math.PI * i / Math.max(nodes.length, 1)), y: 260 + 170 * Math.sin(2 * Math.PI * i / Math.max(nodes.length, 1))}]));
      for (const edge of graph.edges) {
        const from = positions.get(edge.source.id), to = positions.get(edge.target.id);
        if (from && to) {
          const line = element("line", {x1: from.x, y1: from.y, x2: to.x, y2: to.y, class: "mindgarden-edge", "aria-hidden": "true"});
          line.append(element("title", {}, edge.type));
          svg.append(line);
        }
      }
      for (const node of nodes) {
        const position = positions.get(node.id), record = records.get(node.id);
        const link = element("a", {href: new URL("notes/" + encodeURIComponent(node.id) + "/", base).href, "aria-label": `${node.id}: ${record.title}`, tabindex: 0});
        link.append(element("circle", {cx: position.x, cy: position.y, r: 13, class: "mindgarden-node"}));
        link.append(element("text", {x: position.x, y: position.y + 32, "text-anchor": "middle", class: "mindgarden-node-label"}, node.id));
        svg.append(link);
      }
      let zoom = 1;
      function update(delta) {
        zoom = Math.max(0.5, Math.min(3, zoom + delta));
        svg.setAttribute("viewBox", `${400 - 400 / zoom} ${260 - 260 / zoom} ${800 / zoom} ${520 / zoom}`);
      }
      host.querySelector('[data-zoom="in"]').onclick = () => update(0.25);
      host.querySelector('[data-zoom="out"]').onclick = () => update(-0.25);
      host.querySelector('[data-zoom="reset"]').onclick = () => { zoom = 1; update(0); };
      controls.forEach(button => { button.disabled = nodes.length === 0; });
      status.textContent = nodes.length ? "Use Tab to select a note, or the zoom controls to explore. The complete typed relationships are listed below." : "No reviewed nodes are selected yet.";
    } catch (_) {
      status.textContent = "The interactive view is unavailable. The complete relationship list remains below.";
    }
  }
  document.addEventListener("DOMContentLoaded", render);
  document.addEventListener("nav", render);
  document.addEventListener("render", render);
  render();
})();

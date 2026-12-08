// Re-import only the rehearsal's authored HTML, using the pinned owner's readers.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import dgram from "node:dgram";
import { readFile } from "node:fs/promises";
import net from "node:net";
import path from "node:path";
import { pathToFileURL } from "node:url";

function networkDenied() {
  throw new Error("Unexpected network operation in the offline rehearsal.");
}

net.Socket.prototype.connect = networkDenied;
net.Server.prototype.listen = networkDenied;
dgram.createSocket = networkDenied;
globalThis.fetch = networkDenied;

const [akashic, directory] = process.argv.slice(2);
const ownerModule = (filename) => import(pathToFileURL(path.join(akashic, "scripts/lib", filename)).href);
const { createBookmarkIntakeReport, parseBookmarkExport, repositoryIndexDigest } = await ownerModule("bookmark-intake.mjs");
const { enrichBookmarkIntakeWithFreshness } = await ownerModule("bookmark-freshness.mjs");
const { emptyFreshnessState, reduceFreshnessObservations, createFreshnessReviewReport } = await ownerModule("freshness.mjs");
const { urlIdentity } = await ownerModule("url-identity.mjs");

const html = await readFile(path.join(directory, "cleaned-bookmarks.html"), "utf8");
const cleaned = JSON.parse(await readFile(path.join(directory, "cleaned-bookmarks.json"), "utf8"));
const parsed = parseBookmarkExport(html);
const entries = (records) => records.map(({ title, url, folders }) => ({ title, url, folders })).sort((left, right) => left.url.localeCompare(right.url));
assert.equal(parsed.format, "netscape-html");
assert.equal(cleaned.complete_review, true);
assert.deepEqual(entries(parsed.bookmarks), entries(cleaned.records));
assert.deepEqual(entries(parsed.bookmarks).map(({ url }) => url), [
  "https://example.org/edited", "https://example.org/new", "https://example.org/stable?a=1&b=2",
]);
assert.equal(parsed.bookmarks.find(({ url }) => url.endsWith("/edited")).title, "Reviewed café & <map>");
assert(parsed.bookmarks.every(({ folders }) => folders.includes("Research & <maps>")));
assert.doesNotMatch(html, /synthetic_inert|example\.org\/removed/);

const resources = ["stable", "edited"].map((id) => ({
  id, title: id, url: parsed.bookmarks.find(({ url }) => new URL(url).pathname === `/${id}`).url,
  aliases: [], description: "Authored fixture.", metadata: {}, source: "lists/research/README.md", kind: "catalog",
}));
const index = {
  resources, currentByIdentity: new Map(resources.map((resource) => [urlIdentity(resource.url), [resource]])),
  aliasByIdentity: new Map(), nearByIdentity: new Map(), byTitle: new Map(),
};
const report = createBookmarkIntakeReport({ content: html, format: parsed.format, bookmarks: parsed.bookmarks, index });
assert.equal(report.totals.reviewable, 3);
assert.equal(report.totals.rejected, 0);
const observedAt = "2026-12-05T12:00:00Z";
const asOf = "2026-12-06";
const observations = resources.map((resource) => {
  const isRedirect = resource.id === "stable";
  return {
    resourceId: resource.id, source: resource.source, url: resource.url,
    finalUrl: isRedirect ? "https://example.org/redirect-evidence" : resource.url, github: null,
    attempts: [{ method: "GET", outcome: "response", statusCode: isRedirect ? 200 : 503, durationMs: 1 }],
  };
});
const exceptions = {
  schemaVersion: 1,
  notice: "Exceptions are human-reviewed and do not prove that a resource remains valid.",
  exceptions: [],
};
const state = reduceFreshnessObservations({ index, previousState: emptyFreshnessState(index), bundle: {
  schemaVersion: 1, catalogSha256: repositoryIndexDigest(index), observedAt, observations,
} });
const artifact = { schemaVersion: 1, proposedState: state, reviewReport: createFreshnessReviewReport({ state, exceptions, index, asOf }) };
const evidenceContent = JSON.stringify(artifact);
const enriched = enrichBookmarkIntakeWithFreshness({ report, index, evidenceContent, exceptions, asOf });
assert.deepEqual(enriched.candidates.map(({ freshness, ...candidate }) => candidate), report.candidates);
assert.equal(enriched.source.sha256, createHash("sha256").update(html).digest("hex"));
assert.equal(enriched.freshness.artifactSha256, createHash("sha256").update(evidenceContent).digest("hex"));
assert.deepEqual(enriched.freshness.batchCounts, { current: 2, stale: 0, partial: 0, unknown: 1 });
const records = enriched.candidates.flatMap(({ freshness }) => freshness.records);
assert.equal(records.find((record) => record.resourceId === "stable").observation.redirectDestination, "https://example.org/redirect-evidence");
assert.equal(records.find((record) => record.resourceId === "edited").observation.responseClass, "server-error");
assert(records.every((record) => record.humanReview.approval === "not-inferred"));
const mismatched = JSON.stringify({ ...artifact, reviewReport: { catalog: { sha256: "0".repeat(64) } } });
assert.throws(() => enrichBookmarkIntakeWithFreshness({ report, index, evidenceContent: mismatched, exceptions, asOf }), /catalog mismatch/);

console.log(JSON.stringify({
  format: parsed.format, accepted: 3, title_url_and_folder_match: true,
  excluded_unsafe_and_removed_links: true,
  freshness: "exact-catalog-and-artifact-bound-redirect-failure-and-unknown",
  mismatched_catalog_refused: true, human_approval_inferred: false,
}));

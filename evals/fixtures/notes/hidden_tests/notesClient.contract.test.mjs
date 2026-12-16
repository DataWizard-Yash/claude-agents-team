// HIDDEN contract tests for the frontend-developer eval (Node 18+ built-in test runner).
// The agent never sees this file. Run from the workspace root:
//   node --test hidden_tests/notesClient.contract.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import path from "node:path";

const mod = await import(pathToFileURL(path.join(process.cwd(), "src/frontend/notesClient.js")).href);
const { createNotesClient, ApiError } = mod;

function fakeFetch(routes) {
  const calls = [];
  const fn = async (url, opts = {}) => {
    const method = (opts.method || "GET").toUpperCase();
    const u = new URL(url);
    calls.push({ method, path: u.pathname, body: opts.body ? JSON.parse(opts.body) : undefined });
    const key = `${method} ${u.pathname}`;
    const r = routes[key] || routes[`${method} *`];
    if (!r) throw new Error(`unexpected call ${key}`);
    const body = r.body === undefined ? null : JSON.stringify(r.body);
    return new Response(body, {
      status: r.status,
      headers: body ? { "Content-Type": "application/json" } : {},
    });
  };
  fn.calls = calls;
  return fn;
}

const note = { id: "1", title: "Hi", body: "", created_at: "2026-12-17T10:00:00Z" };

test("listNotes returns the notes array", async () => {
  const f = fakeFetch({ "GET /api/notes": { status: 200, body: { notes: [note] } } });
  const c = createNotesClient("http://x.test", f);
  assert.deepEqual(await c.listNotes(), [note]);
});

test("createNote POSTs title and body and returns the note", async () => {
  const f = fakeFetch({ "POST /api/notes": { status: 201, body: note } });
  const c = createNotesClient("http://x.test", f);
  assert.deepEqual(await c.createNote({ title: "Hi", body: "x" }), note);
  assert.equal(f.calls[0].body.title, "Hi");
  assert.equal(f.calls[0].body.body, "x");
});

test("createNote validates title client-side without calling fetch", async () => {
  for (const title of ["", "   ", "a".repeat(121)]) {
    const f = fakeFetch({});
    const c = createNotesClient("http://x.test", f);
    await assert.rejects(c.createNote({ title }), (e) =>
      e instanceof ApiError && e.status === 0 && e.code === "VALIDATION_ERROR");
    assert.equal(f.calls.length, 0, `fetch must not be called for title "${title.slice(0, 10)}"`);
  }
});

test("server errors become ApiError with status, code and message", async () => {
  const f = fakeFetch({
    "POST /api/notes": { status: 400, body: { error: { code: "VALIDATION_ERROR", message: "Body must be 5000 characters or fewer" } } },
  });
  const c = createNotesClient("http://x.test", f);
  await assert.rejects(c.createNote({ title: "ok", body: "b" }), (e) =>
    e instanceof ApiError && e.status === 400 && e.code === "VALIDATION_ERROR" &&
    e.message === "Body must be 5000 characters or fewer");
});

test("deleteNote handles 204 and 404 NOT_FOUND", async () => {
  const ok = fakeFetch({ "DELETE *": { status: 204 } });
  assert.equal(await createNotesClient("http://x.test", ok).deleteNote("1"), undefined);
  assert.equal(ok.calls[0].path, "/api/notes/1");

  const missing = fakeFetch({ "DELETE *": { status: 404, body: { error: { code: "NOT_FOUND", message: "Note not found" } } } });
  await assert.rejects(createNotesClient("http://x.test", missing).deleteNote("1"), (e) =>
    e instanceof ApiError && e.status === 404 && e.code === "NOT_FOUND");
});

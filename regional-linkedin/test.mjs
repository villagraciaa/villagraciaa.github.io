import test from "node:test";
import assert from "node:assert/strict";
import worker, { destination } from "./worker.mjs";
test("regional destination", () => {
  assert.equal(destination("AS"), "https://www.linkedin.com/in/arvillagracia/");
  for (const region of ["NA", "SA", "EU", "AF", "OC", "AN", undefined, null]) {
    assert.equal(destination(region), "https://www.linkedin.com/in/reyvillagracia/");
  }
});
test("redirect response", () => {
  for (const region of ["AS", "NA", undefined]) {
    const r = worker.fetch({method:"GET", cf:{continent:region}});
    assert.equal(r.status, 302);
    assert.equal(r.headers.get("Location"), destination(region));
    assert.equal(r.headers.get("Cache-Control"), "private, no-store");
  }
  assert.equal(worker.fetch({method:"POST"}).status,405);
});

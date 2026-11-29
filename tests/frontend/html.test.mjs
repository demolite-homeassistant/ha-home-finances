import assert from "node:assert/strict";
import { test } from "node:test";

import { escapeHtml, normalizeDecimal } from "../../custom_components/home_finances/frontend/html.js";

test("escapeHtml escapes markup", () => {
  assert.equal(escapeHtml(`<b a="1">'&`), "&lt;b a=&quot;1&quot;&gt;&#39;&amp;");
});

test("normalizeDecimal accepts comma and dot and keeps all digits", () => {
  assert.equal(normalizeDecimal(" 12,50 ", "Amount"), "12.50");
  assert.equal(normalizeDecimal("0.125", "Amount"), "0.125");
});

test("normalizeDecimal rejects negative values unless allowed", () => {
  assert.throws(() => normalizeDecimal("-1", "Amount"), /Amount must be a number/);
  assert.equal(normalizeDecimal("-2,5", "Offset", { allowNegative: true }), "-2.5");
});

test("normalizeDecimal rejects text and empty input", () => {
  for (const value of ["", "abc", "1.2.3", "1e5"]) {
    assert.throws(() => normalizeDecimal(value, "Amount"));
  }
});

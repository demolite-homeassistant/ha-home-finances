import assert from "node:assert/strict";
import { test } from "node:test";

import { availablePersonEntities, initials, personInfo, renderPerson } from "../../custom_components/home_finances/frontend/people.js";

const states = {
  "person.anna": { entity_id: "person.anna", attributes: { friendly_name: "Anna", entity_picture: "/a.png" } },
  "person.ben": { entity_id: "person.ben", attributes: { friendly_name: "Ben" } },
  "sensor.power": { entity_id: "sensor.power", attributes: {} },
};

test("personInfo uses the HA name and picture", () => {
  assert.deepEqual(personInfo(states, { entity_id: "person.anna" }), { name: "Anna", picture: "/a.png", missing: false });
});

test("personInfo marks people deleted in HA as missing", () => {
  assert.deepEqual(personInfo(states, { entity_id: "person.gone" }), { name: "person.gone", picture: null, missing: true });
});

test("availablePersonEntities lists only unused person entities", () => {
  const budget = { people: [{ entity_id: "person.anna" }] };
  assert.deepEqual(availablePersonEntities(states, budget), [{ entityId: "person.ben", name: "Ben" }]);
});

test("renderPerson shows initials without picture and escapes the name", () => {
  const html = renderPerson({ name: "<x> y", picture: null, missing: true });
  assert.match(html, /&lt;x&gt; y/);
  assert.match(html, /Missing in Home Assistant/);
  assert.equal(initials("person.gone"), "PG");
});

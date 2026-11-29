import { escapeHtml } from "./html.js";

const PERSON_PREFIX = "person.";

/**
 * Return the display name, picture and missing flag of a budget person from the HA states.
 */
export function personInfo(states, person) {
  const state = states[person.entity_id];
  return {
    name: state?.attributes.friendly_name ?? person.entity_id,
    picture: state?.attributes.entity_picture ?? null,
    missing: !state,
  };
}

/**
 * Return the HA person entities that are not part of the budget yet, sorted by name.
 */
export function availablePersonEntities(states, budget) {
  const used = new Set(budget.people.map((person) => person.entity_id));
  return Object.values(states)
    .filter((state) => state.entity_id.startsWith(PERSON_PREFIX) && !used.has(state.entity_id))
    .map((state) => ({ entityId: state.entity_id, name: state.attributes.friendly_name ?? state.entity_id }))
    .sort((left, right) => left.name.localeCompare(right.name));
}

/**
 * Render the avatar and name of a budget person, marking people missing in HA.
 */
export function renderPerson(info) {
  const avatar = info.picture
    ? `<img class="avatar" src="${escapeHtml(info.picture)}" alt="">`
    : `<span class="avatar">${escapeHtml(initials(info.name))}</span>`;
  const missing = info.missing ? ` <span class="badge">Missing in Home Assistant</span>` : "";
  return `<span class="person">${avatar}<span>${escapeHtml(info.name)}${missing}</span></span>`;
}

/**
 * Return up to two initials of a name.
 */
export function initials(name) {
  return name
    .split(/[\s._-]+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join("");
}

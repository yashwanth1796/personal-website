import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";
import { renderToStaticMarkup } from "react-dom/server";
import ClassicView from "../src/components/ClassicView";
import experiences from "../src/data/experiences.json";
import { profile } from "../src/data/profile";
import projects from "../src/data/projects.json";
import { layout, stations } from "../src/lib/transit";

const aiClaims = /\b(?:LLMs?|LangChain|OpenAI|embeddings?|RAG|Copilot|Tabnine|AI|MCP|Claude)\b/i;

test("AI experience is attributed only to SurveyMonkey", () => {
  for (const experience of experiences) {
    if (experience.company === "SurveyMonkey") continue;
    assert.doesNotMatch(JSON.stringify(experience), aiClaims, experience.company);
  }
  for (const project of projects) {
    assert.ok(experiences.some(role => role.company === project.company), `Unknown employer: ${project.company}`);
    if (project.company === "SurveyMonkey") continue;
    assert.doesNotMatch(JSON.stringify(project), aiClaims, project.title);
  }
});

test("current role and full dates agree with the career data", () => {
  assert.equal(stations.filter(role => role.current).length, 1);
  for (const role of stations) {
    assert.equal(role.current, role.period.endsWith("Present"), role.company);
  }
});

test("the featured Wrench case study is on both maps and expanded in the list", () => {
  const featured = projects.filter(project => project.featured);
  assert.equal(featured.length, 1);
  assert.match(featured[0].title, /Wrench MCP/);
  const html = renderToStaticMarkup(<ClassicView showWriting={false} />);
  for (const orientation of ["horizontal", "vertical"] as const) {
    const map = layout(orientation);
    const stop = map.projects.flatMap(group => group.stops).find(project => project.featured);
    assert.ok(stop?.caseStudy);
    assert.equal(stations[stop.station].company, "SurveyMonkey");
    assert.ok(stop.lanes.includes("ai") && stop.lanes.includes("react"));
    assert.ok(html.includes(`<details id="${stop.id}" open`));
    assert.ok(html.includes(stop.caseStudy.result));
    if (orientation === "vertical") {
      const stops = map.projects.find(group => group.station === stop.station)!.stops;
      assert.ok(stops.every(item => item.y + 16 < map.terminus.y), "project stops clear the terminus");
    }
  }
});

test("the public profile links to LinkedIn and both resume files without JavaScript", () => {
  const html = renderToStaticMarkup(<ClassicView showWriting={false} />);
  assert.ok(html.includes(`href="${profile.linkedin}"`));
  assert.notEqual(profile.primaryResume, profile.frontendResume);
  for (const path of [profile.primaryResume, profile.frontendResume]) {
    assert.ok(existsSync(`public${path}`), path);
    assert.ok(html.includes(`href="${path}" download`), path);
  }
});

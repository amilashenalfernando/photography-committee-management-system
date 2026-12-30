const test = require("node:test");
const assert = require("node:assert/strict");
const { interval } = require("./clock.cjs");
test("coverage display starts at report time", () => {
  assert.equal(interval("08:30:00", "11:00:00"), "08:30 – 11:00");
});

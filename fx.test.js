"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const { stackScale, shakeAmplitude, particleCount, flyerCount, odometerValues } = require("./fx.js");

test("stack scale grows from the committed total and caps at 1.6", () => {
  assert.equal(stackScale(0), 1);
  assert.equal(stackScale(8), 1.4);
  assert.equal(stackScale(80), 1.6);
});

test("stack shake grows and caps at 10 pixels", () => {
  assert.ok(shakeAmplitude(4) > shakeAmplitude(2));
  assert.equal(shakeAmplitude(80), 10);
});

test("particle burst is capped at 60", () => {
  assert.ok(particleCount(2) < particleCount(4));
  assert.equal(particleCount(80), 60);
});

test("flyer count follows the stack up to twelve", () => {
  assert.equal(flyerCount(0), 0);
  assert.equal(flyerCount(8), 8);
  assert.equal(flyerCount(12), 12);
  assert.equal(flyerCount(80), 12);
});

test("odometer includes the previous and committed totals in at most twelve steps", () => {
  assert.deepEqual(odometerValues(3, 3), [3]);
  assert.deepEqual(odometerValues(6, 8), [6, 7, 8]);
  for (const [from, to] of [[6, 1000000], [1000000, 6]]) {
    const values = odometerValues(from, to);
    assert.equal(values[0], from);
    assert.equal(values.at(-1), to);
    assert.ok(values.length - 1 <= 12);
    assert.ok(values.slice(1).every((value, i) => Math.sign(value - values[i]) === Math.sign(to - from)));
  }
});

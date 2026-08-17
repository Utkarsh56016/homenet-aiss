const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const { validateRq4Governance } = require('./validate-rq4-governance.cjs');

test('validates clean RQ4 governance state', () => {
  const result = validateRq4Governance();
  assert.strictEqual(result.valid, true, `Validation errors: ${result.errors.join('; ')}`);
  assert.strictEqual(result.errors.length, 0);
});

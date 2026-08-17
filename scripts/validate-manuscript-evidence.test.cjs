const test = require('node:test');
const assert = require('node:assert/strict');
const { validateManuscriptEvidence } = require('./validate-manuscript-evidence.cjs');

test('validates manuscript evidence registry successfully', () => {
  const result = validateManuscriptEvidence();
  assert.equal(result, true, 'Manuscript evidence validation must pass on clean reconciled artifacts');
});

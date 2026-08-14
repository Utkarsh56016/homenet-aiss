'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const {
  validateStructuredRecord,
  validateStatusSeparation,
} = require('./validate-phase0-contract.cjs');

const ROOT = path.resolve(__dirname, '..');
const schema = JSON.parse(fs.readFileSync(
  path.join(ROOT, 'schemas/phase0/research-contract.schema.json'),
  'utf8',
));
const validFixture = JSON.parse(fs.readFileSync(
  path.join(ROOT, 'fixtures/phase0/valid/non-final-contract.json'),
  'utf8',
));
const invalidFixture = JSON.parse(fs.readFileSync(
  path.join(ROOT, 'fixtures/phase0/invalid/status-conflation.json'),
  'utf8',
));

test('accepts a NON-FINAL contract collection with stable identities and unresolved values', () => {
  const result = validateStructuredRecord(validFixture, schema);

  assert.equal(result.ok, true, result.diagnostics.map((item) => item.message).join('\n'));
  assert.equal(validFixture.artifact_status, 'NON-FINAL');
});

test('reports path-specific diagnostics for required identity fields', () => {
  const record = structuredClone(validFixture);
  delete record.records[0].record_id;
  delete record.records[0].record_kind;
  delete record.records[0].gate_ref;

  const result = validateStructuredRecord(record, schema);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$..records[0].record_id', '$..records[0].record_kind', '$..records[0].gate_ref'],
  );
});

test('rejects duplicate identifiers and dangling cross-record references deterministically', () => {
  const record = structuredClone(validFixture);
  record.records[1].record_id = record.records[0].record_id;
  record.records[2].references.push('record-does-not-exist');

  const result = validateStructuredRecord(record, schema);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$..records[1].record_id', '$..records[2].references[1]'],
  );
});

test('rejects engineering status conflation with research approval or hypothesis support', () => {
  const result = validateStatusSeparation(invalidFixture);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$..research_gate_status', '$..hypothesis_outcome'],
  );
});

test('rejects frozen NON-FINAL methodology selections', () => {
  const record = structuredClone(validFixture);
  record.records[4].claim_status = 'frozen';
  record.records[4].methodology.final_threshold = 0.91;

  const result = validateStructuredRecord(record, schema);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$..records[4].claim_status', '$..records[4].methodology.final_threshold'],
  );
});

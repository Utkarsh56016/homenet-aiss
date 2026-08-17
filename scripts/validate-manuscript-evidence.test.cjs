const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { validateManuscriptEvidence } = require('./validate-manuscript-evidence.cjs');

test('validates clean manuscript evidence registry successfully', () => {
  const result = validateManuscriptEvidence();
  assert.equal(result, true, 'Manuscript evidence validation must pass on clean reconciled artifacts');
});

test('detects correct policy latency values and differences', () => {
  const repoRoot = path.resolve(__dirname, '..');
  const master = JSON.parse(fs.readFileSync(path.join(repoRoot, 'research', 'manuscript-evidence', 'evidence-registry.json'), 'utf8'));
  const rq2 = master.frozen_evidence_summary.rq2;

  assert.equal(rq2.p1_mean_latency_ns, 641.51076, 'P1 mean latency must be 641.51076 ns');
  assert.equal(rq2.p2_mean_latency_ns, 721.60112, 'P2 mean latency must be 721.60112 ns');
  assert.ok(Math.abs(rq2.p2_minus_p1_mean_latency_diff_ns - 80.09036) < 1e-4, 'P2 - P1 mean diff must be 80.09036 ns');

  assert.equal(rq2.p1_median_latency_ns, 612, 'P1 median latency must be 612 ns');
  assert.equal(rq2.p2_median_latency_ns, 731, 'P2 median latency must be 731 ns');
  assert.equal(rq2.p2_minus_p1_median_latency_diff_ns, 119, 'P2 - P1 median diff must be 119 ns');
});

test('verifies per-device source-order contiguous split terminology', () => {
  const repoRoot = path.resolve(__dirname, '..');
  const packs = fs.readFileSync(path.join(repoRoot, 'research', 'manuscript-evidence', 'section-evidence-packs.md'), 'utf8');
  assert.ok(packs.includes('source-order contiguous'), 'Evidence pack must include source-order contiguous terminology');
  assert.ok(!packs.includes('temporal split'), 'Evidence pack must not contain unsupported "temporal split" phrasing');
});

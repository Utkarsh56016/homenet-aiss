'use strict';

const assert = require('node:assert/strict');
const cp = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const {
  validateDocument,
  validateStructuredRecord,
  validateStatusSeparation,
  validateTerminology,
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
const terminologyFixturePath = path.join(ROOT, 'fixtures/phase0/invalid/terminology-overclaim.md');
const terminologyFixture = fs.readFileSync(terminologyFixturePath, 'utf8');

test('accepts a NON-FINAL contract collection with stable identities and unresolved values', () => {
  const result = validateStructuredRecord(validFixture, schema);

  assert.equal(result.ok, true, result.diagnostics.map((item) => item.message).join('\n'));
  assert.equal(validFixture.artifact_status, 'NON-FINAL');
});

test('reports path-specific diagnostics for required identity fields', () => {
  const record = structuredClone(validFixture);
  delete record.records[6].record_id;
  delete record.records[6].record_kind;
  delete record.records[6].gate_ref;

  const result = validateStructuredRecord(record, schema);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$.records[6].record_id', '$.records[6].record_kind', '$.records[6].gate_ref'],
  );
});

test('rejects duplicate identifiers and dangling cross-record references deterministically', () => {
  const record = structuredClone(validFixture);
  record.records[6].record_id = record.records[4].record_id;
  record.records[2].references.push('record-does-not-exist');

  const result = validateStructuredRecord(record, schema);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$.records[6].record_id', '$.records[2].references[1]'],
  );
});

test('rejects engineering status conflation with research approval or hypothesis support', () => {
  const result = validateStatusSeparation(invalidFixture);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$.research_gate_status', '$.hypothesis_outcome'],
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
    ['$.records[4].claim_status', '$.records[4].methodology.final_threshold'],
  );
});

test('rejects every locked terminology overclaim with a line-level diagnostic', () => {
  const result = validateTerminology(terminologyFixture, 'fixtures/phase0/invalid/terminology-overclaim.md');

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    [3, 4, 5, 6, 7, 8, 9, 10].map((line) => `fixtures/phase0/invalid/terminology-overclaim.md:${line}`),
  );
  assert.match(result.diagnostics[3].message, /trusted-benign normality training/i);
  assert.match(result.diagnostics[4].message, /Engineering Ship/i);
});

test('allows caveats that prohibit a locked terminology overclaim', () => {
  const content = [
    'Detector/model agreement must not be called calibrated confidence unless experimentally validated.',
    'Firewall DROP must not be described as VLAN isolation or VLAN quarantine.',
    'An OUI/manufacturer heuristic is not exact device-specific CVE/CVSS attribution.',
    'Malicious deception observations must not enter trusted-benign normality training unless an explicitly approved exception experiment justifies it.',
    'GSD Ship does not establish research-gate approval, hypothesis support, scientific validation, publication evidence, or paper claim validation.',
  ].join('\n');

  assert.equal(validateTerminology(content).ok, true);
});

test('validates only the requested area and reports document metadata/status gaps', () => {
  const result = validateDocument('foundation', { root: ROOT, schema });

  assert.equal(result.ok, true, result.diagnostics.map((item) => item.message).join('\n'));
});

test('rejects empty evidence and gate-reference sections alongside conflated document statuses', (t) => {
  const root = fs.mkdtempSync(path.join(process.cwd(), 'phase0-document-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  fs.writeFileSync(
    path.join(root, 'contract.md'),
    [
      '# Evidence Links',
      '# Gate References',
      '# Status Separation',
      'engineering_acceptance_status: passed',
      'research_gate_status: approved',
      'hypothesis_outcome: supported',
      'decision_evidence.research_gate: []',
      'decision_evidence.hypothesis: []',
    ].join('\n'),
  );
  const documentSchema = {
    areas: {
      sample: {
        files: [{
          path: 'contract.md',
          sections: ['Evidence Links', 'Gate References'],
          required_nonempty_sections: ['Evidence Links', 'Gate References'],
        }],
      },
    },
  };

  const result = validateDocument('sample', { root, schema: documentSchema });

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    [
      'contract.md',
      'contract.md',
      'contract.md:$.research_gate_status',
      'contract.md:$.hypothesis_outcome',
    ],
  );
  assert.match(result.diagnostics[0].message, /Evidence Links/);
  assert.match(result.diagnostics[1].message, /Gate References/);
});

test('runs every populated area with --all without checking unrelated repository paths', (t) => {
  const root = fs.mkdtempSync(path.join(process.cwd(), 'phase0-all-areas-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const areas = {};
  for (const area of ['literature', 'experiment', 'evaluation', 'safety', 'gates']) {
    const relativePath = `research/${area}/record.md`;
    const absolutePath = path.join(root, relativePath);
    fs.mkdirSync(path.dirname(absolutePath), { recursive: true });
    fs.writeFileSync(absolutePath, '# Evidence Links\n- evidence-record\n# Gate References\n- gate-record\n');
    areas[area] = {
      files: [{
        path: relativePath,
        sections: ['Evidence Links', 'Gate References'],
        required_nonempty_sections: ['Evidence Links', 'Gate References'],
      }],
    };
  }
  const schemaPath = path.join(root, 'schemas/phase0/research-contract.schema.json');
  fs.mkdirSync(path.dirname(schemaPath), { recursive: true });
  fs.writeFileSync(schemaPath, JSON.stringify({ areas }));

  const outcome = cp.spawnSync(
    process.execPath,
    ['scripts/validate-phase0-contract.cjs', '--root', root, '--all'],
    { cwd: ROOT, encoding: 'utf8' },
  );

  assert.equal(outcome.status, 0, outcome.stderr);
  assert.match(outcome.stdout, /validation passed/i);
});

test('routes a Markdown terminology fixture through the CLI', () => {
  const outcome = cp.spawnSync(
    process.execPath,
    ['scripts/validate-phase0-contract.cjs', '--fixture', 'fixtures/phase0/invalid/terminology-overclaim.md'],
    { cwd: ROOT, encoding: 'utf8' },
  );

  assert.equal(outcome.status, 1);
  assert.match(outcome.stderr, /Unsupported uncertainty claim/);
  assert.match(outcome.stderr, /Engineering Ship/);
});

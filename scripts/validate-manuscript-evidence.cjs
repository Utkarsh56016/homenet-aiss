#!/usr/bin/env node
const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..');
const evidenceDir = path.join(repoRoot, 'research', 'manuscript-evidence');

function readJson(filename) {
  const filePath = path.join(evidenceDir, filename);
  if (!fs.existsSync(filePath)) {
    throw new Error(`Missing expected manuscript evidence file: ${filename}`);
  }
  return JSON.parse(fs.readFileSync(filePath, 'utf8'));
}

function readText(filename) {
  const filePath = path.join(evidenceDir, filename);
  if (!fs.existsSync(filePath)) {
    throw new Error(`Missing expected manuscript evidence file: ${filename}`);
  }
  return fs.readFileSync(filePath, 'utf8');
}

function validateManuscriptEvidence() {
  const errors = [];

  // 1. Validate Master Registry
  const master = readJson('evidence-registry.json');
  if (master.schema_version !== '1.0.0') {
    errors.push('evidence-registry.json: schema_version must be 1.0.0');
  }
  if (master.governance_status !== 'RESEARCH_SCOPE_COMPLETE_WITH_DECLARED_DEFERRALS') {
    errors.push(`evidence-registry.json: invalid governance_status ${master.governance_status}`);
  }
  if (master.manuscript_readiness_status !== 'MANUSCRIPT_EVIDENCE_CORRECTED_AND_READY_FOR_EXTERNAL_REVIEW') {
    errors.push(`evidence-registry.json: invalid manuscript_readiness_status ${master.manuscript_readiness_status}`);
  }

  const ds = master.frozen_evidence_summary.dataset;
  if (ds.benign_train_rows !== 333556 || ds.benign_validation_rows !== 111183 ||
      ds.benign_final_test_rows !== 111193 || ds.attack_final_test_rows !== 6506674 ||
      ds.total_final_evaluation_rows !== 6617867 || ds.devices_count !== 9 ||
      ds.features_count !== 115 || ds.attack_source_files_count !== 80) {
    errors.push('evidence-registry.json: dataset split counts mismatch frozen authoritative values');
  }

  // 2. Validate Table Registry
  const tables = readJson('table-registry.json');
  if (tables.total_tables !== 10 || tables.tables.length !== 10) {
    errors.push(`table-registry.json: expected 10 tables, found ${tables.tables.length}`);
  }

  const t1 = tables.tables.find(t => t.table_id === 'T1');
  if (!t1 || t1.population_summary.benign_train_rows !== 333556 || t1.population_summary.total_final_evaluation_rows !== 6617867) {
    errors.push('table-registry.json: T1 population summary does not match frozen values');
  }

  const t2 = tables.tables.find(t => t.table_id === 'T2');
  if (!t2 || t2.detector_specifications.isolation_forest.max_samples !== 'auto' ||
      t2.detector_specifications.autoencoder.batch_size !== 256 ||
      t2.detector_specifications.autoencoder.max_epochs !== 100) {
    errors.push('table-registry.json: T2 detector specifications do not match frozen contract');
  }

  const t3 = tables.tables.find(t => t.table_id === 'T3');
  if (!t3 || t3.empirical_values.AE.macro_tpr !== 0.7207 || t3.empirical_values.OR.macro_fpr !== 0.0162 ||
      t3.empirical_values.AND.macro_fpr !== 0.0023 || t3.empirical_values.IF.macro_fpr !== 0.0088) {
    errors.push('table-registry.json: T3 RQ1 primary q=0.01 values do not match frozen values');
  }

  const t4 = tables.tables.find(t => t.table_id === 'T4');
  if (!t4 || t4.empirical_values.IF.macro_f1 !== 0.731297 || t4.empirical_values.OR.macro_fpr !== 0.0841) {
    errors.push('table-registry.json: T4 RQ1 secondary q=0.05 values do not match frozen values');
  }

  const t5 = tables.tables.find(t => t.table_id === 'T5');
  const expectedBatches = [1, 16, 64, 256, 1024];
  expectedBatches.forEach(b => {
    if (!t5.throughput_rows_per_sec[`batch_${b}`]) {
      errors.push(`table-registry.json: T5 missing batch size ${b}`);
    }
  });

  const t6 = tables.tables.find(t => t.table_id === 'T6');
  if (!t6 || t6.fixture_details.fixture_shape !== '100 x 115' || t6.fixture_details.pass_status !== 'ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE') {
    errors.push('table-registry.json: T6 ARM64 fixture details do not match frozen contract');
  }

  const t8 = tables.tables.find(t => t.table_id === 'T8');
  if (!t8 || Math.abs(t8.statistical_summary.cross_seed_mean - (-0.0032169365237775817)) > 1e-12) {
    errors.push('table-registry.json: T8 Delta_UCR mean does not match frozen value');
  }

  const t9 = tables.tables.find(t => t.table_id === 'T9');
  if (!t9 || t9.metric_summaries.delta_acr.cross_seed_mean !== 0.0 || t9.metric_summaries.combined_acs !== 'NOT_DEFINED') {
    errors.push('table-registry.json: T9 Delta_ACR or combined ACS does not match frozen contract');
  }

  // 3. Validate Figure Registry
  const figures = readJson('figure-registry.json');
  if (figures.total_figures !== 6 || figures.figures.length !== 6) {
    errors.push(`figure-registry.json: expected 6 figures, found ${figures.figures.length}`);
  }

  // 4. Validate Claims & Prohibitions
  const claims = readJson('claim-registry.json');
  if (claims.total_claims !== 8 || claims.claims.length !== 8) {
    errors.push(`claim-registry.json: expected 8 claims, found ${claims.claims.length}`);
  }

  const prohibitions = readJson('prohibited-claim-register.json');
  if (prohibitions.total_prohibitions !== 12) {
    errors.push(`prohibited-claim-register.json: expected 12 prohibitions, found ${prohibitions.total_prohibitions}`);
  }

  // 5. Validate Literature Audit
  const litAudit = readJson('literature-readiness-audit.json');
  const requiredGaps = litAudit.literature_coverage_by_area.filter(a => a.status === 'EVIDENCE_REQUIRED');
  if (requiredGaps.length === 0) {
    errors.push('literature-readiness-audit.json: must identify areas requiring external verification (EVIDENCE_REQUIRED)');
  }

  // 6. Validate Readiness Matrix
  const matrix = readJson('paper-assembly-readiness-matrix.json');
  if (matrix.global_status !== 'MANUSCRIPT_EVIDENCE_CORRECTED_AND_READY_FOR_EXTERNAL_REVIEW') {
    errors.push(`paper-assembly-readiness-matrix.json: invalid global_status ${matrix.global_status}`);
  }

  // 7. Check Prohibited Phrases in Positive Claims & Section Packs
  const packsText = readText('section-evidence-packs.md');
  const claimsText = JSON.stringify(claims.claims.map(c => c.claim_text));

  const strictlyForbiddenPositivePatterns = [
    /\bstate-of-the-art\b/i,
    /\bproven\b/i,
    /\bguarantees\b/i,
    /\battack containment preserved\b/i,
    /\bwithout attack degradation\b/i,
    /\bnon-inferior\b/i,
    /\bequivalent\b(?!\s*to|\s*values)/i,
    /\bcalibrated confidence\b/i,
    /\bJetson Nano performance\b/i,
    /\bVLAN isolation\b/i
  ];

  strictlyForbiddenPositivePatterns.forEach(pat => {
    if (pat.test(claimsText)) {
      errors.push(`claim-registry.json positive claims match prohibited pattern: ${pat}`);
    }
  });

  // Ensure no wrong split numbers (41,200) in section packs or table registry
  if (packsText.includes('41,200') || JSON.stringify(tables).includes('41200')) {
    errors.push('Section packs or tables contain erroneous 41,200 split row count');
  }

  if (errors.length > 0) {
    console.error('Manuscript Evidence Validation FAILED with errors:');
    errors.forEach(e => console.error(`  - ${e}`));
    return false;
  }

  console.log('Manuscript Evidence Validation PASSED: All 8 registries reconciled and consistent with frozen research contracts.');
  return true;
}

if (require.main === module) {
  const passed = validateManuscriptEvidence();
  process.exit(passed ? 0 : 1);
}

module.exports = { validateManuscriptEvidence };

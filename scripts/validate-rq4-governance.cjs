#!/usr/bin/env node
/**
 * scripts/validate-rq4-governance.cjs
 * Validates RQ4 isolated research extension invariants, contract structure,
 * reconciliation with authoritative frozen evidence registry, and terminology safeguards.
 */

'use strict';

const fs = require('fs');
const path = require('path');

function validateRq4Governance(options = {}) {
  const rootDir = options.rootDir || path.resolve(__dirname, '..');
  const errors = [];

  // 1. Load Authoritative Manuscript Evidence Registry
  const evidencePath = path.join(rootDir, 'research/manuscript-evidence/evidence-registry.json');
  let evidence = null;
  if (!fs.existsSync(evidencePath)) {
    errors.push(`Missing master evidence registry: ${evidencePath}`);
  } else {
    try {
      evidence = JSON.parse(fs.readFileSync(evidencePath, 'utf8'));
    } catch (err) {
      errors.push(`Failed to parse evidence registry: ${err.message}`);
    }
  }

  // 2. Verify Scope Completion Decision & Prior Research Invariants
  const decisionPath = path.join(rootDir, 'research/gates/research-scope-completion-decision.json');
  if (!fs.existsSync(decisionPath)) {
    errors.push(`Missing research scope completion decision: ${decisionPath}`);
  } else {
    try {
      const decision = JSON.parse(fs.readFileSync(decisionPath, 'utf8'));
      if (decision.accepted_research_states?.rq1?.status !== 'CLOSED') {
        errors.push(`RQ1 status must remain 'CLOSED', got '${decision.accepted_research_states?.rq1?.status}'`);
      }
      if (decision.accepted_research_states?.rq2?.status !== 'CLOSED') {
        errors.push(`RQ2 status must remain 'CLOSED', got '${decision.accepted_research_states?.rq2?.status}'`);
      }
      if (decision.declared_deferrals?.rq3_adaptation_and_deception?.status !== 'DEFERRED') {
        errors.push(`RQ3 must remain 'DEFERRED', got '${decision.declared_deferrals?.rq3_adaptation_and_deception?.status}'`);
      }
    } catch (err) {
      errors.push(`Failed to parse research scope completion decision: ${err.message}`);
    }
  }

  // 3. Verify RQ4 Positioning Document Content & Frozen Evidence Consistency
  const posPath = path.join(rootDir, 'research/position/rq4-extension-position.md');
  if (!fs.existsSync(posPath)) {
    errors.push(`Missing RQ4 positioning document: ${posPath}`);
  } else {
    const posContent = fs.readFileSync(posPath, 'utf8');

    if (!posContent.includes('RQ4_ISOLATED_EXTENSION')) {
      errors.push("RQ4 positioning document missing 'RQ4_ISOLATED_EXTENSION' governance declaration");
    }
    if (!posContent.includes('PLATFORM_C: X86_ONLY_AVAILABLE')) {
      errors.push("RQ4 positioning document must declare 'PLATFORM_C: X86_ONLY_AVAILABLE'");
    }

    // Reconcile frozen resource numbers
    if (!posContent.includes('65.3127') || !posContent.includes('703.6431') || !posContent.includes('63.3378')) {
      errors.push("RQ4 positioning document must accurately reference batch-1 throughputs (65.3127, 703.6431, 63.3378)");
    }
    if (!posContent.includes('1222.4') || !posContent.includes('MB')) {
      errors.push("RQ4 positioning document must accurately reference whole-process RSS (1222.4 ± 10.2 MB)");
    }
    if (!posContent.includes('80.09036')) {
      errors.push("RQ4 positioning document must accurately reference P2-P1 mean latency difference (80.09036 ns)");
    }

    // Check prohibited words outside the prohibited-claims table
    const lines = posContent.split('\n');
    let insideProhibitedTable = false;
    lines.forEach((line, idx) => {
      if (line.includes('Permitted vs. Prohibited Claims')) insideProhibitedTable = true;
      if (insideProhibitedTable && line.startsWith('## ')) insideProhibitedTable = false;

      if (!insideProhibitedTable) {
        if (line.toLowerCase().includes('robust scaling') || line.includes('RobustScaler')) {
          errors.push(`Line ${idx + 1}: Prohibited term 'robust scaling' found in positioning note`);
        }
        if (line.toLowerCase().includes('maintaining attack containment')) {
          errors.push(`Line ${idx + 1}: Prohibited term 'maintaining attack containment' found in positioning note`);
        }
        if (line.toLowerCase().includes('preserved attack containment')) {
          errors.push(`Line ${idx + 1}: Prohibited term 'preserved attack containment' found in positioning note`);
        }
        if (line.includes('proved effective')) {
          errors.push(`Line ${idx + 1}: Prohibited term 'proved effective' found in positioning note`);
        }
        if (line.toLowerCase().includes('statistically non-inferior') && line.includes('RQ1')) {
          errors.push(`Line ${idx + 1}: Inaccurate framing 'statistically non-inferior' found for RQ1`);
        }
      }
    });
  }

  // 4. Verify RQ4 Contract Content & Invariants
  const contractPath = path.join(rootDir, 'research/contracts/rq4-systems-evaluation-contract.json');
  if (!fs.existsSync(contractPath)) {
    errors.push(`Missing RQ4 contract: ${contractPath}`);
  } else {
    try {
      const contract = JSON.parse(fs.readFileSync(contractPath, 'utf8'));

      if (contract.artifact_status !== 'DRAFT_AWAITING_HUMAN_REVIEW') {
        errors.push(`RQ4 contract status must be 'DRAFT_AWAITING_HUMAN_REVIEW', got '${contract.artifact_status}'`);
      }
      if (contract.governance_scope !== 'RQ4_ISOLATED_EXTENSION') {
        errors.push(`RQ4 governance_scope must be 'RQ4_ISOLATED_EXTENSION', got '${contract.governance_scope}'`);
      }
      if (contract.isolation_guarantees?.rq1_immutable !== true) {
        errors.push("RQ4 contract isolation_guarantees.rq1_immutable must be true");
      }
      if (contract.isolation_guarantees?.rq2_immutable !== true) {
        errors.push("RQ4 contract isolation_guarantees.rq2_immutable must be true");
      }
      if (contract.isolation_guarantees?.rq3_status !== 'DEFERRED') {
        errors.push("RQ4 contract isolation_guarantees.rq3_status must be 'DEFERRED'");
      }
      if (contract.platform_specification?.platform_classification !== 'PLATFORM_C_X86_ONLY_AVAILABLE') {
        errors.push("RQ4 contract platform_classification must be 'PLATFORM_C_X86_ONLY_AVAILABLE'");
      }
      if (contract.platform_specification?.physical_jetson_status !== 'DEFERRED_HARDWARE_UNAVAILABLE') {
        errors.push("RQ4 contract physical_jetson_status must be 'DEFERRED_HARDWARE_UNAVAILABLE'");
      }

      // Check preprocessing is train-fitted median + StandardScaler
      const coreStages = contract.system_boundaries?.CORE_PIPELINE?.stages || [];
      const prepStage = coreStages.find((s) => s.toLowerCase().includes('preprocessing')) || '';
      if (prepStage.toLowerCase().includes('robust scaling') || prepStage.includes('RobustScaler')) {
        errors.push("RQ4 contract preprocessing must not contain 'robust scaling'; must be StandardScaler");
      }
      if (!prepStage.includes('StandardScaler')) {
        errors.push("RQ4 contract preprocessing must explicitly specify 'StandardScaler'");
      }

      // Check hypothesis status and ensure no ungrounded numeric bounds exist
      if (contract.hypothesis?.status !== 'H4_DRAFT_AWAITING_BOUND_JUSTIFICATION') {
        errors.push(`RQ4 contract hypothesis.status must be 'H4_DRAFT_AWAITING_BOUND_JUSTIFICATION', got '${contract.hypothesis?.status}'`);
      }
      if (contract.hypothesis?.median_latency_limit !== undefined || contract.hypothesis?.p99_latency_limit !== undefined) {
        errors.push("RQ4 contract must not contain ungrounded hard latency limits without requirement provenance");
      }

      // Check load points status is PILOT_CALIBRATION_CANDIDATES
      if (contract.workload_contract?.load_points_records_per_sec?.status !== 'PILOT_CALIBRATION_CANDIDATES') {
        errors.push("RQ4 contract load_points status must be 'PILOT_CALIBRATION_CANDIDATES'");
      }

      // Check primary execution mode is declared
      if (contract.workload_contract?.primary_execution_mode !== 'PER_RECORD_SINGLE_WORKER') {
        errors.push("RQ4 contract primary_execution_mode must be 'PER_RECORD_SINGLE_WORKER'");
      }

      // Check required configurations S1-S4
      const configIds = (contract.configurations || []).map((c) => c.config_id);
      ['S1', 'S2', 'S3', 'S4'].forEach((reqId) => {
        if (!configIds.includes(reqId)) {
          errors.push(`RQ4 contract missing required configuration '${reqId}'`);
        }
      });

      // Check workload requirements
      if (!contract.workload_contract?.feature_count || contract.workload_contract.feature_count !== 115) {
        errors.push("RQ4 contract workload must specify feature_count: 115");
      }

      // Check prohibited claims registered
      if (!contract.prohibited_claims || !contract.prohibited_claims.includes('jetson_nano_specific_claim')) {
        errors.push("RQ4 contract must explicitly include 'jetson_nano_specific_claim' in prohibited_claims");
      }
    } catch (err) {
      errors.push(`Failed to parse RQ4 contract JSON: ${err.message}`);
    }
  }

  // 5. Verify RQ4 Readiness Gate
  const gatePath = path.join(rootDir, 'research/gates/rq4-extension-readiness.json');
  if (!fs.existsSync(gatePath)) {
    errors.push(`Missing RQ4 readiness gate: ${gatePath}`);
  } else {
    try {
      const gate = JSON.parse(fs.readFileSync(gatePath, 'utf8'));
      const allowedStatuses = [
        'READY_FOR_HUMAN_REVIEW',
        'PILOT_BENCHMARK_AUTHORIZED',
        'PILOT_CORRECTIVE_RERUN_REQUIRED',
        'PILOT_COMPLETE_AWAITING_CONTRACT_FREEZE_REVIEW',
        'PILOT_VALIDATED_AWAITING_CONTRACT_FREEZE',
      ];
      if (!allowedStatuses.includes(gate.gate_status)) {
        errors.push(`RQ4 gate_status must be one of ${JSON.stringify(allowedStatuses)}, got '${gate.gate_status}'`);
      }
      if (gate.authorization_state?.primary_benchmark_authorized !== false) {
        errors.push("RQ4 primary benchmark must NOT be authorized in readiness gate during pilot phase");
      }
      if (gate.authorization_state?.draft_contract_frozen !== false) {
        errors.push("RQ4 draft contract must NOT be frozen in readiness gate during pilot phase");
      }
    } catch (err) {
      errors.push(`Failed to parse RQ4 gate JSON: ${err.message}`);
    }
  }

  // 6. Verify Manuscript Registries have not been modified
  if (evidence) {
    if (evidence.frozen_evidence_summary?.rq4 !== undefined) {
      errors.push("Manuscript evidence registry must not contain 'rq4' before primary benchmark execution");
    }
  }

  return {
    valid: errors.length === 0,
    errors,
  };
}

if (require.main === module) {
  const result = validateRq4Governance();
  if (!result.valid) {
    console.error('RQ4 Governance Validation FAILED:');
    result.errors.forEach((e) => console.error(` - ${e}`));
    process.exit(1);
  } else {
    console.log('RQ4 Governance Validation PASSED: Isolated extension, immutability, reconciled frozen evidence, and draft states verified.');
  }
}

module.exports = { validateRq4Governance };

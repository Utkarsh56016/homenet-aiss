#!/usr/bin/env node
/**
 * scripts/validate-rq4-governance.cjs
 * Validates RQ4 isolated research extension invariants, contract structure,
 * and immutability of prior frozen RQ1/RQ2 states.
 */

'use strict';

const fs = require('fs');
const path = require('path');

function validateRq4Governance(options = {}) {
  const rootDir = options.rootDir || path.resolve(__dirname, '..');
  const errors = [];

  // 1. Verify Scope Completion Decision & Prior Research Invariants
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

  // 2. Verify RQ4 Positioning Document
  const posPath = path.join(rootDir, 'research/position/rq4-extension-position.md');
  if (!fs.existsSync(posPath)) {
    errors.push(`Missing RQ4 positioning document: ${posPath}`);
  } else {
    const posContent = fs.readFileSync(posPath, 'utf8');
    if (!posContent.includes('RQ4_ISOLATED_EXTENSION')) {
      errors.push("RQ4 positioning document missing 'RQ4_ISOLATED_EXTENSION' governance declaration");
    }
    if (!posContent.includes('PLATFORM_C: X86_ONLY_AVAILABLE')) {
      errors.push("RQ4 positioning document must accurately declare 'PLATFORM_C: X86_ONLY_AVAILABLE'");
    }
    if (posContent.includes('claim calibrated confidence')) {
      errors.push("Prohibited claim found in positioning note");
    }
  }

  // 3. Verify RQ4 Contract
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
      if (contract.workload_contract?.min_repetitions < 5) {
        errors.push("RQ4 contract workload min_repetitions must be >= 5");
      }

      // Check prohibited claims registered
      if (!contract.prohibited_claims || !contract.prohibited_claims.includes('jetson_nano_specific_claim')) {
        errors.push("RQ4 contract must explicitly include 'jetson_nano_specific_claim' in prohibited_claims");
      }
    } catch (err) {
      errors.push(`Failed to parse RQ4 contract JSON: ${err.message}`);
    }
  }

  // 4. Verify RQ4 Readiness Gate
  const gatePath = path.join(rootDir, 'research/gates/rq4-extension-readiness.json');
  if (!fs.existsSync(gatePath)) {
    errors.push(`Missing RQ4 readiness gate: ${gatePath}`);
  } else {
    try {
      const gate = JSON.parse(fs.readFileSync(gatePath, 'utf8'));
      if (gate.gate_status !== 'READY_FOR_HUMAN_REVIEW') {
        errors.push(`RQ4 gate_status must be 'READY_FOR_HUMAN_REVIEW', got '${gate.gate_status}'`);
      }
      if (gate.authorization_state?.primary_benchmark_authorized !== false) {
        errors.push("RQ4 primary benchmark must NOT be authorized in readiness gate");
      }
    } catch (err) {
      errors.push(`Failed to parse RQ4 gate JSON: ${err.message}`);
    }
  }

  // 5. Verify Manuscript Registries have not been modified
  const evidencePath = path.join(rootDir, 'research/manuscript-evidence/evidence-registry.json');
  if (fs.existsSync(evidencePath)) {
    try {
      const evidence = JSON.parse(fs.readFileSync(evidencePath, 'utf8'));
      if (evidence.frozen_evidence_summary?.rq4 !== undefined) {
        errors.push("Manuscript evidence registry must not contain 'rq4' before primary benchmark execution");
      }
    } catch (err) {
      errors.push(`Failed to parse evidence registry: ${err.message}`);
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
    console.log('RQ4 Governance Validation PASSED: Isolated extension, immutability, and draft contract verified.');
  }
}

module.exports = { validateRq4Governance };

// =========================================================================
// HomeNet-AiSS Static LaTeX and Manuscript Consistency Validator
// Governance: PAPER-WORKFLOW-AMENDMENT-20260820-001
// =========================================================================

const fs = require('fs');
const path = require('path');

function validateStaticManuscript() {
  const repoRoot = path.resolve(__dirname, '..');
  const draftsDir = path.join(repoRoot, 'research', 'manuscript-evidence', 'drafts');
  const bibFile = path.join(repoRoot, 'manuscript', 'sn-bibliography.bib');
  const stagingFile = path.join(repoRoot, 'manuscript', 'sn-article-staging.tex');

  const errors = [];

  // 1. Read Bibliography Keys
  if (!fs.existsSync(bibFile)) {
    errors.push('Missing staging bibliography file: manuscript/sn-bibliography.bib');
    return { valid: false, errors };
  }
  const bibContent = fs.readFileSync(bibFile, 'utf8');
  const bibKeyRegex = /@\w+\s*\{\s*([^,]+),/g;
  const bibKeys = new Set();
  let bibMatch;
  while ((bibMatch = bibKeyRegex.exec(bibContent)) !== null) {
    bibKeys.add(bibMatch[1].trim());
  }

  // 2. Read Draft Files
  const draftFiles = fs.readdirSync(draftsDir).filter(f => f.endsWith('.tex'));
  const definedLabels = new Set();
  const definedSections = [];

  draftFiles.forEach(file => {
    const filePath = path.join(draftsDir, file);
    const content = fs.readFileSync(filePath, 'utf8');

    // Check brace balance
    let openBraces = (content.match(/\{/g) || []).length;
    let closeBraces = (content.match(/\}/g) || []).length;
    if (openBraces !== closeBraces) {
      errors.push(`${file}: Brace mismatch (open: ${openBraces}, close: ${closeBraces})`);
    }

    // Check citation keys
    const citeRegex = /\\citep?\{([^}]+)\}/g;
    let citeMatch;
    while ((citeMatch = citeRegex.exec(content)) !== null) {
      const keys = citeMatch[1].split(',').map(k => k.trim());
      keys.forEach(k => {
        if (!bibKeys.has(k)) {
          errors.push(`${file}: Undefined citation key '\\cite{${k}}'`);
        }
      });
    }

    // Check duplicate labels
    const labelRegex = /\\label\{([^}]+)\}/g;
    let labelMatch;
    while ((labelMatch = labelRegex.exec(content)) !== null) {
      const label = labelMatch[1].trim();
      if (definedLabels.has(label)) {
        errors.push(`${file}: Duplicate label definition '\\label{${label}}'`);
      }
      definedLabels.add(label);
    }

    // Check section commands
    const secRegex = /\\section\{([^}]+)\}/g;
    let secMatch;
    while ((secMatch = secRegex.exec(content)) !== null) {
      definedSections.push({ file, title: secMatch[1].trim() });
    }
  });

  // 3. Check staging file input paths
  const stagingContent = fs.readFileSync(stagingFile, 'utf8');
  const inputRegex = /\\input\{([^}]+)\}/g;
  let inputMatch;
  while ((inputMatch = inputRegex.exec(stagingContent)) !== null) {
    const relPath = inputMatch[1].trim();
    const resolvedPath = path.resolve(path.join(repoRoot, 'manuscript'), relPath);
    if (!fs.existsSync(resolvedPath)) {
      errors.push(`sn-article-staging.tex: Input path does not exist '${relPath}' (resolved: ${resolvedPath})`);
    }
  }

  return {
    valid: errors.length === 0,
    errors,
    totalDrafts: draftFiles.length,
    totalBibKeys: bibKeys.size,
    totalLabels: definedLabels.size,
    totalSections: definedSections.length
  };
}

if (require.main === module) {
  const result = validateStaticManuscript();
  if (!result.valid) {
    console.error('Static Manuscript Validation FAILED:');
    result.errors.forEach(e => console.error('  - ' + e));
    process.exit(1);
  }
  console.log(`Static Manuscript Validation PASSED: ${result.totalDrafts} draft files, ${result.totalBibKeys} BibTeX keys, ${result.totalLabels} labels, ${result.totalSections} sections checked.`);
}

module.exports = { validateStaticManuscript };

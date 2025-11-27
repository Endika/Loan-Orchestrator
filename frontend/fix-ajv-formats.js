#!/usr/bin/env node

const fs = require('fs');
const path = require('path');

function patchSchemaUtils(validatePath, name) {
    if (!fs.existsSync(validatePath)) {
        return false;
    }

    let content = fs.readFileSync(validatePath, 'utf8');
    let modified = false;

    const isCommonJS = content.includes('const Ajv = require') || content.includes('const ajvKeywords = require');
    const isES6 = content.includes('_interopRequireDefault');

    if (isCommonJS) {
        if (!content.includes('const ajvFormats = require')) {
            content = content.replace(
                /const ajvKeywords = require\(['"]ajv-keywords['"]\);/,
                `const ajvKeywords = require('ajv-keywords');
const ajvFormats = require('ajv-formats');`
            );
            modified = true;
        }

        if (!content.includes('ajvFormats(ajv);')) {
            content = content.replace(
                /const ajv = new Ajv\(\{[^}]+\}\);/,
                `const ajv = new Ajv({
  allErrors: true,
  verbose: true,
  $data: true
});
ajvFormats(ajv);`
            );
            modified = true;
        }

        if (content.includes("'formatMinimum', 'formatMaximum'")) {
            content = content.replace(
                /ajvKeywords\(ajv, \['instanceof', 'formatMinimum', 'formatMaximum', 'patternRequired'\]\);/,
                `ajvKeywords(ajv, ['instanceof', 'patternRequired']); // formatMinimum/formatMaximum provided by ajv-formats`
            );
            modified = true;
        }
    } else if (isES6) {
        if (!content.includes('var _ajvFormats')) {
            content = content.replace(
                /var _ajvKeywords = _interopRequireDefault\(require\("ajv-keywords"\)\);/,
                `var _ajvKeywords = _interopRequireDefault(require("ajv-keywords"));

var _ajvFormats = _interopRequireDefault(require("ajv-formats"));`
            );
            modified = true;
        }

        if (!content.includes('(0, _ajvFormats.default)(ajv);')) {
            content = content.replace(
                /const ajv = new _ajv\.default\(\{[^}]+\}\);/,
                `const ajv = new _ajv.default({
  allErrors: true,
  verbose: true,
  $data: true
});
(0, _ajvFormats.default)(ajv);`
            );
            modified = true;
        }

        if (content.includes("'formatMinimum', 'formatMaximum'")) {
            content = content.replace(
                /\(0, _ajvKeywords\.default\)\(ajv, \['instanceof', 'formatMinimum', 'formatMaximum', 'patternRequired'\]\);/,
                `(0, _ajvKeywords.default)(ajv, ['instanceof', 'patternRequired']); // formatMinimum/formatMaximum provided by ajv-formats`
            );
            modified = true;
        }
    }

    if (modified) {
        fs.writeFileSync(validatePath, content, 'utf8');
        console.log(`Successfully patched ${name} schema-utils to initialize ajv-formats`);
        return true;
    } else {
        console.log(`${name} schema-utils already correctly patched`);
        return false;
    }
}

const reactDevUtilsPath = path.join(
    __dirname,
    'node_modules',
    'react-dev-utils',
    'node_modules',
    'schema-utils',
    'dist',
    'validate.js'
);

const babelLoaderPath = path.join(
    __dirname,
    'node_modules',
    'babel-loader',
    'node_modules',
    'schema-utils',
    'dist',
    'validate.js'
);

let patched = false;
patched = patchSchemaUtils(reactDevUtilsPath, 'react-dev-utils') || patched;
patched = patchSchemaUtils(babelLoaderPath, 'babel-loader') || patched;

if (!patched) {
    console.log('No schema-utils files found to patch');
}


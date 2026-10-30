import globals from 'globals';

export default [
  { ignores: ['dist/**', 'build/**', 'node_modules/**', '*.tsbuildinfo'] },
  {
    files: ['src/**/*.mjs', 'tests/**/*.mjs'],
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'module',
      globals: { ...globals.browser, ...globals.node, fetch: 'readonly' },
    },
    rules: {
      'no-undef': 'error',
      'no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
    },
  },
];

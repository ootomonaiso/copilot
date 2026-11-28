// ESLint flat config 雛形(ESLint 10系。.eslintrcは使わない)
import js from '@eslint/js';

export default [
  js.configs.recommended,
  {
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'module',
    },
    rules: {
      'no-var': 'error',
      eqeqeq: ['error', 'always'],
      'no-unused-vars': 'warn',
      'prefer-const': 'error',
      'no-implicit-globals': 'error',
    },
  },
  {
    ignores: ['dist/**', 'node_modules/**'],
  },
];

module.exports = [
    {
      files: ["**/*.js", "**/*.mjs"], // ES Modules
      languageOptions: {
        ecmaVersion: 2022,
        sourceType: "module",
      },
      rules: {
        // Your ESLint rules for ES modules
      },
    },
    {
      files: ["**/*.cjs"], // CommonJS Modules
      languageOptions: {
        ecmaVersion: 2022,
        sourceType: "script",
      },
      rules: {
        // Your ESLint rules for CommonJS
      },
    },
  ];
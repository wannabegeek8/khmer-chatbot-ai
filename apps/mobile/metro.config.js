const { getDefaultConfig } = require('@expo/metro-config');
const path = require('path');

const config = getDefaultConfig(__dirname);

// Watch all files within the monorepo
config.watchFolders = [
  __dirname,
  path.resolve(__dirname, '../../packages/ui'),
  path.resolve(__dirname, '../../packages/lib'),
];

// Let Metro know where to resolve packages
config.resolver.nodeModulesPaths = [
  path.resolve(__dirname, 'node_modules'),
  path.resolve(__dirname, '../../node_modules'),
];

// Add support for TypeScript files from packages
config.resolver.sourceExts.push('tsx', 'ts');

module.exports = config;

const path = require('path');

module.exports = {
  webpack: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
    configure: (webpackConfig) => {
      // Add TypeScript file resolution
      webpackConfig.resolve.extensions = [
        ...webpackConfig.resolve.extensions,
        '.tsx',
        '.ts',
      ];
      return webpackConfig;
    },
  },
};

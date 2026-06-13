module.exports = {
  transpileDependencies: [],
  lintOnSave: false,
  configureWebpack: {
    devtool: 'source-map',
    performance: {
      hints: false
    }
  },
  devServer: {
    port: 8080,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true,
        pathRewrite: {
          '^/api': '/api'
        }
      }
    }
  }
} 
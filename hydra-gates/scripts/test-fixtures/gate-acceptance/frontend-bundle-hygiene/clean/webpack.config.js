const webpackConfig = require('@nextcloud/webpack-vue-config')

const isDev = process.env.NODE_ENV === 'development'

webpackConfig.devtool = isDev ? 'cheap-source-map' : 'hidden-source-map'

module.exports = webpackConfig

const path = require('node:path');
const HtmlWebpackPlugin = require('html-webpack-plugin');

module.exports = (env, { mode }) => {
  const isProduction = mode === 'production';

  return {
    context: __dirname,
    entry: './src/index.tsx',
    output: {
      path: path.join(__dirname, 'dist'),
      filename: isProduction ? 'assets/[name].[contenthash].js' : 'assets/[name].js',
    },
    devtool: isProduction ? false : 'cheap-module-source-map',
    devServer: {
      host: process.env.HOST ?? 'localhost',
      port: Number(process.env.PORT ?? 8080),
      static: false,
    },
    resolve: {
      extensions: ['.tsx', '.ts', '.js'],
    },
    module: {
      rules: [
        {
          test: /\.tsx?$/,
          exclude: /node_modules/,
          use: 'ts-loader',
        },
      ],
    },
    plugins: [
      new HtmlWebpackPlugin({ template: './src/index.html' }),
    ],
  };
};

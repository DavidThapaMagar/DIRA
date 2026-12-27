import type { NextConfig } from 'next';
const config: NextConfig = { output: 'export', images: { unoptimized: true }, assetPrefix: process.env.RELATIVE ? './' : undefined, reactStrictMode: false };
export default config;

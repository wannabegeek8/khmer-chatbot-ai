/** @type {import('next').NextConfig} */
const nextConfig = {
  transpilePackages: ['ui', 'lib'],
  experimental: {
    externalDir: true,
  },
  reactStrictMode: true,
  swcMinify: true,
  images: {
    domains: ['localhost'],
  },
};

module.exports = nextConfig;

import path from "node:path";
import { fileURLToPath } from "node:url";

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  devIndicators: false,
  outputFileTracingRoot: path.dirname(fileURLToPath(import.meta.url)),
  // Pictures come ready-made from public/i (scripts/images.mjs).
  images: { loader: "custom", loaderFile: "./lib/image-loader.ts", deviceSizes: [640, 828, 1080, 1536, 1920], imageSizes: [384] },
  async headers() {
    const cache = (value) => [{ key: "Cache-Control", value }];
    return [
      { source: "/i/:path*", headers: cache("public, max-age=31536000, immutable") }, // names change with their contents
      { source: "/room/:path*", headers: cache("public, max-age=86400, stale-while-revalidate=604800") },
      { source: "/video/:path*", headers: cache("public, max-age=86400, stale-while-revalidate=604800") },
      {
        source: "/(.*)",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "X-Frame-Options", value: "SAMEORIGIN" },
        ],
      },
    ];
  },
};

export default nextConfig;

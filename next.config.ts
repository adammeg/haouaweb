import type { NextConfig } from "next";

const securityHeaders = [
  { key: "X-DNS-Prefetch-Control", value: "on" },
  { key: "X-Frame-Options", value: "SAMEORIGIN" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  {
    key: "Permissions-Policy",
    value: "camera=(), microphone=(self), geolocation=(), on-device-speech-recognition=(self)",
  },
];

const nextConfig: NextConfig = {
  // Base clinique vérifiée lue à l'exécution par les routes de Hawae : elle doit accompagner le serveur déployé.
  outputFileTracingIncludes: {
    "/api/**/*": ["./data/clinical-kb/clinical-kb.json"],
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: securityHeaders,
      },
    ];
  },
  webpack: (config, { isServer }) => {
    // MongoDB driver has optional deps for enterprise features; we don't use them.
    // Prevent bundler from failing/trying to resolve them.
    config.resolve = config.resolve || {};
    config.resolve.fallback = {
      ...(config.resolve.fallback || {}),
      kerberos: false,
      "@mongodb-js/zstd": false,
      "@aws-sdk/credential-providers": false,
      "gcp-metadata": false,
      snappy: false,
      socks: false,
      "mongodb-client-encryption": false,
    };
    return config;
  },
};

export default nextConfig;

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  env: {
    TEMPO_RPC_MAINNET: process.env.TEMPO_RPC_MAINNET || 'https://rpc.tempo.xyz',
    TEMPO_RPC_MODERATO: process.env.TEMPO_RPC_MODERATO || 'https://rpc.moderato.tempo.xyz',
    NEXT_PUBLIC_EXPIORER_BASE: process.env.NEXT_PUBLIC_EXPLORER_BASE || 'https://explore.testnet.tempo.xyz',
  },
}

module.exports = nextConfig

# AgentPay Dashboard

Next.js frontend for monitoring Tempo MPP streaming payments.

## Setup

```bash
# Install dependencies
npm install

# Configure environment
cp .env.example .env.local
# Edit .env.local with your settings

# Run development server
npm run dev
```

## Features

- 🔗 Connect to Tempo Network (Mainnet/Moderato)
- 💰 View payment streams in real-time
- 📊 Track spending & claimable amounts
- 👛 Wallet connection via RainbowKit
- 🚀 Deploy & manage AgentPay contracts
- ⚡ Live USD balance updates

## Tech Stack

- Next.js 14 (App Router)
- TypeScript
- Wagmi + Viem (Ethereum hooks)
- RainbowKit (Wallet UI)
- Tailwind CSS
- Recharts (Data visualization)

## Project Structure

```
src/
├── app/              # Next.js App Router pages
├── components/       # Reusable UI components
├── hooks/           # Custom React hooks
├── lib/             # Utility functions & config
└── types/           # TypeScript definitions
```

## Development

```bash
# Lint code
npm run lint

# Build for production
npm run build

# Start production server
npm start
```

## Deploy

```bash
# Build and deploy to Vercel/Netlify
vercel deploy
```

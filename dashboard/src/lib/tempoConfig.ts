import { Chain, http } from 'viem'
import { mainnet, sepolia } from 'viem/chains'
import {-config} from 'wagmi'
import { getDefaultConfig } from '@rainbow-me/rainbowkit'

const tempoModerato: Chain = {
  id: 42431,
  name: 'Tempo Moderato',
  network: 'tempo-moderato',
  nativeCurrency: {
    decimals: 18,
    name: 'USD',
    symbol: 'USD',
  },
  rpcUrls: {
    default: { http: ['https://rpc.moderato.tempo.xyz'] },
    public: { http: ['https://rpc.moderato.tempo.xyz'] },
  },
  blockExplorers: {
    default: { name: 'Tempo Explorer', url: 'https://explore.testnet.tempo.xyz' },
  },
  testnet: true,
}

const tempoMainnet: Chain = {
  id: 4217,
  name: 'Tempo Mainnet',
  network: 'tempo-mainnet',
  nativeCurrency: {
    decimals: 18,
    name: 'USD',
    symbol: 'USD',
  },
  rpcUrls: {
    default: { http: ['https://rpc.tempo.xyz'] },
    public: { http: ['https://rpc.tempo.xyz'] },
  },
  blockExplorers: {
    default: { name: 'Tempo Explorer', url: 'https://explore.tempo.xyz' },
  },
}

export const TempoConfig = getDefaultConfig({
  appName: 'AgentPay Dashboard',
  projectId: 'your-project-id', // Replace with WalletConnect project ID
  chains: [tempoModerato, tempoMainnet] as any,
  transports: {
    [tempoModerato.id]: http(),
    [tempoMainnet.id]: http(),
  },
})

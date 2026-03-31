'use client'

import { ConnectButton } from '@rainbow-me/rainbowkit'
import { useAccount } from 'wagmi'
import { useEffect, useState } from 'react'
import StreamCard from '@/components/StreamCard'
import BudgetMeter from '@/components/BudgetMeter'
import { formatAmount, formatAddress } from '@/lib/utils'

export default function Home() {
  const { isConnected, address } = useAccount()
  const [streams, setStreams] = useState<any[]>([])
  const [totalStreamed, setTotalStreamed] = useState(0)
  
  // Demo data - replace with API calls
  useEffect(() => {
    if (isConnected) {
      setStreams([
        {
          id: 'stream_1711900800_ab12cd',
          recipient: '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
          totalAmount: 100.0,
          ratePerSecond: 1.0,
          claimedAmount: 45.32,
          remainingAmount: 54.68,
          status: 'active',
          startTime: Date.now() - 45320,
        },
        {
          id: 'stream_1711901200_ef34gh',
          recipient: '0x8ba1f109551bD432803012645Hc136c19Ac',
          totalAmount: 50.0,
          ratePerSecond: 0.5,
          claimedAmount: 50.0,
          remainingAmount: 0,
          status: 'completed',
          startTime: Date.now() - 100000,
        },
      ])
      setTotalStreamed(95.32)
    }
  }, [isConnected])

  if (!isConnected) {
    return (
      <main className="min-h-screen flex items-center justify-center p-4">
        <div className="text-center space-y-6">
          <h1 className="text-5xl font-bold gradient-text">
            AgentPay Dashboard
          </h1>
          <p className="text-slate-300 text-xl max-w-2xl">
            Monitor real-time streaming payments for AI agents on Tempo L1
          </p>
          <div className="pt-8">
            <ConnectButton />
          </div>
          <div className="flex items-center justify-center gap-4 pt-8">
            <div className="card">
              <p className="text-sm text-slate-400">Network</p>
              <p className="text-lg font-semibold">Tempo Moderato</p>
            </div>
            <div className="card">
              <p className="text-sm text-slate-400">Status</p>
              <p className="text-lg font-semibold text-green-400">● Live</p>
            </div>
            <div className="card">
              <p className="text-sm text-slate-400">Speed</p>
              <p className="text-lg font-semibold">~0.6s</p>
            </div>
          </div>
        </div>
      </main>
    )
  }

  return (
    <main className="min-h-screen p-8">
      {/* Header */}
      <header className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold gradient-text">AgentPay Dashboard</h1>
          <p className="text-slate-400">Connected: {formatAddress(address)}</p>
        </div>
        <ConnectButton />
      </header>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div className="card">
          <p className="text-sm text-slate-400 mb-1">Total Streamed</p>
          <p className="text-2xl font-bold">${formatAmount(totalStreamed)}</p>
        </div>
        <div className="card">
          <p className="text-sm text-slate-400 mb-1">Active Streams</p>
          <p className="text-2xl font-bold">{streams.filter(s => s.status === 'active').length}</p>
        </div>
        <div className="card">
          <p className="text-sm text-slate-400 mb-1">Completed</p>
          <p className="text-2xl font-bold">{streams.filter(s => s.status === 'completed').length}</p>
        </div>
        <div className="card">
          <BudgetMeter walletAddress={address} />
        </div>
      </div>

      {/* Streams List */}
      <section className="space-y-4">
        <h2 className="text-2xl font-bold mb-4">Payment Streams</h2>
        {streams.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-slate-400">No active streams</p>
            <button className="mt-4 px-6 py-2 bg-tempo-primary hover:bg-tempo-secondary rounded-lg transition-colors">
              Create New Stream
            </button>
          </div>
        ) : (
          streams.map((stream) => (
            <StreamCard key={stream.id} stream={stream} />
          ))
        )}
      </section>

      {/* Footer */}
      <footer className="mt-16 text-center text-slate-500 text-sm">
        <p>Powered by Tempo L1 • MPP Streaming Payments</p>
        <p className="mt-2">
          <a href="https://explore.testnet.tempo.xyz" className="hover:text-tempo-primary transition-colors">
            View on Explorer
          </a>
        </p>
      </footer>
    </main>
  )
}

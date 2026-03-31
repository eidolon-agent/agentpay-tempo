'use client'

import { formatAmount, formatAddress, getStatusColor } from '@/lib/utils'

interface StreamCardProps {
  stream: {
    id: string
    recipient: string
    totalAmount: number
    ratePerSecond: number
    claimedAmount: number
    remainingAmount: number
    status: string
    startTime: number
  }
}

export default function StreamCard({ stream }: StreamCardProps) {
  const progress = (stream.claimedAmount / stream.totalAmount) * 100
  
  return (
    <div className="card hover:scale-[1.02] transition-transform">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-semibold">Stream {formatAddress(stream.id, 6)}</h3>
          <p className="text-sm text-slate-400">To: {formatAddress(stream.recipient)}</p>
        </div>
        <span className={`px-3 py-1 rounded-full text-sm font-medium ${
          stream.status === 'active' ? 'bg-green-500/20 text-green-400' :
          stream.status === 'completed' ? 'bg-blue-500/20 text-blue-400' :
          'bg-slate-500/20 text-slate-400'
        }`}>
          {stream.status}
        </span>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-4">
        <div>
          <p className="text-sm text-slate-400">Rate</p>
          <p className="text-lg font-bold">${formatAmount(stream.ratePerSecond)}/s</p>
        </div>
        <div>
          <p className="text-sm text-slate-400">Total</p>
          <p className="text-lg font-bold">${formatAmount(stream.totalAmount)}</p>
        </div>
        <div>
          <p className="text-sm text-slate-400">Remaining</p>
          <p className="text-lg font-bold text-yellow-400">${formatAmount(stream.remainingAmount)}</p>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="relative h-2 bg-slate-700 rounded-full overflow-hidden">
        <div 
          className="absolute top-0 left-0 h-full bg-gradient-to-r from-tempo-primary to-tempo-accent transition-all duration-300"
          style={{ width: `${progress}%` }}
        />
      </div>
      
      <div className="flex justify-between mt-2 text-sm">
        <span className="text-slate-400">Claimed: ${formatAmount(stream.claimedAmount)}</span>
        <span className={getStatusColor(stream.status)}>{progress.toFixed(1)}%</span>
      </div>
    </div>
  )
}

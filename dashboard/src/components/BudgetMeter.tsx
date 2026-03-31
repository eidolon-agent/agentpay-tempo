'use client'

import { useState, useEffect } from 'react'

interface BudgetMeterProps {
  walletAddress: string
}

export default function BudgetMeter({ walletAddress }: BudgetMeterProps) {
  const [limit, setLimit] = useState(1000)
  const [spent, setSpent] = useState(245.67)
  const [remaining, setRemaining] = useState(limit - spent)
  
  const percentage = (spent / limit) * 100
  const isWarning = percentage > 80
  const isDanger = percentage > 95

  return (
    <div>
      <p className="text-sm text-slate-400 mb-1">Monthly Budget</p>
      <div className="relative h-2 bg-slate-700 rounded-full overflow-hidden mb-2">
        <div 
          className={`absolute top-0 left-0 h-full transition-all duration-300 ${
            isDanger ? 'bg-red-500' : isWarning ? 'bg-yellow-500' : 'bg-green-500'
          }`}
          style={{ width: `${percentage}%` }}
        />
      </div>
      <div className="flex justify-between text-xs">
        <span className="text-slate-400">${spent.toFixed(2)} spent</span>
        <span className={isDanger ? 'text-red-400' : 'text-green-400'}>
          ${remaining.toFixed(2)} left
        </span>
      </div>
    </div>
  )
}

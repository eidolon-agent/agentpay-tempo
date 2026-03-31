export function formatAmount(amount: number): string {
  return amount.toFixed(2)
}

export function formatAddress(address: string, chars: number = 4): string {
  if (!address) return ''
  return `${address.slice(0, chars + 2)}...${address.slice(-chars)}`
}

export function formatDuration(seconds: number): string {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}m ${secs}s`
}

export function getStatusColor(status: string): string {
  const colors: { [key: string]: string } = {
    active: 'text-green-400',
    completed: 'text-blue-400',
    cancelled: 'text-red-400',
    created: 'text-yellow-400',
  }
  return colors[status] || 'text-slate-400'
}

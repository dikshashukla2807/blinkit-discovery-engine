import { createContext, useContext, useMemo, useState } from 'react'

const FilterContext = createContext(null)

const initial = {
  source: '',
  sentiment: '',
  theme: '',
  segment: '',
  rating_min: '',
  rating_max: '',
  q: '',
}

export function FilterProvider({ children }) {
  const [filters, setFilters] = useState(initial)
  const value = useMemo(
    () => ({
      filters,
      setFilters,
      update: (key, value) => setFilters((prev) => ({ ...prev, [key]: value })),
      reset: () => setFilters(initial),
    }),
    [filters],
  )
  return <FilterContext.Provider value={value}>{children}</FilterContext.Provider>
}

export function useFilters() {
  const ctx = useContext(FilterContext)
  if (!ctx) throw new Error('useFilters must be used within FilterProvider')
  return ctx
}

import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Overview from './pages/Overview'
import Themes from './pages/Themes'
import Insights from './pages/Insights'
import Segments from './pages/Segments'
import Opportunities from './pages/Opportunities'
import Evidence from './pages/Evidence'
import Interview from './pages/Interview'
import Reports from './pages/Reports'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Overview />} />
        <Route path="themes" element={<Themes />} />
        <Route path="insights" element={<Insights />} />
        <Route path="segments" element={<Segments />} />
        <Route path="opportunities" element={<Opportunities />} />
        <Route path="evidence" element={<Evidence />} />
        <Route path="interview" element={<Interview />} />
        <Route path="reports" element={<Reports />} />
      </Route>
    </Routes>
  )
}

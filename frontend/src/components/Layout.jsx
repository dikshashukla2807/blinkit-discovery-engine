import { NavLink, Outlet } from 'react-router-dom'
import GlobalFilters from './GlobalFilters'

const links = [
  ['/', 'Overview'],
  ['/themes', 'Themes'],
  ['/insights', 'Insights'],
  ['/segments', 'Segments'],
  ['/opportunities', 'Opportunities'],
  ['/evidence', 'Evidence Explorer'],
  ['/interview', 'Interview Planner'],
  ['/reports', 'Reports'],
]

export default function Layout() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-mark">
          <div className="eyebrow">Blinkit Growth · Internal</div>
          <h1>Product Discovery Engine</h1>
          <p>Research problems and opportunities before proposing solutions.</p>
        </div>
        <nav className="nav-list">
          {links.map(([to, label]) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
            >
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-foot">
          Metric focus: % of MACs buying from at least one <strong>new category</strong> each month.
          No feature recommendations.
        </div>
      </aside>
      <main className="main">
        <GlobalFilters />
        <Outlet />
      </main>
    </div>
  )
}

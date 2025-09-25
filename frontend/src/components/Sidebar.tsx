import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { 
  LayoutDashboard, 
  Globe, 
  FileSearch, 
  Users, 
  Search, 
  Quote, 
  FileText, 
  BarChart3,
  Settings
} from 'lucide-react'

const navigation = [
  { name: 'Dashboard', href: '/', icon: LayoutDashboard },
  { name: 'Websites', href: '/websites', icon: Globe },
  { name: 'Audits', href: '/audits', icon: FileSearch },
  { name: 'Competitors', href: '/competitors', icon: Users },
  { name: 'AI Search', href: '/ai-search', icon: Search },
  { name: 'Citations', href: '/citations', icon: Quote },
  { name: 'Content Optimization', href: '/content-optimization', icon: FileText },
  { name: 'Reports', href: '/reports', icon: BarChart3 },
]

export function Sidebar() {
  const location = useLocation()
  const { user } = useAuth()

  return (
    <div className="flex flex-col w-64 bg-white shadow-lg">
      <div className="flex items-center justify-center h-16 px-4 bg-blue-600">
        <h1 className="text-xl font-bold text-white">RankAI</h1>
      </div>
      
      <nav className="flex-1 px-4 py-6 space-y-2">
        {navigation.map((item) => {
          const isActive = location.pathname === item.href
          return (
            <Link
              key={item.name}
              to={item.href}
              className={`flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors ${
                isActive
                  ? 'bg-blue-100 text-blue-700'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              }`}
            >
              <item.icon className="w-5 h-5 mr-3" />
              {item.name}
            </Link>
          )
        })}
        
        {user?.role === 'admin' && (
          <Link
            to="/admin"
            className={`flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors ${
              location.pathname === '/admin'
                ? 'bg-blue-100 text-blue-700'
                : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
            }`}
          >
            <Settings className="w-5 h-5 mr-3" />
            Admin
          </Link>
        )}
      </nav>
      
      <div className="px-4 py-4 border-t border-gray-200">
        <div className="text-xs text-gray-500">
          Plan: <span className="font-medium capitalize">{user?.plan_type}</span>
        </div>
        {user?.trial_ends_at && (
          <div className="text-xs text-orange-600 mt-1">
            Trial ends soon
          </div>
        )}
      </div>
    </div>
  )
}

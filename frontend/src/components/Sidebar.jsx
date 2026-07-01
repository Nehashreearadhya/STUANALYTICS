import { NavLink, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import {
  HomeIcon,
  UsersIcon,
  AcademicCapIcon,
  BookOpenIcon,
  ChartBarIcon,
  BellIcon,
  SparklesIcon,
  ChatBubbleLeftRightIcon,
  ClipboardDocumentListIcon,
  XMarkIcon,
  ShieldCheckIcon,
} from '@heroicons/react/24/outline'

const navigation = {
  admin: [
    { name: 'Dashboard', href: '/dashboard', icon: HomeIcon },
    { name: 'Admin Control', href: '/admin-dashboard', icon: ShieldCheckIcon },
    { name: 'Students', href: '/students', icon: UsersIcon },
    { name: 'Teachers', href: '/teachers', icon: AcademicCapIcon },
    { name: 'Courses', href: '/courses', icon: BookOpenIcon },
    { name: 'Grades', href: '/grades', icon: ClipboardDocumentListIcon },
    { name: 'Attendance', href: '/attendance', icon: ClipboardDocumentListIcon },
    { name: 'Analytics', href: '/analytics', icon: ChartBarIcon },
    { name: 'Notifications', href: '/notifications', icon: BellIcon },
    { name: 'AI Predictions', href: '/ai-predictions', icon: SparklesIcon },
    { name: 'Feedback', href: '/feedback', icon: ChatBubbleLeftRightIcon },
  ],
  teacher: [
    { name: 'Dashboard', href: '/dashboard', icon: HomeIcon },
    { name: 'Students', href: '/students', icon: UsersIcon },
    { name: 'Courses', href: '/courses', icon: BookOpenIcon },
    { name: 'Grades', href: '/grades', icon: ClipboardDocumentListIcon },
    { name: 'Attendance', href: '/attendance', icon: ClipboardDocumentListIcon },
    { name: 'Analytics', href: '/analytics', icon: ChartBarIcon },
    { name: 'Notifications', href: '/notifications', icon: BellIcon },
    { name: 'AI Predictions', href: '/ai-predictions', icon: SparklesIcon },
    { name: 'Feedback', href: '/feedback', icon: ChatBubbleLeftRightIcon },
  ],
  student: [
    { name: 'Dashboard', href: '/dashboard', icon: HomeIcon },
    { name: 'My Courses', href: '/courses', icon: BookOpenIcon },
    { name: 'My Grades', href: '/grades', icon: ClipboardDocumentListIcon },
    { name: 'Attendance', href: '/attendance', icon: ClipboardDocumentListIcon },
    { name: 'Analytics', href: '/analytics', icon: ChartBarIcon },
    { name: 'Notifications', href: '/notifications', icon: BellIcon },
    { name: 'Feedback', href: '/feedback', icon: ChatBubbleLeftRightIcon },
  ],
}

export default function Sidebar({ isOpen, onClose }) {
  const { user } = useAuth()
  const location = useLocation()
  const role = user?.is_superuser ? 'admin' : user?.role || 'student'
  const navItems = navigation[role] || navigation.student

  return (
    <aside
      className={`fixed inset-y-0 left-0 z-50 w-64 bg-white border-r border-gray-200 transform transition-transform duration-300 ease-in-out lg:translate-x-0 ${
        isOpen ? 'translate-x-0' : '-translate-x-full'
      }`}
    >
      {/* Logo */}
      <div className="flex items-center justify-between h-16 px-6 border-b border-gray-200">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-accent-500 rounded-lg flex items-center justify-center">
            <AcademicCapIcon className="w-5 h-5 text-white" />
          </div>
          <span className="text-lg font-bold text-gray-900">SEAP</span>
        </div>
        <button onClick={onClose} className="lg:hidden text-gray-500 hover:text-gray-700">
          <XMarkIcon className="w-6 h-6" />
        </button>
      </div>

      {/* Nav links */}
      <nav className="mt-6 px-3 space-y-1">
        {navItems.map((item) => {
          const isActive = location.pathname === item.href || location.pathname.startsWith(item.href + '/')
          return (
            <NavLink
              key={item.name}
              to={item.href}
              onClick={onClose}
              className={isActive ? 'sidebar-link-active' : 'sidebar-link-inactive'}
            >
              <item.icon className="w-5 h-5 flex-shrink-0" />
              <span>{item.name}</span>
            </NavLink>
          )
        })}
      </nav>

      {/* User role badge */}
      <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-200">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary-400 to-accent-400 flex items-center justify-center text-white font-semibold text-sm">
            {user?.first_name?.[0] || user?.username?.[0] || 'U'}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-gray-900 truncate">
              {user?.first_name} {user?.last_name}
            </p>
            <p className="text-xs text-gray-500 capitalize">{role}</p>
          </div>
        </div>
      </div>
    </aside>
  )
}

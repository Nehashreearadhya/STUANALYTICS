import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { analyticsAPI, courseAPI } from '../api/endpoints'
import StatCard from '../components/StatCard'
import {
  UsersIcon, AcademicCapIcon, BookOpenIcon,
  ChartBarIcon, ClipboardDocumentCheckIcon, ClockIcon,
} from '@heroicons/react/24/outline'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'

const COLORS = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b']

export default function Dashboard() {
  const { user, isAdmin, isTeacher, isStudent } = useAuth()
  const [stats, setStats] = useState(null)
  const [recentCourses, setRecentCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [gradeDistribution, setGradeDistribution] = useState([])

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, coursesRes] = await Promise.all([
          analyticsAPI.getPlatformStats(),
          courseAPI.list({ page_size: 5 }),
        ])
        setStats(statsRes.data.data)
        setRecentCourses(coursesRes.data?.data?.results || coursesRes.data?.data || [])
      } catch (err) {
        console.error('Failed to fetch dashboard data:', err)
      } finally {
        setLoading(false)
      }
    }
    fetchData()
  }, [])

  const statCards = stats
    ? [
        { title: 'Total Students', value: stats.total_students, icon: UsersIcon, color: 'primary' },
        { title: 'Total Teachers', value: stats.total_teachers, icon: AcademicCapIcon, color: 'accent' },
        { title: 'Active Courses', value: stats.total_courses, icon: BookOpenIcon, color: 'blue' },
        { title: 'Enrollments', value: stats.active_enrollments, icon: ChartBarIcon, color: 'green' },
        { title: 'Avg Attendance', value: `${stats.avg_attendance_rate}%`, icon: ClipboardDocumentCheckIcon, color: 'orange' },
        { title: 'Avg GPA', value: stats.avg_gpa?.toFixed(2), icon: ClockIcon, color: 'primary' },
      ]
    : []

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Welcome */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.first_name || user?.username}!
        </h1>
        <p className="mt-1 text-gray-500">
          {isStudent ? "Here's your academic overview" : "Here's your institutional overview"}
        </p>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {statCards.map((card) => (
          <StatCard key={card.title} {...card} />
        ))}
      </div>

      {/* Charts + Recent Courses */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Attendance Overview Chart */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold text-gray-900">Platform Activity</h3>
          </div>
          <div className="card-body">
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={[
                  { name: 'Mon', events: 120 },
                  { name: 'Tue', events: 190 },
                  { name: 'Wed', events: 150 },
                  { name: 'Thu', events: 210 },
                  { name: 'Fri', events: 180 },
                  { name: 'Sat', events: 90 },
                  { name: 'Sun', events: 60 },
                ]}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="name" fontSize={12} />
                  <YAxis fontSize={12} />
                  <Tooltip />
                  <Bar dataKey="events" fill="url(#gradientBar)" radius={[4, 4, 0, 0]} />
                  <defs>
                    <linearGradient id="gradientBar" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#667eea" stopOpacity={0.8} />
                      <stop offset="95%" stopColor="#764ba2" stopOpacity={0.8} />
                    </linearGradient>
                  </defs>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Recent Courses */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold text-gray-900">Recent Courses</h3>
          </div>
          <div className="card-body">
            <div className="space-y-3">
              {recentCourses.length === 0 ? (
                <p className="text-gray-500 text-sm">No courses found</p>
              ) : (
                recentCourses.map((course) => (
                  <div key={course.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div>
                      <p className="font-medium text-gray-900">{course.title}</p>
                      <p className="text-sm text-gray-500">{course.code}</p>
                    </div>
                    <span className={`badge ${course.status === 'active' ? 'badge-success' : 'badge-info'}`}>
                      {course.status}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      {(isAdmin || isTeacher) && (
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold text-gray-900">Quick Actions</h3>
          </div>
          <div className="card-body">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <a href="/courses" className="flex flex-col items-center p-4 bg-primary-50 rounded-xl hover:bg-primary-100 transition-colors">
                <BookOpenIcon className="w-8 h-8 text-primary-600 mb-2" />
                <span className="text-sm font-medium text-primary-700">Manage Courses</span>
              </a>
              <a href="/grades" className="flex flex-col items-center p-4 bg-accent-50 rounded-xl hover:bg-accent-100 transition-colors">
                <ClipboardDocumentCheckIcon className="w-8 h-8 text-accent-600 mb-2" />
                <span className="text-sm font-medium text-accent-700">Grade Students</span>
              </a>
              <a href="/analytics" className="flex flex-col items-center p-4 bg-blue-50 rounded-xl hover:bg-blue-100 transition-colors">
                <ChartBarIcon className="w-8 h-8 text-blue-600 mb-2" />
                <span className="text-sm font-medium text-blue-700">View Analytics</span>
              </a>
              <a href="/ai-predictions" className="flex flex-col items-center p-4 bg-green-50 rounded-xl hover:bg-green-100 transition-colors">
                <AcademicCapIcon className="w-8 h-8 text-green-600 mb-2" />
                <span className="text-sm font-medium text-green-700">AI Insights</span>
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

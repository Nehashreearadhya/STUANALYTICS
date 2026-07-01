import { useState, useEffect } from 'react'
import { notificationAPI } from '../api/endpoints'
import toast from 'react-hot-toast'

export default function Notifications() {
  const [notifications, setNotifications] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')

  useEffect(() => { fetchNotifications() }, [filter])

  const fetchNotifications = async () => {
    setLoading(true)
    try {
      const params = filter === 'unread' ? { is_read: false } : {}
      const res = await notificationAPI.list(params)
      setNotifications(res.data?.data?.results || res.data?.data || [])
    } catch {
      toast.error('Failed to load notifications')
    } finally {
      setLoading(false)
    }
  }

  const markRead = async (id) => {
    try {
      await notificationAPI.markRead(id)
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: true } : n))
      )
    } catch {
      toast.error('Failed to mark notification')
    }
  }

  const markAllRead = async () => {
    try {
      await notificationAPI.markAllRead()
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })))
      toast.success('All notifications marked as read')
    } catch {
      toast.error('Failed to mark all as read')
    }
  }

  const priorityColors = {
    low: 'border-l-blue-400',
    medium: 'border-l-yellow-400',
    high: 'border-l-orange-400',
    critical: 'border-l-red-500',
  }

  const channelIcons = {
    email: '📧',
    sms: '📱',
    whatsapp: '💬',
    in_app: '🔔',
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Notifications</h1>
          <p className="mt-1 text-gray-500">Stay updated with academic alerts</p>
        </div>
        <div className="flex items-center gap-3">
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="input-field w-36"
          >
            <option value="all">All</option>
            <option value="unread">Unread</option>
          </select>
          <button onClick={markAllRead} className="btn-secondary text-sm">
            Mark All Read
          </button>
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div>
        </div>
      ) : notifications.length === 0 ? (
        <div className="card card-body text-center py-12">
          <p className="text-gray-500">No notifications</p>
        </div>
      ) : (
        <div className="space-y-3">
          {notifications.map((notif) => (
            <div
              key={notif.id}
              onClick={() => !notif.is_read && markRead(notif.id)}
              className={`card border-l-4 ${priorityColors[notif.priority] || ''} ${
                !notif.is_read ? 'bg-blue-50/50 cursor-pointer' : ''
              }`}
            >
              <div className="p-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <span className="text-lg">{channelIcons[notif.channel] || '🔔'}</span>
                    <div>
                      <p className={`font-medium ${!notif.is_read ? 'text-gray-900' : 'text-gray-600'}`}>
                        {notif.title}
                      </p>
                      <p className="text-sm text-gray-500 mt-1">{notif.message}</p>
                      <p className="text-xs text-gray-400 mt-2">
                        {new Date(notif.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={`badge ${notif.priority === 'critical' ? 'badge-danger' : notif.priority === 'high' ? 'badge-warning' : 'badge-info'}`}>
                      {notif.priority}
                    </span>
                    {!notif.is_read && (
                      <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

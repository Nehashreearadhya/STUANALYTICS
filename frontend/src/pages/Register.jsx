import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { authAPI } from '../api/endpoints'
import toast from 'react-hot-toast'

export default function Register() {
  const [formData, setFormData] = useState({
    username: '', email: '', first_name: '', last_name: '',
    password: '', password_confirm: '', role: 'student', phone_number: '',
  })
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (formData.password !== formData.password_confirm) {
      toast.error('Passwords do not match')
      return
    }
    setLoading(true)
    try {
      await authAPI.register(formData)
      toast.success('Registration successful! Please log in.')
      navigate('/login')
    } catch (err) {
      const errors = err.response?.data?.error?.message || err.response?.data || {}
      const msg = typeof errors === 'object'
        ? Object.values(errors).flat().join(' ')
        : 'Registration failed. Please try again.'
      toast.error(msg)
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value })
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-500 via-primary-600 to-accent-600 px-4 py-8">
      <div className="w-full max-w-lg">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-white">Create Account</h1>
          <p className="mt-2 text-white/80">Join the Smart Education Analytics Platform</p>
        </div>

        <div className="bg-white rounded-2xl shadow-xl p-8">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">First Name</label>
                <input name="first_name" required value={formData.first_name} onChange={handleChange} className="input-field" />
              </div>
              <div>
                <label className="label">Last Name</label>
                <input name="last_name" required value={formData.last_name} onChange={handleChange} className="input-field" />
              </div>
            </div>

            <div>
              <label className="label">Username</label>
              <input name="username" required value={formData.username} onChange={handleChange} className="input-field" />
            </div>

            <div>
              <label className="label">Email</label>
              <input name="email" type="email" required value={formData.email} onChange={handleChange} className="input-field" />
            </div>

            <div>
              <label className="label">Role</label>
              <select name="role" value={formData.role} onChange={handleChange} className="input-field">
                <option value="student">Student</option>
                <option value="teacher">Teacher</option>
              </select>
            </div>

            <div>
              <label className="label">Phone Number (optional)</label>
              <input name="phone_number" value={formData.phone_number} onChange={handleChange} className="input-field" />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">Password</label>
                <input name="password" type="password" required value={formData.password} onChange={handleChange} className="input-field" />
              </div>
              <div>
                <label className="label">Confirm Password</label>
                <input name="password_confirm" type="password" required value={formData.password_confirm} onChange={handleChange} className="input-field" />
              </div>
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full py-3 text-base">
              {loading ? 'Creating account...' : 'Create Account'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-gray-500">
            Already have an account?{' '}
            <Link to="/login" className="text-primary-600 hover:text-primary-700 font-medium">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  )
}

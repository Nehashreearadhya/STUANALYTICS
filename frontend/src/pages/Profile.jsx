import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { authAPI, profileAPI } from '../api/endpoints'
import toast from 'react-hot-toast'

export default function Profile() {
  const { user, isStudent, isTeacher, isAdmin } = useAuth()
  const [profile, setProfile] = useState(null)
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(false)
  const [form, setForm] = useState({})

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        let res
        if (isStudent) res = await profileAPI.getMyStudentProfile()
        else if (isTeacher) res = await profileAPI.getMyTeacherProfile()
        else res = await profileAPI.getAdminProfile(user?.id)
        setProfile(res.data.data)
        setForm(res.data.data)
      } catch {
        // Profile may not exist yet
      } finally {
        setLoading(false)
      }
    }
    fetchProfile()
  }, [user])

  const handleSave = async () => {
    try {
      if (isStudent) await profileAPI.updateStudentProfile(profile.id, form)
      else if (isTeacher) await profileAPI.updateTeacherProfile(profile.id, form)
      toast.success('Profile updated successfully')
      setEditing(false)
    } catch {
      toast.error('Failed to update profile')
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">My Profile</h1>
        <button
          onClick={() => setEditing(!editing)}
          className={editing ? 'btn-secondary' : 'btn-primary'}
        >
          {editing ? 'Cancel' : 'Edit Profile'}
        </button>
      </div>

      {/* User Info Card */}
      <div className="card">
        <div className="p-6">
          <div className="flex items-center gap-6">
            <div className="w-20 h-20 rounded-full bg-gradient-to-br from-primary-400 to-accent-400 flex items-center justify-center text-white text-2xl font-bold">
              {user?.first_name?.[0] || user?.username?.[0] || 'U'}
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">
                {user?.first_name} {user?.last_name}
              </h2>
              <p className="text-gray-500">{user?.email}</p>
              <span className="badge-info mt-2 capitalize">{user?.role}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Profile Details */}
      {profile && (
        <div className="card">
          <div className="card-header">
            <h3 className="font-semibold text-gray-900">Profile Details</h3>
          </div>
          <div className="card-body">
            {editing ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {isStudent && (
                  <>
                    <div>
                      <label className="label">Department</label>
                      <input value={form.department || ''} onChange={(e) => setForm({ ...form, department: e.target.value })} className="input-field" />
                    </div>
                    <div>
                      <label className="label">Academic Year</label>
                      <input value={form.academic_year || ''} onChange={(e) => setForm({ ...form, academic_year: e.target.value })} className="input-field" />
                    </div>
                    <div>
                      <label className="label">Learning Preference</label>
                      <select value={form.learning_preference || ''} onChange={(e) => setForm({ ...form, learning_preference: e.target.value })} className="input-field">
                        <option value="">Select</option>
                        <option value="visual">Visual</option>
                        <option value="auditory">Auditory</option>
                        <option value="reading">Reading/Writing</option>
                        <option value="kinesthetic">Kinesthetic</option>
                      </select>
                    </div>
                    <div>
                      <label className="label">Bio</label>
                      <textarea value={form.bio || ''} onChange={(e) => setForm({ ...form, bio: e.target.value })} className="input-field" rows={3} />
                    </div>
                  </>
                )}
                {isTeacher && (
                  <>
                    <div>
                      <label className="label">Department</label>
                      <select value={form.department || ''} onChange={(e) => setForm({ ...form, department: e.target.value })} className="input-field">
                        <option value="">Select</option>
                        <option value="science">Science</option>
                        <option value="mathematics">Mathematics</option>
                        <option value="humanities">Humanities</option>
                        <option value="technology">Technology</option>
                        <option value="arts">Arts</option>
                        <option value="business">Business</option>
                      </select>
                    </div>
                    <div>
                      <label className="label">Designation</label>
                      <input value={form.designation || ''} onChange={(e) => setForm({ ...form, designation: e.target.value })} className="input-field" />
                    </div>
                    <div>
                      <label className="label">Specialization</label>
                      <input value={form.specialization || ''} onChange={(e) => setForm({ ...form, specialization: e.target.value })} className="input-field" />
                    </div>
                    <div>
                      <label className="label">Bio</label>
                      <textarea value={form.bio || ''} onChange={(e) => setForm({ ...form, bio: e.target.value })} className="input-field" rows={3} />
                    </div>
                  </>
                )}
                <div className="col-span-full">
                  <button onClick={handleSave} className="btn-primary">Save Changes</button>
                </div>
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                {isStudent && (
                  <>
                    <InfoField label="Student ID" value={profile.student_id} />
                    <InfoField label="Department" value={profile.department} />
                    <InfoField label="Academic Year" value={profile.academic_year} />
                    <InfoField label="GPA" value={profile.gpa} />
                    <InfoField label="Attendance Rate" value={profile.attendance_rate ? `${profile.attendance_rate}%` : '-'} />
                    <InfoField label="Learning Preference" value={profile.learning_preference} />
                    <InfoField label="Enrollment Date" value={profile.enrollment_date} />
                    <InfoField label="Graduation Date" value={profile.graduation_date} />
                  </>
                )}
                {isTeacher && (
                  <>
                    <InfoField label="Employee ID" value={profile.employee_id} />
                    <InfoField label="Department" value={profile.department} />
                    <InfoField label="Designation" value={profile.designation} />
                    <InfoField label="Specialization" value={profile.specialization} />
                    <InfoField label="Experience" value={profile.years_of_experience ? `${profile.years_of_experience} years` : '-'} />
                    <InfoField label="Office" value={profile.office_location} />
                  </>
                )}
                {profile.bio && (
                  <div className="col-span-full">
                    <p className="text-sm text-gray-500">Bio</p>
                    <p className="mt-1 text-gray-900">{profile.bio}</p>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

function InfoField({ label, value }) {
  return (
    <div>
      <p className="text-sm text-gray-500">{label}</p>
      <p className="mt-1 font-medium text-gray-900">{value || '-'}</p>
    </div>
  )
}

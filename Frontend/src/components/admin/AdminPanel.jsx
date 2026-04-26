import { useState, useEffect } from 'react';
import axios from 'axios';
import Button from '../ui/Button';
import Card from '../ui/Card';
import { Users, Trash2, AlertCircle, Shield } from 'lucide-react';
import { useToast } from '../../context/ToastContext';

const API_BASE_URL = 'http://localhost:5000/api';

export default function AdminPanel() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [deleteConfirm, setDeleteConfirm] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const { addToast } = useToast();

  const currentUserId = localStorage.getItem('user_id');
  const token = localStorage.getItem('token');

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/admin/users`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      setUsers(response.data.data || []);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to fetch users');
      setUsers([]);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteUser = async (userId) => {
    if (!deleteConfirm || deleteConfirm !== userId) {
      setDeleteConfirm(userId);
      return;
    }

    try {
      setDeleting(true);
      await axios.delete(`${API_BASE_URL}/admin/users/${userId}`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      setUsers(users.filter(u => u.id !== userId));
      setDeleteConfirm(null);
    } catch (err) {
      addToast('Error deleting user: ' + (err.response?.data?.message || err.message), 'error');
    } finally {
      setDeleting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="animate-spin mb-4">
            <Shield size={48} className="text-blue-600 mx-auto" />
          </div>
          <h2 className="text-2xl font-bold text-slate-700">Loading admin panel...</h2>
        </div>
      </div>
    );
  }

  if (error && error.includes('Admin access required')) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="bg-red-100 border-2 border-red-400 rounded-lg p-6 max-w-md">
          <div className="flex items-center gap-3 mb-2">
            <AlertCircle className="text-red-600" size={24} />
            <h2 className="text-xl font-bold text-red-700">Access Denied</h2>
          </div>
          <p className="text-red-600">You do not have admin access. Only administrators can view this page.</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="bg-red-100 border-2 border-red-400 rounded-lg p-6 max-w-md">
          <div className="flex items-center gap-3 mb-2">
            <AlertCircle className="text-red-600" size={24} />
            <h2 className="text-xl font-bold text-red-700">Error</h2>
          </div>
          <p className="text-red-600">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="fade-in">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-4">
          <Shield className="text-blue-600" size={40} />
          <h1 className="text-4xl font-bold text-slate-900">Admin Panel</h1>
        </div>
        <p className="text-slate-600 text-lg">Manage users and system administration</p>
      </div>

      {users && users.length > 0 ? (
        <div className="overflow-x-auto">
          <table className="w-full border-collapse">
            <thead>
              <tr className="bg-gradient-to-r from-blue-600 to-purple-600">
                <th className="p-4 text-left text-white font-semibold">ID</th>
                <th className="p-4 text-left text-white font-semibold">Name</th>
                <th className="p-4 text-left text-white font-semibold">Email</th>
                <th className="p-4 text-left text-white font-semibold">Role</th>
                <th className="p-4 text-left text-white font-semibold">Joined</th>
                <th className="p-4 text-left text-white font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map(user => (
                <tr key={user.id} className="border-b border-slate-200 hover:bg-slate-50">
                  <td className="p-4 text-slate-900 font-medium">{user.id}</td>
                  <td className="p-4 text-slate-900">{user.name}</td>
                  <td className="p-4 text-slate-600">{user.email}</td>
                  <td className="p-4">
                    {user.is_admin ? (
                      <span className="bg-blue-100 text-blue-800 text-xs px-3 py-1 rounded-full font-semibold flex items-center gap-1 w-fit">
                        <Shield size={14} />
                        Admin
                      </span>
                    ) : (
                      <span className="bg-slate-100 text-slate-800 text-xs px-3 py-1 rounded-full font-semibold">
                        User
                      </span>
                    )}
                  </td>
                  <td className="p-4 text-slate-600 text-sm">
                    {new Date(user.created_at).toLocaleDateString()}
                  </td>
                  <td className="p-4">
                    {Number(currentUserId) !== user.id && !user.is_admin ? (
                      <div className="flex gap-2">
                        {deleteConfirm === user.id ? (
                          <>
                            <Button
                              variant="primary"
                              onClick={() => handleDeleteUser(user.id)}
                              disabled={deleting}
                              className="text-sm px-3 py-1 bg-red-600 hover:bg-red-700"
                            >
                              {deleting ? 'Deleting...' : 'Confirm'}
                            </Button>
                            <Button
                              variant="outline"
                              onClick={() => setDeleteConfirm(null)}
                              disabled={deleting}
                              className="text-sm px-3 py-1"
                            >
                              Cancel
                            </Button>
                          </>
                        ) : (
                          <button
                            onClick={() => handleDeleteUser(user.id)}
                            className="text-red-600 hover:text-red-800 hover:bg-red-50 p-2 rounded transition"
                            title="Delete user"
                          >
                            <Trash2 size={20} />
                          </button>
                        )}
                      </div>
                    ) : (
                      <span className="text-slate-500 text-sm">
                        {Number(currentUserId) === user.id ? '(Current User)' : '(Admin)'}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="text-center py-12">
          <Users size={64} className="text-slate-300 mx-auto mb-4" />
          <h3 className="text-2xl font-semibold text-slate-600">No users found</h3>
          <p className="text-slate-500 mt-2">There are no users in the system</p>
        </div>
      )}
    </div>
  );
}

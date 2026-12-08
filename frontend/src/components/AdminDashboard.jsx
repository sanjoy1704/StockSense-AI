import React, { useState, useEffect, useCallback } from 'react';
import {
  Shield,
  Users,
  UserCheck,
  UserX,
  UserPlus,
  Search,
  RefreshCw,
  Lock,
  ShieldAlert,
  Star,
  MessageSquare,
  CheckCircle2,
  XCircle
} from 'lucide-react';
import stockSenseApi from '../services/api';
import { useAuth } from '../context/AuthContext';

function formatRegisteredIST(isoValue) {
  if (!isoValue) return 'N/A';
  try {
    const raw = String(isoValue);
    const normalized = raw.endsWith('Z') || raw.includes('+') ? raw : `${raw.replace(' ', 'T')}Z`;
    const date = new Date(normalized);
    if (Number.isNaN(date.getTime())) return raw;
    return date.toLocaleString('en-IN', {
      timeZone: 'Asia/Kolkata',
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      hour12: true,
    }) + ' IST';
  } catch {
    return String(isoValue);
  }
}

export default function AdminDashboard({ onOpenAuth }) {
  const { user, isAuthenticated, isAdmin } = useAuth();

  const [stats, setStats] = useState({
    total_users: 0,
    active_users: 0,
    inactive_users: 0,
    admin_users: 0,
    new_last_7_days: 0,
  });
  const [users, setUsers] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [isLoading, setIsLoading] = useState(false);
  const [updatingId, setUpdatingId] = useState(null);
  const [error, setError] = useState('');

  const loadUsers = useCallback(async () => {
    if (!isAuthenticated || !isAdmin) return;
    setIsLoading(true);
    setError('');
    try {
      const res = await stockSenseApi.getAdminUsers(searchTerm, statusFilter);
      setStats(res.stats || stats);
      setUsers(res.users || []);
    } catch (err) {
      setError(err.message || 'Unable to fetch registered users.');
    } finally {
      setIsLoading(false);
    }
  }, [isAuthenticated, isAdmin, searchTerm, statusFilter]);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  const handleToggleActive = async (targetUser) => {
    setUpdatingId(targetUser.id);
    setError('');
    try {
      const updated = await stockSenseApi.updateAdminUser(targetUser.id, {
        is_active: !targetUser.is_active,
      });
      setUsers((prev) => prev.map((u) => (u.id === updated.id ? updated : u)));
      loadUsers();
    } catch (err) {
      setError(err.message || 'Failed to update user status.');
    } finally {
      setUpdatingId(null);
    }
  };

  const handleToggleAdmin = async (targetUser) => {
    setUpdatingId(targetUser.id);
    setError('');
    try {
      const updated = await stockSenseApi.updateAdminUser(targetUser.id, {
        is_superuser: !targetUser.is_superuser,
      });
      setUsers((prev) => prev.map((u) => (u.id === updated.id ? updated : u)));
      loadUsers();
    } catch (err) {
      setError(err.message || 'Failed to update user role.');
    } finally {
      setUpdatingId(null);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="max-w-xl mx-auto mt-10 p-8 rounded-2xl bg-navy-900 border border-navy-800 text-center space-y-4 shadow-terminal animate-fade-in">
        <div className="w-14 h-14 mx-auto rounded-2xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
          <Lock className="w-7 h-7" />
        </div>
        <h2 className="text-xl font-bold text-white">Administrator Sign-In Required</h2>
        <p className="text-xs text-slate-400 leading-relaxed">
          Sign in with an administrator account to inspect all registered users, account status, watchlists, and activity.
        </p>
        <button
          onClick={onOpenAuth}
          className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-lg bg-emerald-500 hover:bg-emerald-600 text-navy-950 font-bold text-xs transition-all shadow-glow-emerald"
        >
          <Shield className="w-4 h-4" />
          <span>Sign In as Admin</span>
        </button>
      </div>
    );
  }

  if (!isAdmin) {
    return (
      <div className="max-w-xl mx-auto mt-10 p-8 rounded-2xl bg-navy-900 border border-ruby-500/30 text-center space-y-3 shadow-terminal animate-fade-in">
        <div className="w-14 h-14 mx-auto rounded-2xl bg-ruby-500/10 border border-ruby-500/30 flex items-center justify-center text-ruby-400">
          <ShieldAlert className="w-7 h-7" />
        </div>
        <h2 className="text-lg font-bold text-white">Restricted Administrator Area</h2>
        <p className="text-xs text-slate-400 leading-relaxed">
          Signed in as <span className="font-mono text-slate-200">{user?.email}</span>. Only administrator accounts can access registered user records.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <div className="flex items-center space-x-2">
            <Shield className="w-5 h-5 text-emerald-400" />
            <h2 className="text-xl font-bold text-white">Admin Dashboard — Registered Users</h2>
          </div>
          <p className="text-xs text-slate-400 mt-0.5">
            Monitor registered accounts, registration timestamps, activity metrics, and account status.
          </p>
        </div>

        <button
          onClick={loadUsers}
          disabled={isLoading}
          className="inline-flex items-center space-x-2 px-3.5 py-2 rounded-lg bg-navy-900 hover:bg-navy-800 border border-navy-800 text-xs font-mono text-emerald-300 transition-colors self-start sm:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin' : ''}`} />
          <span>Refresh Users</span>
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl bg-navy-900 border border-navy-800 space-y-1">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Total Registered</span>
            <Users className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-white">{stats.total_users}</div>
          <div className="text-[11px] font-mono text-slate-500">All database accounts</div>
        </div>

        <div className="p-4 rounded-xl bg-navy-900 border border-navy-800 space-y-1">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Active Users</span>
            <UserCheck className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-emerald-400">{stats.active_users}</div>
          <div className="text-[11px] font-mono text-slate-500">{stats.inactive_users} deactivated</div>
        </div>

        <div className="p-4 rounded-xl bg-navy-900 border border-navy-800 space-y-1">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>New (Last 7 Days)</span>
            <UserPlus className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-amber-300">{stats.new_last_7_days}</div>
          <div className="text-[11px] font-mono text-slate-500">Recent sign-ups</div>
        </div>

        <div className="p-4 rounded-xl bg-navy-900 border border-navy-800 space-y-1">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Administrators</span>
            <Shield className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-purple-300">{stats.admin_users}</div>
          <div className="text-[11px] font-mono text-slate-500">Superuser accounts</div>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-ruby-500/10 border border-ruby-500/30 text-ruby-300 text-xs font-mono">
          {error}
        </div>
      )}

      {/* Search & Filter Toolbar */}
      <div className="bg-navy-900 border border-navy-800 rounded-xl overflow-hidden shadow-terminal">
        <div className="p-4 border-b border-navy-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="relative flex-1 max-w-md">
            <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search registered person by name, username, or email..."
              className="w-full pl-9 pr-3 py-2 rounded-lg bg-navy-950 border border-navy-800 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500/50"
            />
          </div>

          <div className="flex items-center space-x-1.5 text-xs font-mono">
            {[
              { id: 'all', label: 'All' },
              { id: 'active', label: 'Active' },
              { id: 'inactive', label: 'Inactive' },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setStatusFilter(tab.id)}
                className={`px-3 py-1.5 rounded-lg border transition-colors ${
                  statusFilter === tab.id
                    ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30 font-bold'
                    : 'bg-navy-950 text-slate-400 hover:text-white border-navy-800'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {/* Registered Users Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-navy-800 bg-navy-950/60 text-[11px] font-mono uppercase tracking-wider text-slate-400">
                <th className="py-3 px-4">ID</th>
                <th className="py-3 px-4">Registered Person</th>
                <th className="py-3 px-4">Email</th>
                <th className="py-3 px-4">Role</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Activity</th>
                <th className="py-3 px-4">Registered At</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-navy-800/70 text-xs">
              {users.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-10 text-center text-slate-500 font-mono">
                    {isLoading ? 'Loading registered users...' : 'No registered users match your filter.'}
                  </td>
                </tr>
              ) : (
                users.map((u) => {
                  const isSelf = u.id === user?.id;
                  return (
                    <tr key={u.id} className="hover:bg-navy-850/40 transition-colors">
                      <td className="py-3 px-4 font-mono text-slate-500">#{u.id}</td>
                      <td className="py-3 px-4">
                        <div className="flex items-center space-x-2.5">
                          <div className="w-7 h-7 rounded-full bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 flex items-center justify-center font-bold text-xs shrink-0">
                            {(u.full_name || u.username || '?').slice(0, 1).toUpperCase()}
                          </div>
                          <div>
                            <div className="font-semibold text-white">
                              {u.full_name || u.username}
                              {isSelf && (
                                <span className="ml-1.5 text-[10px] font-mono px-1.5 py-0.2 rounded bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">
                                  You
                                </span>
                              )}
                            </div>
                            <div className="text-[11px] font-mono text-slate-400">@{u.username}</div>
                          </div>
                        </div>
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-300">{u.email}</td>
                      <td className="py-3 px-4">
                        {u.is_superuser ? (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-purple-500/15 text-purple-300 border border-purple-500/30">
                            <Shield className="w-3 h-3" />
                            ADMIN
                          </span>
                        ) : (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-mono bg-navy-800 text-slate-300 border border-navy-700">
                            USER
                          </span>
                        )}
                      </td>
                      <td className="py-3 px-4">
                        {u.is_active ? (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                            <CheckCircle2 className="w-3 h-3" />
                            Active
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-ruby-500/15 text-ruby-300 border border-ruby-500/30">
                            <XCircle className="w-3 h-3" />
                            Inactive
                          </span>
                        )}
                      </td>
                      <td className="py-3 px-4 font-mono text-[11px] text-slate-300">
                        <div className="flex items-center gap-3">
                          <span className="inline-flex items-center gap-1" title="Watchlist stocks">
                            <Star className="w-3 h-3 text-amber-400" />
                            {u.watchlist_count}
                          </span>
                          <span className="inline-flex items-center gap-1" title="AI Chat sessions">
                            <MessageSquare className="w-3 h-3 text-cyan-400" />
                            {u.chat_sessions_count}
                          </span>
                        </div>
                      </td>
                      <td className="py-3 px-4 font-mono text-[11px] text-slate-400 whitespace-nowrap">
                        {formatRegisteredIST(u.created_at)}
                      </td>
                      <td className="py-3 px-4 text-right whitespace-nowrap space-x-1.5">
                        <button
                          onClick={() => handleToggleActive(u)}
                          disabled={isSelf || updatingId === u.id}
                          className={`px-2 py-1 rounded text-[11px] font-mono border transition-colors disabled:opacity-40 disabled:cursor-not-allowed ${
                            u.is_active
                              ? 'bg-ruby-500/10 hover:bg-ruby-500/20 text-ruby-300 border-ruby-500/30'
                              : 'bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
                          }`}
                          title={isSelf ? 'Cannot deactivate yourself' : (u.is_active ? 'Deactivate account' : 'Activate account')}
                        >
                          {u.is_active ? 'Deactivate' : 'Activate'}
                        </button>
                        <button
                          onClick={() => handleToggleAdmin(u)}
                          disabled={isSelf || updatingId === u.id}
                          className="px-2 py-1 rounded text-[11px] font-mono bg-navy-850 hover:bg-navy-800 text-slate-300 border border-navy-700 transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
                          title={isSelf ? 'Cannot change your own role' : (u.is_superuser ? 'Revoke admin' : 'Make admin')}
                        >
                          {u.is_superuser ? 'Revoke Admin' : 'Make Admin'}
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { supabase } from '../lib/supabaseClient';
import Sidebar from '../components/layout/Sidebar';

import { User, Mail, Calendar, Edit2, Save, X, Lock, MapPin, Camera, FileText, Crop } from 'lucide-react';
import { useToast } from '../context/ToastContext';

/* ── shared input style ── */
const inputStyle = {
  width: '100%',
  background: 'rgba(255,255,255,0.04)',
  border: '1px solid rgba(255,255,255,0.1)',
  borderRadius: '10px',
  padding: '0.65rem 0.9rem',
  color: '#EBEBEB',
  fontFamily: "'Space Grotesk', sans-serif",
  fontSize: '0.88rem',
  outline: 'none',
  boxSizing: 'border-box',
  transition: 'border-color 0.2s',
};

const labelStyle = {
  display: 'block',
  fontFamily: "'Space Grotesk', sans-serif",
  fontSize: '0.6rem',
  letterSpacing: '0.1em',
  textTransform: 'uppercase',
  color: 'rgba(235,235,235,0.35)',
  marginBottom: '0.45rem',
};

const cardStyle = {
  background: 'rgba(255,255,255,0.03)',
  border: '1px solid rgba(255,255,255,0.07)',
  borderRadius: '16px',
  padding: '1.5rem',
  marginBottom: '1.25rem',
};

const Profile = () => {
  const { user } = useAuth();
  const { toast } = useToast();
  const [editing, setEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [changingPassword, setChangingPassword] = useState(false);

  const [displayName, setDisplayName] = useState('');
  const [bio, setBio] = useState('');

  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [passwordError, setPasswordError] = useState('');

  useEffect(() => {
    if (user?.user_metadata) {
      setDisplayName(user.user_metadata.display_name || '');
      setBio(user.user_metadata.bio || '');
    }
  }, [user]);

  const handleUpdateProfile = async () => {
    setLoading(true);
    try {
      const { error } = await supabase.auth.updateUser({
        data: { display_name: displayName, bio },
      });
      if (error) throw error;
      toast.success('Profile updated successfully!');
      setEditing(false);
    } catch (error) {
      toast.error(error.message || 'Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  const handleCancelEdit = () => {
    setEditing(false);
    setDisplayName(user?.user_metadata?.display_name || '');
    setBio(user?.user_metadata?.bio || '');
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    setPasswordError('');
    if (newPassword !== confirmPassword) { setPasswordError('Passwords do not match'); return; }
    if (newPassword.length < 8) { setPasswordError('Password must be at least 8 characters'); return; }
    setLoading(true);
    try {
      const { error } = await supabase.auth.updateUser({ password: newPassword });
      if (error) throw error;
      toast.success('Password changed successfully!');
      setChangingPassword(false);
      setNewPassword('');
      setConfirmPassword('');
    } catch (error) {
      setPasswordError(error.message || 'Failed to change password');
    } finally {
      setLoading(false);
    }
  };

  const initials = (displayName || user?.email || 'U')
    .split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2);

  const joinedDate = user?.created_at
    ? new Date(user.created_at).toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric' })
    : '—';

  /* ── stats ── */
  const stats = [
    { icon: MapPin,    label: 'Fields',        value: '—' },
    { icon: Camera,    label: 'Scans',          value: '—' },
    { icon: FileText,  label: 'Prescriptions',  value: '—' },
    { icon: Crop,      label: 'Acres',          value: '—' },
  ];

  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: '#050505', color: '#EBEBEB' }}>
      {/* Sidebar */}
      <div className="hidden lg:block">
        <Sidebar />
      </div>

      {/* Main */}
      <div style={{ flex: 1, overflowX: 'hidden' }}>

        {/* Page header */}
        <div style={{ padding: '2rem 2rem 1.5rem' }}>
          <p style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.65rem', letterSpacing: '0.12em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)', margin: 0 }}>
            NutriPlot AI
          </p>
          <h1 style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: 'clamp(1.7rem, 3vw, 2.4rem)', fontWeight: 400, color: '#EBEBEB', margin: '0.2rem 0 0' }}>
            Profile
          </h1>
        </div>

        <div style={{ padding: '0 2rem', maxWidth: '720px' }}>

          {/* ── Profile card ── */}
          <div style={cardStyle}>
            {/* Avatar row */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <div style={{
                  width: 64, height: 64, borderRadius: '50%',
                  background: 'rgba(16,185,129,0.12)',
                  border: '1px solid rgba(16,185,129,0.25)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0,
                }}>
                  <span style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.4rem', color: '#10b981' }}>
                    {initials}
                  </span>
                </div>
                <div>
                  <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.2rem', color: '#EBEBEB', margin: '0 0 0.2rem' }}>
                    {displayName || user?.email?.split('@')[0] || 'User'}
                  </p>
                  <p style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.78rem', color: 'rgba(235,235,235,0.4)', margin: 0 }}>
                    <Mail size={12} />
                    {user?.email}
                  </p>
                </div>
              </div>

              {/* Edit / Save / Cancel */}
              {!editing ? (
                <button
                  onClick={() => setEditing(true)}
                  style={{
                    display: 'flex', alignItems: 'center', gap: '0.4rem',
                    fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.75rem',
                    color: 'rgba(235,235,235,0.5)', background: 'none',
                    border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px',
                    padding: '0.45rem 0.8rem', cursor: 'pointer', transition: 'color 0.2s, border-color 0.2s',
                  }}
                  onMouseEnter={(e) => { e.currentTarget.style.color = '#EBEBEB'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.25)'; }}
                  onMouseLeave={(e) => { e.currentTarget.style.color = 'rgba(235,235,235,0.5)'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'; }}
                >
                  <Edit2 size={13} /> Edit
                </button>
              ) : (
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <button
                    onClick={handleCancelEdit}
                    style={{
                      display: 'flex', alignItems: 'center', gap: '0.35rem',
                      fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.75rem',
                      color: 'rgba(235,235,235,0.45)', background: 'none',
                      border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px',
                      padding: '0.45rem 0.8rem', cursor: 'pointer',
                    }}
                  >
                    <X size={12} /> Cancel
                  </button>
                  <button
                    onClick={handleUpdateProfile}
                    disabled={loading}
                    style={{
                      display: 'flex', alignItems: 'center', gap: '0.35rem',
                      fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.75rem',
                      color: '#050505', background: '#10b981',
                      border: 'none', borderRadius: '8px',
                      padding: '0.45rem 0.9rem', cursor: loading ? 'not-allowed' : 'pointer',
                      opacity: loading ? 0.6 : 1,
                    }}
                  >
                    <Save size={12} /> {loading ? 'Saving…' : 'Save'}
                  </button>
                </div>
              )}
            </div>

            {/* Fields */}
            {editing ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <div>
                  <label style={labelStyle}>Display Name</label>
                  <input
                    style={inputStyle}
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    placeholder="Your name"
                    onFocus={(e) => (e.target.style.borderColor = 'rgba(16,185,129,0.5)')}
                    onBlur={(e) => (e.target.style.borderColor = 'rgba(255,255,255,0.1)')}
                  />
                </div>
                <div>
                  <label style={labelStyle}>Bio</label>
                  <textarea
                    style={{ ...inputStyle, resize: 'vertical', minHeight: '80px' }}
                    value={bio}
                    onChange={(e) => setBio(e.target.value)}
                    placeholder="Tell us about yourself…"
                    rows={3}
                    onFocus={(e) => (e.target.style.borderColor = 'rgba(16,185,129,0.5)')}
                    onBlur={(e) => (e.target.style.borderColor = 'rgba(255,255,255,0.1)')}
                  />
                </div>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
                {displayName && (
                  <div>
                    <span style={labelStyle}>Display Name</span>
                    <p style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.9rem', color: '#EBEBEB', margin: 0 }}>{displayName}</p>
                  </div>
                )}
                {bio && (
                  <div>
                    <span style={labelStyle}>Bio</span>
                    <p style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.88rem', color: 'rgba(235,235,235,0.65)', margin: 0, lineHeight: 1.6 }}>{bio}</p>
                  </div>
                )}
                <div style={{ paddingTop: '0.75rem', borderTop: '1px solid rgba(255,255,255,0.06)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <Calendar size={13} color="rgba(235,235,235,0.3)" />
                  <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.75rem', color: 'rgba(235,235,235,0.3)' }}>
                    Joined {joinedDate}
                  </span>
                </div>
              </div>
            )}
          </div>

          {/* ── Security card ── */}
          <div style={cardStyle}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1.25rem' }}>
              <div style={{ width: 30, height: 30, borderRadius: '8px', background: 'rgba(16,185,129,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <Lock size={14} color="#10b981" />
              </div>
              <span style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.05rem', color: '#EBEBEB' }}>Security</span>
            </div>

            {!changingPassword ? (
              <button
                onClick={() => setChangingPassword(true)}
                style={{
                  fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.78rem',
                  color: 'rgba(235,235,235,0.5)', background: 'none',
                  border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px',
                  padding: '0.5rem 1rem', cursor: 'pointer',
                  transition: 'color 0.2s, border-color 0.2s',
                }}
                onMouseEnter={(e) => { e.currentTarget.style.color = '#EBEBEB'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.25)'; }}
                onMouseLeave={(e) => { e.currentTarget.style.color = 'rgba(235,235,235,0.5)'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'; }}
              >
                Change password
              </button>
            ) : (
              <form onSubmit={handleChangePassword} style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
                {passwordError && (
                  <div style={{ background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)', borderRadius: '8px', padding: '0.65rem 0.9rem' }}>
                    <p style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.78rem', color: '#f87171', margin: 0 }}>{passwordError}</p>
                  </div>
                )}
                <div>
                  <label style={labelStyle}>New Password</label>
                  <input
                    type="password"
                    style={inputStyle}
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    placeholder="Min. 8 characters"
                    required
                    onFocus={(e) => (e.target.style.borderColor = 'rgba(16,185,129,0.5)')}
                    onBlur={(e) => (e.target.style.borderColor = 'rgba(255,255,255,0.1)')}
                  />
                </div>
                <div>
                  <label style={labelStyle}>Confirm New Password</label>
                  <input
                    type="password"
                    style={inputStyle}
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    placeholder="Repeat password"
                    required
                    onFocus={(e) => (e.target.style.borderColor = 'rgba(16,185,129,0.5)')}
                    onBlur={(e) => (e.target.style.borderColor = 'rgba(255,255,255,0.1)')}
                  />
                </div>
                <div style={{ display: 'flex', gap: '0.6rem' }}>
                  <button
                    type="submit"
                    disabled={loading}
                    style={{
                      fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.78rem',
                      color: '#050505', background: '#10b981', border: 'none',
                      borderRadius: '8px', padding: '0.55rem 1.1rem', cursor: loading ? 'not-allowed' : 'pointer',
                      opacity: loading ? 0.6 : 1,
                    }}
                  >
                    {loading ? 'Updating…' : 'Update password'}
                  </button>
                  <button
                    type="button"
                    onClick={() => { setChangingPassword(false); setNewPassword(''); setConfirmPassword(''); setPasswordError(''); }}
                    style={{
                      fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.78rem',
                      color: 'rgba(235,235,235,0.45)', background: 'none',
                      border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px',
                      padding: '0.55rem 1rem', cursor: 'pointer',
                    }}
                  >
                    Cancel
                  </button>
                </div>
              </form>
            )}
          </div>

          {/* ── Stats row ── */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.75rem', marginBottom: '1.25rem' }}>
            {stats.map(({ icon, label, value }) => {
              const IconComponent = icon;

              return (
              <div key={label} style={{
                background: 'rgba(255,255,255,0.03)',
                border: '1px solid rgba(255,255,255,0.07)',
                borderRadius: '14px', padding: '1rem 1.1rem',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.5rem' }}>
                  <IconComponent size={13} color="rgba(235,235,235,0.3)" />
                  <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.6rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)' }}>{label}</span>
                </div>
                <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.6rem', color: '#EBEBEB', margin: 0 }}>{value}</p>
              </div>
              );
            })}
          </div>

        </div>
      </div>


    </div>
  );
};

export default Profile;

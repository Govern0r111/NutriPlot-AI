import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getFields } from '../services/fieldService';
import { getScans } from '../services/scanService';
import Sidebar from '../components/layout/Sidebar';

import {
  MapPin, Camera, Leaf, TrendingUp, Upload,
  Plus, ArrowRight, Activity, FileText,
} from 'lucide-react';

/* ── helpers ── */
const getGreeting = () => {
  const h = new Date().getHours();
  if (h < 12) return 'Good morning';
  if (h < 17) return 'Good afternoon';
  return 'Good evening';
};

const getBadge = (scan) => {
  const d = scan.diagnosis?.toLowerCase();
  if (!d || d === 'healthy') return { label: 'Healthy', bg: 'rgba(16,185,129,0.12)', color: '#10b981' };
  if (d.includes('nitrogen'))   return { label: 'Nitrogen',   bg: 'rgba(245,158,11,0.12)',  color: '#f59e0b' };
  if (d.includes('potassium'))  return { label: 'Potassium',  bg: 'rgba(239,68,68,0.12)',   color: '#ef4444' };
  if (d.includes('phosphorus')) return { label: 'Phosphorus', bg: 'rgba(249,115,22,0.12)',  color: '#f97316' };
  return { label: scan.diagnosis || 'Unknown', bg: 'rgba(255,255,255,0.07)', color: 'rgba(235,235,235,0.55)' };
};

/* ── Stat card ── */
const StatCard = ({ icon, label, value, sub, iconBg, iconColor, onClick }) => {
  const IconComponent = icon;

  return (
  <button
    onClick={onClick}
    style={{
      background: 'rgba(255,255,255,0.03)',
      border: '1px solid rgba(255,255,255,0.07)',
      borderRadius: '16px',
      padding: '1.25rem',
      textAlign: 'left',
      cursor: 'pointer',
      transition: 'border-color 0.3s cubic-bezier(0.16,1,0.3,1), background 0.3s',
      width: '100%',
    }}
    onMouseEnter={(e) => {
      e.currentTarget.style.borderColor = 'rgba(16,185,129,0.22)';
      e.currentTarget.style.background = 'rgba(16,185,129,0.04)';
    }}
    onMouseLeave={(e) => {
      e.currentTarget.style.borderColor = 'rgba(255,255,255,0.07)';
      e.currentTarget.style.background = 'rgba(255,255,255,0.03)';
    }}
  >
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.625rem', marginBottom: '0.875rem' }}>
      <div style={{
        width: '34px', height: '34px', borderRadius: '9px',
        background: iconBg, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0,
      }}>
        <IconComponent size={15} color={iconColor} />
      </div>
      <span style={{
        fontFamily: "'Space Grotesk', sans-serif",
        fontSize: '0.6rem', letterSpacing: '0.1em', textTransform: 'uppercase',
        color: 'rgba(235,235,235,0.35)', fontWeight: 500,
      }}>{label}</span>
    </div>
    <p style={{
      fontFamily: "'Newsreader', Georgia, serif",
      fontSize: '2rem', fontWeight: 400, color: '#EBEBEB', margin: '0 0 0.2rem', lineHeight: 1,
    }}>{value}</p>
    {sub && (
      <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.72rem', color: iconColor, margin: 0, opacity: 0.8 }}>
        {sub}
      </p>
    )}
  </button>
  );
};

/* ── Action card ── */
const ActionCard = ({ icon, label, sub, iconBg, iconColor, onClick }) => {
  const IconComponent = icon;

  return (
  <button
    onClick={onClick}
    style={{
      display: 'flex', alignItems: 'center', gap: '0.875rem',
      padding: '1rem',
      background: 'rgba(255,255,255,0.03)',
      border: '1px solid rgba(255,255,255,0.07)',
      borderRadius: '14px', textAlign: 'left', cursor: 'pointer',
      transition: 'border-color 0.3s cubic-bezier(0.16,1,0.3,1), background 0.3s',
      width: '100%',
    }}
    onMouseEnter={(e) => {
      e.currentTarget.style.borderColor = 'rgba(255,255,255,0.15)';
      e.currentTarget.style.background = 'rgba(255,255,255,0.05)';
    }}
    onMouseLeave={(e) => {
      e.currentTarget.style.borderColor = 'rgba(255,255,255,0.07)';
      e.currentTarget.style.background = 'rgba(255,255,255,0.03)';
    }}
  >
    <div style={{
      width: '36px', height: '36px', borderRadius: '10px',
      background: iconBg, flexShrink: 0,
      display: 'flex', alignItems: 'center', justifyContent: 'center',
    }}>
      <IconComponent size={16} color={iconColor} />
    </div>
    <div style={{ minWidth: 0 }}>
      <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.825rem', fontWeight: 500, color: '#EBEBEB', margin: '0 0 0.1rem', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{label}</p>
      <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.7rem', color: 'rgba(235,235,235,0.35)', margin: 0 }}>{sub}</p>
    </div>
  </button>
  );
};

/* ── Main component ── */
const Dashboard = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [fields, setFields] = useState([]);
  const [recentScans, setRecentScans] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        const [fieldsRes, scansRes] = await Promise.allSettled([
          getFields({ page: 1, page_size: 100 }),
          getScans(null, { page: 1, page_size: 5 }),
        ]);
        if (fieldsRes.status === 'fulfilled') setFields(fieldsRes.value.items || []);
        if (scansRes.status === 'fulfilled') setRecentScans(scansRes.value.items || []);
      } catch (error) {
        console.error('Dashboard load error:', error);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const totalFields = fields.length;
  const healthyCount = recentScans.filter(
    (s) => !s.diagnosis || s.diagnosis.toLowerCase() === 'healthy'
  ).length;
  const healthPct =
    recentScans.length > 0
      ? Math.round((healthyCount / recentScans.length) * 100)
      : null;
  const username = user?.user_metadata?.display_name || user?.email?.split('@')[0] || 'Farmer';

  return (
    <div style={{ display: 'flex', height: '100vh', background: '#050505', overflow: 'hidden', fontFamily: 'Inter, sans-serif' }}>
      <Sidebar />

      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        <div className="flex-1 overflow-y-auto pb-16 lg:pb-0">

          {loading ? (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', gap: '0.75rem' }}>
              <div style={{
                width: '32px', height: '32px', borderRadius: '50%',
                border: '2px solid rgba(255,255,255,0.08)',
                borderTopColor: '#10b981',
                animation: 'spin 0.75s linear infinite',
              }} />
              <span style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.875rem', color: 'rgba(235,235,235,0.3)' }}>
                Loading…
              </span>
            </div>
          ) : (
            <div className="pt-16 lg:pt-8" style={{ maxWidth: '880px', margin: '0 auto', paddingLeft: '1.5rem', paddingRight: '1.5rem', paddingBottom: '2rem' }}>

              {/* ── Header ── */}
              <div style={{ marginBottom: '2rem' }}>
                <h1 style={{
                  fontFamily: "'Newsreader', Georgia, serif",
                  fontSize: '2.5rem', fontWeight: 400, color: '#EBEBEB',
                  lineHeight: 1.1, margin: '0 0 0.4rem', letterSpacing: '-0.02em',
                }}>
                  {getGreeting()},{' '}
                  <span style={{ color: '#10b981' }}>{username}</span>
                </h1>
                <p style={{
                  fontFamily: "'Space Grotesk', sans-serif",
                  fontSize: '0.68rem', letterSpacing: '0.1em',
                  color: 'rgba(235,235,235,0.3)', margin: 0, textTransform: 'uppercase',
                }}>
                  {new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}
                </p>
              </div>

              {/* ── Stats strip ── */}
              <div className="grid grid-cols-3 gap-3" style={{ marginBottom: '2rem' }}>
                <StatCard
                  icon={MapPin}
                  label="Fields"
                  value={totalFields}
                  sub={totalFields === 1 ? '1 active field' : `${totalFields} active fields`}
                  iconBg="rgba(16,185,129,0.12)"
                  iconColor="#10b981"
                  onClick={() => navigate('/fields')}
                />
                <StatCard
                  icon={Camera}
                  label="Recent Scans"
                  value={recentScans.length}
                  sub="Last 5 loaded"
                  iconBg="rgba(99,102,241,0.12)"
                  iconColor="#818cf8"
                  onClick={() => navigate('/scans')}
                />
                <StatCard
                  icon={Activity}
                  label="Health Rate"
                  value={healthPct !== null ? `${healthPct}%` : '—'}
                  sub={
                    healthPct !== null
                      ? `${healthyCount} of ${recentScans.length} healthy`
                      : 'No scans yet'
                  }
                  iconBg={
                    healthPct === null || healthPct >= 70
                      ? 'rgba(16,185,129,0.12)'
                      : 'rgba(245,158,11,0.12)'
                  }
                  iconColor={
                    healthPct === null || healthPct >= 70 ? '#10b981' : '#f59e0b'
                  }
                  onClick={() => navigate('/scans')}
                />
              </div>

              {/* ── Main content ── */}
              {totalFields === 0 ? (
                /* Empty state */
                <div style={{
                  background: 'rgba(255,255,255,0.03)',
                  border: '1px solid rgba(255,255,255,0.07)',
                  borderRadius: '20px',
                  padding: '3.5rem 2rem',
                  display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center',
                }}>
                  <div style={{
                    width: '64px', height: '64px', borderRadius: '50%',
                    background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.18)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    marginBottom: '1.5rem',
                  }}>
                    <MapPin size={24} color="#10b981" />
                  </div>
                  <h2 style={{
                    fontFamily: "'Newsreader', Georgia, serif",
                    fontSize: '1.75rem', fontWeight: 400, color: '#EBEBEB',
                    margin: '0 0 0.5rem', letterSpacing: '-0.01em',
                  }}>No fields yet</h2>
                  <p style={{
                    fontFamily: 'Inter, sans-serif', fontSize: '0.875rem',
                    color: 'rgba(235,235,235,0.4)', margin: '0 0 2rem', maxWidth: '300px', lineHeight: 1.6,
                  }}>
                    Create your first field to begin scanning crops and tracking nutrient deficiencies.
                  </p>
                  <button
                    onClick={() => navigate('/fields')}
                    className="cs-pill-emerald"
                    style={{
                      display: 'inline-flex', alignItems: 'center', gap: '0.5rem',
                      padding: '0.75rem 1.75rem',
                      background: '#10b981', color: '#050505',
                      fontFamily: "'Space Grotesk', sans-serif",
                      fontSize: '0.8rem', fontWeight: 600, letterSpacing: '0.06em', textTransform: 'uppercase',
                      border: 'none', borderRadius: '10px', cursor: 'pointer',
                    }}
                  >
                    <Plus size={14} />
                    Add first field
                  </button>
                </div>
              ) : (
                <>
                  {/* Recent Scans card */}
                  <div style={{
                    background: 'rgba(255,255,255,0.03)',
                    border: '1px solid rgba(255,255,255,0.07)',
                    borderRadius: '20px', overflow: 'hidden',
                    marginBottom: '1.5rem',
                  }}>
                    {/* Card header */}
                    <div style={{
                      display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                      padding: '1.125rem 1.5rem',
                      borderBottom: '1px solid rgba(255,255,255,0.06)',
                    }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <TrendingUp size={14} color="#10b981" />
                        <span style={{
                          fontFamily: "'Space Grotesk', sans-serif",
                          fontSize: '0.65rem', letterSpacing: '0.1em', textTransform: 'uppercase',
                          color: 'rgba(235,235,235,0.45)', fontWeight: 500,
                        }}>Recent Scans</span>
                      </div>
                      <button
                        onClick={() => navigate('/scans')}
                        style={{
                          display: 'flex', alignItems: 'center', gap: '0.2rem',
                          fontFamily: 'Inter, sans-serif', fontSize: '0.75rem',
                          color: 'rgba(16,185,129,0.65)', background: 'none', border: 'none',
                          cursor: 'pointer', transition: 'color 0.2s', padding: 0,
                        }}
                        onMouseEnter={(e) => (e.currentTarget.style.color = '#10b981')}
                        onMouseLeave={(e) => (e.currentTarget.style.color = 'rgba(16,185,129,0.65)')}
                      >
                        View all <ArrowRight size={12} />
                      </button>
                    </div>

                    {/* Scan list or empty */}
                    {recentScans.length === 0 ? (
                      <div style={{
                        padding: '3rem 1.5rem',
                        display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center',
                      }}>
                        <Leaf size={28} color="rgba(235,235,235,0.12)" style={{ marginBottom: '0.75rem' }} />
                        <p style={{
                          fontFamily: 'Inter, sans-serif', fontSize: '0.875rem',
                          color: 'rgba(235,235,235,0.3)', margin: 0,
                        }}>
                          No scans yet — upload a leaf image to get started.
                        </p>
                      </div>
                    ) : (
                      <ul style={{ listStyle: 'none', margin: 0, padding: 0 }}>
                        {recentScans.map((scan, i) => {
                          const badge = getBadge(scan);
                          return (
                            <li
                              key={scan.id}
                              onClick={() => navigate('/scans')}
                              style={{
                                display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                                padding: '0.875rem 1.5rem',
                                borderBottom:
                                  i < recentScans.length - 1
                                    ? '1px solid rgba(255,255,255,0.04)'
                                    : 'none',
                                cursor: 'pointer',
                                transition: 'background 0.2s',
                              }}
                              onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255,255,255,0.025)')}
                              onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
                            >
                              <div style={{ display: 'flex', alignItems: 'center', gap: '0.875rem' }}>
                                {scan.image_url ? (
                                  <img
                                    src={scan.image_url}
                                    alt="scan"
                                    style={{
                                      width: '40px', height: '40px', borderRadius: '10px',
                                      objectFit: 'cover', flexShrink: 0,
                                      border: '1px solid rgba(255,255,255,0.08)',
                                    }}
                                  />
                                ) : (
                                  <div style={{
                                    width: '40px', height: '40px', borderRadius: '10px', flexShrink: 0,
                                    background: 'rgba(255,255,255,0.05)',
                                    border: '1px solid rgba(255,255,255,0.08)',
                                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                                  }}>
                                    <Leaf size={16} color="rgba(235,235,235,0.3)" />
                                  </div>
                                )}
                                <div>
                                  <p style={{
                                    fontFamily: 'Inter, sans-serif', fontSize: '0.875rem',
                                    fontWeight: 500, color: '#EBEBEB', margin: '0 0 0.15rem',
                                  }}>
                                    {scan.field_name || 'Field scan'}
                                  </p>
                                  <p style={{
                                    fontFamily: 'Inter, sans-serif', fontSize: '0.72rem',
                                    color: 'rgba(235,235,235,0.3)', margin: 0,
                                  }}>
                                    {scan.created_at
                                      ? new Date(scan.created_at).toLocaleDateString('en-US', {
                                          month: 'short', day: 'numeric', year: 'numeric',
                                        })
                                      : ''}
                                  </p>
                                </div>
                              </div>
                              <span style={{
                                fontFamily: "'Space Grotesk', sans-serif",
                                fontSize: '0.6rem', fontWeight: 600, letterSpacing: '0.07em',
                                textTransform: 'uppercase', background: badge.bg, color: badge.color,
                                padding: '0.25rem 0.625rem', borderRadius: '6px', flexShrink: 0,
                              }}>
                                {badge.label}
                              </span>
                            </li>
                          );
                        })}
                      </ul>
                    )}
                  </div>

                  {/* Quick actions */}
                  <div>
                    <p style={{
                      fontFamily: "'Space Grotesk', sans-serif",
                      fontSize: '0.6rem', letterSpacing: '0.1em', textTransform: 'uppercase',
                      color: 'rgba(235,235,235,0.25)', margin: '0 0 0.75rem',
                    }}>
                      Quick Actions
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <ActionCard icon={Upload}     label="Upload Field Image"  sub="Drone or satellite"  iconBg="rgba(16,185,129,0.1)"  iconColor="#10b981"  onClick={() => navigate('/fields')} />
                      <ActionCard icon={Camera}     label="New Scan"            sub="Capture leaf image"  iconBg="rgba(99,102,241,0.1)"  iconColor="#818cf8"  onClick={() => navigate('/scans')} />
                      <ActionCard icon={MapPin}     label="Manage Fields"       sub="View & edit fields"  iconBg="rgba(245,158,11,0.1)"  iconColor="#f59e0b"  onClick={() => navigate('/fields')} />
                      <ActionCard icon={FileText}   label="Prescriptions"       sub="Nutrient plans"      iconBg="rgba(239,68,68,0.1)"   iconColor="#f87171"  onClick={() => navigate('/prescriptions')} />
                    </div>
                  </div>
                </>
              )}

            </div>
          )}

        </div>

      </div>
    </div>
  );
};

export default Dashboard;

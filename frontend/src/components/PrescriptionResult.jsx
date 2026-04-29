import {
  IndianRupee, Droplets, Clock, Sparkles, ShieldAlert,
  Eye, TrendingUp, BadgeCheck, AlertTriangle, RotateCcw, Beaker,
} from 'lucide-react';

/* ── section card wrapper ── */
const Section = ({ icon: Icon, label, children, borderColor = 'rgba(255,255,255,0.07)' }) => (
  <div style={{
    background: 'rgba(255,255,255,0.02)', border: `1px solid ${borderColor}`,
    borderRadius: '16px', padding: '1.15rem 1.3rem', marginBottom: '0.85rem',
  }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
      <Icon size={14} color="rgba(235,235,235,0.35)" />
      <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)' }}>
        {label}
      </span>
    </div>
    {children}
  </div>
);

/* tag colors */
const tagStyle = (tag) => {
  const t = (tag || '').toLowerCase();
  if (t.includes('efficient')) return { bg: 'rgba(16,185,129,0.1)', border: 'rgba(16,185,129,0.25)', color: '#10b981' };
  if (t.includes('cost'))      return { bg: 'rgba(59,130,246,0.1)', border: 'rgba(59,130,246,0.25)', color: '#3b82f6' };
  if (t.includes('eco') || t.includes('organic')) return { bg: 'rgba(34,197,94,0.1)', border: 'rgba(34,197,94,0.25)', color: '#22c55e' };
  return { bg: 'rgba(255,255,255,0.06)', border: 'rgba(255,255,255,0.12)', color: 'rgba(235,235,235,0.6)' };
};

const PrescriptionResult = ({ result, accent, accentBg, onReset }) => {
  const ins = result.ai_insights;

  return (
    <div style={{ maxWidth: 660, margin: '0 auto' }}>

      {/* ── AI Badge ── */}
      <div style={{
        display: 'inline-flex', alignItems: 'center', gap: '0.4rem',
        background: 'linear-gradient(135deg, rgba(139,92,246,0.12), rgba(16,185,129,0.12))',
        border: '1px solid rgba(139,92,246,0.2)', borderRadius: '999px',
        padding: '0.35rem 0.9rem', marginBottom: '1rem',
      }}>
        <Sparkles size={13} color="#a78bfa" />
        <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.68rem', letterSpacing: '0.08em', color: '#a78bfa', fontWeight: 600 }}>
          AI-POWERED PRESCRIPTION
        </span>
      </div>

      {/* ── Hero Card ── */}
      <div style={{
        background: `linear-gradient(135deg, ${accentBg} 0%, rgba(255,255,255,0.02) 100%)`,
        border: `1px solid ${accent}33`, borderRadius: '20px', padding: '2rem', marginBottom: '0.85rem',
      }}>
        <p style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.66rem', letterSpacing: '0.12em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)', margin: '0 0 0.5rem' }}>
          Recommended Treatment
        </p>
        <h2 style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: 'clamp(2.2rem, 5vw, 3.5rem)', fontWeight: 400, color: accent, margin: '0 0 0.25rem', lineHeight: 1.1 }}>
          {result.total_quantity_kg} kg
        </h2>
        <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.15rem', color: '#EBEBEB', margin: '0 0 0.2rem' }}>
          of {result.fertilizer_type}
        </p>
        <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.4)', margin: 0 }}>
          {result.area_acres} acres · {result.crop_type} · {result.deficiency} · {result.severity}
        </p>
      </div>

      {/* ── Summary ── */}
      {(ins?.summary || result.summary) && (
        <Section icon={BadgeCheck} label="Treatment Strategy">
          <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.02rem', color: 'rgba(235,235,235,0.75)', margin: 0, lineHeight: 1.65 }}>
            "{ins?.summary || result.summary}"
          </p>
        </Section>
      )}

      {/* ── Nutrient Requirement ── */}
      {ins?.nutrient_requirement?.nutrient && (
        <Section icon={Beaker} label="Nutrient Requirement">
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
            <div style={{ flex: 1, minWidth: 120 }}>
              <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.8rem', color: '#10b981', margin: '0 0 0.15rem' }}>
                {ins.nutrient_requirement.required_per_acre_kg} <span style={{ fontSize: '0.9rem', color: 'rgba(235,235,235,0.4)' }}>kg/acre</span>
              </p>
              <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.5)', margin: 0 }}>
                {ins.nutrient_requirement.nutrient}
              </p>
            </div>
            {ins.nutrient_requirement.description && (
              <p style={{ flex: 2, minWidth: 200, fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.4)', margin: 0, lineHeight: 1.6 }}>
                {ins.nutrient_requirement.description}
              </p>
            )}
          </div>
        </Section>
      )}

      {/* ── Split Application Plan ── */}
      {ins?.split_application?.length > 0 && (
        <Section icon={Clock} label="Split Application Plan">
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
            {ins.split_application.map((s, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <div style={{
                  width: 8, height: 8, borderRadius: '50%', background: '#10b981', flexShrink: 0,
                  boxShadow: '0 0 6px rgba(16,185,129,0.4)',
                }} />
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: '0.25rem' }}>
                    <span style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.85rem', color: 'rgba(235,235,235,0.85)', fontWeight: 500 }}>
                      {s.stage}
                      <span style={{ color: 'rgba(235,235,235,0.35)', fontWeight: 400 }}> · {s.timing}</span>
                    </span>
                    <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.8rem', color: '#10b981', fontWeight: 600 }}>
                      {s.kg_per_acre} kg/acre
                    </span>
                  </div>
                  <div style={{ height: 4, borderRadius: 2, background: 'rgba(255,255,255,0.06)', overflow: 'hidden' }}>
                    <div style={{ height: '100%', width: `${s.percentage}%`, background: 'linear-gradient(90deg, #10b981, #059669)', borderRadius: 2, transition: 'width 0.6s ease' }} />
                  </div>
                  <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.65rem', color: 'rgba(235,235,235,0.3)' }}>{s.percentage}%</span>
                </div>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* ── Fertilizer Options ── */}
      {ins?.fertilizer_options?.length > 0 && (
        <Section icon={Droplets} label="Fertilizer Options">
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
            {ins.fertilizer_options.map((opt, i) => {
              const ts = tagStyle(opt.tag);
              return (
                <div key={i} style={{
                  background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.06)',
                  borderRadius: '12px', padding: '1rem 1.1rem',
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem', flexWrap: 'wrap' }}>
                    <span style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.88rem', color: 'rgba(235,235,235,0.9)', fontWeight: 600 }}>
                      {opt.name}
                    </span>
                    {opt.tag && (
                      <span style={{
                        fontSize: '0.6rem', fontFamily: "'Space Grotesk', sans-serif", letterSpacing: '0.06em',
                        padding: '0.2rem 0.55rem', borderRadius: '999px', fontWeight: 600,
                        background: ts.bg, border: `1px solid ${ts.border}`, color: ts.color,
                      }}>
                        {opt.tag.toUpperCase()}
                      </span>
                    )}
                  </div>
                  {opt.composition && (
                    <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.45)', margin: '0 0 0.35rem' }}>
                      <strong style={{ color: 'rgba(235,235,235,0.6)' }}>Composition:</strong> {opt.composition}
                    </p>
                  )}
                  <div style={{ display: 'flex', gap: '1.5rem', flexWrap: 'wrap', marginBottom: '0.4rem' }}>
                    <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.45)', margin: 0 }}>
                      <strong style={{ color: 'rgba(235,235,235,0.6)' }}>Dose:</strong> {opt.dose_per_acre || opt.dose_per_hectare}
                    </p>
                    {opt.total_for_area && (
                      <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.45)', margin: 0 }}>
                        <strong style={{ color: 'rgba(235,235,235,0.6)' }}>Total:</strong> {opt.total_for_area}
                      </p>
                    )}
                  </div>
                  {opt.application_method && (
                    <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.76rem', color: 'rgba(235,235,235,0.4)', margin: '0 0 0.5rem', fontStyle: 'italic' }}>
                      {opt.application_method}
                    </p>
                  )}
                  {(opt.pros?.length > 0 || opt.cons?.length > 0) && (
                    <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                      {opt.pros?.length > 0 && (
                        <div style={{ flex: 1, minWidth: 140 }}>
                          {opt.pros.map((p, j) => (
                            <p key={j} style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.74rem', color: '#10b981', margin: '0.15rem 0' }}>✓ {p}</p>
                          ))}
                        </div>
                      )}
                      {opt.cons?.length > 0 && (
                        <div style={{ flex: 1, minWidth: 140 }}>
                          {opt.cons.map((c, j) => (
                            <p key={j} style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.74rem', color: 'rgba(239,68,68,0.7)', margin: '0.15rem 0' }}>✗ {c}</p>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </Section>
      )}

      {/* ── Cost & Rate Grid ── */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.75rem', marginBottom: '0.85rem' }}>
        <div style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '14px', padding: '1rem 1.1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.5rem' }}>
            <IndianRupee size={14} color="rgba(235,235,235,0.35)" />
            <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)' }}>Est. cost</span>
          </div>
          <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.6rem', color: '#EBEBEB', margin: 0 }}>
            ₹{ins?.cost_estimate?.total_inr || result.estimated_cost_inr}
          </p>
          {ins?.cost_estimate?.per_acre_inr && (
            <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.72rem', color: 'rgba(235,235,235,0.35)', margin: '0.2rem 0 0' }}>
              ₹{ins.cost_estimate.per_acre_inr} / acre
            </p>
          )}
        </div>
        <div style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '14px', padding: '1rem 1.1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.5rem' }}>
            <Droplets size={14} color="rgba(235,235,235,0.35)" />
            <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)' }}>Rate / acre</span>
          </div>
          <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.6rem', color: '#EBEBEB', margin: 0 }}>{result.rate_per_acre} kg</p>
        </div>
      </div>

      {/* ── Practical Warnings ── */}
      {(ins?.warnings?.length > 0 || result.safety_notes?.length > 0) && (
        <Section icon={ShieldAlert} label="Practical Warnings" borderColor="rgba(245,158,11,0.15)">
          <ul style={{ margin: 0, paddingLeft: '1.1rem' }}>
            {(ins?.warnings || result.safety_notes || []).map((w, i) => (
              <li key={i} style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.78rem', color: 'rgba(245,158,11,0.7)', marginBottom: '0.35rem', lineHeight: 1.5 }}>
                {w}
              </li>
            ))}
          </ul>
        </Section>
      )}

      {/* ── Monitoring Plan ── */}
      {ins?.monitoring && (
        <Section icon={Eye} label="Monitoring Plan" borderColor="rgba(59,130,246,0.15)">
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
            {ins.monitoring.visual_signs && (
              <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'flex-start' }}>
                <Eye size={14} color="#3b82f6" style={{ marginTop: 2, flexShrink: 0 }} />
                <div>
                  <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.7rem', color: 'rgba(235,235,235,0.35)', margin: '0 0 0.15rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Watch for</p>
                  <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.82rem', color: 'rgba(235,235,235,0.7)', margin: 0 }}>{ins.monitoring.visual_signs}</p>
                </div>
              </div>
            )}
            {ins.monitoring.reapply_after && (
              <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'flex-start' }}>
                <Clock size={14} color="#3b82f6" style={{ marginTop: 2, flexShrink: 0 }} />
                <div>
                  <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.7rem', color: 'rgba(235,235,235,0.35)', margin: '0 0 0.15rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Reassess</p>
                  <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.82rem', color: 'rgba(235,235,235,0.7)', margin: 0 }}>{ins.monitoring.reapply_after}</p>
                </div>
              </div>
            )}
            {ins.monitoring.success_indicator && (
              <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'flex-start' }}>
                <TrendingUp size={14} color="#10b981" style={{ marginTop: 2, flexShrink: 0 }} />
                <div>
                  <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.7rem', color: 'rgba(235,235,235,0.35)', margin: '0 0 0.15rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Success looks like</p>
                  <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.82rem', color: 'rgba(235,235,235,0.7)', margin: 0 }}>{ins.monitoring.success_indicator}</p>
                </div>
              </div>
            )}
          </div>
        </Section>
      )}

      {/* ── Application Timing (fallback when no AI insights) ── */}
      {!ins && result.application_timing && (
        <Section icon={Clock} label="Application Timing">
          <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.85rem', color: 'rgba(235,235,235,0.7)', margin: '0 0 0.3rem', fontWeight: 500 }}>
            {result.application_timing.stage}
          </p>
          <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.45)', margin: 0 }}>
            {result.application_timing.notes}
          </p>
        </Section>
      )}

      {/* ── Powered by badge ── */}
      <div style={{ textAlign: 'center', margin: '1.25rem 0 0.75rem' }}>
        <span style={{
          fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.6rem', letterSpacing: '0.1em',
          color: 'rgba(235,235,235,0.2)', textTransform: 'uppercase',
        }}>
          Powered by Hugging Face AI · Qwen 2.5
        </span>
      </div>

      {/* ── New scan button ── */}
      <button
        onClick={onReset}
        style={{
          width: '100%', background: 'rgba(255,255,255,0.04)',
          border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px',
          padding: '0.875rem 1rem', fontFamily: "'Space Grotesk', sans-serif",
          fontWeight: 600, fontSize: '0.9rem', color: '#EBEBEB', cursor: 'pointer',
          display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem',
          transition: 'border-color 0.2s, background 0.2s',
        }}
        onMouseEnter={(e) => { e.currentTarget.style.borderColor = '#10b981'; e.currentTarget.style.background = 'rgba(16,185,129,0.06)'; }}
        onMouseLeave={(e) => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'; e.currentTarget.style.background = 'rgba(255,255,255,0.04)'; }}
      >
        <RotateCcw size={15} /> New prescription
      </button>
    </div>
  );
};

export default PrescriptionResult;

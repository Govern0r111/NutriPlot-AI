import { useState } from 'react';
import {
  IndianRupee, Droplets, Clock, Sparkles, ShieldAlert,
  Eye, TrendingUp, BadgeCheck, RotateCcw, Beaker,
  Star, Coins, Sprout, ChevronDown, ChevronUp, Zap,
} from 'lucide-react';

/* ── shared section wrapper ── */
const Section = ({ icon: Icon, label, children, border = 'rgba(255,255,255,0.07)' }) => (
  <div style={{ background: 'rgba(255,255,255,0.02)', border: `1px solid ${border}`, borderRadius: '16px', padding: '1.15rem 1.3rem', marginBottom: '0.85rem' }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
      <Icon size={14} color="rgba(235,235,235,0.35)" />
      <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)' }}>{label}</span>
    </div>
    {children}
  </div>
);

/* ── tag config for the 3 recommendation types ── */
const TAG_CONFIG = {
  efficient: { icon: Star, color: '#10b981', bg: 'rgba(16,185,129,0.08)', border: 'rgba(16,185,129,0.25)', glow: 'rgba(16,185,129,0.15)', label: '★ BEST PICK' },
  cost:      { icon: Coins, color: '#3b82f6', bg: 'rgba(59,130,246,0.08)', border: 'rgba(59,130,246,0.22)', glow: 'rgba(59,130,246,0.12)', label: '₹ BUDGET FRIENDLY' },
  eco:       { icon: Sprout, color: '#22c55e', bg: 'rgba(34,197,94,0.08)', border: 'rgba(34,197,94,0.22)', glow: 'rgba(34,197,94,0.12)', label: '🌿 ECO-FRIENDLY' },
  default:   { icon: Zap, color: 'rgba(235,235,235,0.6)', bg: 'rgba(255,255,255,0.04)', border: 'rgba(255,255,255,0.1)', glow: 'transparent', label: 'OPTION' },
};

const getTag = (tag) => {
  const t = (tag || '').toLowerCase();
  if (t.includes('efficient') || t.includes('best')) return TAG_CONFIG.efficient;
  if (t.includes('cost') || t.includes('budget')) return TAG_CONFIG.cost;
  if (t.includes('eco') || t.includes('organic') || t.includes('green')) return TAG_CONFIG.eco;
  return TAG_CONFIG.default;
};

/* ── Single recommendation card ── */
const RecommendationCard = ({ opt, index, isFirst }) => {
  const [open, setOpen] = useState(isFirst);
  const cfg = getTag(opt.tag);
  const _Icon = cfg.icon;

  return (
    <div style={{
      background: cfg.bg, border: `1px solid ${cfg.border}`, borderRadius: '16px',
      overflow: 'hidden', transition: 'box-shadow 0.3s',
      boxShadow: isFirst ? `0 0 20px ${cfg.glow}` : 'none',
    }}>
      {/* Header — always visible */}
      <button onClick={() => setOpen(o => !o)} style={{
        width: '100%', display: 'flex', alignItems: 'center', gap: '0.75rem',
        padding: '1rem 1.2rem', background: 'none', border: 'none', cursor: 'pointer', textAlign: 'left',
      }}>
        {/* rank circle */}
        <div style={{
          width: 36, height: 36, borderRadius: '50%', flexShrink: 0,
          background: isFirst ? cfg.color : 'rgba(255,255,255,0.06)',
          border: `1.5px solid ${cfg.color}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.85rem', fontWeight: 700, color: isFirst ? '#050505' : cfg.color }}>{index + 1}</span>
        </div>

        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', flexWrap: 'wrap', marginBottom: '0.2rem' }}>
            <span style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.92rem', fontWeight: 600, color: '#EBEBEB' }}>{opt.name}</span>
            <span style={{
              fontSize: '0.55rem', fontFamily: "'Space Grotesk',sans-serif", letterSpacing: '0.08em', fontWeight: 700,
              padding: '0.15rem 0.5rem', borderRadius: '999px', background: `${cfg.color}22`, color: cfg.color, border: `1px solid ${cfg.color}44`,
            }}>{cfg.label}</span>
          </div>
          {opt.composition && <span style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.75rem', color: 'rgba(235,235,235,0.4)' }}>{opt.composition}</span>}
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem', flexShrink: 0 }}>
          <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.82rem', fontWeight: 600, color: cfg.color }}>{opt.dose_per_acre || opt.dose_per_hectare}</span>
          {open ? <ChevronUp size={16} color="rgba(235,235,235,0.3)" /> : <ChevronDown size={16} color="rgba(235,235,235,0.3)" />}
        </div>
      </button>

      {/* Expandable details */}
      {open && (
        <div style={{ padding: '0 1.2rem 1.1rem', borderTop: `1px solid ${cfg.border}` }}>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '0.6rem', margin: '0.85rem 0' }}>
            {opt.total_for_area && (
              <div style={{ background: 'rgba(0,0,0,0.2)', borderRadius: '10px', padding: '0.6rem 0.75rem' }}>
                <p style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.58rem', letterSpacing: '0.08em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)', margin: '0 0 0.2rem' }}>Total needed</p>
                <p style={{ fontFamily: "'Newsreader',Georgia,serif", fontSize: '1.2rem', color: '#EBEBEB', margin: 0 }}>{opt.total_for_area}</p>
              </div>
            )}
            {opt.application_method && (
              <div style={{ background: 'rgba(0,0,0,0.2)', borderRadius: '10px', padding: '0.6rem 0.75rem' }}>
                <p style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.58rem', letterSpacing: '0.08em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)', margin: '0 0 0.2rem' }}>Method</p>
                <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.7)', margin: 0 }}>{opt.application_method}</p>
              </div>
            )}
          </div>

          {/* Pros / Cons */}
          {(opt.pros?.length > 0 || opt.cons?.length > 0) && (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
              <div>
                <p style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.58rem', letterSpacing: '0.08em', color: 'rgba(16,185,129,0.6)', margin: '0 0 0.35rem', textTransform: 'uppercase' }}>Advantages</p>
                {(opt.pros || []).map((p, j) => (
                  <p key={j} style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.76rem', color: '#10b981', margin: '0.2rem 0', display: 'flex', gap: '0.3rem', alignItems: 'baseline' }}>
                    <span style={{ flexShrink: 0 }}>✓</span> {p}
                  </p>
                ))}
              </div>
              <div>
                <p style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.58rem', letterSpacing: '0.08em', color: 'rgba(239,68,68,0.5)', margin: '0 0 0.35rem', textTransform: 'uppercase' }}>Trade-offs</p>
                {(opt.cons || []).map((c, j) => (
                  <p key={j} style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.76rem', color: 'rgba(239,68,68,0.65)', margin: '0.2rem 0', display: 'flex', gap: '0.3rem', alignItems: 'baseline' }}>
                    <span style={{ flexShrink: 0 }}>✗</span> {c}
                  </p>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

/* ══════════════════════════════════════════════════════════
   MAIN COMPONENT
   ══════════════════════════════════════════════════════════ */
const PrescriptionResult = ({ result, accent, accentBg, onReset }) => {
  const ins = result.ai_insights;
  const options = ins?.fertilizer_options || [];

  return (
    <div style={{ maxWidth: 680, margin: '0 auto' }}>

      {/* ── AI Badge ── */}
      <div style={{
        display: 'inline-flex', alignItems: 'center', gap: '0.4rem',
        background: 'linear-gradient(135deg, rgba(139,92,246,0.12), rgba(16,185,129,0.12))',
        border: '1px solid rgba(139,92,246,0.2)', borderRadius: '999px',
        padding: '0.35rem 0.9rem', marginBottom: '1rem',
      }}>
        <Sparkles size={13} color="#a78bfa" />
        <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.68rem', letterSpacing: '0.08em', color: '#a78bfa', fontWeight: 600 }}>AI-POWERED PRESCRIPTION</span>
      </div>

      {/* ── Hero ── */}
      <div style={{
        background: `linear-gradient(135deg, ${accentBg} 0%, rgba(255,255,255,0.02) 100%)`,
        border: `1px solid ${accent}33`, borderRadius: '20px', padding: '2rem', marginBottom: '0.85rem',
      }}>
        <p style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.66rem', letterSpacing: '0.12em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)', margin: '0 0 0.5rem' }}>Recommended Treatment</p>
        <h2 style={{ fontFamily: "'Newsreader',Georgia,serif", fontSize: 'clamp(2.2rem,5vw,3.5rem)', fontWeight: 400, color: accent, margin: '0 0 0.25rem', lineHeight: 1.1 }}>{result.total_quantity_kg} kg</h2>
        <p style={{ fontFamily: "'Newsreader',Georgia,serif", fontSize: '1.15rem', color: '#EBEBEB', margin: '0 0 0.2rem' }}>of {result.fertilizer_type}</p>
        <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.4)', margin: 0 }}>
          {result.area_acres} acres · {result.crop_type} · {result.deficiency} · {result.severity}
        </p>
      </div>

      {/* ── Summary ── */}
      {(ins?.summary || result.summary) && (
        <Section icon={BadgeCheck} label="Treatment Strategy">
          <p style={{ fontFamily: "'Newsreader',Georgia,serif", fontSize: '1.02rem', color: 'rgba(235,235,235,0.75)', margin: 0, lineHeight: 1.65 }}>
            &ldquo;{ins?.summary || result.summary}&rdquo;
          </p>
        </Section>
      )}

      {/* ── Nutrient Requirement ── */}
      {ins?.nutrient_requirement?.nutrient && (
        <Section icon={Beaker} label="Nutrient Requirement">
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
            <div style={{ flex: 1, minWidth: 120 }}>
              <p style={{ fontFamily: "'Newsreader',Georgia,serif", fontSize: '1.8rem', color: '#10b981', margin: '0 0 0.15rem' }}>
                {ins.nutrient_requirement.required_per_acre_kg} <span style={{ fontSize: '0.9rem', color: 'rgba(235,235,235,0.4)' }}>kg/acre</span>
              </p>
              <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.5)', margin: 0 }}>{ins.nutrient_requirement.nutrient}</p>
            </div>
            {ins.nutrient_requirement.description && (
              <p style={{ flex: 2, minWidth: 200, fontFamily: 'Inter,sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.4)', margin: 0, lineHeight: 1.6 }}>{ins.nutrient_requirement.description}</p>
            )}
          </div>
        </Section>
      )}

      {/* ── Split Application Plan ── */}
      {ins?.split_application?.length > 0 && (
        <Section icon={Clock} label="Split Application Plan">
          {ins.split_application.map((s, i) => (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: i < ins.split_application.length - 1 ? '0.65rem' : 0 }}>
              <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#10b981', flexShrink: 0, boxShadow: '0 0 6px rgba(16,185,129,0.4)' }} />
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: '0.25rem' }}>
                  <span style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.85rem', color: 'rgba(235,235,235,0.85)', fontWeight: 500 }}>
                    {s.stage}<span style={{ color: 'rgba(235,235,235,0.35)', fontWeight: 400 }}> · {s.timing}</span>
                  </span>
                  <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.8rem', color: '#10b981', fontWeight: 600 }}>{s.kg_per_acre} kg/acre</span>
                </div>
                <div style={{ height: 4, borderRadius: 2, background: 'rgba(255,255,255,0.06)', overflow: 'hidden' }}>
                  <div style={{ height: '100%', width: `${s.percentage}%`, background: 'linear-gradient(90deg,#10b981,#059669)', borderRadius: 2 }} />
                </div>
                <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.65rem', color: 'rgba(235,235,235,0.3)' }}>{s.percentage}%</span>
              </div>
            </div>
          ))}
        </Section>
      )}

      {/* ═══════════════════════════════════════════════════
         ★  THE 3 RECOMMENDATIONS — centerpiece
         ═══════════════════════════════════════════════════ */}
      {options.length > 0 && (
        <div style={{ marginBottom: '0.85rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
            <Droplets size={14} color="rgba(235,235,235,0.35)" />
            <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)' }}>
              {options.length} Fertilizer Recommendations
            </span>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
            {options.map((opt, i) => (
              <RecommendationCard key={i} opt={opt} index={i} isFirst={i === 0} />
            ))}
          </div>
        </div>
      )}

      {/* ── Cost & Rate ── */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2,1fr)', gap: '0.75rem', marginBottom: '0.85rem' }}>
        <div style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '14px', padding: '1rem 1.1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.5rem' }}>
            <IndianRupee size={14} color="rgba(235,235,235,0.35)" />
            <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)' }}>Est. cost</span>
          </div>
          <p style={{ fontFamily: "'Newsreader',Georgia,serif", fontSize: '1.6rem', color: '#EBEBEB', margin: 0 }}>₹{ins?.cost_estimate?.total_inr || result.estimated_cost_inr}</p>
          {ins?.cost_estimate?.per_acre_inr && <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.72rem', color: 'rgba(235,235,235,0.35)', margin: '0.2rem 0 0' }}>₹{ins.cost_estimate.per_acre_inr}/acre</p>}
          {ins?.cost_estimate?.breakdown && <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.7rem', color: 'rgba(235,235,235,0.3)', margin: '0.25rem 0 0', fontStyle: 'italic' }}>{ins.cost_estimate.breakdown}</p>}
        </div>
        <div style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '14px', padding: '1rem 1.1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.5rem' }}>
            <Droplets size={14} color="rgba(235,235,235,0.35)" />
            <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)' }}>Rate / acre</span>
          </div>
          <p style={{ fontFamily: "'Newsreader',Georgia,serif", fontSize: '1.6rem', color: '#EBEBEB', margin: 0 }}>{result.rate_per_acre} kg</p>
        </div>
      </div>

      {/* ── Warnings ── */}
      {(ins?.warnings?.length > 0 || result.safety_notes?.length > 0) && (
        <Section icon={ShieldAlert} label="Practical Warnings" border="rgba(245,158,11,0.15)">
          <ul style={{ margin: 0, paddingLeft: '1.1rem' }}>
            {(ins?.warnings || result.safety_notes || []).map((w, i) => (
              <li key={i} style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.78rem', color: 'rgba(245,158,11,0.7)', marginBottom: '0.35rem', lineHeight: 1.5 }}>{w}</li>
            ))}
          </ul>
        </Section>
      )}

      {/* ── Monitoring ── */}
      {ins?.monitoring && (
        <Section icon={Eye} label="Monitoring Plan" border="rgba(59,130,246,0.15)">
          {[
            { icon: Eye, color: '#3b82f6', label: 'Watch for', text: ins.monitoring.visual_signs },
            { icon: Clock, color: '#3b82f6', label: 'Reassess', text: ins.monitoring.reapply_after },
            { icon: TrendingUp, color: '#10b981', label: 'Success looks like', text: ins.monitoring.success_indicator },
          ].filter(m => m.text).map((m, i) => (
            <div key={i} style={{ display: 'flex', gap: '0.6rem', alignItems: 'flex-start', marginBottom: i < 2 ? '0.6rem' : 0 }}>
              <m.icon size={14} color={m.color} style={{ marginTop: 2, flexShrink: 0 }} />
              <div>
                <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.7rem', color: 'rgba(235,235,235,0.35)', margin: '0 0 0.15rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>{m.label}</p>
                <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.82rem', color: 'rgba(235,235,235,0.7)', margin: 0 }}>{m.text}</p>
              </div>
            </div>
          ))}
        </Section>
      )}

      {/* ── Fallback timing (when no AI insights) ── */}
      {!ins && result.application_timing && (
        <Section icon={Clock} label="Application Timing">
          <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.85rem', color: 'rgba(235,235,235,0.7)', margin: '0 0 0.3rem', fontWeight: 500 }}>{result.application_timing.stage}</p>
          <p style={{ fontFamily: 'Inter,sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.45)', margin: 0 }}>{result.application_timing.notes}</p>
        </Section>
      )}

      {/* ── Footer ── */}
      <div style={{ textAlign: 'center', margin: '1.25rem 0 0.75rem' }}>
        <span style={{ fontFamily: "'Space Grotesk',sans-serif", fontSize: '0.6rem', letterSpacing: '0.1em', color: 'rgba(235,235,235,0.2)', textTransform: 'uppercase' }}>
          Powered by Hugging Face AI · Qwen 2.5
        </span>
      </div>

      <button onClick={onReset} style={{
        width: '100%', background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.1)',
        borderRadius: '12px', padding: '0.875rem 1rem', fontFamily: "'Space Grotesk',sans-serif",
        fontWeight: 600, fontSize: '0.9rem', color: '#EBEBEB', cursor: 'pointer',
        display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem',
        transition: 'border-color 0.2s, background 0.2s',
      }}
        onMouseEnter={e => { e.currentTarget.style.borderColor = '#10b981'; e.currentTarget.style.background = 'rgba(16,185,129,0.06)'; }}
        onMouseLeave={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'; e.currentTarget.style.background = 'rgba(255,255,255,0.04)'; }}
      >
        <RotateCcw size={15} /> New prescription
      </button>
    </div>
  );
};

export default PrescriptionResult;

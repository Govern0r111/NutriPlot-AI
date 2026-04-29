import { useState, useRef, useCallback } from 'react';
import Sidebar from '../components/layout/Sidebar';
import { diagnoseLeaf, calculatePrescription } from '../services/prescriptionService';
import {
  Upload, Leaf, FlaskConical, CheckCircle2, AlertTriangle,
  ChevronRight, RotateCcw, IndianRupee, Droplets, Clock,
} from 'lucide-react';

/* ── helpers ──────────────────────────────────────────── */
const CROPS = ['Soybean', 'Cotton', 'Potato', 'Tomato'];
const UNITS = ['acres', 'hectares', 'square_meters'];
const UNIT_LABELS = { acres: 'Acres', hectares: 'Hectares', square_meters: 'Sq Meters' };

const deficiencyColor = (d = '') => {
  const l = d.toLowerCase();
  if (l.includes('nitrogen'))   return { accent: '#f59e0b', bg: 'rgba(245,158,11,0.10)' };
  if (l.includes('potassium'))  return { accent: '#ef4444', bg: 'rgba(239,68,68,0.10)' };
  if (l.includes('phosphorus')) return { accent: '#f97316', bg: 'rgba(249,115,22,0.10)' };
  if (l.includes('magnesium'))  return { accent: '#8b5cf6', bg: 'rgba(139,92,246,0.10)' };
  if (l.includes('iron'))       return { accent: '#6366f1', bg: 'rgba(99,102,241,0.10)' };
  if (l.includes('calcium'))    return { accent: '#06b6d4', bg: 'rgba(6,182,212,0.10)' };
  if (l.includes('healthy'))    return { accent: '#10b981', bg: 'rgba(16,185,129,0.10)' };
  return { accent: 'rgba(235,235,235,0.6)', bg: 'rgba(255,255,255,0.06)' };
};

/* ── main component ────────────────────────────────────── */
const Prescriptions = () => {
  // Step: 1 = upload/diagnose  2 = form  3 = result
  const [step, setStep] = useState(1);
  const [dragOver, setDragOver] = useState(false);
  const [imagePreview, setImagePreview] = useState(null);
  const [imageFile, setImageFile] = useState(null);
  const [diagnosing, setDiagnosing] = useState(false);
  const [diagnosis, setDiagnosis] = useState(null);    // {deficiency, confidence, severity, is_healthy}
  const [diagError, setDiagError]   = useState('');

  const [cropType, setCropType]     = useState('Wheat');
  const [area, setArea]             = useState('');
  const [unit, setUnit]             = useState('acres');
  const [calculating, setCalculating] = useState(false);
  const [calcError, setCalcError]   = useState('');

  const [result, setResult]         = useState(null);  // CalculateResponse

  const fileInputRef = useRef(null);

  /* ── file handlers ── */
  const handleFile = useCallback((file) => {
    if (!file) return;

    // Strict frontend validation
    const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
    if (!validTypes.includes(file.type)) {
      setDiagError('Unrecognized file format. Please upload a JPEG, PNG, or WEBP image.');
      return;
    }
    
    // Size limit: 5MB
    const maxSize = 5 * 1024 * 1024;
    if (file.size > maxSize) {
      setDiagError('File is too large. Please upload an image under 5MB.');
      return;
    }

    setImageFile(file);
    setDiagnosis(null);
    setDiagError('');
    const reader = new FileReader();
    reader.onload = (e) => setImagePreview(e.target.result);
    reader.readAsDataURL(file);
  }, []);

  const onDrop = useCallback((e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files?.[0];
    handleFile(file);
  }, [handleFile]);

  const onFileChange = (e) => handleFile(e.target.files?.[0]);

  /* ── Step 1: diagnose ── */
  const handleDiagnose = async () => {
    if (!imageFile) return;
    setDiagnosing(true);
    setDiagError('');
    try {
      const data = await diagnoseLeaf(imageFile);
      setDiagnosis(data);
      if (!data.is_healthy) setStep(2);
    } catch (err) {
      const responseDetail = err?.response?.data?.detail;
      const responseStatus = err?.response?.status;
      const fallbackMessage = responseStatus
        ? `Diagnosis failed (HTTP ${responseStatus}). Please try again.`
        : (err?.message || 'Diagnosis failed. Please check your connection and try again.');
      setDiagError(responseDetail || fallbackMessage);
    } finally {
      setDiagnosing(false);
    }
  };

  /* ── Step 2: calculate ── */
  const handleCalculate = async () => {
    if (!area || isNaN(Number(area)) || Number(area) <= 0) {
      setCalcError('Please enter a valid field area.');
      return;
    }
    setCalculating(true);
    setCalcError('');
    try {
      const data = await calculatePrescription({
        deficiency: diagnosis.deficiency,
        severity:   diagnosis.severity || 'Moderate',
        crop_type:  cropType,
        area:       parseFloat(area),
        unit,
      });
      setResult(data);
      setStep(3);
    } catch (err) {
      setCalcError(err?.response?.data?.detail || 'Calculation failed. Please try again.');
    } finally {
      setCalculating(false);
    }
  };

  /* ── reset ── */
  const handleReset = () => {
    setStep(1);
    setImagePreview(null);
    setImageFile(null);
    setDiagnosis(null);
    setDiagError('');
    setArea('');
    setCalcError('');
    setResult(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  /* ── derived ── */
  const { accent, bg: accentBg } = diagnosis ? deficiencyColor(diagnosis.deficiency) : { accent: '#10b981', bg: 'rgba(16,185,129,0.10)' };

  /* ══ RENDER ═════════════════════════════════════════════ */
  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: '#050505', color: '#EBEBEB' }}>
      {/* Sidebar (desktop) */}
      <div style={{ display: 'none' }} className="lg-sidebar">
        <div style={{ display: 'none' }}>
          <Sidebar />
        </div>
      </div>
      <div className="hidden lg:block">
        <Sidebar />
      </div>

        {/* Main */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflowX: 'hidden' }}>

        {/* ── Page header ── */}
        <div style={{
          padding: '2rem 2rem 0',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        }}>
          <div>
            <p style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.65rem', letterSpacing: '0.12em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)', margin: 0 }}>
              NutriPlot AI
            </p>
            <h1 style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: 'clamp(1.7rem, 3vw, 2.4rem)', fontWeight: 400, color: '#EBEBEB', margin: '0.2rem 0 0' }}>
              Prescription Calculator
            </h1>
          </div>
          {step !== 1 && (
            <button onClick={handleReset} style={{
              display: 'flex', alignItems: 'center', gap: '0.4rem',
              fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.78rem',
              color: 'rgba(235,235,235,0.45)', background: 'none', border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '8px', padding: '0.45rem 0.9rem', cursor: 'pointer',
              transition: 'color 0.2s, border-color 0.2s',
            }}
              onMouseEnter={(e) => { e.currentTarget.style.color = '#EBEBEB'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.25)'; }}
              onMouseLeave={(e) => { e.currentTarget.style.color = 'rgba(235,235,235,0.45)'; e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'; }}
            >
              <RotateCcw size={13} /> New scan
            </button>
          )}
        </div>

        {/* ── Step indicator ── */}
        <div style={{ padding: '1.25rem 2rem 0', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          {[1, 2, 3].map((s) => (
            <div key={s} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <div style={{
                width: 28, height: 28, borderRadius: '50%',
                background: step >= s ? '#10b981' : 'rgba(255,255,255,0.06)',
                border: `1px solid ${step >= s ? '#10b981' : 'rgba(255,255,255,0.1)'}`,
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.72rem', fontWeight: 600,
                color: step >= s ? '#050505' : 'rgba(235,235,235,0.3)',
                transition: 'all 0.3s',
              }}>
                {s}
              </div>
              <span style={{
                fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.68rem',
                letterSpacing: '0.06em', textTransform: 'uppercase',
                color: step >= s ? 'rgba(235,235,235,0.7)' : 'rgba(235,235,235,0.25)',
                transition: 'color 0.3s',
              }}>
                {s === 1 ? 'Diagnose' : s === 2 ? 'Field Info' : 'Prescription'}
              </span>
              {s < 3 && <div style={{ width: 32, height: 1, background: step > s ? '#10b981' : 'rgba(255,255,255,0.07)', transition: 'background 0.3s' }} />}
            </div>
          ))}
        </div>

        {/* ── Content area ── */}
        <div style={{ padding: '1.5rem 2rem', flex: 1 }}>

          {/* ════ STEP 1: Upload & Diagnose ════ */}
          {step === 1 && (
            <div style={{ maxWidth: 680, margin: '0 auto' }}>
              {/* Drop zone */}
              <div
                onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                onDragLeave={() => setDragOver(false)}
                onDrop={onDrop}
                onClick={() => !imagePreview && fileInputRef.current?.click()}
                style={{
                  background: dragOver ? 'rgba(16,185,129,0.06)' : imagePreview ? 'rgba(255,255,255,0.02)' : 'rgba(255,255,255,0.02)',
                  border: `2px dashed ${dragOver ? '#10b981' : imagePreview ? 'rgba(255,255,255,0.12)' : 'rgba(255,255,255,0.10)'}`,
                  borderRadius: '20px',
                  padding: imagePreview ? '1rem' : '3.5rem 2rem',
                  cursor: imagePreview ? 'default' : 'pointer',
                  textAlign: 'center', transition: 'all 0.2s',
                  position: 'relative', overflow: 'hidden',
                  minHeight: imagePreview ? 0 : 220,
                  display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
                }}
              >
                {imagePreview ? (
                  <div style={{ width: '100%', position: 'relative' }}>
                    <img
                      src={imagePreview}
                      alt="Leaf preview"
                      style={{ width: '100%', maxHeight: 300, objectFit: 'contain', borderRadius: '12px' }}
                    />
                    <button
                      onClick={(e) => { e.stopPropagation(); handleReset(); }}
                      style={{
                        position: 'absolute', top: 10, right: 10,
                        background: 'rgba(0,0,0,0.6)', border: 'none', borderRadius: '50%',
                        width: 28, height: 28, display: 'flex', alignItems: 'center', justifyContent: 'center',
                        cursor: 'pointer', color: '#EBEBEB',
                      }}
                    >
                      <RotateCcw size={13} />
                    </button>
                  </div>
                ) : (
                  <>
                    <div style={{
                      width: 64, height: 64, borderRadius: '50%',
                      background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.18)',
                      display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '1.25rem',
                    }}>
                      <Upload size={26} color="#10b981" />
                    </div>
                    <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.3rem', color: '#EBEBEB', margin: '0 0 0.4rem' }}>
                      Drop a leaf image here
                    </p>
                    <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.35)', margin: 0 }}>
                      or click to browse — JPEG, PNG supported
                    </p>
                  </>
                )}
              </div>
              <input ref={fileInputRef} type="file" accept="image/*" style={{ display: 'none' }} onChange={onFileChange} />

              {/* Change image link */}
              {imagePreview && (
                <button
                  onClick={() => fileInputRef.current?.click()}
                  style={{
                    fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.75rem',
                    color: 'rgba(235,235,235,0.35)', background: 'none', border: 'none',
                    cursor: 'pointer', padding: '0.5rem 0', display: 'block', marginTop: '0.5rem',
                  }}
                >
                  Change image
                </button>
              )}

              {/* Diagnosis result badge */}
              {diagnosis && (
                <div style={{
                  marginTop: '1.25rem',
                  background: accentBg,
                  border: `1px solid ${accent}33`,
                  borderRadius: '14px',
                  padding: '1rem 1.25rem',
                  display: 'flex', alignItems: 'center', gap: '0.75rem',
                }}>
                  {diagnosis.is_healthy
                    ? <CheckCircle2 size={22} color="#10b981" />
                    : <AlertTriangle size={22} color={accent} />}
                  <div style={{ flex: 1 }}>
                    <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.2rem', color: accent, margin: 0 }}>
                      {diagnosis.deficiency}
                    </p>
                    <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.45)', margin: '0.1rem 0 0' }}>
                      {diagnosis.confidence}% confidence · {diagnosis.severity} severity
                    </p>
                  </div>
                </div>
              )}

              {/* Healthy branch */}
              {diagnosis?.is_healthy && (
                <div style={{
                  marginTop: '0.75rem',
                  background: 'rgba(16,185,129,0.05)', border: '1px solid rgba(16,185,129,0.15)',
                  borderRadius: '12px', padding: '0.8rem 1rem',
                  fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.5)',
                }}>
                  Your plant appears healthy. No fertilizer prescription is needed at this time.
                </div>
              )}

              {diagError && (
                <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: '#ef4444', marginTop: '0.75rem' }}>
                  {diagError}
                </p>
              )}

              {/* Analyse button */}
              {imageFile && !diagnosis && (
                <button
                  onClick={handleDiagnose}
                  disabled={diagnosing}
                  style={{
                    marginTop: '1.25rem', width: '100%',
                    background: diagnosing ? 'rgba(16,185,129,0.3)' : '#10b981',
                    border: 'none', borderRadius: '12px',
                    padding: '0.875rem 1rem',
                    fontFamily: "'Space Grotesk', sans-serif", fontWeight: 600, fontSize: '0.9rem',
                    color: diagnosing ? 'rgba(5,5,5,0.6)' : '#050505',
                    cursor: diagnosing ? 'not-allowed' : 'pointer',
                    display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem',
                    transition: 'background 0.2s',
                  }}
                >
                  {diagnosing ? (
                    <>
                      <span style={{ width: 16, height: 16, border: '2px solid rgba(5,5,5,0.4)', borderTopColor: '#050505', borderRadius: '50%', animation: 'spin 0.8s linear infinite', display: 'inline-block' }} />
                      Analysing…
                    </>
                  ) : (
                    <><Leaf size={16} /> Analyse Leaf</>
                  )}
                </button>
              )}

              {/* Continue to step 2 (after diagnosis of deficiency) */}
              {diagnosis && !diagnosis.is_healthy && (
                <button
                  onClick={() => setStep(2)}
                  style={{
                    marginTop: '1rem', width: '100%',
                    background: 'rgba(255,255,255,0.04)',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '12px', padding: '0.875rem 1rem',
                    fontFamily: "'Space Grotesk', sans-serif", fontWeight: 600, fontSize: '0.9rem',
                    color: '#EBEBEB',
                    cursor: 'pointer',
                    display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem',
                    transition: 'border-color 0.2s, background 0.2s',
                  }}
                  onMouseEnter={(e) => { e.currentTarget.style.borderColor = '#10b981'; e.currentTarget.style.background = 'rgba(16,185,129,0.06)'; }}
                  onMouseLeave={(e) => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'; e.currentTarget.style.background = 'rgba(255,255,255,0.04)'; }}
                >
                  Enter field details <ChevronRight size={16} />
                </button>
              )}
            </div>
          )}

          {/* ════ STEP 2: Field Info Form ════ */}
          {step === 2 && diagnosis && (
            <div style={{ maxWidth: 560, margin: '0 auto' }}>

              {/* Diagnosis summary pill */}
              <div style={{
                background: accentBg, border: `1px solid ${accent}33`,
                borderRadius: '12px', padding: '0.7rem 1rem',
                display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1.75rem',
              }}>
                <AlertTriangle size={16} color={accent} />
                <span style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.82rem', color: accent }}>
                  {diagnosis.deficiency} · {diagnosis.confidence}% confidence · {diagnosis.severity}
                </span>
              </div>

              {/* Crop type */}
              <div style={{ marginBottom: '1.25rem' }}>
                <label style={{ display: 'block', fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.7rem', letterSpacing: '0.08em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.4)', marginBottom: '0.5rem' }}>
                  Crop type
                </label>
                <select
                  value={cropType}
                  onChange={(e) => setCropType(e.target.value)}
                  style={{
                    width: '100%', background: 'rgba(255,255,255,0.04)',
                    border: '1px solid rgba(255,255,255,0.1)', borderRadius: '10px',
                    padding: '0.75rem 0.9rem', color: '#EBEBEB',
                    fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.9rem',
                    cursor: 'pointer', outline: 'none',
                  }}
                  onFocus={(e) => { e.target.style.borderColor = '#10b981'; }}
                  onBlur={(e) => { e.target.style.borderColor = 'rgba(255,255,255,0.1)'; }}
                >
                  {CROPS.map((c) => <option key={c} value={c} style={{ background: '#111' }}>{c}</option>)}
                </select>
              </div>

              {/* Area input */}
              <div style={{ marginBottom: '1.25rem' }}>
                <label style={{ display: 'block', fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.7rem', letterSpacing: '0.08em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.4)', marginBottom: '0.5rem' }}>
                  Affected area
                </label>
                <input
                  type="number"
                  min="0.01"
                  step="0.01"
                  placeholder="e.g. 2.5"
                  value={area}
                  onChange={(e) => { setArea(e.target.value); setCalcError(''); }}
                  style={{
                    width: '100%', boxSizing: 'border-box',
                    background: 'rgba(255,255,255,0.04)',
                    border: '1px solid rgba(255,255,255,0.1)', borderRadius: '10px',
                    padding: '0.75rem 0.9rem', color: '#EBEBEB',
                    fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.9rem',
                    outline: 'none',
                  }}
                  onFocus={(e) => { e.target.style.borderColor = '#10b981'; }}
                  onBlur={(e) => { e.target.style.borderColor = 'rgba(255,255,255,0.1)'; }}
                />
              </div>

              {/* Unit selector */}
              <div style={{ marginBottom: '1.75rem' }}>
                <label style={{ display: 'block', fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.7rem', letterSpacing: '0.08em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.4)', marginBottom: '0.5rem' }}>
                  Unit
                </label>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  {UNITS.map((u) => (
                    <button
                      key={u}
                      onClick={() => setUnit(u)}
                      style={{
                        flex: 1, padding: '0.6rem 0.4rem',
                        background: unit === u ? '#10b981' : 'rgba(255,255,255,0.03)',
                        border: `1px solid ${unit === u ? '#10b981' : 'rgba(255,255,255,0.1)'}`,
                        borderRadius: '9px',
                        fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.78rem', fontWeight: unit === u ? 600 : 400,
                        color: unit === u ? '#050505' : 'rgba(235,235,235,0.55)',
                        cursor: 'pointer', transition: 'all 0.2s',
                      }}
                    >
                      {UNIT_LABELS[u]}
                    </button>
                  ))}
                </div>
              </div>

              {calcError && (
                <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: '#ef4444', marginBottom: '0.75rem' }}>
                  {calcError}
                </p>
              )}

              <button
                onClick={handleCalculate}
                disabled={calculating}
                style={{
                  width: '100%',
                  background: calculating ? 'rgba(16,185,129,0.3)' : '#10b981',
                  border: 'none', borderRadius: '12px',
                  padding: '0.9rem 1rem',
                  fontFamily: "'Space Grotesk', sans-serif", fontWeight: 600, fontSize: '0.95rem',
                  color: calculating ? 'rgba(5,5,5,0.6)' : '#050505',
                  cursor: calculating ? 'not-allowed' : 'pointer',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem',
                  transition: 'background 0.2s',
                }}
              >
                {calculating ? (
                  <>
                    <span style={{ width: 16, height: 16, border: '2px solid rgba(5,5,5,0.4)', borderTopColor: '#050505', borderRadius: '50%', animation: 'spin 0.8s linear infinite', display: 'inline-block' }} />
                    Calculating…
                  </>
                ) : (
                  <><FlaskConical size={16} /> Calculate Prescription</>
                )}
              </button>

              <button
                onClick={() => setStep(1)}
                style={{
                  marginTop: '0.6rem', width: '100%',
                  background: 'none', border: 'none',
                  fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.78rem',
                  color: 'rgba(235,235,235,0.3)', cursor: 'pointer', padding: '0.4rem',
                }}
              >
                ← Back
              </button>
            </div>
          )}

          {/* ════ STEP 3: Prescription Result ════ */}
          {step === 3 && result && (
            <div style={{ maxWidth: 640, margin: '0 auto' }}>

              {/* Hero result card */}
              <div style={{
                background: `linear-gradient(135deg, ${accentBg} 0%, rgba(255,255,255,0.02) 100%)`,
                border: `1px solid ${accent}33`,
                borderRadius: '20px', padding: '2rem',
                marginBottom: '1rem',
              }}>
                <p style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.66rem', letterSpacing: '0.12em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)', margin: '0 0 0.5rem' }}>
                  Fertilizer prescription
                </p>
                <h2 style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: 'clamp(2.2rem, 5vw, 3.5rem)', fontWeight: 400, color: accent, margin: '0 0 0.25rem', lineHeight: 1.1 }}>
                  {result.total_quantity_kg} kg
                </h2>
                <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.15rem', color: '#EBEBEB', margin: '0 0 0.2rem' }}>
                  of {result.fertilizer_type}
                </p>
                <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.4)', margin: 0 }}>
                  for {result.area_acres} acres of {result.crop_type} ({result.deficiency} · {result.severity})
                </p>
              </div>

              {/* Summary sentence */}
              <div style={{
                background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.06)',
                borderRadius: '14px', padding: '1rem 1.25rem', marginBottom: '1rem',
              }}>
                <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.05rem', color: 'rgba(235,235,235,0.75)', margin: 0, lineHeight: 1.6 }}>
                  "{result.summary}"
                </p>
              </div>

              {/* Stats grid */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.75rem', marginBottom: '1rem' }}>
                {/* Cost */}
                <div style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '14px', padding: '1rem 1.1rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.5rem' }}>
                    <IndianRupee size={14} color="rgba(235,235,235,0.35)" />
                    <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)' }}>Est. cost</span>
                  </div>
                  <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.6rem', color: '#EBEBEB', margin: 0 }}>₹{result.estimated_cost_inr}</p>
                </div>
                {/* Rate */}
                <div style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '14px', padding: '1rem 1.1rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.5rem' }}>
                    <Droplets size={14} color="rgba(235,235,235,0.35)" />
                    <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.62rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.3)' }}>Rate / acre</span>
                  </div>
                  <p style={{ fontFamily: "'Newsreader', Georgia, serif", fontSize: '1.6rem', color: '#EBEBEB', margin: 0 }}>{result.rate_per_acre} kg</p>
                </div>
              </div>

              {/* Application timing */}
              {result.application_timing && (
                <div style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '14px', padding: '1rem 1.25rem', marginBottom: '1rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
                    <Clock size={14} color="rgba(235,235,235,0.35)" />
                    <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.65rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(235,235,235,0.35)' }}>Application timing</span>
                  </div>
                  <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.85rem', color: 'rgba(235,235,235,0.7)', margin: '0 0 0.3rem', fontWeight: 500 }}>
                    {result.application_timing.stage}
                  </p>
                  <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.45)', margin: '0 0 0.3rem' }}>
                    {result.application_timing.timing}
                  </p>
                  {result.application_timing.notes && (
                    <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.35)', margin: 0, fontStyle: 'italic' }}>
                      {result.application_timing.notes}
                    </p>
                  )}
                </div>
              )}

              {/* Alternative Options */}
              {result.alternative_options && result.alternative_options.length > 0 && (
                <div style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '14px', padding: '1rem 1.25rem', marginBottom: '1rem' }}>
                  <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.65rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(16,185,129,0.7)', display: 'block', marginBottom: '0.75rem' }}>
                    Alternative Options
                  </span>
                  {result.alternative_options.map((opt, i) => (
                    <div key={i} style={{ marginBottom: i === result.alternative_options.length - 1 ? 0 : '1rem', paddingBottom: i === result.alternative_options.length - 1 ? 0 : '1rem', borderBottom: i === result.alternative_options.length - 1 ? 'none' : '1px solid rgba(255,255,255,0.05)' }}>
                      <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.85rem', color: 'rgba(235,235,235,0.85)', margin: '0 0 0.3rem', fontWeight: 500 }}>
                        {opt.name}
                      </p>
                      <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.5)', margin: 0 }}>
                        <strong style={{ color: 'rgba(235,235,235,0.7)' }}>Dose:</strong> {opt.dose_per_hectare || opt.rate || opt.dose}
                      </p>
                      {opt.application_method && (
                        <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.5)', margin: '0.2rem 0 0 0' }}>
                          <strong style={{ color: 'rgba(235,235,235,0.7)' }}>Method:</strong> {opt.application_method}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {/* Safety notes */}
              {result.safety_notes?.length > 0 && (
                <div style={{ background: 'rgba(245,158,11,0.04)', border: '1px solid rgba(245,158,11,0.12)', borderRadius: '14px', padding: '1rem 1.25rem', marginBottom: '1.5rem' }}>
                  <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.65rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(245,158,11,0.55)', display: 'block', marginBottom: '0.6rem' }}>
                    Safety reminders
                  </span>
                  <ul style={{ margin: 0, paddingLeft: '1.2rem' }}>
                    {result.safety_notes.map((note, i) => (
                      <li key={i} style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.78rem', color: 'rgba(235,235,235,0.4)', marginBottom: '0.3rem' }}>
                        {note}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* New scan button */}
              <button
                onClick={handleReset}
                style={{
                  width: '100%',
                  background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.1)',
                  borderRadius: '12px', padding: '0.875rem 1rem',
                  fontFamily: "'Space Grotesk', sans-serif", fontWeight: 600, fontSize: '0.9rem',
                  color: '#EBEBEB', cursor: 'pointer',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem',
                  transition: 'border-color 0.2s, background 0.2s',
                }}
                onMouseEnter={(e) => { e.currentTarget.style.borderColor = '#10b981'; e.currentTarget.style.background = 'rgba(16,185,129,0.06)'; }}
                onMouseLeave={(e) => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'; e.currentTarget.style.background = 'rgba(255,255,255,0.04)'; }}
              >
                <RotateCcw size={15} /> New prescription
              </button>
            </div>
          )}

        </div>
      </div>

      {/* Mobile bottom nav */}
      <div className="lg:hidden">

      </div>

      <style>{`
        @keyframes spin { to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
};

export default Prescriptions;


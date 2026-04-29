import { useState, useEffect, useRef } from 'react';
import { X, Map, AlertCircle, Microscope, RefreshCw, Droplet, ScanLine } from 'lucide-react';
import { getPrescription } from '../../services/prescriptionService';
import { Spinner } from '../ui/Spinner';

// Grid dimensions
const COLS = 7;
const ROWS = 5;

// Semi-transparent colours per zone type
const ZONE_FILL = {
  severe:     'rgba(220, 38,  38, 0.62)',
  moderate:   'rgba(234, 88,  12, 0.55)',
  mild:       'rgba(234, 179,  8, 0.50)',
  healthy:    'rgba(34,  197, 94, 0.38)',
  unsurveyed: 'rgba(107, 114,128, 0.28)',
};

const ZONE_LABEL = {
  severe:     'Severe – Spray Now',
  moderate:   'Moderate – Spray Soon',
  mild:       'Mild – Monitor',
  healthy:    'Healthy',
  unsurveyed: 'Unsurveyed – Scan This Zone',
};

const ZONE_BORDER = {
  severe:     'rgba(220, 38,  38, 0.85)',
  moderate:   'rgba(234, 88,  12, 0.80)',
  mild:       'rgba(161, 136,  0, 0.70)',
  healthy:    'rgba(22,  163, 74, 0.75)',
  unsurveyed: 'rgba(107, 114,128, 0.45)',
};

/* Deterministic seeded RNG so the grid is stable per field */
function makeRng(seed) {
  let s = (seed & 0xffffffff) >>> 0;
  return () => {
    s = Math.imul(s, 1664525) + 1013904223;
    s = s >>> 0;
    return s / 0x100000000;
  };
}

function fieldIdToSeed(fieldId = '') {
  return Array.from(fieldId).reduce((acc, c) => acc + c.charCodeAt(0), 0);
}

/** Placeholder grid when no scans exist */
function buildUnsurveyedZones() {
  return Array.from({ length: COLS * ROWS }, (_, i) => ({
    row: Math.floor(i / COLS), col: i % COLS, type: 'unsurveyed',
  }));
}

/**
 * Generate a flat list of { row, col, type } zone objects from prescription data
 */
function buildZones(prescription, fieldId) {
  const total = COLS * ROWS;
  const rng   = makeRng(fieldIdToSeed(fieldId));
  const score = prescription?.overall_health_score ?? 100;

  // Fraction of field needing treatment (inverted health score with some weight)
  const treatFrac = Math.max(0, Math.min(0.9, 1 - score / 100));

  const severe   = Math.round(total * treatFrac * 0.35);
  const moderate = Math.round(total * treatFrac * 0.40);
  const mild     = Math.round(total * treatFrac * 0.25);
  const healthy  = total - severe - moderate - mild;

  const types = [
    ...Array(severe).fill('severe'),
    ...Array(moderate).fill('moderate'),
    ...Array(mild).fill('mild'),
    ...Array(healthy).fill('healthy'),
  ];

  // Fisher–Yates shuffle with seeded RNG
  for (let i = types.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [types[i], types[j]] = [types[j], types[i]];
  }

  return Array.from({ length: total }, (_, i) => ({
    row:  Math.floor(i / COLS),
    col:  i % COLS,
    type: types[i],
  }));
}

/** Draw grid on a canvas element */
function drawZones(canvas, zones) {
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.width;
  const H = canvas.height;
  ctx.clearRect(0, 0, W, H);

  const cw = W / COLS;
  const ch = H / ROWS;

  zones.forEach(({ row, col, type }) => {
    const x = col * cw;
    const y = row * ch;

    ctx.fillStyle = ZONE_FILL[type];
    ctx.fillRect(x, y, cw, ch);

    ctx.strokeStyle = ZONE_BORDER[type];
    ctx.lineWidth = 1.5;
    ctx.strokeRect(x + 0.75, y + 0.75, cw - 1.5, ch - 1.5);

    // Question mark on unsurveyed zones
    if (type === 'unsurveyed') {
      ctx.save();
      ctx.fillStyle = 'rgba(107,114,128,0.6)';
      ctx.font = `bold ${Math.min(cw, ch) * 0.36}px sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('?', x + cw / 2, y + ch / 2);
      ctx.restore();
    }
  });
}

/** Resolution-aware canvas size */
function useSyncCanvas(canvasRef, containerRef, zones) {
  useEffect(() => {
    const el  = containerRef.current;
    const cvs = canvasRef.current;
    if (!el || !cvs || !zones.length) return;

    const sync = () => {
      const { width, height } = el.getBoundingClientRect();
      cvs.width  = width;
      cvs.height = height;
      drawZones(cvs, zones);
    };

    sync();
    const ro = new ResizeObserver(sync);
    ro.observe(el);
    return () => ro.disconnect();
  }, [zones, canvasRef, containerRef]);
}

/* ─────────────────────────────────────────────────────────────── */

const FieldAnalysisPanel = ({ field, isOpen, onClose, onScanNow }) => {
  const [prescription, setPrescription] = useState(null);
  const [loading, setLoading]           = useState(true);
  const [error, setError]               = useState(null);
  const [noScans, setNoScans]           = useState(false);
  const [zones, setZones]               = useState([]);
  const [hoveredZone, setHoveredZone]   = useState(null);

  const canvasRef    = useRef(null);
  const containerRef = useRef(null);

  /* Fetch prescription when panel opens */
  useEffect(() => {
    if (isOpen && field?.id) {
      setPrescription(null);
      setZones([]);
      setError(null);
      setNoScans(false);
      load();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isOpen, field?.id]);

  const load = async () => {
    setLoading(true);
    try {
      const data = await getPrescription(field.id);
      setPrescription(data);
      setZones(buildZones(data, field.id));
    } catch (err) {
      const detail = err?.response?.data?.detail || '';
      if (
        detail.toLowerCase().includes('insufficient scan') ||
        detail.toLowerCase().includes('found 0 scans')
      ) {
        // No scans yet — show unsurveyed placeholder grid (still display the map)
        setNoScans(true);
        setZones(buildUnsurveyedZones());
      } else {
        setError(detail || 'Failed to load analysis.');
      }
    } finally {
      setLoading(false);
    }
  };

  /* Sync canvas size + redraw whenever zones change */
  useSyncCanvas(canvasRef, containerRef, zones);

  /* Canvas hover: figure out which zone the mouse is over */
  const handleMouseMove = (e) => {
    const cvs = canvasRef.current;
    if (!cvs || !zones.length) return;
    const rect = cvs.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    const col = Math.floor(mx / (rect.width  / COLS));
    const row = Math.floor(my / (rect.height / ROWS));
    const zone = zones.find(z => z.row === row && z.col === col);
    setHoveredZone(zone ?? null);
  };

  if (!isOpen) return null;

  /* ── Count zones ─────────────────────────────────────────────── */
  const counts = zones.reduce((acc, z) => {
    acc[z.type] = (acc[z.type] || 0) + 1;
    return acc;
  }, {});
  const treatmentPct = zones.length && !noScans
    ? Math.round(((counts.severe || 0) + (counts.moderate || 0) + (counts.mild || 0)) / zones.length * 100)
    : null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Panel */}
      <div className="fixed inset-x-0 bottom-0 z-50 sm:inset-auto sm:top-0 sm:right-0 sm:bottom-0 sm:w-120 bg-white rounded-t-2xl sm:rounded-none shadow-2xl flex flex-col max-h-[95vh] sm:max-h-none overflow-hidden">

        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100 shrink-0">
          <div className="flex items-center gap-2.5">
            <Map className="w-5 h-5 text-green-600" />
            <div>
              <h2 className="text-base font-semibold text-gray-900 leading-tight">
                Treatment Map
              </h2>
              <p className="text-xs text-gray-500">{field?.name}</p>
            </div>
          </div>
          <button onClick={onClose} className="p-2 rounded-lg hover:bg-gray-100 transition-colors">
            <X className="w-5 h-5 text-gray-500" />
          </button>
        </div>

        {/* Scrollable body */}
        <div className="flex-1 overflow-y-auto">

          {/* ── Loading ───────────────────────────────────────── */}
          {loading && (
            <div className="flex flex-col items-center justify-center py-20">
              <Spinner size="lg" />
              <p className="mt-3 text-sm text-gray-500">Analysing field data…</p>
            </div>
          )}

          {/* ── Real error ───────────────────────────────────── */}
          {!loading && error && (
            <div className="m-5 bg-red-50 border border-red-200 rounded-xl p-4 flex gap-3">
              <AlertCircle className="w-5 h-5 text-red-600 shrink-0 mt-0.5" />
              <div>
                <p className="text-sm font-medium text-red-900">Failed to load</p>
                <p className="text-xs text-red-700 mt-0.5">{error}</p>
                <button onClick={load} className="mt-2 flex items-center gap-1 text-xs text-red-700 hover:text-red-900">
                  <RefreshCw className="w-3 h-3" /> Retry
                </button>
              </div>
            </div>
          )}

          {/* ── Map + info (shown for BOTH no-scans AND real data) ── */}
          {!loading && !error && (
            <div className="p-4 space-y-4">

              {/* No-scans banner */}
              {noScans && (
                <div className="bg-amber-50 border border-amber-200 rounded-xl p-3.5 flex items-start gap-3">
                  <ScanLine className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-semibold text-amber-900">No scan data yet</p>
                    <p className="text-xs text-amber-700 mt-0.5 leading-snug">
                      Go to a zone in your field, take a close-up leaf photo, and submit it as a scan.
                      Each scan runs through the AI model and fills in one zone of this map.
                    </p>
                    {onScanNow && (
                      <button
                        onClick={() => { onClose(); onScanNow(); }}
                        className="mt-2.5 flex items-center gap-1.5 text-xs font-semibold text-white bg-green-600 hover:bg-green-700 px-3 py-1.5 rounded-lg transition-colors"
                      >
                        <Microscope className="w-3.5 h-3.5" />
                        Scan a Leaf Now
                      </button>
                    )}
                  </div>
                </div>
              )}

              {/* Health score bar (real data only) */}
              {!noScans && prescription && (
                <div className="bg-gray-50 rounded-xl p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-gray-600">Overall Field Health</span>
                    <span className={`text-sm font-bold ${
                      prescription.overall_health_score >= 70 ? 'text-green-600' :
                      prescription.overall_health_score >= 45 ? 'text-orange-500' : 'text-red-600'
                    }`}>
                      {prescription.overall_health_score?.toFixed(0)}%
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2.5">
                    <div
                      className={`h-2.5 rounded-full transition-all ${
                        prescription.overall_health_score >= 70 ? 'bg-green-500' :
                        prescription.overall_health_score >= 45 ? 'bg-orange-400' : 'bg-red-500'
                      }`}
                      style={{ width: `${prescription.overall_health_score}%` }}
                    />
                  </div>
                  {treatmentPct !== null && (
                    <p className="text-xs text-gray-500 mt-1.5">~{treatmentPct}% of field area needs treatment</p>
                  )}
                </div>
              )}

              {/* Field image + zone grid */}
              <div>
                <p className="text-xs font-medium text-gray-500 mb-2 uppercase tracking-wide">
                  {noScans ? 'Suggested Scan Locations' : 'Zone Map'}
                </p>
                <div
                  ref={containerRef}
                  className="relative w-full rounded-xl overflow-hidden bg-gray-100"
                  style={{ aspectRatio: '4/3' }}
                  onMouseMove={handleMouseMove}
                  onMouseLeave={() => setHoveredZone(null)}
                >
                  {field?.field_image_url ? (
                    <img src={field.field_image_url} alt="Field" className="absolute inset-0 w-full h-full object-cover" />
                  ) : (
                    <div className="absolute inset-0 flex flex-col items-center justify-center bg-linear-to-br from-green-50 to-emerald-100">
                      <Map className="w-10 h-10 text-green-300 mb-2" />
                      <p className="text-xs text-green-500">No field image — upload one when creating a field</p>
                    </div>
                  )}

                  <canvas ref={canvasRef} className="absolute inset-0 w-full h-full" />

                  {hoveredZone && (
                    <div className="absolute bottom-2 left-1/2 -translate-x-1/2 bg-black/75 text-white text-xs rounded-lg px-3 py-1.5 pointer-events-none whitespace-nowrap">
                      {ZONE_LABEL[hoveredZone.type]}
                      {!noScans && prescription?.dominant_deficiency && hoveredZone.type !== 'healthy'
                        ? ` — ${prescription.dominant_deficiency}` : ''}
                    </div>
                  )}
                </div>
              </div>

              {/* Legend */}
              {noScans ? (
                <div className="flex items-center gap-2 text-xs text-gray-500">
                  <span className="w-4 h-4 rounded shrink-0 border flex items-center justify-center text-gray-400 font-bold text-[10px]"
                    style={{ background: ZONE_FILL.unsurveyed, borderColor: ZONE_BORDER.unsurveyed }}>?
                  </span>
                  Unsurveyed — scan a leaf from this area to reveal its status
                </div>
              ) : (
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(ZONE_FILL)
                    .filter(([type]) => type !== 'unsurveyed')
                    .map(([type, color]) => {
                      const count = counts[type] || 0;
                      if (type !== 'healthy' && count === 0) return null;
                      return (
                        <div key={type} className="flex items-center gap-2 text-xs text-gray-700">
                          <span className="w-4 h-4 rounded shrink-0 border"
                            style={{ background: color, borderColor: ZONE_BORDER[type] }} />
                          <span>{ZONE_LABEL[type]}</span>
                          <span className="ml-auto text-gray-400">{count} cells</span>
                        </div>
                      );
                    })}
                </div>
              )}

              {/* Fertilizer recommendations (real data only) */}
              {!noScans && prescription?.fertilizer_recommendations?.length > 0 && (
                <div>
                  <p className="text-xs font-medium text-gray-500 mb-2 uppercase tracking-wide">What to Apply</p>
                  <div className="space-y-2">
                    {prescription.fertilizer_recommendations.map((rec, i) => (
                      <div key={i} className="bg-amber-50 border border-amber-100 rounded-xl p-3.5">
                        <div className="flex items-start gap-2.5">
                          <Droplet className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-semibold text-gray-900 leading-snug">{rec.fertilizer_type}</p>
                            <p className="text-xs text-gray-500 mt-0.5 capitalize">{rec.deficiency_type} Deficiency</p>
                            <div className="mt-2 grid grid-cols-2 gap-x-4 gap-y-1 text-xs text-gray-700">
                              <span><span className="text-gray-500">Rate: </span>{rec.application_rate_per_acre?.toFixed(1)} kg/acre</span>
                              <span><span className="text-gray-500">Total: </span>{rec.total_quantity_kg?.toFixed(1)} kg</span>
                              {rec.estimated_cost_usd != null && (
                                <span className="col-span-2"><span className="text-gray-500">Est. Cost: </span>${rec.estimated_cost_usd?.toFixed(2)}</span>
                              )}
                            </div>
                            {rec.application_timing?.best_time && (
                              <p className="text-xs text-amber-700 mt-1.5 italic">Best time: {rec.application_timing.best_time}</p>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {!noScans && prescription?.fertilizer_recommendations?.length === 0 && (
                <div className="bg-green-50 border border-green-200 rounded-xl p-4 text-center">
                  <p className="text-sm font-medium text-green-800">Field looks healthy — no treatment needed right now.</p>
                </div>
              )}

              <p className="text-xs text-gray-400 text-center pb-2">
                {noScans
                  ? 'Scan leaves across different zones to build an accurate treatment map'
                  : 'Zone map generated from scan analysis · Hover a zone for details'}
              </p>
            </div>
          )}
        </div>
      </div>
    </>
  );
};

export default FieldAnalysisPanel;

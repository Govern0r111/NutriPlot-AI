import { useState, useEffect } from 'react';
import axios from 'axios';
import { supabase } from '../lib/supabaseClient';

// ─────────────────────────────────────────────
// Helpers
// ─────────────────────────────────────────────
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

async function runCheck(fn) {
  const start = Date.now();
  try {
    const result = await fn();
    return { status: 'ok', ms: Date.now() - start, data: result };
  } catch (err) {
    return {
      status: 'error',
      ms: Date.now() - start,
      error: err.message,
      httpStatus: err.response?.status,
      responseData: err.response?.data,
      requestUrl: err.config?.url,
      requestHeaders: err.config?.headers,
    };
  }
}

// ─────────────────────────────────────────────
// Sub-components
// ─────────────────────────────────────────────
function Badge({ ok, expected = false }) {
  if (expected) {
    return (
      <span className="inline-block bg-blue-100 text-blue-800 text-xs font-bold px-2 py-0.5 rounded">
        EXPECTED
      </span>
    );
  }
  return ok ? (
    <span className="inline-block bg-green-100 text-green-800 text-xs font-bold px-2 py-0.5 rounded">
      PASS
    </span>
  ) : (
    <span className="inline-block bg-red-100 text-red-800 text-xs font-bold px-2 py-0.5 rounded">
      FAIL
    </span>
  );
}

function Section({ title, children }) {
  return (
    <div className="bg-white border border-gray-200 rounded-lg shadow-sm mb-6">
      <div className="bg-gray-50 border-b border-gray-200 px-4 py-2 rounded-t-lg">
        <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">{title}</h2>
      </div>
      <div className="p-4">{children}</div>
    </div>
  );
}

function Row({ label, value, mono = true, redact = false }) {
  const display = redact && value
    ? String(value).slice(0, 8) + '••••••••' + String(value).slice(-4)
    : value ?? <span className="text-red-500 italic">not set</span>;
  return (
    <div className="flex items-start gap-3 py-1 border-b last:border-0 border-gray-100 text-sm">
      <span className="w-52 shrink-0 text-gray-500 font-medium">{label}</span>
      <span className={mono ? 'font-mono text-gray-800 break-all' : 'text-gray-800 break-all'}>
        {display}
      </span>
    </div>
  );
}

function JsonBlock({ data }) {
  return (
    <pre className="bg-gray-900 text-green-300 rounded p-3 text-xs overflow-auto max-h-64 whitespace-pre-wrap">
      {JSON.stringify(data, null, 2)}
    </pre>
  );
}

function ResultCard({ label, result, expectedStatus = null }) {
  if (!result) return null;
  const ok = result.status === 'ok';
  // Treat a specific HTTP status as "expected" (e.g. 401 on a no-auth probe)
  const isExpected = !ok && expectedStatus !== null && result.httpStatus === expectedStatus;
  const borderCls = isExpected
    ? 'border-blue-200 bg-blue-50'
    : ok
    ? 'border-green-300 bg-green-50'
    : 'border-red-300 bg-red-50';
  return (
    <div className={`rounded border p-3 mb-3 ${borderCls}`}>
      <div className="flex items-center gap-2 mb-2">
        <Badge ok={ok} expected={isExpected} />
        <span className="text-sm font-medium">{label}</span>
        <span className="ml-auto text-xs text-gray-500">{result.ms}ms</span>
      </div>

      {isExpected && (
        <p className="text-xs text-blue-700">
          Received <strong>{result.httpStatus}</strong> — this is correct. The endpoint is properly
          protected and rejects requests that carry no authentication token.
        </p>
      )}

      {!ok && !isExpected && (
        <div className="space-y-2 text-xs">
          <div>
            <span className="font-semibold text-red-700">Error: </span>
            <span className="font-mono text-red-800">{result.error}</span>
          </div>
          {result.httpStatus && (
            <div>
              <span className="font-semibold text-red-700">HTTP Status: </span>
              <span className="font-mono text-red-800">{result.httpStatus}</span>
            </div>
          )}
          {result.requestUrl && (
            <div>
              <span className="font-semibold text-gray-700">Request URL: </span>
              <span className="font-mono text-gray-800 break-all">{result.requestUrl}</span>
            </div>
          )}
          {result.requestHeaders && (
            <details className="mt-1">
              <summary className="cursor-pointer font-semibold text-gray-700">Request Headers</summary>
              <JsonBlock data={result.requestHeaders} />
            </details>
          )}
          {result.responseData && (
            <details className="mt-1" open>
              <summary className="cursor-pointer font-semibold text-red-700">Server Response Body (raw error)</summary>
              <JsonBlock data={result.responseData} />
            </details>
          )}
        </div>
      )}

      {ok && result.data && (
        <details>
          <summary className="cursor-pointer text-xs font-semibold text-green-700">Response Data</summary>
          <JsonBlock data={result.data} />
        </details>
      )}
    </div>
  );
}

// ─────────────────────────────────────────────
// Main Debug Page
// ─────────────────────────────────────────────
export default function Debug() {
  const [running, setRunning] = useState(false);
  const [results, setResults] = useState(null);

  // ── Create-field test state ──────────────────
  const [cfName, setCfName] = useState('Debug Test Field');
  const [cfCrop, setCfCrop] = useState('');
  const [cfImage, setCfImage] = useState(null);
  const [cfRunning, setCfRunning] = useState(false);
  const [cfResult, setCfResult] = useState(null);
  // ── Create-field test runner ─────────────────
  const runCreateFieldTest = async () => {
    setCfRunning(true);
    setCfResult(null);
    const { data: { session } } = await supabase.auth.getSession();
    const token = session?.access_token ?? null;
    if (!token) {
      setCfResult({ status: 'error', ms: 0, error: 'No session — log in first', httpStatus: null, responseData: null });
      setCfRunning(false);
      return;
    }
    const formData = new FormData();
    formData.append('name', cfName.trim() || 'Debug Test Field');
    if (cfCrop.trim()) formData.append('crop_type', cfCrop.trim());
    if (cfImage) formData.append('field_image', cfImage);
    const r = await runCheck(() =>
      axios.post(`${API_BASE}/fields`, formData, {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data',
        },
      }).then(res => res.data)
    );
    setCfResult(r);
    setCfRunning(false);
  };

  const runAll = async () => {
    setRunning(true);
    setResults(null);

    // ── 1. Supabase session ──────────────────────────────────
    const { data: { session } } = await supabase.auth.getSession();
    const token = session?.access_token ?? null;
    const tokenPreview = token ? token.slice(0, 20) + '…' : null;
    const tokenExpiry = session?.expires_at
      ? new Date(session.expires_at * 1000).toLocaleString()
      : null;

    // ── 2. Backend health (no auth) ──────────────────────────
    const health = await runCheck(() =>
      axios.get(`${API_BASE}/health`).then(r => r.data)
    );

    // ── 3. Root endpoint (no auth) ───────────────────────────
    const root = await runCheck(() =>
      axios.get(API_BASE.replace('/api/v1', '')).then(r => r.data)
    );

    // ── 4. Fields without auth ───────────────────────────────
    const fieldsNoAuth = await runCheck(() =>
      axios.get(`${API_BASE}/fields`).then(r => r.data)
    );

    // ── 5. Fields with auth ──────────────────────────────────
    const fieldsWithAuth = token
      ? await runCheck(() =>
          axios
            .get(`${API_BASE}/fields`, {
              headers: { Authorization: `Bearer ${token}` },
            })
            .then(r => r.data)
        )
      : { status: 'error', ms: 0, error: 'No Supabase session – user is not logged in' };

    // ── 6. Auth /me with bearer ──────────────────────────────
    const authMe = token
      ? await runCheck(() =>
          axios
            .get(`${API_BASE}/auth/me`, {
              headers: { Authorization: `Bearer ${token}` },
            })
            .then(r => r.data)
        )
      : { status: 'error', ms: 0, error: 'No Supabase session – cannot test /auth/me' };

    setResults({
      env: {
        VITE_API_URL: import.meta.env.VITE_API_URL,
        VITE_SUPABASE_URL: import.meta.env.VITE_SUPABASE_URL,
        VITE_SUPABASE_ANON_KEY: import.meta.env.VITE_SUPABASE_ANON_KEY,
        resolvedBase: API_BASE,
        mode: import.meta.env.MODE,
      },
      auth: {
        hasSession: !!session,
        userId: session?.user?.id,
        email: session?.user?.email,
        provider: session?.user?.app_metadata?.provider,
        tokenPreview,
        tokenExpiry,
        isExpired: session?.expires_at
          ? session.expires_at * 1000 < Date.now()
          : null,
      },
      health,
      root,
      fieldsNoAuth,
      fieldsWithAuth,
      authMe,
    });

    setRunning(false);
  };

  // Auto-run on mount
  useEffect(() => {
    const timerId = window.setTimeout(() => {
      void runAll();
    }, 0);

    return () => window.clearTimeout(timerId);
  }, []);

  return (
    <div className="min-h-screen bg-gray-100 p-4 md:p-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">API Debug Panel</h1>
            <p className="text-sm text-gray-500 mt-0.5">
              Diagnoses field fetch &amp; field creation (400/500) errors
            </p>
          </div>
          <button
            onClick={runAll}
            disabled={running}
            className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium px-4 py-2 rounded-lg"
          >
            {running ? '⟳ Running…' : '▶ Re-run All Checks'}
          </button>
        </div>

        {running && (
          <div className="text-center py-12 text-gray-500">
            <div className="inline-block w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mb-3" />
            <p>Running diagnostics…</p>
          </div>
        )}

        {results && (
          <>
            {/* ── Environment variables ── */}
            <Section title="1 · Environment Variables">
              <Row label="MODE" value={results.env.mode} />
              <Row label="VITE_API_URL" value={results.env.VITE_API_URL} />
              <Row label="Resolved API Base" value={results.env.resolvedBase} />
              <Row label="VITE_SUPABASE_URL" value={results.env.VITE_SUPABASE_URL} />
              <Row
                label="VITE_SUPABASE_ANON_KEY"
                value={results.env.VITE_SUPABASE_ANON_KEY}
                redact
              />
            </Section>

            {/* ── Auth status ── */}
            <Section title="2 · Supabase Auth Session">
              <div className="flex items-center gap-2 mb-3">
                <Badge ok={results.auth.hasSession} />
                <span className="text-sm font-medium">
                  {results.auth.hasSession ? 'User is signed in' : 'No active session — user is NOT logged in'}
                </span>
              </div>
              {results.auth.hasSession && (
                <>
                  <Row label="User ID" value={results.auth.userId} />
                  <Row label="Email" value={results.auth.email} mono={false} />
                  <Row label="Provider" value={results.auth.provider} />
                  <Row label="Token Preview" value={results.auth.tokenPreview} />
                  <Row label="Token Expiry" value={results.auth.tokenExpiry} mono={false} />
                  <Row
                    label="Token Expired?"
                    value={
                      results.auth.isExpired === null
                        ? 'unknown'
                        : results.auth.isExpired
                        ? '⚠️ YES — token has expired'
                        : 'No'
                    }
                    mono={false}
                  />
                </>
              )}
              {!results.auth.hasSession && (
                <p className="text-sm text-red-600 mt-2">
                  <strong>Root cause candidate:</strong> The backend requires a valid Bearer token. Without
                  a session the request is rejected with a 401/500. Please{' '}
                  <a href="/login" className="underline text-blue-600">log in</a> and re-run checks.
                </p>
              )}
            </Section>

            {/* ── Backend health ── */}
            <Section title="3 · Backend Connectivity">
              <ResultCard label="GET /api/v1/health  (no auth)" result={results.health} />
              <ResultCard label="GET /  (root, no auth)" result={results.root} />
              {results.health.status === 'error' && (
                <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded p-3 mt-2">
                  <strong>Backend unreachable.</strong> Possible causes:
                  <ul className="list-disc ml-5 mt-1 space-y-1">
                    <li>Backend server is not running</li>
                    <li><code>VITE_API_URL</code> is wrong (currently: <code>{results.env.resolvedBase}</code>)</li>
                    <li>CORS is blocking the request</li>
                    <li>Port mismatch — backend may be on a different port</li>
                  </ul>
                </div>
              )}
            </Section>

            {/* ── Fields endpoint ── */}
            <Section title="4 · Fields Endpoint — Core Diagnostic">
              <ResultCard
                label="GET /api/v1/fields  (WITHOUT auth token)"
                result={results.fieldsNoAuth}
                expectedStatus={401}
              />
              <ResultCard
                label="GET /api/v1/fields  (WITH auth token)"
                result={results.fieldsWithAuth}
              />
              <ResultCard
                label="GET /api/v1/auth/me  (WITH auth token)"
                result={results.authMe}
              />

              {/* Analysis */}
              {(results.fieldsWithAuth.status === 'error') && (
                <div className="text-sm bg-yellow-50 border border-yellow-200 rounded p-3 mt-3 space-y-1">
                  <p className="font-semibold text-yellow-800">Diagnosis for fields 500 error:</p>
                  {results.health.status === 'error' && (
                    <p className="text-red-700">• Backend is not reachable at all — fix connectivity first.</p>
                  )}
                  {results.health.status === 'ok' && !results.auth.hasSession && (
                    <p className="text-red-700">• No session token → backend rejects auth → likely propagates as 500. Log in and re-test.</p>
                  )}
                  {results.health.status === 'ok' && results.auth.hasSession && results.auth.isExpired && (
                    <p className="text-red-700">• Session token is <strong>expired</strong>. Sign out and sign back in.</p>
                  )}
                  {results.health.status === 'ok' && results.auth.hasSession && !results.auth.isExpired && (
                    <p className="text-orange-700">
                      • Backend is up and token looks valid, but fields still fails.
                      Check the "Server Response Body" above for the exact Python traceback.
                      Common causes: database migration not run, PostGIS missing, env vars missing in backend.
                    </p>
                  )}
                  {results.fieldsWithAuth.responseData && (
                    <div>
                      <p className="font-semibold text-gray-700 mt-2">Raw server error body:</p>
                      <JsonBlock data={results.fieldsWithAuth.responseData} />
                    </div>
                  )}
                </div>
              )}
            </Section>

            {/* ── Create field test ── */}
            <Section title="5 · Create Field Test (POST /api/v1/fields)">
              <p className="text-xs text-gray-500 mb-3">
                Fires the exact same <code>multipart/form-data</code> POST that the Fields page uses.
                Pinpoints 400 / 422 validation errors and image-upload failures.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-3">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Field Name <span className="text-red-500">*</span></label>
                  <input
                    className="w-full border border-gray-300 rounded px-2 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
                    value={cfName}
                    onChange={e => setCfName(e.target.value)}
                    placeholder="Debug Test Field"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Crop Type <span className="text-gray-400">(optional)</span></label>
                  <select
                    className="w-full border border-gray-300 rounded px-2 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
                    value={cfCrop}
                    onChange={e => setCfCrop(e.target.value)}
                  >
                    <option value="">-- none --</option>
                    {['Wheat','Rice','Corn','Soybean','Cotton','Sugarcane','Vegetables','Fruits','Other'].map(c => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
                <div className="sm:col-span-2">
                  <label className="block text-xs font-medium text-gray-600 mb-1">
                    Field Image <span className="text-gray-400">(optional — JPG / PNG / WebP, max 50 MB)</span>
                  </label>
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    className="text-sm"
                    onChange={e => setCfImage(e.target.files?.[0] ?? null)}
                  />
                  {cfImage && (
                    <p className="text-xs text-gray-500 mt-1">
                      Selected: <strong>{cfImage.name}</strong> ({(cfImage.size / 1024).toFixed(1)} KB, {cfImage.type})
                    </p>
                  )}
                </div>
              </div>

              <button
                onClick={runCreateFieldTest}
                disabled={cfRunning}
                className="bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white text-sm font-medium px-4 py-2 rounded-lg mb-3"
              >
                {cfRunning ? '⏳ Sending…' : '▶ Send POST /api/v1/fields'}
              </button>

              {cfResult && (
                <>
                  <ResultCard label="POST /api/v1/fields" result={cfResult} />

                  {/* Detailed diagnosis */}
                  {cfResult.status === 'error' && (
                    <div className="text-sm bg-yellow-50 border border-yellow-200 rounded p-3 mt-2 space-y-1">
                      <p className="font-semibold text-yellow-800">Diagnosis:</p>
                      {cfResult.httpStatus === 400 && (() => {
                        const raw = JSON.stringify(cfResult.responseData ?? '');
                        const isDbConstraint = raw.includes('not-null constraint') || raw.includes('violates') || raw.includes('DatabaseError');
                        return isDbConstraint ? (
                          <p className="text-red-700">
                            <strong>400 — Database constraint violation.</strong> A column in the{' '}
                            <code>fields</code> table still has a <code>NOT NULL</code> constraint that
                            the model treats as nullable. Run{' '}
                            <code>alembic upgrade head</code> to apply the latest migration that drops
                            those constraints. The exact column is named in the "Server Response Body" above.
                          </p>
                        ) : (
                          <p className="text-red-700">
                            <strong>400 Bad Request</strong> — input validation rejected the payload.
                            Most common cause: crop type or field name failed the validator.
                            The exact rule that fired is in the "Server Response Body" above.
                          </p>
                        );
                      })()}
                      {cfResult.httpStatus === 422 && (
                        <p className="text-red-700">
                          <strong>422 Unprocessable Entity</strong> — Pydantic schema validation failed.
                          Check the <code>detail</code> array in the response body for the exact field/rule.
                        </p>
                      )}
                      {cfResult.httpStatus === 401 && (
                        <p className="text-red-700">
                          <strong>401 Unauthorized</strong> — token missing or expired. Re-run the main checks first.
                        </p>
                      )}
                      {cfResult.httpStatus === 500 && (
                        <p className="text-orange-700">
                          <strong>500 Internal Server Error</strong> — backend code crashed.
                          Check the Python traceback in the response body, then check backend logs.
                        </p>
                      )}
                      {cfResult.responseData && (
                        <div>
                          <p className="font-semibold text-gray-700 mt-2">Raw server error:</p>
                          <JsonBlock data={cfResult.responseData} />
                        </div>
                      )}
                    </div>
                  )}

                  {cfResult.status === 'ok' && (
                    <p className="text-green-700 text-sm mt-1">
                      ✅ Field created successfully (id: <code>{cfResult.data?.id}</code>).
                      The create-field flow is working end-to-end.
                      {cfResult.data?.field_image_url
                        ? ' Image was uploaded successfully.'
                        : cfImage
                        ? ' ⚠️ Field was created but the image URL is empty — image upload may have silently failed. Check backend logs.'
                        : ''}
                    </p>
                  )}
                </>
              )}
            </Section>

            {/* ── Summary verdict ── */}
            <Section title="6 · Overall Verdict">
              {(() => {
                const backendOk = results.health.status === 'ok';
                const sessionOk = results.auth.hasSession && !results.auth.isExpired;
                const fieldsOk = results.fieldsWithAuth.status === 'ok';

                if (fieldsOk) {
                  return <p className="text-green-700 font-medium">✅ Everything looks healthy. Fields API is responding correctly.</p>;
                }
                if (!backendOk) {
                  return <p className="text-red-700 font-medium">🔴 Backend is unreachable. Start your FastAPI server and/or fix VITE_API_URL.</p>;
                }
                if (!sessionOk) {
                  return <p className="text-red-700 font-medium">🟡 Backend is running but user is not authenticated. Log in first.</p>;
                }
                return (
                  <div>
                    <p className="text-orange-700 font-medium">🟠 Backend is running and user is authenticated — but the fields endpoint returns an error.</p>
                    <p className="text-sm text-gray-600 mt-1">
                      Expand the "Server Response Body" in Section 4 above — it contains the Python traceback
                      that pinpoints the exact cause (missing DB table, env var, etc.).
                    </p>
                  </div>
                );
              })()}
            </Section>

            <p className="text-xs text-gray-400 text-center pb-8">
              Navigate to <code>/debug</code> any time · Last run: {new Date().toLocaleTimeString()}
            </p>
          </>
        )}
      </div>
    </div>
  );
}

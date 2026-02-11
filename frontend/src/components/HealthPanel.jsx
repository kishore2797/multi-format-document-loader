import { useState, useEffect } from 'react';
import { Activity, CheckCircle2, XCircle, RefreshCw } from 'lucide-react';
import { getHealth, getDiagnostics } from '../api';

export default function HealthPanel() {
  const [health, setHealth] = useState(null);
  const [diagnostics, setDiagnostics] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchHealth = async () => {
    setLoading(true);
    setError(null);
    try {
      const [h, d] = await Promise.all([getHealth(), getDiagnostics()]);
      setHealth(h);
      setDiagnostics(d);
    } catch (err) {
      setError('Failed to connect to backend. Is the server running?');
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchHealth();
  }, []);

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Activity className="h-5 w-5 text-indigo-600" />
          <h3 className="text-sm font-semibold text-gray-800">System Health</h3>
        </div>
        <button
          onClick={fetchHealth}
          disabled={loading}
          className="p-1.5 hover:bg-gray-100 rounded-lg transition-colors"
        >
          <RefreshCw className={`h-4 w-4 text-gray-500 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-3 mb-4">
          <p className="text-sm text-red-700">{error}</p>
        </div>
      )}

      {health && (
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            {health.status === 'healthy' ? (
              <CheckCircle2 className="h-4 w-4 text-green-500" />
            ) : (
              <XCircle className="h-4 w-4 text-red-500" />
            )}
            <span className="text-sm font-medium text-gray-700 capitalize">{health.status}</span>
          </div>

          <div className="space-y-2">
            <p className="text-xs font-medium text-gray-500 uppercase tracking-wide">Parsers</p>
            {Object.entries(health.parsers).map(([ext, info]) => (
              <div key={ext} className="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2">
                <span className="text-sm font-mono text-gray-700">{ext}</span>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-gray-500">{info.parser_class}</span>
                  {info.status === 'available' ? (
                    <CheckCircle2 className="h-3.5 w-3.5 text-green-500" />
                  ) : (
                    <XCircle className="h-3.5 w-3.5 text-red-500" />
                  )}
                </div>
              </div>
            ))}
          </div>

          {diagnostics && diagnostics.benchmarks && (
            <div className="space-y-2">
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wide">Diagnostics</p>
              {Object.entries(diagnostics.benchmarks).map(([fmt, ms]) => (
                <div key={fmt} className="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2">
                  <span className="text-sm font-mono text-gray-700">.{fmt}</span>
                  <span className="text-xs text-gray-500">
                    {ms > 0 ? `${ms}ms` : ms === 0 ? 'Available' : 'Error'}
                  </span>
                </div>
              ))}
            </div>
          )}

          <div className="pt-2 border-t border-gray-100">
            <p className="text-xs text-gray-500">
              Supported: {health.supported_formats?.join(', ')}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

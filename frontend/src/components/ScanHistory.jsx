import { useState, useEffect, useCallback } from 'react';
import { format } from 'date-fns';
import { 
  Calendar, 
  Filter, 
  TrendingUp, 
  CheckCircle, 
  AlertCircle, 
  XCircle,
  MapPin,
  Camera
} from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { cn } from '../lib/utils';
import { Button } from './ui/Button';
import { Spinner } from './ui/Spinner';
import { getScans } from '../services/scanService';

/**
 * ScanHistory Component
 * Displays chronological scan history with trends and filtering
 */
const ScanHistory = ({ fieldId, onScanClick }) => {
  const [scans, setScans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all'); // 'all', 'healthy', 'nitrogen', 'potassium', etc.
  const [stats, setStats] = useState(null);

  const fetchScans = useCallback(async () => {
    try {
      setLoading(true);
      const response = await getScans(fieldId, { page: 1, page_size: 100 });
      const scanList = response.items || [];
      // Sort by date, newest first
      const sortedScans = scanList.sort((a, b) => 
        new Date(b.created_at) - new Date(a.created_at)
      );
      setScans(sortedScans);
    } catch (error) {
      console.error('Failed to fetch scans:', error);
    } finally {
      setLoading(false);
    }
  }, [fieldId]);

  const calculateStats = useCallback(() => {
    const total = scans.length;
    const deficiencyCounts = scans.reduce((acc, scan) => {
      const type = scan.deficiency_detected || 'unknown';
      acc[type] = (acc[type] || 0) + 1;
      return acc;
    }, {});

    const healthyCount = deficiencyCounts.healthy || 0;
    const healthyPercentage = total > 0 ? (healthyCount / total) * 100 : 0;

    // Find most common deficiency (excluding healthy)
    const deficiencies = Object.entries(deficiencyCounts)
      .filter(([type]) => type !== 'healthy' && type !== 'unknown')
      .sort(([, a], [, b]) => b - a);
    const mostCommonDeficiency = deficiencies.length > 0 ? deficiencies[0][0] : 'none';

    // Get last scan date
    const lastScanDate = scans.length > 0 ? scans[0].created_at : null;

    setStats({
      totalScans: total,
      healthyPercentage: healthyPercentage.toFixed(1),
      mostCommonDeficiency,
      lastScanDate,
      deficiencyCounts
    });
  }, [scans]);

  useEffect(() => {
    if (fieldId) {
      void fetchScans();
    }
  }, [fieldId, fetchScans]);

  useEffect(() => {
    if (scans.length > 0) {
      calculateStats();
      return;
    }

    setStats(null);
  }, [scans, calculateStats]);

  // Prepare trend data for the chart
  const getTrendData = () => {
    if (scans.length === 0) return [];

    // Group scans by date
    const dateGroups = scans.reduce((acc, scan) => {
      const date = format(new Date(scan.created_at), 'MMM dd');
      if (!acc[date]) {
        acc[date] = { healthy: 0, nitrogen: 0, potassium: 0, total: 0 };
      }
      const type = scan.deficiency_detected || 'unknown';
      if (type !== 'unknown') {
        acc[date][type] = (acc[date][type] || 0) + 1;
        acc[date].total += 1;
      }
      return acc;
    }, {});

    // Convert to array and calculate percentages
    return Object.entries(dateGroups)
      .map(([date, counts]) => ({
        date,
        healthy: ((counts.healthy / counts.total) * 100).toFixed(1),
        nitrogen: ((counts.nitrogen / counts.total) * 100).toFixed(1),
        potassium: ((counts.potassium / counts.total) * 100).toFixed(1),
      }))
      .reverse() // Oldest to newest for chart
      .slice(-10); // Last 10 data points
  };

  const getDeficiencyBadge = (deficiency) => {
    const badges = {
      healthy: { color: 'bg-green-100 text-green-800 border-green-200', icon: CheckCircle, label: 'Healthy' },
      nitrogen: { color: 'bg-yellow-100 text-yellow-800 border-yellow-200', icon: AlertCircle, label: 'Nitrogen Deficiency' },
      potassium: { color: 'bg-red-100 text-red-800 border-red-200', icon: XCircle, label: 'Potassium Deficiency' },
    };

    const badge = badges[deficiency] || { 
      color: 'bg-gray-100 text-gray-800 border-gray-200', 
      icon: AlertCircle, 
      label: deficiency || 'Unknown' 
    };

    const Icon = badge.icon;

    return (
      <span className={cn('inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border', badge.color)}>
        <Icon size={14} />
        {badge.label}
      </span>
    );
  };

  // unused
  // const getStatusColor = (status) => {
  //   if (status === 'completed') return 'text-green-600';
  //   if (status === 'processing') return 'text-yellow-600';
  //   if (status === 'failed') return 'text-red-600';
  //   return 'text-gray-600';
  // };

  const filteredScans = scans.filter((scan) => {
    if (filter === 'all') return true;
    const isHealthy = scan.deficiency_detected === 'healthy';
    if (filter === 'healthy') return isHealthy;
    if (filter === 'deficient') return !isHealthy;
    return scan.deficiency_detected === filter;
  });

  const trendData = getTrendData();

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-12">
        <Spinner size="lg" />
        <p className="mt-4 text-gray-600">Loading scan history...</p>
      </div>
    );
  }

  if (scans.length === 0) {
    return (
      <div className="text-center py-12">
        <Camera className="w-16 h-16 text-gray-300 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No Scans Yet</h3>
        <p className="text-gray-600">Capture your first scan to start tracking field health.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Stats Overview */}
      {stats && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white border border-gray-200 rounded-lg p-4">
            <p className="text-sm text-gray-600 mb-1">Total Scans</p>
            <p className="text-2xl font-bold text-gray-900">{stats.totalScans}</p>
          </div>
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <p className="text-sm text-gray-600 mb-1">Healthy</p>
            <p className="text-2xl font-bold text-green-700">{stats.healthyPercentage}%</p>
          </div>
          <div className="bg-white border border-gray-200 rounded-lg p-4">
            <p className="text-sm text-gray-600 mb-1">Common Issue</p>
            <p className="text-lg font-semibold text-gray-900 capitalize">
              {stats.mostCommonDeficiency === 'none' ? 'None' : stats.mostCommonDeficiency}
            </p>
          </div>
          <div className="bg-white border border-gray-200 rounded-lg p-4">
            <p className="text-sm text-gray-600 mb-1">Last Scan</p>
            <p className="text-sm font-medium text-gray-900">
              {stats.lastScanDate ? format(new Date(stats.lastScanDate), 'MMM dd, yyyy') : 'N/A'}
            </p>
          </div>
        </div>
      )}

      {/* Trend Chart */}
      {trendData.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <div className="flex items-center gap-2 mb-4">
            <TrendingUp className="w-5 h-5 text-gray-600" />
            <h3 className="text-lg font-semibold text-gray-900">Health Trends</h3>
          </div>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="date" tick={{ fontSize: 12 }} stroke="#6b7280" />
              <YAxis tick={{ fontSize: 12 }} stroke="#6b7280" label={{ value: '%', angle: -90, position: 'insideLeft' }} />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'white', 
                  border: '1px solid #e5e7eb', 
                  borderRadius: '8px',
                  fontSize: '12px'
                }}
              />
              <Legend wrapperStyle={{ fontSize: '12px' }} />
              <Line 
                type="monotone" 
                dataKey="healthy" 
                stroke="#16a34a" 
                strokeWidth={2}
                name="Healthy"
                dot={{ fill: '#16a34a', r: 4 }}
              />
              <Line 
                type="monotone" 
                dataKey="nitrogen" 
                stroke="#eab308" 
                strokeWidth={2}
                name="Nitrogen Def."
                dot={{ fill: '#eab308', r: 4 }}
              />
              <Line 
                type="monotone" 
                dataKey="potassium" 
                stroke="#dc2626" 
                strokeWidth={2}
                name="Potassium Def."
                dot={{ fill: '#dc2626', r: 4 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Filter Buttons */}
      <div className="flex items-center gap-2 flex-wrap">
        <Filter className="w-4 h-4 text-gray-500" />
        <span className="text-sm text-gray-600">Filter:</span>
        <Button
          onClick={() => setFilter('all')}
          variant={filter === 'all' ? 'primary' : 'outline'}
          size="sm"
        >
          All
        </Button>
        <Button
          onClick={() => setFilter('healthy')}
          variant={filter === 'healthy' ? 'primary' : 'outline'}
          size="sm"
        >
          Healthy
        </Button>
        <Button
          onClick={() => setFilter('nitrogen')}
          variant={filter === 'nitrogen' ? 'primary' : 'outline'}
          size="sm"
        >
          Nitrogen
        </Button>
        <Button
          onClick={() => setFilter('potassium')}
          variant={filter === 'potassium' ? 'primary' : 'outline'}
          size="sm"
        >
          Potassium
        </Button>
      </div>

      {/* Scan List */}
      <div className="space-y-3">
        <h3 className="text-lg font-semibold text-gray-900">
          Scan History ({filteredScans.length})
        </h3>
        <div className="space-y-3">
          {filteredScans.map((scan) => (
            <div
              key={scan.id}
              onClick={() => onScanClick && onScanClick(scan)}
              className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer"
            >
              <div className="flex items-start gap-4">
                {/* Thumbnail */}
                {scan.thumbnail_url && (
                  <img
                    src={scan.thumbnail_url}
                    alt="Scan thumbnail"
                    className="w-20 h-20 object-cover rounded-lg border border-gray-200"
                    loading="lazy"
                  />
                )}
                
                {/* Details */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <div>
                      {getDeficiencyBadge(scan.deficiency_detected)}
                      {scan.confidence_score && (
                        <p className="text-sm text-gray-600 mt-1">
                          Confidence: {(scan.confidence_score * 100).toFixed(1)}%
                        </p>
                      )}
                    </div>
                    <div className="text-sm text-gray-500">
                      <div className="flex items-center gap-1">
                        <Calendar size={14} />
                        {format(new Date(scan.created_at), 'MMM dd, yyyy')}
                      </div>
                      <div className="text-xs mt-1">
                        {format(new Date(scan.created_at), 'h:mm a')}
                      </div>
                    </div>
                  </div>

                  {/* Location */}
                  {scan.latitude && scan.longitude && (
                    <div className="flex items-center gap-1 text-xs text-gray-500 mb-1">
                      <MapPin size={12} />
                      {scan.latitude.toFixed(4)}, {scan.longitude.toFixed(4)}
                    </div>
                  )}

                  {/* Notes */}
                  {scan.notes && (
                    <p className="text-sm text-gray-700 mt-2 line-clamp-2">{scan.notes}</p>
                  )}

                  {/* Processing Time */}
                  {scan.processing_time && (
                    <p className="text-xs text-gray-500 mt-2">
                      Processed in {scan.processing_time.toFixed(2)}s
                    </p>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default ScanHistory;

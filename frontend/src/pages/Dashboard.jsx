import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { getFields } from '../services/fieldService';
import { getScans } from '../services/scanService';
import Sidebar from '../components/layout/Sidebar';
import BottomNav from '../components/layout/BottomNav';
import { Spinner } from '../components/ui/Spinner';
import { MapPin, Camera, ChevronRight, Leaf, TrendingUp, Upload } from 'lucide-react';

const Dashboard = () => {
  const { user } = useAuth();
  const { toast } = useToast();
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
        if (fieldsRes.status === 'fulfilled') {
          setFields(fieldsRes.value.items || []);
        }
        if (scansRes.status === 'fulfilled') {
          setRecentScans(scansRes.value.items || []);
        }
      } catch (error) {
        console.error('Dashboard load error:', error);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const totalFields = fields.length;
  const totalScans = recentScans.length;

  const getDeficiencyBadge = (scan) => {
    const d = scan.diagnosis?.toLowerCase();
    if (!d || d === 'healthy') return { label: 'Healthy', color: 'bg-green-100 text-green-700' };
    if (d.includes('nitrogen')) return { label: 'Nitrogen', color: 'bg-yellow-100 text-yellow-700' };
    if (d.includes('potassium')) return { label: 'Potassium', color: 'bg-red-100 text-red-700' };
    if (d.includes('phosphorus')) return { label: 'Phosphorus', color: 'bg-orange-100 text-orange-700' };
    return { label: scan.diagnosis, color: 'bg-gray-100 text-gray-700' };
  };

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      <Sidebar />

      <div className="flex-1 flex flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto pb-20 lg:pb-0">
          {loading ? (
            <div className="flex items-center justify-center h-full">
              <Spinner className="h-8 w-8 text-green-600" />
            </div>
          ) : (
            <div className="max-w-5xl mx-auto p-6 space-y-6">
              {/* Header */}
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
                <p className="text-sm text-gray-500 mt-0.5">
                  Welcome back, {user?.email?.split('@')[0]}
                </p>
              </div>

              {/* Stat Cards */}
              <div className="grid grid-cols-2 gap-4">
                <button
                  onClick={() => navigate('/fields')}
                  className="bg-white rounded-xl shadow-sm p-4 text-left hover:shadow-md transition-shadow"
                >
                  <div className="flex items-center gap-3 mb-2">
                    <div className="p-2 bg-green-100 rounded-lg">
                      <MapPin className="h-5 w-5 text-green-600" />
                    </div>
                    <span className="text-sm font-medium text-gray-500">My Fields</span>
                  </div>
                  <p className="text-3xl font-bold text-gray-900">{totalFields}</p>
                  <p className="text-xs text-green-600 mt-1 flex items-center gap-1">
                    Manage fields <ChevronRight className="h-3 w-3" />
                  </p>
                </button>

                <button
                  onClick={() => navigate('/scans')}
                  className="bg-white rounded-xl shadow-sm p-4 text-left hover:shadow-md transition-shadow"
                >
                  <div className="flex items-center gap-3 mb-2">
                    <div className="p-2 bg-blue-100 rounded-lg">
                      <Camera className="h-5 w-5 text-blue-600" />
                    </div>
                    <span className="text-sm font-medium text-gray-500">Recent Scans</span>
                  </div>
                  <p className="text-3xl font-bold text-gray-900">{totalScans}</p>
                  <p className="text-xs text-blue-600 mt-1 flex items-center gap-1">
                    Start scanning <ChevronRight className="h-3 w-3" />
                  </p>
                </button>
              </div>

              {/* Getting Started / Recent Scans */}
              {totalFields === 0 ? (
                <div className="bg-white rounded-xl shadow-sm p-10 flex flex-col items-center text-center">
                  <div className="p-4 bg-gray-100 rounded-full mb-4">
                    <MapPin className="h-8 w-8 text-gray-400" />
                  </div>
                  <h2 className="text-lg font-semibold text-gray-800 mb-1">No fields found</h2>
                  <p className="text-sm text-gray-500 mb-6">
                    Create a field first to start scanning
                  </p>
                  <button
                    onClick={() => navigate('/fields')}
                    className="px-5 py-2.5 bg-green-600 text-white text-sm font-medium rounded-lg hover:bg-green-700 transition-colors flex items-center gap-2"
                  >
                    <Upload className="h-4 w-4" />
                    Upload Field Image
                  </button>
                </div>
              ) : (
                <div className="bg-white rounded-xl shadow-sm overflow-hidden">
                  <div className="px-5 py-4 border-b border-gray-100 flex items-center justify-between">
                    <h2 className="text-base font-semibold text-gray-800 flex items-center gap-2">
                      <TrendingUp className="h-4 w-4 text-green-600" />
                      Recent Scans
                    </h2>
                    <button
                      onClick={() => navigate('/scans')}
                      className="text-xs text-green-600 hover:text-green-700 font-medium flex items-center gap-0.5"
                    >
                      View all <ChevronRight className="h-3 w-3" />
                    </button>
                  </div>
                  {recentScans.length === 0 ? (
                    <div className="p-8 flex flex-col items-center text-center">
                      <Leaf className="h-8 w-8 text-gray-300 mb-2" />
                      <p className="text-sm text-gray-500">No scans yet. Upload a leaf image to get started.</p>
                    </div>
                  ) : (
                    <ul className="divide-y divide-gray-50">
                      {recentScans.map((scan) => {
                        const badge = getDeficiencyBadge(scan);
                        return (
                          <li
                            key={scan.id}
                            className="px-5 py-3 flex items-center justify-between hover:bg-gray-50 cursor-pointer"
                            onClick={() => navigate('/scans')}
                          >
                            <div className="flex items-center gap-3">
                              {scan.image_url ? (
                                <img
                                  src={scan.image_url}
                                  alt="scan"
                                  className="h-10 w-10 rounded-lg object-cover shrink-0"
                                />
                              ) : (
                                <div className="h-10 w-10 rounded-lg bg-gray-100 flex items-center justify-center shrink-0">
                                  <Leaf className="h-5 w-5 text-gray-400" />
                                </div>
                              )}
                              <div>
                                <p className="text-sm font-medium text-gray-800">
                                  {scan.field_name || 'Field scan'}
                                </p>
                                <p className="text-xs text-gray-400">
                                  {scan.created_at
                                    ? new Date(scan.created_at).toLocaleDateString()
                                    : ''}
                                </p>
                              </div>
                            </div>
                            <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${badge.color}`}>
                              {badge.label}
                            </span>
                          </li>
                        );
                      })}
                    </ul>
                  )}
                </div>
              )}

              {/* Quick Actions */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <button
                  onClick={() => navigate('/fields')}
                  className="flex items-center gap-3 p-4 bg-white rounded-xl shadow-sm hover:shadow-md transition-shadow text-left"
                >
                  <div className="p-2 bg-green-50 rounded-lg">
                    <Upload className="h-5 w-5 text-green-600" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-gray-800">Upload Field Image</p>
                    <p className="text-xs text-gray-400">Drone or satellite image</p>
                  </div>
                </button>
                <button
                  onClick={() => navigate('/scans')}
                  className="flex items-center gap-3 p-4 bg-white rounded-xl shadow-sm hover:shadow-md transition-shadow text-left"
                >
                  <div className="p-2 bg-blue-50 rounded-lg">
                    <Camera className="h-5 w-5 text-blue-600" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-gray-800">New Scan</p>
                    <p className="text-xs text-gray-400">Capture a leaf image</p>
                  </div>
                </button>
              </div>
            </div>
          )}
        </div>

        <BottomNav />
      </div>
    </div>
  );
};

export default Dashboard;

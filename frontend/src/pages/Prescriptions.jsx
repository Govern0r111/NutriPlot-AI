import { useState, useEffect } from 'react';
import { useToast } from '../context/ToastContext';
import { getFields } from '../services/fieldService';
import Sidebar from '../components/layout/Sidebar';
import BottomNav from '../components/layout/BottomNav';
import PrescriptionPanel from '../components/PrescriptionPanel';
import ScanHistory from '../components/ScanHistory';
import { Button } from '../components/ui/Button';
import { Spinner } from '../components/ui/Spinner';
import {
  FileText,
  CheckCircle,
  AlertCircle,
  History,
  ChevronRight,
  Leaf,
  ArrowLeft,
} from 'lucide-react';

const Prescriptions = () => {
  const { toast } = useToast();

  const [fields, setFields] = useState([]);
  const [selectedField, setSelectedField] = useState(null);
  const [view, setView] = useState('fields'); // 'fields' | 'history'
  const [isPrescriptionOpen, setIsPrescriptionOpen] = useState(false);
  const [loading, setLoading] = useState(true);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    fetchFields();
  }, []);

  const fetchFields = async () => {
    try {
      setLoading(true);
      const response = await getFields({ page: 1, page_size: 100 });
      setFields(response.items || []);
    } catch (error) {
      console.error('Failed to fetch fields:', error);
      toast.error('Failed to load fields');
    } finally {
      setLoading(false);
    }
  };

  const handleViewPrescription = (field) => {
    setSelectedField(field);
    setIsPrescriptionOpen(true);
  };

  const handleViewHistory = (field) => {
    setSelectedField(field);
    setView('history');
  };

  const handleScanClick = (scan) => {
    // Open prescription panel for the field this scan belongs to
    const field = fields.find((f) => f.id === scan.field_id) || selectedField;
    if (field) {
      setSelectedField(field);
      setIsPrescriptionOpen(true);
    }
  };

  const handleBackToFields = () => {
    setView('fields');
    setSelectedField(null);
  };

  // Determine status badge for a field's latest scan
  const getFieldStatusBadge = (field) => {
    const latest = field.latest_scan || field.last_scan;
    if (!latest) {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-600 border border-gray-200">
          No scans yet
        </span>
      );
    }
    const diagnosis = latest.deficiency_detected?.toLowerCase();
    if (diagnosis === 'healthy') {
      return (
        <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800 border border-green-200">
          <CheckCircle size={12} />
          Healthy
        </span>
      );
    }
    if (diagnosis) {
      return (
        <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800 border border-yellow-200">
          <AlertCircle size={12} />
          {diagnosis.charAt(0).toUpperCase() + diagnosis.slice(1)} Deficiency
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-600 border border-gray-200">
        Pending
      </span>
    );
  };

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center bg-gray-50">
        <Spinner size="lg" />
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Desktop Sidebar */}
      <div className="hidden lg:block">
        <Sidebar />
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <div className="bg-white border-b px-4 py-4 sm:px-6">
          <div className="flex items-center gap-3">
            {view === 'history' && (
              <button
                onClick={handleBackToFields}
                className="p-1.5 rounded-lg hover:bg-gray-100 transition-colors"
                aria-label="Back to fields"
              >
                <ArrowLeft className="h-5 w-5 text-gray-600" />
              </button>
            )}
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                {view === 'history' && selectedField
                  ? `${selectedField.name} — Scan History`
                  : 'Prescriptions'}
              </h1>
              <p className="text-sm text-gray-600">
                {view === 'history'
                  ? 'Full scan history and health trends for this field'
                  : 'Fertilizer recommendations for your fields'}
              </p>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-auto p-4 sm:p-6">
          {/* ── Field Cards View ── */}
          {view === 'fields' && (
            <>
              {fields.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-full text-center">
                  <Leaf className="h-16 w-16 text-gray-300 mb-4" />
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">No fields yet</h3>
                  <p className="text-gray-600 mb-4">
                    Create a field and run a scan to generate prescriptions.
                  </p>
                  <Button onClick={() => (window.location.href = '/fields')}>
                    Go to Fields
                  </Button>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
                  {fields.map((field) => (
                    <div
                      key={field.id}
                      className="bg-white rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow overflow-hidden"
                    >
                      {/* Field Card Header */}
                      <div className="p-5">
                        <div className="flex items-start justify-between mb-3">
                          <div>
                            <h3 className="text-base font-semibold text-gray-900 mb-0.5">
                              {field.name}
                            </h3>
                            {field.crop_type && (
                              <p className="text-sm text-gray-500 capitalize">
                                {field.crop_type}
                              </p>
                            )}
                          </div>
                          {getFieldStatusBadge(field)}
                        </div>

                        {/* Stats row */}
                        <div className="flex gap-4 text-sm text-gray-600 mb-4">
                          {(field.area_acres || field.area_hectares) && (
                            <span>
                              {field.area_acres?.toFixed(1)
                                ? `${field.area_acres.toFixed(1)} ac`
                                : `${field.area_hectares?.toFixed(1)} ha`}
                            </span>
                          )}
                          {field.scan_count != null && (
                            <span>{field.scan_count} scan{field.scan_count !== 1 ? 's' : ''}</span>
                          )}
                        </div>

                        {/* Action Buttons */}
                        <div className="flex gap-2">
                          <Button
                            variant="outline"
                            size="sm"
                            className="flex-1"
                            onClick={() => handleViewHistory(field)}
                          >
                            <History size={14} className="mr-1.5" />
                            History
                          </Button>
                          <Button
                            size="sm"
                            className="flex-1"
                            onClick={() => handleViewPrescription(field)}
                          >
                            <FileText size={14} className="mr-1.5" />
                            Prescription
                            <ChevronRight size={14} className="ml-1" />
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}

          {/* ── Scan History View ── */}
          {view === 'history' && selectedField && (
            <ScanHistory
              fieldId={selectedField.id}
              onScanClick={handleScanClick}
            />
          )}
        </div>
      </div>

      {/* Prescription Side Panel */}
      <PrescriptionPanel
        fieldId={selectedField?.id}
        isOpen={isPrescriptionOpen}
        onClose={() => setIsPrescriptionOpen(false)}
      />

      {/* Mobile Bottom Navigation */}
      <div className="lg:hidden">
        <BottomNav />
      </div>
    </div>
  );
};

export default Prescriptions;

import { useState, useEffect } from 'react';
import { useToast } from '../context/ToastContext';
import { getFields } from '../services/fieldService';
import Sidebar from '../components/layout/Sidebar';
import BottomNav from '../components/layout/BottomNav';
import ScanHistory from '../components/ScanHistory';
import PrescriptionPanel from '../components/PrescriptionPanel';
import ScanWizard from '../components/scans/ScanWizard';
import { Button } from '../components/ui/Button';
import { Spinner } from '../components/ui/Spinner';
import { Camera } from 'lucide-react';

const Scans = () => {
  const { toast: _toast } = useToast();

  const [fields, setFields] = useState([]);
  const [selectedField, setSelectedField] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isScanWizardOpen, setIsScanWizardOpen] = useState(false);
  const [isPrescriptionOpen, setIsPrescriptionOpen] = useState(false);
  const [prescriptionFieldId, setPrescriptionFieldId] = useState(null);
  const [scanHistoryKey, setScanHistoryKey] = useState(0);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    fetchFields();
  }, []);

  const fetchFields = async () => {
    try {
      setLoading(true);
      const response = await getFields({ page: 1, page_size: 100 });
      const fieldsList = response.items || [];
      setFields(fieldsList);
      if (fieldsList.length > 0 && !selectedField) {
        setSelectedField(fieldsList[0]);
      }
    } catch (error) {
      console.error('Failed to fetch fields:', error);
      // Not a hard block — user can still start a scan with a new upload
    } finally {
      setLoading(false);
    }
  };

  // Open prescription panel when a scan card is clicked
  const handleScanClick = (scan) => {
    const fieldId = scan.field_id || selectedField?.id;
    if (fieldId) {
      setPrescriptionFieldId(fieldId);
      setIsPrescriptionOpen(true);
    }
  };

  // Called by ScanWizard after a successful submit
  const handleScanComplete = (scanData) => {
    // Refresh field list + scan history
    fetchFields();
    setScanHistoryKey((k) => k + 1);

    // Auto-open prescription for non-healthy results
    if (scanData?.deficiency_detected) {
      const isHealthy = scanData.deficiency_detected.toLowerCase() === 'healthy';
      if (!isHealthy && scanData.field_id) {
        setPrescriptionFieldId(scanData.field_id);
        setIsPrescriptionOpen(true);
      }
    }
  };

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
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
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Scans</h1>
              <p className="text-sm text-gray-600">Upload field &amp; leaf images for analysis</p>
            </div>
            <Button onClick={() => setIsScanWizardOpen(true)}>
              <Camera className="h-5 w-5 mr-2" />
              New Scan
            </Button>
          </div>

          {/* Field filter tabs — only shown when user has existing fields */}
          {fields.length > 0 && (
            <div className="flex gap-2 overflow-x-auto pb-1">
              <button
                onClick={() => setSelectedField(null)}
                className={`px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
                  selectedField === null
                    ? 'bg-green-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                All Fields
              </button>
              {fields.map((field) => (
                <button
                  key={field.id}
                  onClick={() => setSelectedField(field)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
                    selectedField?.id === field.id
                      ? 'bg-green-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {field.name}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Scan History */}
        <div className="flex-1 overflow-auto p-4 sm:p-6">
          <ScanHistory
            key={`${selectedField?.id ?? 'all'}-${scanHistoryKey}`}
            fieldId={selectedField?.id ?? null}
            onScanClick={handleScanClick}
          />
        </div>
      </div>

      {/* Scan Wizard */}
      <ScanWizard
        fields={fields}
        isOpen={isScanWizardOpen}
        onClose={() => setIsScanWizardOpen(false)}
        onComplete={handleScanComplete}
      />

      {/* Prescription Side Panel */}
      <PrescriptionPanel
        fieldId={prescriptionFieldId}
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

export default Scans;

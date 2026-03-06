import { useState, useEffect } from 'react';
import { X, FileText, Download, Printer, TrendingUp, AlertCircle, CheckCircle, Droplet, Microscope } from 'lucide-react';
import { cn } from '../lib/utils';
import { Button } from './ui/Button';
import { Spinner } from './ui/Spinner';
import { getPrescription } from '../services/prescriptionService';
import { getField } from '../services/fieldService';
import { generatePrescriptionPDF } from '../utils/pdfExport';

/**
 * PrescriptionPanel Component
 * Displays prescription details with diagnosis results and recommendations
 * Mobile: Slide-up modal
 * Desktop: Right sidebar
 */
const PrescriptionPanel = ({ fieldId, onClose, isOpen, className, onScanNow }) => {
  const [prescription, setPrescription] = useState(null);
  const [field, setField] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [noScans, setNoScans] = useState(false);

  useEffect(() => {
    if (isOpen && fieldId) {
      setPrescription(null);
      setNoScans(false);
      setError(null);
      fetchPrescriptionData();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isOpen, fieldId]);

  const fetchPrescriptionData = async () => {
    try {
      setLoading(true);
      setError(null);
      setNoScans(false);
      
      const [prescriptionData, fieldData] = await Promise.all([
        getPrescription(fieldId),
        getField(fieldId)
      ]);
      
      setPrescription(prescriptionData);
      setField(fieldData);
    } catch (err) {
      console.error('Failed to fetch prescription data:', err);
      const detail = err.response?.data?.detail || '';
      // Detect "no scans yet" vs a real error
      if (
        detail.toLowerCase().includes('insufficient scan') ||
        detail.toLowerCase().includes('found 0 scans')
      ) {
        setNoScans(true);
      } else {
        setError(detail || 'Failed to load prescription. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleExportPDF = () => {
    if (!prescription || !field) return;
    generatePrescriptionPDF(prescription, field);
  };

  const handlePrint = () => {
    window.print();
  };

  const getDeficiencyIcon = (deficiency) => {
    if (deficiency === 'healthy') {
      return <CheckCircle className="w-8 h-8 text-green-600" />;
    }
    return <AlertCircle className="w-8 h-8 text-amber-600" />;
  };

  const getDeficiencyColor = (deficiency) => {
    if (deficiency === 'healthy') return 'bg-green-100 text-green-800 border-green-200';
    if (deficiency === 'nitrogen') return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    if (deficiency === 'potassium') return 'bg-red-100 text-red-800 border-red-200';
    return 'bg-gray-100 text-gray-800 border-gray-200';
  };

  const getSeverityColor = (severity) => {
    if (severity === 'low' || severity === 'mild') return 'text-yellow-600';
    if (severity === 'moderate') return 'text-orange-600';
    if (severity === 'high' || severity === 'severe') return 'text-red-600';
    return 'text-gray-600';
  };

  if (!isOpen) return null;

  return (
    <>
      {/* Mobile Overlay */}
      <div
        className="fixed inset-0 bg-black/50 backdrop-blur-sm z-40 lg:hidden"
        onClick={onClose}
        aria-hidden="true"
      />

      {/* Panel Container */}
      <div
        className={cn(
          // Mobile: slide-up modal from bottom
          'fixed bottom-0 left-0 right-0 z-50',
          'lg:fixed lg:top-0 lg:right-0 lg:bottom-0 lg:left-auto',
          'bg-white rounded-t-2xl lg:rounded-none',
          'shadow-xl',
          'max-h-[90vh] lg:max-h-full',
          'w-full lg:w-125',
          'animate-in slide-in-from-bottom lg:slide-in-from-right duration-300',
          'overflow-y-auto',
          className
        )}
        role="dialog"
        aria-modal="true"
        aria-labelledby="prescription-title"
      >
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-gray-200 p-4 flex items-center justify-between z-10">
          <div className="flex items-center gap-3">
            <FileText className="w-6 h-6 text-green-600" />
            <h2 id="prescription-title" className="text-xl font-semibold text-gray-900">
              Prescription Details
            </h2>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
            aria-label="Close prescription panel"
          >
            <X size={24} />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {loading && (
            <div className="flex flex-col items-center justify-center py-12">
              <Spinner size="lg" />
              <p className="mt-4 text-gray-600">Loading prescription...</p>
            </div>
          )}

          {/* No scans yet — friendly empty state */}
          {noScans && (
            <div className="flex flex-col items-center justify-center py-12 text-center px-4">
              <div className="w-16 h-16 rounded-full bg-green-100 flex items-center justify-center mb-4">
                <Microscope className="w-8 h-8 text-green-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-1">No Scans Yet</h3>
              <p className="text-sm text-gray-500 mb-5">
                Scan a leaf from this field to get fertilizer and treatment recommendations.
              </p>
              {onScanNow && (
                <Button
                  onClick={() => { onClose(); onScanNow(); }}
                  className="bg-green-600 hover:bg-green-700 text-white"
                >
                  <Microscope className="w-4 h-4 mr-2" />
                  Scan a Leaf Now
                </Button>
              )}
            </div>
          )}

          {/* Real error */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <div className="flex items-start gap-3">
                <AlertCircle className="w-5 h-5 text-red-600 mt-0.5 shrink-0" />
                <div>
                  <h3 className="font-medium text-red-900">Error Loading Prescription</h3>
                  <p className="text-sm text-red-700 mt-1">{error}</p>
                  <Button
                    onClick={fetchPrescriptionData}
                    variant="outline"
                    size="sm"
                    className="mt-3"
                  >
                    Try Again
                  </Button>
                </div>
              </div>
            </div>
          )}

          {!loading && !error && prescription && field && (
            <>
              {/* Field Info */}
              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-2">Field Information</h3>
                <div className="space-y-1 text-sm">
                  <p><span className="text-gray-600">Name:</span> <span className="font-medium">{field.name}</span></p>
                  <p><span className="text-gray-600">Crop:</span> <span className="font-medium capitalize">{field.crop_type}</span></p>
                  <p><span className="text-gray-600">Area:</span> <span className="font-medium">{field.area_acres?.toFixed(2)} acres ({field.area_hectares?.toFixed(2)} ha)</span></p>
                </div>
              </div>

              {/* Diagnosis Result */}
              <div className="border-2 rounded-lg p-5">
                <div className="flex items-start gap-4">
                  {getDeficiencyIcon(prescription.deficiency_type)}
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">Diagnosis</h3>
                    <div className="flex flex-wrap gap-2 mb-3">
                      <span className={cn(
                        'px-3 py-1 rounded-full text-sm font-medium border',
                        getDeficiencyColor(prescription.deficiency_type)
                      )}>
                        {prescription.deficiency_type === 'healthy' 
                          ? 'Healthy' 
                          : `${prescription.deficiency_type.charAt(0).toUpperCase() + prescription.deficiency_type.slice(1)} Deficiency`
                        }
                      </span>
                      {prescription.severity && prescription.deficiency_type !== 'healthy' && (
                        <span className={cn(
                          'px-3 py-1 rounded-full text-sm font-medium',
                          getSeverityColor(prescription.severity)
                        )}>
                          {prescription.severity.charAt(0).toUpperCase() + prescription.severity.slice(1)} Severity
                        </span>
                      )}
                    </div>
                    {prescription.confidence_score && (
                      <div className="mt-2">
                        <div className="flex items-center justify-between text-sm mb-1">
                          <span className="text-gray-600">Confidence</span>
                          <span className="font-medium">{(prescription.confidence_score * 100).toFixed(1)}%</span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className="bg-green-600 h-2 rounded-full transition-all duration-500"
                            style={{ width: `${prescription.confidence_score * 100}%` }}
                          />
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* Recommendations - Only show if not healthy */}
              {prescription.deficiency_type !== 'healthy' && (
                <>
                  {/* Fertilizer Recommendation */}
                  <div className="bg-linear-to-br from-green-50 to-emerald-50 border border-green-200 rounded-lg p-5">
                    <div className="flex items-center gap-2 mb-4">
                      <Droplet className="w-5 h-5 text-green-600" />
                      <h3 className="text-lg font-semibold text-gray-900">Recommended Treatment</h3>
                    </div>
                    <div className="space-y-3">
                      <div>
                        <p className="text-sm text-gray-600">Fertilizer Type</p>
                        <p className="text-lg font-semibold text-gray-900">{prescription.fertilizer_type || 'N/A'}</p>
                      </div>
                    </div>
                  </div>

                  {/* Calculation Breakdown */}
                  <div className="border border-gray-200 rounded-lg p-5">
                    <div className="flex items-center gap-2 mb-4">
                      <TrendingUp className="w-5 h-5 text-gray-600" />
                      <h3 className="text-lg font-semibold text-gray-900">Calculation Breakdown</h3>
                    </div>
                    <div className="space-y-3">
                      <div className="flex justify-between py-2 border-b border-gray-100">
                        <span className="text-gray-600">Field Area</span>
                        <span className="font-medium">{field.area_acres?.toFixed(2)} acres</span>
                      </div>
                      <div className="flex justify-between py-2 border-b border-gray-100">
                        <span className="text-gray-600">Application Rate</span>
                        <span className="font-medium">
                          {prescription.application_rate_per_acre?.toFixed(1) || 'N/A'} lbs/acre
                        </span>
                      </div>
                      <div className="flex justify-between py-2 border-b border-gray-100">
                        <span className="text-gray-600">Total Amount Needed</span>
                        <span className="font-semibold text-lg text-green-700">
                          {prescription.total_amount_needed?.toFixed(1) || 'N/A'} lbs
                        </span>
                      </div>
                      {prescription.estimated_cost && (
                        <div className="flex justify-between py-2 bg-gray-50 rounded px-3 mt-2">
                          <span className="text-gray-600">Estimated Cost</span>
                          <span className="font-semibold text-xl text-gray-900">
                            ${prescription.estimated_cost.toFixed(2)}
                          </span>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Application Instructions */}
                  {prescription.recommendations && (
                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-5">
                      <h3 className="font-semibold text-gray-900 mb-3">Application Instructions</h3>
                      <p className="text-sm text-gray-700 leading-relaxed whitespace-pre-line">
                        {prescription.recommendations}
                      </p>
                    </div>
                  )}
                </>
              )}

              {/* Healthy Status Message */}
              {prescription.deficiency_type === 'healthy' && (
                <div className="bg-green-50 border border-green-200 rounded-lg p-5">
                  <div className="flex items-start gap-3">
                    <CheckCircle className="w-6 h-6 text-green-600 mt-0.5 shrink-0" />
                    <div>
                      <h3 className="font-semibold text-green-900 mb-2">Field is Healthy!</h3>
                      <p className="text-sm text-green-700">
                        No nutrient deficiencies detected. Continue with regular maintenance and monitoring.
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* Action Buttons */}
              <div className="grid grid-cols-2 gap-3 pt-4 border-t border-gray-200">
                <Button
                  onClick={handleExportPDF}
                  variant="outline"
                  className="w-full"
                >
                  <Download size={18} className="mr-2" />
                  Export PDF
                </Button>
                <Button
                  onClick={handlePrint}
                  variant="outline"
                  className="w-full"
                >
                  <Printer size={18} className="mr-2" />
                  Print
                </Button>
              </div>

              {/* Timestamp */}
              <div className="text-center text-xs text-gray-500 pt-2">
                Generated on {new Date(prescription.created_at).toLocaleString()}
              </div>
            </>
          )}
        </div>
      </div>
    </>
  );
};

export default PrescriptionPanel;

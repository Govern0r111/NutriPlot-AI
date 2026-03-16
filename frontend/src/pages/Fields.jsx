import { useState, useEffect, useCallback, useRef } from 'react';
import { useToast } from '../context/ToastContext';
import { getFields, createField, deleteField } from '../services/fieldService';
import FieldImageUpload from '../components/fields/FieldImageUpload';
import FieldAnalysisPanel from '../components/fields/FieldAnalysisPanel';
import Sidebar from '../components/layout/Sidebar';

import ScanWizard from '../components/scans/ScanWizard';
import PrescriptionPanel from '../components/PrescriptionPanel';
import { Spinner } from '../components/ui/Spinner';
import { Plus, Upload, Trash2, ImageIcon, X, Leaf, Microscope, ClipboardList, Map } from 'lucide-react';

const CROP_TYPES = ['Wheat', 'Rice', 'Corn', 'Soybean', 'Cotton', 'Sugarcane', 'Vegetables', 'Fruits', 'Other'];

const Fields = () => {
  const { toast } = useToast();
  const toastRef = useRef(toast);

  useEffect(() => {
    toastRef.current = toast;
  }, [toast]);

  const [fields, setFields] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [deleteConfirm, setDeleteConfirm] = useState(null); // fieldId to confirm

  // Panel state
  const [scanWizardField, setScanWizardField] = useState(null);   // field object
  const [prescriptionField, setPrescriptionField] = useState(null); // field object
  const [analysisField, setAnalysisField] = useState(null);          // field object

  // New field form state
  const [imageFile, setImageFile] = useState(null);
  const [fieldName, setFieldName] = useState('');
  const [cropType, setCropType] = useState('');
  const [notes, setNotes] = useState('');

  const fetchFields = useCallback(async () => {
    try {
      setLoading(true);
      const response = await getFields({ page: 1, page_size: 100 });
      setFields(response.fields || response.items || response.data || []);
    } catch (error) {
      console.error('Failed to fetch fields:', error);
      toastRef.current.error('Failed to load fields. Please try again.');
      setFields([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void fetchFields();
  }, [fetchFields]);

  const openModal = () => {
    setImageFile(null);
    setFieldName('');
    setCropType('');
    setNotes('');
    setIsModalOpen(true);
  };

  const closeModal = () => {
    setIsModalOpen(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!fieldName.trim()) {
      toast.error('Field name is required.');
      return;
    }
    try {
      setSubmitting(true);
      const formData = new FormData();
      formData.append('name', fieldName.trim());
      if (cropType) formData.append('crop_type', cropType);
      if (notes.trim()) formData.append('description', notes.trim());
      if (imageFile) formData.append('field_image', imageFile);

      const created = await createField(formData);
      setFields((prev) => [created, ...prev]);
      toast.success('Field created successfully!');
      closeModal();
    } catch (error) {
      console.error('Failed to create field:', error);
      toast.error('Failed to create field. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (fieldId) => {
    try {
      await deleteField(fieldId);
      setFields((prev) => prev.filter((f) => f.id !== fieldId));
      toast.success('Field deleted.');
    } catch (error) {
      console.error('Failed to delete field:', error);
      toast.error('Failed to delete field.');
    } finally {
      setDeleteConfirm(null);
    }
  };

  const getCropBadgeColor = (crop) => {
    const colors = {
      wheat: 'bg-yellow-100 text-yellow-700',
      rice: 'bg-green-100 text-green-700',
      corn: 'bg-orange-100 text-orange-700',
      soybean: 'bg-lime-100 text-lime-700',
      cotton: 'bg-blue-100 text-blue-700',
      sugarcane: 'bg-teal-100 text-teal-700',
    };
    return colors[crop?.toLowerCase()] || 'bg-gray-100 text-gray-600';
  };

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      <Sidebar />

      <div className="flex-1 flex flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto">
          {loading ? (
            <div className="flex items-center justify-center h-full">
              <Spinner className="h-8 w-8 text-green-600" />
            </div>
          ) : (
            <div className="max-w-5xl mx-auto p-6 space-y-6">
              {/* Header */}
              <div className="flex items-center justify-between">
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">My Fields</h1>
                  <p className="text-sm text-gray-500 mt-0.5">
                    {fields.length} field{fields.length !== 1 ? 's' : ''} uploaded
                  </p>
                </div>
                <button
                  onClick={openModal}
                  className="flex items-center gap-2 px-4 py-2.5 bg-green-600 text-white text-sm font-medium rounded-xl hover:bg-green-700 transition-colors"
                >
                  <Upload className="h-4 w-4" />
                  Upload Field Image
                </button>
              </div>

              {/* Empty state */}
              {fields.length === 0 ? (
                <div className="bg-white rounded-xl shadow-sm p-14 flex flex-col items-center text-center">
                  <div className="p-4 bg-gray-100 rounded-full mb-4">
                    <ImageIcon className="h-8 w-8 text-gray-400" />
                  </div>
                  <h2 className="text-lg font-semibold text-gray-800 mb-1">No fields yet</h2>
                  <p className="text-sm text-gray-500 mb-6 max-w-xs">
                    Upload your first drone or satellite image to start monitoring plant health.
                  </p>
                  <button
                    onClick={openModal}
                    className="flex items-center gap-2 px-5 py-2.5 bg-green-600 text-white text-sm font-medium rounded-xl hover:bg-green-700 transition-colors"
                  >
                    <Upload className="h-4 w-4" />
                    Upload Field Image
                  </button>
                </div>
              ) : (
                /* Fields gallery grid */
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
                  {fields.map((field) => (
                    <div
                      key={field.id}
                      className="bg-white rounded-2xl shadow-sm overflow-hidden hover:shadow-md transition-shadow flex flex-col"
                    >
                      {/* Thumbnail */}
                      <div className="relative h-44 bg-gray-100 shrink-0">
                        {field.field_image_url || field.image_url ? (
                          <img
                            src={field.field_image_url || field.image_url}
                            alt={field.name}
                            className="w-full h-full object-cover"
                          />
                        ) : (
                          <div className="w-full h-full flex flex-col items-center justify-center gap-2">
                            <Leaf className="h-10 w-10 text-gray-300" />
                            <p className="text-xs text-gray-400">No image uploaded</p>
                          </div>
                        )}

                        {/* Crop badge overlay */}
                        {field.crop_type && (
                          <span
                            className={`absolute bottom-2 left-2 text-xs px-2 py-0.5 rounded-full font-medium shadow-sm ${
                              getCropBadgeColor(field.crop_type)
                            }`}
                          >
                            {field.crop_type}
                          </span>
                        )}

                        {/* Delete button */}
                        <button
                          onClick={() => setDeleteConfirm(field.id)}
                          className="absolute top-2 right-2 p-1.5 bg-white/90 rounded-full shadow hover:bg-red-50 transition-colors"
                          title="Delete field"
                        >
                          <Trash2 className="h-3.5 w-3.5 text-gray-500" />
                        </button>
                      </div>

                      {/* Info + Actions */}
                      <div className="p-3 flex flex-col gap-3 flex-1">
                        <div className="flex items-start justify-between gap-2">
                          <p className="text-sm font-semibold text-gray-800 leading-snug">{field.name}</p>
                          <span className="text-xs text-gray-400 shrink-0">
                            {field.created_at ? new Date(field.created_at).toLocaleDateString() : ''}
                          </span>
                        </div>

                        {/* Action buttons */}
                        <div className="flex gap-2 mt-auto">
                          <button
                            onClick={() => setScanWizardField(field)}
                            className="flex-1 flex items-center justify-center gap-1.5 py-2 rounded-xl bg-green-600 hover:bg-green-700 text-white text-xs font-semibold transition-colors"
                          >
                            <Microscope className="h-3.5 w-3.5" />
                            Scan Leaf
                          </button>
                          <button
                            onClick={() => setAnalysisField(field)}
                            className="flex-1 flex items-center justify-center gap-1.5 py-2 rounded-xl border border-green-200 bg-green-50 hover:bg-green-100 text-green-700 text-xs font-semibold transition-colors"
                          >
                            <Map className="h-3.5 w-3.5" />
                            Field Map
                          </button>
                          <button
                            onClick={() => setPrescriptionField(field)}
                            className="flex-1 flex items-center justify-center gap-1.5 py-2 rounded-xl border border-gray-200 bg-white hover:bg-gray-50 text-gray-700 text-xs font-semibold transition-colors"
                          >
                            <ClipboardList className="h-3.5 w-3.5" />
                            Results
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>


      </div>

      {/* Upload Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center">
          {/* Backdrop */}
          <div
            className="absolute inset-0 bg-black/50"
            onClick={closeModal}
          />

          {/* Panel */}
          <div className="relative bg-white w-full sm:max-w-lg sm:mx-4 sm:rounded-2xl rounded-t-2xl p-6 space-y-5 max-h-[90vh] overflow-y-auto">
            {/* Header */}
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-gray-900">Upload Field Image</h2>
              <button
                onClick={closeModal}
                className="p-1.5 rounded-lg hover:bg-gray-100 transition-colors"
              >
                <X className="h-5 w-5 text-gray-500" />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Image upload */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                  Field Image
                  <span className="ml-1 text-xs font-normal text-gray-400">(drone or satellite)</span>
                </label>
                <FieldImageUpload
                  value={imageFile}
                  onFileSelect={setImageFile}
                  onClear={() => setImageFile(null)}
                />
              </div>

              {/* Field name */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                  Field Name <span className="text-red-500">*</span>
                </label>
                <input
                  type="text"
                  value={fieldName}
                  onChange={(e) => setFieldName(e.target.value)}
                  placeholder="e.g. North Plot, Field A"
                  required
                  className="w-full px-3 py-2 rounded-xl border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                />
              </div>

              {/* Crop type */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                  Crop Type
                  <span className="ml-1 text-xs font-normal text-gray-400">(optional)</span>
                </label>
                <select
                  value={cropType}
                  onChange={(e) => setCropType(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent bg-white"
                >
                  <option value="">Select crop type…</option>
                  {CROP_TYPES.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>

              {/* Notes */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                  Notes
                  <span className="ml-1 text-xs font-normal text-gray-400">(optional)</span>
                </label>
                <textarea
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Any additional info about this field…"
                  rows={2}
                  className="w-full px-3 py-2 rounded-xl border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent resize-none"
                />
              </div>

              {/* Actions */}
              <div className="flex gap-3 pt-1">
                <button
                  type="button"
                  onClick={closeModal}
                  className="flex-1 px-4 py-2.5 text-sm font-medium text-gray-700 bg-gray-100 rounded-xl hover:bg-gray-200 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="flex-1 flex items-center justify-center gap-2 px-4 py-2.5 text-sm font-medium text-white bg-green-600 rounded-xl hover:bg-green-700 disabled:opacity-60 transition-colors"
                >
                  {submitting ? (
                    <>
                      <Spinner className="h-4 w-4" />
                      Saving…
                    </>
                  ) : (
                    <>
                      <Plus className="h-4 w-4" />
                      Create Field
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Scan Wizard — pre-filled with the clicked field */}
      <ScanWizard
        fields={fields}
        isOpen={!!scanWizardField}
        defaultFieldId={scanWizardField?.id ?? null}
        onClose={() => setScanWizardField(null)}
        onComplete={(scanData) => {
          const launchedFrom = scanWizardField;
          setScanWizardField(null);
          // Auto-open prescription if a deficiency was found
          if (
            scanData?.deficiency_detected &&
            scanData.deficiency_detected.toLowerCase() !== 'healthy' &&
            launchedFrom
          ) {
            setPrescriptionField(launchedFrom);
          }
        }}
      />

      {/* Field Analysis / Treatment Map panel */}
      <FieldAnalysisPanel
        field={analysisField}
        isOpen={!!analysisField}
        onClose={() => setAnalysisField(null)}
        onScanNow={() => {
          setScanWizardField(analysisField);
          setAnalysisField(null);
        }}
      />

      {/* Prescription / Results panel */}
      <PrescriptionPanel
        fieldId={prescriptionField?.id ?? null}
        isOpen={!!prescriptionField}
        onClose={() => setPrescriptionField(null)}
        onScanNow={() => {
          setScanWizardField(prescriptionField);
          setPrescriptionField(null);
        }}
      />

      {/* Delete confirmation dialog */}
      {deleteConfirm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          <div
            className="absolute inset-0 bg-black/50"
            onClick={() => setDeleteConfirm(null)}
          />
          <div className="relative bg-white rounded-2xl p-6 mx-4 max-w-sm w-full shadow-xl space-y-4">
            <h3 className="text-base font-semibold text-gray-900">Delete Field?</h3>
            <p className="text-sm text-gray-500">
              This will permanently delete the field and all associated scans. This cannot be undone.
            </p>
            <div className="flex gap-3">
              <button
                onClick={() => setDeleteConfirm(null)}
                className="flex-1 px-4 py-2.5 text-sm font-medium text-gray-700 bg-gray-100 rounded-xl hover:bg-gray-200 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={() => handleDelete(deleteConfirm)}
                className="flex-1 px-4 py-2.5 text-sm font-medium text-white bg-red-600 rounded-xl hover:bg-red-700 transition-colors"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Fields;

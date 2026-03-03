import { useState } from 'react';
import { X } from 'lucide-react';
import FieldImageStep from './FieldImageStep';
import LeafImageStep from './LeafImageStep';
import { createScan } from '../../services/scanService';
import { useToast } from '../../context/ToastContext';

/**
 * ScanWizard — full-screen modal that guides the user through a two-step scan upload.
 *
 * Props:
 *   fields        – array of existing field objects (may be empty)
 *   isOpen        – boolean
 *   onClose       – () => void
 *   onComplete    – (scanResult: Object) => void  (called on successful submit)
 *   defaultFieldId – string|null  when set, skips step 1 and pre-selects this field
 */
const ScanWizard = ({ fields = [], isOpen, onClose, onComplete, defaultFieldId = null }) => {
  const { toast } = useToast();
  const [step, setStep] = useState(defaultFieldId ? 2 : 1);
  const [fieldImage, setFieldImage] = useState(null);
  const [selectedFieldId, setSelectedFieldId] = useState(defaultFieldId ?? null);
  const [submitting, setSubmitting] = useState(false);

  if (!isOpen) return null;

  /* ── Step 1 callback ─────────────────────────────────────────────── */
  const handleStep1Continue = (imgFile, fieldId) => {
    setFieldImage(imgFile);
    setSelectedFieldId(fieldId);
    setStep(2);
  };

  /* ── Step 2 callback (submit or skip) ───────────────────────────── */
  const handleStep2Submit = async (leafImage) => {
    // If no leaf image provided, just close — backend requires an image
    if (!leafImage) {
      handleClose();
      return;
    }
    setSubmitting(true);
    try {
      const formData = new FormData();

      // Attach field image if user uploaded one
      if (fieldImage) {
        formData.append('field_image', fieldImage);
      }

      // Attach leaf image if user did not skip
      if (leafImage) {
        formData.append('image', leafImage); // backward-compatible key used by existing backend
      }

      // Attach field_id if user selected an existing field
      if (selectedFieldId) {
        formData.append('field_id', selectedFieldId);
      }

      const result = await createScan(formData);
      toast.success('Scan submitted successfully!');
      handleReset();
      onComplete?.(result);
    } catch (err) {
      console.error('Scan submission failed:', err);
      toast.error(err?.response?.data?.detail || 'Scan submission failed. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  /* ── Reset state when closing / completing ───────────────────────── */
  const handleReset = () => {
    setStep(defaultFieldId ? 2 : 1);
    setFieldImage(null);
    setSelectedFieldId(defaultFieldId ?? null);
    setSubmitting(false);
  };

  const handleClose = () => {
    handleReset();
    onClose();
  };

  /* ── Step indicator ──────────────────────────────────────────────── */
  const StepIndicator = () => (
    <div className="flex items-center gap-2 mb-6">
      {[1, 2].map((n) => (
        <div key={n} className="flex items-center gap-2">
          <div
            className={`w-7 h-7 rounded-full flex items-center justify-center text-sm font-semibold transition-colors ${
              step === n
                ? 'bg-green-600 text-white'
                : step > n
                ? 'bg-green-100 text-green-700'
                : 'bg-gray-100 text-gray-400'
            }`}
          >
            {step > n ? (
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path
                  fillRule="evenodd"
                  d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                  clipRule="evenodd"
                />
              </svg>
            ) : (
              n
            )}
          </div>
          <span
            className={`text-sm ${
              step === n ? 'font-medium text-gray-900' : 'text-gray-400'
            }`}
          >
            {n === 1 ? 'Choose Field' : 'Scan Leaf'}
          </span>
          {n < 2 && <div className="w-6 h-px bg-gray-200" />}
        </div>
      ))}
    </div>
  );

  // Resolve field name when launched from a field card
  const defaultField = defaultFieldId
    ? fields.find((f) => f.id === defaultFieldId)
    : null;

  return (
    /* Backdrop */
    <div
      className="fixed inset-0 z-50 flex items-end sm:items-center justify-center"
      aria-modal="true"
      role="dialog"
    >
      {/* Dimmed overlay */}
      <div
        className="absolute inset-0 bg-black/50 backdrop-blur-sm"
        onClick={handleClose}
      />

      {/* Panel */}
      <div className="relative w-full sm:max-w-lg bg-white rounded-t-2xl sm:rounded-2xl shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between px-5 pt-5 pb-0">
          <div>
            <h1 className="text-xl font-bold text-gray-900">
              {defaultFieldId ? 'Scan a Leaf' : 'New Scan'}
            </h1>
            {defaultField && (
              <p className="text-sm text-gray-500 mt-0.5">
                Field: <span className="font-medium text-gray-700">{defaultField.name}</span>
              </p>
            )}
          </div>
          <button
            onClick={handleClose}
            className="p-2 rounded-lg text-gray-500 hover:text-gray-700 hover:bg-gray-100 transition-colors"
            aria-label="Close"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Content */}
        <div className="px-5 pt-4 pb-6 overflow-y-auto max-h-[80vh]">
          {/* Only show the two-step indicator when user started a full scan */}
          {!defaultFieldId && <StepIndicator />}

          {step === 1 && (
            <FieldImageStep
              fields={fields}
              onContinue={handleStep1Continue}
            />
          )}

          {step === 2 && (
            <LeafImageStep
              onSubmit={handleStep2Submit}
              onBack={defaultFieldId ? handleClose : () => setStep(1)}
              onCancel={handleClose}
              submitting={submitting}
            />
          )}
        </div>
      </div>
    </div>
  );
};

export default ScanWizard;

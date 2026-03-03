import { useState, useRef } from 'react';
import { Leaf, X, AlertCircle } from 'lucide-react';
import { Button } from '../ui/Button';

const ACCEPTED_TYPES = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
const MAX_SIZE_MB = 10;
const MAX_SIZE_BYTES = MAX_SIZE_MB * 1024 * 1024;

/**
 * Step 2 of ScanWizard: optional leaf close-up for nutrient prescription.
 * Props:
 *   onSubmit   – (leafImage: File|null) => void   (null = skipped)
 *   onBack     – () => void
 *   submitting – boolean
 */
const LeafImageStep = ({ onSubmit, onBack, onCancel, submitting = false }) => {
  const [leafImage, setLeafImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const inputRef = useRef(null);

  const validate = (file) => {
    if (!ACCEPTED_TYPES.includes(file.type)) {
      return `Unsupported type "${file.type}". Use JPG, PNG, or WebP.`;
    }
    if (file.size > MAX_SIZE_BYTES) {
      return `File too large (${(file.size / 1024 / 1024).toFixed(1)} MB). Maximum is ${MAX_SIZE_MB} MB.`;
    }
    return null;
  };

  const handleFile = (file) => {
    setError(null);
    const err = validate(file);
    if (err) {
      setError(err);
      return;
    }
    setLeafImage(file);
    setPreview(URL.createObjectURL(file));
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragActive(false);
    const file = e.dataTransfer.files?.[0];
    if (file) handleFile(file);
  };

  const clearImage = () => {
    setLeafImage(null);
    if (preview) URL.revokeObjectURL(preview);
    setPreview(null);
    setError(null);
    if (inputRef.current) inputRef.current.value = '';
  };

  const handleSubmit = () => onSubmit(leafImage);
  const handleCancel = () => (onCancel ? onCancel() : onBack());

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">Scan a Leaf</h2>
        <p className="text-sm text-gray-500 mt-0.5">
          Take a close-up photo of a leaf from this area (10–30 cm away). The AI model
          detects the deficiency type and severity — this is what fills in your treatment map.
        </p>
      </div>

      {/* Preview when image is selected */}
      {leafImage ? (
        <div className="flex flex-col gap-3">
          <div className="relative rounded-xl overflow-hidden border border-gray-200">
            <img src={preview} alt="Leaf preview" className="w-full h-52 object-cover" />
            <button
              onClick={clearImage}
              className="absolute top-2 right-2 p-1.5 bg-black/50 hover:bg-black/70 rounded-full text-white transition-colors"
              aria-label="Remove image"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
          <p className="text-xs text-gray-500 truncate px-1">
            {leafImage.name} — {(leafImage.size / 1024 / 1024).toFixed(2)} MB
          </p>
        </div>
      ) : (
        /* Drop zone */
        <div
          onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
          onDragLeave={() => setDragActive(false)}
          onDrop={handleDrop}
          onClick={() => inputRef.current?.click()}
          className={`rounded-xl border-2 border-dashed p-8 flex flex-col items-center justify-center gap-3 cursor-pointer transition-colors select-none ${
            dragActive
              ? 'border-green-500 bg-green-50'
              : 'border-gray-200 bg-gray-50 hover:border-green-400 hover:bg-green-50/50'
          }`}
        >
          <div className="w-12 h-12 rounded-full bg-green-100 flex items-center justify-center">
            <Leaf className="h-6 w-6 text-green-600" />
          </div>
          <div className="text-center">
            <p className="font-medium text-gray-700">Upload a leaf image</p>
            <p className="text-xs text-gray-400 mt-1">
              Drag &amp; drop or click to browse — JPG, PNG, WebP up to {MAX_SIZE_MB} MB
            </p>
          </div>
          <input
            ref={inputRef}
            type="file"
            accept={ACCEPTED_TYPES.join(',')}
            className="hidden"
            onChange={(e) => { const f = e.target.files?.[0]; if (f) handleFile(f); }}
          />
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-start gap-2 p-3 rounded-lg bg-red-50 border border-red-200">
          <AlertCircle className="h-4 w-4 text-red-500 shrink-0 mt-0.5" />
          <p className="text-sm text-red-700">{error}</p>
        </div>
      )}

      {/* Tip */}
      {!leafImage && (
        <p className="text-xs text-gray-400 text-center">
          Scan leaves from multiple spots across the field to build an accurate treatment map.
        </p>
      )}

      {/* Action row */}
      <div className="flex gap-3">
        <Button
          variant="outline"
          onClick={onBack}
          disabled={submitting}
          className="flex-1"
        >
          Back
        </Button>

        {leafImage ? (
          <Button
            onClick={handleSubmit}
            disabled={submitting}
            className="flex-1"
          >
            {submitting ? 'Analysing…' : 'Submit Scan'}
          </Button>
        ) : (
          <Button
            variant="outline"
            onClick={handleCancel}
            disabled={submitting}
            className="flex-1 text-gray-600"
          >
            Cancel
          </Button>
        )}
      </div>
    </div>
  );
};

export default LeafImageStep;

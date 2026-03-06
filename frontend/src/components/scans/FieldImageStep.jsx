import { useState, useEffect } from 'react';
import FieldImageUpload from '../fields/FieldImageUpload';
import { MapPin, ChevronRight, ImageIcon } from 'lucide-react';
import { Button } from '../ui/Button';

/**
 * Step 1 of ScanWizard: upload a drone/satellite field image OR choose an existing field.
 * Props:
 *   fields         – array of existing field objects
 *   onContinue     – (fieldImage: File|null, selectedFieldId: string|null) => void
 */
const FieldImageStep = ({ fields = [], onContinue }) => {
  // Default to 'select' if existing fields exist, else 'upload'
  const [mode, setMode] = useState(fields.length > 0 ? 'select' : 'upload'); // 'select' | 'upload'
  const [fieldImage, setFieldImage] = useState(null);
  const [selectedFieldId, setSelectedFieldId] = useState(null);

  const hasExistingFields = fields.length > 0;

  const canContinue =
    mode === 'select' ? selectedFieldId !== null : fieldImage !== null;

  const handleContinue = () => {
    if (!canContinue) return;
    onContinue(
      mode === 'upload' ? fieldImage : null,
      mode === 'select' ? selectedFieldId : null
    );
  };

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">Choose a Field</h2>
        <p className="text-sm text-gray-500 mt-0.5">
          Select the field you are scanning today, or upload a background image for a new field.
        </p>
      </div>

      {/* Mode tabs — only shown when the user already has fields */}
      {hasExistingFields && (
        <div className="flex rounded-lg border border-gray-200 overflow-hidden text-sm font-medium">
          <button
            onClick={() => setMode('select')}
            className={`flex-1 py-2 transition-colors ${
              mode === 'select'
                ? 'bg-green-600 text-white'
                : 'bg-white text-gray-600 hover:bg-gray-50'
            }`}
          >
            My Fields
          </button>
          <button
            onClick={() => setMode('upload')}
            className={`flex-1 py-2 transition-colors border-l border-gray-200 ${
              mode === 'upload'
                ? 'bg-green-600 text-white'
                : 'bg-white text-gray-600 hover:bg-gray-50'
            }`}
          >
            New field image
          </button>
        </div>
      )}

      {/* Upload mode */}
      {mode === 'upload' && (
        <FieldImageUpload
          value={fieldImage}
          onFileSelect={setFieldImage}
          onClear={() => setFieldImage(null)}
        />
      )}

      {/* Select mode */}
      {mode === 'select' && (
        <div className="flex flex-col gap-2">
          {fields.map((field) => {
            const isSelected = selectedFieldId === field.id;
            const thumb = field.field_image_url || field.image_url;
            return (
              <button
                key={field.id}
                onClick={() => setSelectedFieldId(field.id)}
                className={`flex items-center gap-3 p-3 rounded-xl border text-left transition-colors ${
                  isSelected
                    ? 'border-green-500 bg-green-50'
                    : 'border-gray-200 bg-white hover:border-green-300 hover:bg-gray-50'
                }`}
              >
                {/* Thumbnail */}
                <div className="w-12 h-12 rounded-lg overflow-hidden shrink-0 bg-gray-100 flex items-center justify-center">
                  {thumb ? (
                    <img src={thumb} alt={field.name} className="w-full h-full object-cover" />
                  ) : (
                    <ImageIcon className="h-5 w-5 text-gray-400" />
                  )}
                </div>

                {/* Field info */}
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-900 truncate">{field.name}</p>
                  {field.crop_type && (
                    <p className="text-xs text-gray-500 mt-0.5">{field.crop_type}</p>
                  )}
                </div>

                {/* Selection indicator */}
                {isSelected && (
                  <div className="w-5 h-5 rounded-full bg-green-600 flex items-center justify-center shrink-0">
                    <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        fillRule="evenodd"
                        d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                        clipRule="evenodd"
                      />
                    </svg>
                  </div>
                )}
              </button>
            );
          })}
        </div>
      )}

      {/* Continue button */}
      <Button
        onClick={handleContinue}
        disabled={!canContinue}
        className="w-full"
      >
        Continue
        <ChevronRight className="h-4 w-4 ml-1" />
      </Button>
    </div>
  );
};

export default FieldImageStep;

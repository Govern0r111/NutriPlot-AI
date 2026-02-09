import { useState, useRef } from 'react';
import { Button } from '../ui/Button';
import { Camera, X, RotateCcw, Check } from 'lucide-react';

const CameraCapture = ({ onCapture, onCancel, maxFileSize = 10 * 1024 * 1024 }) => {
  const [capturedImage, setCapturedImage] = useState(null);
  const [error, setError] = useState('');
  const [previewUrl, setPreviewUrl] = useState(null);
  const fileInputRef = useRef(null);

  const validateFile = (file) => {
    // Check file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
    if (!validTypes.includes(file.type)) {
      setError('Invalid file type. Please upload JPEG or PNG images only.');
      return false;
    }

    // Check file size
    if (file.size > maxFileSize) {
      setError(`File size exceeds ${maxFileSize / (1024 * 1024)}MB limit.`);
      return false;
    }

    return true;
  };

  const handleFileSelect = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setError('');

    if (!validateFile(file)) {
      return;
    }

    // Create preview URL
    const reader = new FileReader();
    reader.onload = (event) => {
      setPreviewUrl(event.target.result);
      setCapturedImage(file);
    };
    reader.onerror = () => {
      setError('Failed to read image file.');
    };
    reader.readAsDataURL(file);
  };

  const handleCameraClick = () => {
    setError('');
    fileInputRef.current?.click();
  };

  const handleRetake = () => {
    setCapturedImage(null);
    setPreviewUrl(null);
    setError('');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleConfirm = () => {
    if (capturedImage && onCapture) {
      onCapture(capturedImage);
    }
  };

  const handleCancel = () => {
    handleRetake();
    if (onCancel) {
      onCancel();
    }
  };

  return (
    <div className="space-y-4">
      {/* Hidden file input */}
      <input
        ref={fileInputRef}
        type="file"
        accept="image/jpeg,image/jpg,image/png"
        capture="environment"
        onChange={handleFileSelect}
        className="hidden"
      />

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md text-sm">
          {error}
        </div>
      )}

      {!previewUrl ? (
        <div className="flex flex-col items-center justify-center p-8 border-2 border-dashed border-gray-300 rounded-lg bg-gray-50">
          <Camera className="h-16 w-16 text-gray-400 mb-4" />
          <p className="text-gray-600 mb-4 text-center">
            Take a photo of the crop leaf
          </p>
          <Button onClick={handleCameraClick}>
            <Camera className="h-5 w-5 mr-2" />
            Open Camera
          </Button>
          <p className="text-xs text-gray-500 mt-4">
            JPEG or PNG, max {maxFileSize / (1024 * 1024)}MB
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {/* Image Preview */}
          <div className="relative rounded-lg overflow-hidden border-2 border-gray-200">
            <img
              src={previewUrl}
              alt="Captured preview"
              className="w-full h-auto max-h-96 object-contain bg-gray-100"
            />
          </div>

          {/* Action Buttons */}
          <div className="flex gap-3">
            <Button
              variant="outline"
              onClick={handleRetake}
              className="flex-1"
            >
              <RotateCcw className="h-5 w-5 mr-2" />
              Retake
            </Button>
            <Button
              onClick={handleConfirm}
              className="flex-1"
            >
              <Check className="h-5 w-5 mr-2" />
              Confirm
            </Button>
          </div>

          <Button
            variant="ghost"
            onClick={handleCancel}
            className="w-full"
          >
            <X className="h-5 w-5 mr-2" />
            Cancel
          </Button>
        </div>
      )}
    </div>
  );
};

export default CameraCapture;

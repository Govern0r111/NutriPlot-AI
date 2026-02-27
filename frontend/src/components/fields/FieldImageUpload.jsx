import { useState, useRef, useCallback } from 'react';
import { Upload, X, ImageIcon, AlertCircle } from 'lucide-react';

const ACCEPTED_TYPES = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp', 'image/tiff', 'image/tif'];
const MAX_SIZE_MB = 50;
const MAX_SIZE_BYTES = MAX_SIZE_MB * 1024 * 1024;

const FieldImageUpload = ({ onFileSelect, onClear, value }) => {
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState('');
  const inputRef = useRef(null);

  const validate = (file) => {
    if (!ACCEPTED_TYPES.includes(file.type.toLowerCase())) {
      return 'Only JPG, PNG, WebP and TIFF images are supported.';
    }
    if (file.size > MAX_SIZE_BYTES) {
      return `File is too large. Maximum size is ${MAX_SIZE_MB} MB.`;
    }
    return null;
  };

  const handleFile = useCallback(
    (file) => {
      if (!file) return;
      const err = validate(file);
      if (err) {
        setError(err);
        return;
      }
      setError('');
      onFileSelect(file);
    },
    [onFileSelect]
  );

  const onInputChange = (e) => {
    if (e.target.files?.[0]) handleFile(e.target.files[0]);
  };

  const onDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files?.[0]) handleFile(e.dataTransfer.files[0]);
  };

  const onDragOver = (e) => {
    e.preventDefault();
    setDragActive(true);
  };

  const onDragLeave = (e) => {
    e.preventDefault();
    setDragActive(false);
  };

  const handleClear = () => {
    setError('');
    if (inputRef.current) inputRef.current.value = '';
    onClear?.();
  };

  const formatBytes = (bytes) => {
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  // Preview mode — file already selected
  if (value) {
    const previewUrl = URL.createObjectURL(value);
    return (
      <div className="space-y-2">
        <div className="relative rounded-xl overflow-hidden border border-gray-200 bg-gray-50">
          <img
            src={previewUrl}
            alt="Field preview"
            className="w-full h-52 object-cover"
          />
          <button
            type="button"
            onClick={handleClear}
            className="absolute top-2 right-2 p-1.5 bg-white rounded-full shadow hover:bg-red-50 transition-colors"
            title="Remove image"
          >
            <X className="h-4 w-4 text-gray-600" />
          </button>
        </div>
        <div className="flex items-center gap-2 text-xs text-gray-500">
          <ImageIcon className="h-3.5 w-3.5" />
          <span className="truncate font-medium">{value.name}</span>
          <span className="shrink-0 text-gray-400">({formatBytes(value.size)})</span>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <div
        className={`relative flex flex-col items-center justify-center rounded-xl border-2 border-dashed cursor-pointer transition-colors p-8 ${
          dragActive
            ? 'border-green-500 bg-green-50'
            : 'border-gray-300 bg-gray-50 hover:border-green-400 hover:bg-green-50/40'
        }`}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onDrop={onDrop}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".jpg,.jpeg,.png,.webp,.tiff,.tif"
          className="hidden"
          onChange={onInputChange}
        />
        <div className={`p-3 rounded-full mb-3 ${dragActive ? 'bg-green-100' : 'bg-gray-100'}`}>
          <Upload className={`h-6 w-6 ${dragActive ? 'text-green-600' : 'text-gray-400'}`} />
        </div>
        <p className="text-sm font-medium text-gray-700">
          {dragActive ? 'Drop image here' : 'Click or drag & drop your field image'}
        </p>
        <p className="text-xs text-gray-400 mt-1">
          JPG, PNG, WebP, TIFF — up to {MAX_SIZE_MB} MB
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 text-xs text-red-600 bg-red-50 rounded-lg px-3 py-2">
          <AlertCircle className="h-3.5 w-3.5 shrink-0" />
          {error}
        </div>
      )}
    </div>
  );
};

export default FieldImageUpload;

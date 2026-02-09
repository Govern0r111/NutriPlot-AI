import { useState } from 'react';
import { useToast } from '../../context/ToastContext';
import { compressImage, validateImage } from '../../utils/imageProcessing';
import { Button } from '../ui/Button';
import { Spinner } from '../ui/Spinner';
import { Upload, X, CheckCircle, AlertCircle } from 'lucide-react';
import axios from 'axios';

const ImageUpload = ({ 
  imageFile, 
  fieldId, 
  zoneId, 
  onUploadComplete, 
  onCancel,
  autoUpload = false 
}) => {
  const [uploading, setUploading] = useState(false);
  const [compressing, setCompressing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [compressionProgress, setCompressionProgress] = useState(0);
  const [uploadStatus, setUploadStatus] = useState(null); // 'success', 'error', null
  const [error, setError] = useState('');
  const [retryCount, setRetryCount] = useState(0);
  const { toast } = useToast();

  const MAX_RETRIES = 3;

  const handleUpload = async () => {
    if (!imageFile) {
      setError('No image file provided');
      return;
    }

    // Validate image
    const validation = validateImage(imageFile);
    if (!validation.valid) {
      setError(validation.error);
      toast.error(validation.error);
      return;
    }

    try {
      // Step 1: Compress image
      setCompressing(true);
      setError('');
      
      const compressedFile = await compressImage(
        imageFile,
        {},
        (progress) => setCompressionProgress(progress)
      );
      
      setCompressing(false);
      toast.success('Image compressed successfully');

      // Step 2: Upload to backend
      setUploading(true);
      const formData = new FormData();
      formData.append('image', compressedFile);
      formData.append('fieldId', fieldId);
      if (zoneId) {
        formData.append('zoneId', zoneId);
      }

      // TODO: Replace with actual API endpoint
      // const response = await axios.post(
      //   `${import.meta.env.VITE_API_URL}/scans/upload`,
      //   formData,
      //   {
      //     headers: {
      //       'Content-Type': 'multipart/form-data',
      //     },
      //     onUploadProgress: (progressEvent) => {
      //       const percentCompleted = Math.round(
      //         (progressEvent.loaded * 100) / progressEvent.total
      //       );
      //       setProgress(percentCompleted);
      //     },
      //   }
      // );

      // Mock upload with progress simulation
      await simulateUpload((prog) => setProgress(prog));

      setUploadStatus('success');
      toast.success('Image uploaded successfully');
      
      if (onUploadComplete) {
        // onUploadComplete(response.data);
        onUploadComplete({ 
          scanId: Date.now().toString(),
          status: 'processing',
          uploadedAt: new Date().toISOString()
        });
      }
    } catch (err) {
      console.error('Upload failed:', err);
      setUploadStatus('error');
      setError(err.message || 'Upload failed');
      
      // Retry logic
      if (retryCount < MAX_RETRIES) {
        toast.warning(`Upload failed. Retrying... (${retryCount + 1}/${MAX_RETRIES})`);
        setRetryCount(retryCount + 1);
        setTimeout(() => handleUpload(), 2000);
      } else {
        toast.error('Upload failed after multiple attempts. Please try again later.');
      }
    } finally {
      setUploading(false);
      setCompressing(false);
    }
  };

  // Simulate upload for demo purposes
  const simulateUpload = (onProgress) => {
    return new Promise((resolve) => {
      let progress = 0;
      const interval = setInterval(() => {
        progress += 10;
        onProgress(progress);
        if (progress >= 100) {
          clearInterval(interval);
          resolve();
        }
      }, 200);
    });
  };

  const handleRetry = () => {
    setError('');
    setUploadStatus(null);
    setProgress(0);
    setCompressionProgress(0);
    setRetryCount(0);
    handleUpload();
  };

  const handleCancelUpload = () => {
    setError('');
    setUploadStatus(null);
    setProgress(0);
    setCompressionProgress(0);
    if (onCancel) {
      onCancel();
    }
  };

  // Auto-upload when component mounts if enabled
  useState(() => {
    if (autoUpload && imageFile) {
      handleUpload();
    }
  }, [autoUpload, imageFile]);

  return (
    <div className="space-y-4">
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md text-sm flex items-start gap-2">
          <AlertCircle className="h-5 w-5 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {compressing && (
        <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
          <div className="flex items-center gap-3 mb-2">
            <Spinner size="sm" />
            <span className="text-sm font-medium text-gray-900">
              Compressing image...
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${compressionProgress}%` }}
            />
          </div>
          <div className="text-xs text-gray-600 mt-1">
            {compressionProgress}%
          </div>
        </div>
      )}

      {uploading && (
        <div className="bg-green-50 border border-green-200 rounded-md p-4">
          <div className="flex items-center gap-3 mb-2">
            <Spinner size="sm" />
            <span className="text-sm font-medium text-gray-900">
              Uploading image...
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-green-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
          <div className="text-xs text-gray-600 mt-1">
            {progress}%
          </div>
        </div>
      )}

      {uploadStatus === 'success' && (
        <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-md flex items-center gap-2">
          <CheckCircle className="h-5 w-5 shrink-0" />
          <span className="text-sm">
            Image uploaded successfully! Processing diagnosis...
          </span>
        </div>
      )}

      {uploadStatus === 'error' && (
        <div className="flex gap-3">
          <Button variant="outline" onClick={handleCancelUpload} className="flex-1">
            Cancel
          </Button>
          <Button onClick={handleRetry} className="flex-1">
            <Upload className="h-5 w-5 mr-2" />
            Retry Upload
          </Button>
        </div>
      )}

      {!uploadStatus && !uploading && !compressing && (
        <div className="flex gap-3">
          <Button variant="outline" onClick={handleCancelUpload} className="flex-1">
            <X className="h-5 w-5 mr-2" />
            Cancel
          </Button>
          <Button onClick={handleUpload} className="flex-1">
            <Upload className="h-5 w-5 mr-2" />
            Upload Image
          </Button>
        </div>
      )}

      {retryCount > 0 && retryCount < MAX_RETRIES && (
        <div className="text-xs text-gray-500 text-center">
          Retry attempt {retryCount} of {MAX_RETRIES}
        </div>
      )}
    </div>
  );
};

export default ImageUpload;

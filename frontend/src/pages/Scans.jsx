import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import Sidebar from '../components/layout/Sidebar';
import BottomNav from '../components/layout/BottomNav';
import CameraCapture from '../components/camera/CameraCapture';
import ImageUpload from '../components/camera/ImageUpload';
import { Modal } from '../components/ui/Modal';
import { Button } from '../components/ui/Button';
import { Spinner } from '../components/ui/Spinner';
import { Camera, MapPin, Calendar, CheckCircle, Clock, AlertCircle } from 'lucide-react';
import { format } from 'date-fns';

const Scans = () => {
  const { user } = useAuth();
  const { toast } = useToast();
  
  const [fields, setFields] = useState([]);
  const [selectedField, setSelectedField] = useState(null);
  const [scans, setScans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isCameraOpen, setIsCameraOpen] = useState(false);
  const [capturedImage, setCapturedImage] = useState(null);
  const [showUploadModal, setShowUploadModal] = useState(false);

  useEffect(() => {
    fetchFields();
  }, []);

  useEffect(() => {
    if (selectedField) {
      fetchScans(selectedField.id);
    }
  }, [selectedField]);

  const fetchFields = async () => {
    try {
      setLoading(true);
      // TODO: Replace with actual API call
      const mockFields = JSON.parse(localStorage.getItem('mockFields') || '[]');
      setFields(mockFields);
      
      if (mockFields.length > 0) {
        setSelectedField(mockFields[0]);
      }
    } catch (error) {
      console.error('Failed to fetch fields:', error);
      toast.error('Failed to load fields');
    } finally {
      setLoading(false);
    }
  };

  const fetchScans = async (fieldId) => {
    try {
      // TODO: Replace with actual API call
      const mockScans = JSON.parse(localStorage.getItem(`scans_${fieldId}`) || '[]');
      setScans(mockScans);
    } catch (error) {
      console.error('Failed to fetch scans:', error);
      toast.error('Failed to load scans');
    }
  };

  const handleCameraOpen = () => {
    if (!selectedField) {
      toast.warning('Please select a field first');
      return;
    }
    setIsCameraOpen(true);
  };

  const handleImageCapture = (imageFile) => {
    setCapturedImage(imageFile);
    setIsCameraOpen(false);
    setShowUploadModal(true);
  };

  const handleUploadComplete = (scanData) => {
    const newScan = {
      id: scanData.scanId,
      fieldId: selectedField.id,
      fieldName: selectedField.name,
      status: scanData.status,
      image: URL.createObjectURL(capturedImage),
      createdAt: scanData.uploadedAt,
      diagnosis: null,
      confidence: null
    };

    const updatedScans = [newScan, ...scans];
    setScans(updatedScans);
    
    // Save to localStorage
    localStorage.setItem(`scans_${selectedField.id}`, JSON.stringify(updatedScans));
    
    // Update field scan count
    const updatedFields = fields.map(f => 
      f.id === selectedField.id 
        ? { ...f, scanCount: (f.scanCount || 0) + 1, lastScanDate: new Date().toISOString() }
        : f
    );
    setFields(updatedFields);
    localStorage.setItem('mockFields', JSON.stringify(updatedFields));
    
    setShowUploadModal(false);
    setCapturedImage(null);
    toast.success('Scan created! Diagnosis will be available shortly.');
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'processing':
        return <Clock className="h-5 w-5 text-yellow-600" />;
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-600" />;
      case 'error':
        return <AlertCircle className="h-5 w-5 text-red-600" />;
      default:
        return <Clock className="h-5 w-5 text-gray-400" />;
    }
  };

  const getStatusBadge = (status) => {
    const badges = {
      processing: 'bg-yellow-100 text-yellow-800',
      completed: 'bg-green-100 text-green-800',
      error: 'bg-red-100 text-red-800'
    };
    return `px-2 py-1 rounded-full text-xs font-medium ${badges[status] || 'bg-gray-100 text-gray-800'}`;
  };

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <Spinner size="lg" />
      </div>
    );
  }

  if (fields.length === 0) {
    return (
      <div className="flex h-screen bg-gray-50">
        <div className="hidden lg:block">
          <Sidebar />
        </div>
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <MapPin className="mx-auto h-16 w-16 text-gray-400" />
            <h2 className="mt-4 text-xl font-semibold text-gray-900">No fields found</h2>
            <p className="mt-2 text-gray-600">Create a field first to start scanning</p>
            <Button className="mt-4" onClick={() => window.location.href = '/fields'}>
              Go to Fields
            </Button>
          </div>
        </div>
        <div className="lg:hidden">
          <BottomNav />
        </div>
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
              <h1 className="text-2xl font-bold text-gray-900">Leaf Scans</h1>
              <p className="text-sm text-gray-600">Capture and analyze crop health</p>
            </div>
            <Button onClick={handleCameraOpen}>
              <Camera className="h-5 w-5 mr-2" />
              New Scan
            </Button>
          </div>

          {/* Field Selector */}
          <div className="flex gap-2 overflow-x-auto pb-2">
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
        </div>

        {/* Scans Grid */}
        <div className="flex-1 overflow-auto p-4 sm:p-6">
          {scans.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full">
              <Camera className="h-16 w-16 text-gray-400 mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No scans yet</h3>
              <p className="text-gray-600 mb-4">Start by capturing a leaf image</p>
              <Button onClick={handleCameraOpen}>
                <Camera className="h-5 w-5 mr-2" />
                Take First Scan
              </Button>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {scans.map((scan) => (
                <div
                  key={scan.id}
                  className="bg-white rounded-lg shadow-sm overflow-hidden hover:shadow-md transition-shadow"
                >
                  <div className="aspect-square bg-gray-100">
                    <img
                      src={scan.image}
                      alt="Leaf scan"
                      className="w-full h-full object-cover"
                    />
                  </div>
                  <div className="p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      {getStatusIcon(scan.status)}
                      <span className={getStatusBadge(scan.status)}>
                        {scan.status}
                      </span>
                    </div>
                    
                    {scan.diagnosis && (
                      <div>
                        <div className="text-sm font-medium text-gray-900">
                          {scan.diagnosis}
                        </div>
                        {scan.confidence && (
                          <div className="text-xs text-gray-500">
                            Confidence: {scan.confidence}%
                          </div>
                        )}
                      </div>
                    )}

                    <div className="flex items-center gap-2 text-xs text-gray-500">
                      <Calendar className="h-3 w-3" />
                      <span>{format(new Date(scan.createdAt), 'MMM d, yyyy HH:mm')}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Camera Modal */}
      <Modal
        isOpen={isCameraOpen}
        onClose={() => setIsCameraOpen(false)}
        title="Capture Leaf Image"
      >
        <CameraCapture
          onCapture={handleImageCapture}
          onCancel={() => setIsCameraOpen(false)}
        />
      </Modal>

      {/* Upload Modal */}
      <Modal
        isOpen={showUploadModal}
        onClose={() => {
          setShowUploadModal(false);
          setCapturedImage(null);
        }}
        title="Upload Scan"
      >
        {capturedImage && (
          <div className="space-y-4">
            <div className="rounded-lg overflow-hidden border">
              <img
                src={URL.createObjectURL(capturedImage)}
                alt="Captured"
                className="w-full h-auto"
              />
            </div>
            <ImageUpload
              imageFile={capturedImage}
              fieldId={selectedField?.id}
              onUploadComplete={handleUploadComplete}
              onCancel={() => {
                setShowUploadModal(false);
                setCapturedImage(null);
              }}
            />
          </div>
        )}
      </Modal>

      {/* Mobile Bottom Navigation */}
      <div className="lg:hidden">
        <BottomNav />
      </div>
    </div>
  );
};

export default Scans;

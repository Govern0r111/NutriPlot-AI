import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { getFields } from '../services/fieldService';
import { getScans, deleteScan } from '../services/scanService';
import Sidebar from '../components/layout/Sidebar';
import BottomNav from '../components/layout/BottomNav';
import CameraCapture from '../components/camera/CameraCapture';
import ImageUpload from '../components/camera/ImageUpload';
import ZoneManager from '../components/map/ZoneManager';
import { Modal } from '../components/ui/Modal';
import { Button } from '../components/ui/Button';
import { Spinner } from '../components/ui/Spinner';
import { Camera, MapPin, Calendar, CheckCircle, Clock, AlertCircle, Map, List } from 'lucide-react';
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
  const [view, setView] = useState('list'); // 'list' or 'map'
  const [selectedZone, setSelectedZone] = useState(null); // Zone for capture
  const pollingInterval = useRef(null);

  useEffect(() => {
    fetchFields();
  }, []);

  useEffect(() => {
    if (selectedField) {
      fetchScans(selectedField.id);
    }
  }, [selectedField]);

  // Start polling for scan updates when scans are processing
  useEffect(() => {
    const hasProcessingScans = scans.some(scan => scan.status === 'processing');
    
    if (hasProcessingScans && selectedField) {
      // Poll every 5 seconds
      pollingInterval.current = setInterval(() => {
        fetchScans(selectedField.id);
      }, 5000);
    } else {
      // Clear polling if no processing scans
      if (pollingInterval.current) {
        clearInterval(pollingInterval.current);
        pollingInterval.current = null;
      }
    }

    // Cleanup on unmount
    return () => {
      if (pollingInterval.current) {
        clearInterval(pollingInterval.current);
      }
    };
  }, [scans, selectedField]);

  const fetchFields = async () => {
    try {
      setLoading(true);
      const response = await getFields({ page: 1, page_size: 100 });
      const fieldsList = response.items || [];
      setFields(fieldsList);
      
      if (fieldsList.length > 0) {
        setSelectedField(fieldsList[0]);
      }
    } catch (error) {
      console.error('Failed to fetch fields:', error);
      toast.error('Failed to load fields. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const fetchScans = async (fieldId) => {
    try {
      const response = await getScans(fieldId, { page: 1, page_size: 50 });
      setScans(response.items || []);
    } catch (error) {
      console.error('Failed to fetch scans:', error);
      toast.error('Failed to load scans');
    }
  };

  // Transform scans to zones format for ZoneManager
  const transformScansToZones = () => {
    return scans
      .filter(scan => scan.latitude && scan.longitude) // Only scans with location
      .map(scan => ({
        id: scan.id,
        latitude: scan.latitude,
        longitude: scan.longitude,
        status: getZoneStatusFromScan(scan),
        diagnosis: scan.deficiency_detected,
        confidence_score: scan.confidence_score,
        createdAt: scan.created_at
      }));
  };

  // Determine zone status based on scan data
  const getZoneStatusFromScan = (scan) => {
    if (scan.status === 'processing') return 'processing';
    if (!scan.deficiency_detected) return 'no_scan';
    if (scan.deficiency_detected.toLowerCase() === 'healthy') return 'healthy';
    return 'deficiency';
  };

  // Handle zone creation (camera capture at specific location)
  const handleZoneCreate = async (lat, lng) => {
    setSelectedZone({ latitude: lat, longitude: lng });
    setIsCameraOpen(true);
    toast.info('Zone marked! Now capture a leaf image.');
  };

  // Handle zone deletion
  const handleZoneDelete = async (zoneId) => {
    try {
      await deleteScan(zoneId);
      await fetchScans(selectedField.id);
      toast.success('Scan deleted successfully');
    } catch (error) {
      console.error('Error deleting scan:', error);
      toast.error('Failed to delete scan');
      throw error;
    }
  };

  const handleCameraOpen = () => {
    if (!selectedField) {
      toast.warning('Please select a field first');
      return;
    }
    // Clear selected zone if opening camera manually (not from zone pin)
    setSelectedZone(null);
    setIsCameraOpen(true);
  };

  const handleImageCapture = (imageFile) => {
    setCapturedImage(imageFile);
    setIsCameraOpen(false);
    setShowUploadModal(true);
  };

  const handleUploadComplete = (scanData) => {
    // Refresh scans list to include new scan
    if (selectedField) {
      fetchScans(selectedField.id);
    }
    
    // Refresh fields list to update scan counts
    fetchFields();
    
    // Close modal and clear state
    setShowUploadModal(false);
    setCapturedImage(null);
    setSelectedZone(null);
    
    // Show diagnosis result if available
    if (scanData.deficiency_detected) {
      const isHealthy = scanData.deficiency_detected.toLowerCase() === 'healthy';
      const message = isHealthy 
        ? 'Scan complete! Plant is healthy.' 
        : `Scan complete! Detected: ${scanData.deficiency_detected}`;
      toast.success(message);
    } else {
      toast.success('Scan uploaded! Diagnosis will be available shortly.');
    }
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
            <div className="flex gap-2">
              {/* View Toggle */}
              <div className="hidden sm:flex gap-1 bg-gray-100 rounded-lg p-1">
                <button
                  onClick={() => setView('list')}
                  className={`px-3 py-1.5 rounded text-sm font-medium transition-colors ${
                    view === 'list'
                      ? 'bg-white text-gray-900 shadow-sm'
                      : 'text-gray-600 hover:text-gray-900'
                  }`}
                >
                  <List className="h-4 w-4" />
                </button>
                <button
                  onClick={() => setView('map')}
                  className={`px-3 py-1.5 rounded text-sm font-medium transition-colors ${
                    view === 'map'
                      ? 'bg-white text-gray-900 shadow-sm'
                      : 'text-gray-600 hover:text-gray-900'
                  }`}
                >
                  <Map className="h-4 w-4" />
                </button>
              </div>
              
              {/* New Scan Button */}
              <Button onClick={handleCameraOpen}>
                <Camera className="h-5 w-5 mr-2" />
                New Scan
              </Button>
            </div>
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

        {/* Scans Grid or Map View */}
        <div className="flex-1 overflow-auto p-4 sm:p-6">
          {view === 'map' && selectedField ? (
            // Map View with ZoneManager
            <div className="h-full">
              <ZoneManager
                field={selectedField}
                zones={transformScansToZones()}
                onZoneCreate={handleZoneCreate}
                onZoneDelete={handleZoneDelete}
              />
            </div>
          ) : scans.length === 0 ? (
            // Empty state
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
            // List view with grid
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
          setSelectedZone(null);
        }}
        title="Upload Scan"
      >
        {capturedImage && (
          <div className="space-y-4">
            {selectedZone && (
              <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg text-sm">
                <div className="font-medium text-blue-900 mb-1">Zone Location</div>
                <div className="text-blue-700">
                  📍 {selectedZone.latitude.toFixed(6)}, {selectedZone.longitude.toFixed(6)}
                </div>
              </div>
            )}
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
              zoneCoordinates={selectedZone}
              onUploadComplete={handleUploadComplete}
              onCancel={() => {
                setShowUploadModal(false);
                setCapturedImage(null);
                setSelectedZone(null);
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

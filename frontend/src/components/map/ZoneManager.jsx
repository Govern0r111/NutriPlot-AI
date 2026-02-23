import { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Polygon, Popup, useMapEvents } from 'react-leaflet';
import * as turf from '@turf/turf';
import L from 'leaflet';
import { useToast } from '../../context/ToastContext';
import { Button } from '../ui/Button';
import { MapPin, Trash2, Circle } from 'lucide-react';
import 'leaflet/dist/leaflet.css';

// Custom marker icons based on zone status
const createMarkerIcon = (status) => {
  const colors = {
    'no_scan': '#9ca3af',      // Gray - no image captured
    'processing': '#eab308',    // Yellow - analyzing
    'healthy': '#16a34a',       // Green - healthy diagnosis
    'deficiency': '#dc2626',    // Red - deficiency detected
    'pending': '#3b82f6'        // Blue - pending pin (not yet scanned)
  };

  const color = colors[status] || colors['no_scan'];

  return L.divIcon({
    className: 'custom-marker',
    html: `
      <div style="
        background-color: ${color};
        width: 24px;
        height: 24px;
        border-radius: 50%;
        border: 3px solid white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3);
        position: relative;
        transform: translate(-50%, -50%);
      ">
        <div style="
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          width: 8px;
          height: 8px;
          background-color: white;
          border-radius: 50%;
        "></div>
      </div>
    `,
    iconSize: [24, 24],
    iconAnchor: [12, 12],
    popupAnchor: [0, -12]
  });
};

// Component to handle map clicks for dropping pins
function MapClickHandler({ onMapClick, isDropPinMode, fieldBoundary }) {
  useMapEvents({
    click(e) {
      if (isDropPinMode && fieldBoundary) {
        onMapClick(e.latlng);
      }
    }
  });
  return null;
}

const ZoneManager = ({ 
  field,              // Field object with boundary GeoJSON
  zones = [],         // Array of existing zones/scans with {id, latitude, longitude, status}
  onZoneCreate,       // Callback when new zone is created (lat, lng)
  onZoneDelete,       // Callback when zone is deleted (zoneId)
  readOnly = false    // If true, disable pin dropping and deletion
}) => {
  const { toast } = useToast();
  const [isDropPinMode, setIsDropPinMode] = useState(false);
  const [pendingPins, setPendingPins] = useState([]);
  const [mapCenter, setMapCenter] = useState([20.5937, 78.9629]); // Default center

  // Calculate map center from field boundary
  useEffect(() => {
    if (field?.boundary?.coordinates?.[0]) {
      try {
        const polygon = turf.polygon(field.boundary.coordinates);
        const center = turf.center(polygon);
        setMapCenter([center.geometry.coordinates[1], center.geometry.coordinates[0]]);
      } catch (error) {
        console.error('Error calculating field center:', error);
      }
    }
  }, [field]);

  // Validate if point is within field boundary
  const isPointInField = (lat, lng) => {
    if (!field?.boundary?.coordinates) {
      return false;
    }

    try {
      const point = turf.point([lng, lat]);
      const polygon = turf.polygon(field.boundary.coordinates);
      return turf.booleanPointInPolygon(point, polygon);
    } catch (error) {
      console.error('Error validating point:', error);
      return false;
    }
  };

  // Handle map click to drop pin
  const handleMapClick = (latlng) => {
    const { lat, lng } = latlng;

    // Validate pin is within field
    if (!isPointInField(lat, lng)) {
      toast.error('Pin must be placed within field boundary');
      return;
    }

    // Create pending pin
    const newPin = {
      id: `pending_${Date.now()}`,
      latitude: lat,
      longitude: lng,
      status: 'pending',
      isPending: true
    };

    setPendingPins([...pendingPins, newPin]);
    toast.success('Pin dropped! Confirm to create zone.');
  };

  // Confirm and create zone
  const handleConfirmPin = async (pin) => {
    try {
      await onZoneCreate(pin.latitude, pin.longitude);
      // Remove from pending
      setPendingPins(pendingPins.filter(p => p.id !== pin.id));
      setIsDropPinMode(false);
    } catch (error) {
      console.error('Error creating zone:', error);
      toast.error('Failed to create zone');
    }
  };

  // Cancel pending pin
  const handleCancelPin = (pinId) => {
    setPendingPins(pendingPins.filter(p => p.id !== pinId));
    if (pendingPins.length <= 1) {
      setIsDropPinMode(false);
    }
  };

  // Delete existing zone
  const handleDeleteZone = async (zoneId) => {
    if (window.confirm('Are you sure you want to delete this zone?')) {
      try {
        await onZoneDelete(zoneId);
        toast.success('Zone deleted successfully');
      } catch (error) {
        console.error('Error deleting zone:', error);
        toast.error('Failed to delete zone');
      }
    }
  };

  // Toggle pin drop mode
  const toggleDropPinMode = () => {
    setIsDropPinMode(!isDropPinMode);
    if (isDropPinMode) {
      // Clear pending pins when exiting mode
      setPendingPins([]);
    }
  };

  // Get status color and label
  const getStatusInfo = (status) => {
    const statusMap = {
      'no_scan': { color: 'bg-gray-500', label: 'No Scan' },
      'processing': { color: 'bg-yellow-500', label: 'Processing' },
      'healthy': { color: 'bg-green-600', label: 'Healthy' },
      'deficiency': { color: 'bg-red-600', label: 'Deficiency' },
      'pending': { color: 'bg-blue-500', label: 'Pending' }
    };
    return statusMap[status] || statusMap['no_scan'];
  };

  // Convert field boundary to Leaflet polygon format
  const getPolygonPositions = () => {
    if (!field?.boundary?.coordinates?.[0]) return [];
    return field.boundary.coordinates[0].map(coord => [coord[1], coord[0]]); // [lat, lng]
  };

  const allZones = [...zones, ...pendingPins];

  return (
    <div className="flex flex-col lg:flex-row gap-4 h-full">
      {/* Map Section */}
      <div className="flex-1 relative">
        {/* Controls */}
        {!readOnly && (
          <div className="absolute top-4 left-4 z-1000 bg-white rounded-lg shadow-lg p-2">
            <Button
              onClick={toggleDropPinMode}
              variant={isDropPinMode ? 'primary' : 'outline'}
              size="sm"
              className="whitespace-nowrap"
            >
              <MapPin className="h-4 w-4 mr-2" />
              {isDropPinMode ? 'Exit Pin Mode' : 'Drop Pin'}
            </Button>
          </div>
        )}

        {/* Instructions */}
        {isDropPinMode && (
          <div className="absolute top-4 left-1/2 transform -translate-x-1/2 z-1000 bg-blue-100 border border-blue-400 text-blue-700 px-4 py-2 rounded-md shadow-lg max-w-md text-center">
           Click anywhere within the field boundary to drop a pin
          </div>
        )}

        {/* Map */}
        <MapContainer
          center={mapCenter}
          zoom={16}
          className="w-full h-full rounded-lg"
          style={{ minHeight: '500px' }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          {/* Map click handler */}
          <MapClickHandler
            onMapClick={handleMapClick}
            isDropPinMode={isDropPinMode}
            fieldBoundary={field?.boundary}
          />

          {/* Field boundary */}
          {field?.boundary && (
            <Polygon
              positions={getPolygonPositions()}
              pathOptions={{
                color: '#16a34a',
                fillColor: '#16a34a',
                fillOpacity: 0.1,
                weight: 2
              }}
            />
          )}

          {/* Zone markers */}
          {allZones.map((zone) => (
            <Marker
              key={zone.id}
              position={[zone.latitude, zone.longitude]}
              icon={createMarkerIcon(zone.status)}
            >
              <Popup>
                <div className="p-2">
                  <div className="font-semibold mb-2">
                    {zone.isPending ? 'New Pin' : `Zone ${zone.id.slice(0, 8)}`}
                  </div>
                  <div className="text-sm text-gray-600 mb-2">
                    Status: <span className={`font-medium ${getStatusInfo(zone.status).color.replace('bg-', 'text-')}`}>
                      {getStatusInfo(zone.status).label}
                    </span>
                  </div>
                  <div className="text-xs text-gray-500 mb-3">
                    {zone.latitude.toFixed(6)}, {zone.longitude.toFixed(6)}
                  </div>
                  {zone.isPending ? (
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        onClick={() => handleConfirmPin(zone)}
                      >
                        Confirm
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => handleCancelPin(zone.id)}
                      >
                        Cancel
                      </Button>
                    </div>
                  ) : (
                    !readOnly && (
                      <Button
                        size="sm"
                        variant="destructive"
                        onClick={() => handleDeleteZone(zone.id)}
                      >
                        <Trash2 className="h-3 w-3 mr-1" />
                        Delete
                      </Button>
                    )
                  )}
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>

      {/* Zone List Section */}
      <div className="w-full lg:w-80 bg-white rounded-lg shadow-lg p-4">
        <h3 className="text-lg font-semibold mb-4">
          Zones ({allZones.length})
        </h3>

        {/* Legend */}
        <div className="mb-4 p-3 bg-gray-50 rounded-lg">
          <div className="text-sm font-medium text-gray-700 mb-2">Status Legend:</div>
          <div className="space-y-2 text-sm">
            <div className="flex items-center gap-2">
              <Circle className="h-3 w-3 fill-gray-500 text-gray-500" />
              <span className="text-gray-600">No Scan</span>
            </div>
            <div className="flex items-center gap-2">
              <Circle className="h-3 w-3 fill-yellow-500 text-yellow-500" />
              <span className="text-gray-600">Processing</span>
            </div>
            <div className="flex items-center gap-2">
              <Circle className="h-3 w-3 fill-green-600 text-green-600" />
              <span className="text-gray-600">Healthy</span>
            </div>
            <div className="flex items-center gap-2">
              <Circle className="h-3 w-3 fill-red-600 text-red-600" />
              <span className="text-gray-600">Deficiency</span>
            </div>
            <div className="flex items-center gap-2">
              <Circle className="h-3 w-3 fill-blue-500 text-blue-500" />
              <span className="text-gray-600">Pending</span>
            </div>
          </div>
        </div>

        {/* Zone list */}
        <div className="space-y-2 max-h-125 overflow-y-auto">
          {allZones.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <MapPin className="h-12 w-12 mx-auto mb-2 opacity-50" />
              <p>No zones yet</p>
              <p className="text-sm mt-1">Click "Drop Pin" to add zones</p>
            </div>
          ) : (
            allZones.map((zone) => (
              <div
                key={zone.id}
                className="p-3 border rounded-lg hover:bg-gray-50 transition-colors"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <Circle
                        className={`h-3 w-3 fill-current ${getStatusInfo(zone.status).color.replace('bg-', 'text-')}`}
                      />
                      <span className="font-medium text-sm">
                        {zone.isPending ? 'New Pin' : `Zone ${zone.id.slice(0, 8)}`}
                      </span>
                    </div>
                    <div className="text-xs text-gray-500">
                      {zone.latitude.toFixed(6)}, {zone.longitude.toFixed(6)}
                    </div>
                    {zone.diagnosis && (
                      <div className="text-xs text-gray-700 mt-1">
                        {zone.diagnosis}
                      </div>
                    )}
                  </div>
                  {!readOnly && !zone.isPending && (
                    <button
                      onClick={() => handleDeleteZone(zone.id)}
                      className="text-red-600 hover:text-red-800 p-1"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  )}
                  {zone.isPending && (
                    <div className="flex gap-1">
                      <button
                        onClick={() => handleConfirmPin(zone)}
                        className="text-green-600 hover:text-green-800 text-xs px-2 py-1"
                      >
                        ✓
                      </button>
                      <button
                        onClick={() => handleCancelPin(zone.id)}
                        className="text-gray-600 hover:text-gray-800 text-xs px-2 py-1"
                      >
                        ✕
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default ZoneManager;

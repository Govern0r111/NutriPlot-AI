import { useEffect, useRef, useState } from 'react';
import { MapContainer, TileLayer, FeatureGroup, useMap } from 'react-leaflet';
import { EditControl } from 'react-leaflet-draw';
import * as turf from '@turf/turf';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import 'leaflet-draw/dist/leaflet.draw.css';

// Fix for default marker icons in Leaflet
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
});

// Component to handle map centering on user location (optional)
function LocationControl({ onLocationFound, onLocationError }) {
  const map = useMap();

  useEffect(() => {
    // Try to get user location, but don't fail if unavailable
    map.locate({ setView: false, maxZoom: 16, timeout: 5000 });

    const handleLocationFound = (e) => {
      onLocationFound(e.latlng);
      map.setView(e.latlng, 16);
    };

    const handleLocationError = (e) => {
      // Silently fail - map will use default center
      onLocationError(e.message);
      console.log('Location not available, using default center');
    };

    map.on('locationfound', handleLocationFound);
    map.on('locationerror', handleLocationError);

    return () => {
      map.off('locationfound', handleLocationFound);
      map.off('locationerror', handleLocationError);
    };
  }, [map, onLocationFound, onLocationError]);

  return null;
}

const FieldMap = ({ 
  onFieldDrawn, 
  existingFields: _existingFields = [],
  selectedFieldId: _selectedFieldId = null,
  onFieldClick: _onFieldClick = null,
  unitPreference = 'acres' // 'acres', 'hectares', or 'sqm'
}) => {
  const [center, setCenter] = useState([20.5937, 78.9629]); // Default: Center of India
  const [locationError, setLocationError] = useState('');
  const [drawnArea, setDrawnArea] = useState(null);
  const featureGroupRef = useRef(null);

  const handleLocationFound = (latlng) => {
    setCenter([latlng.lat, latlng.lng]);
    setLocationError('');
  };

  const handleLocationError = (error) => {
    // Silently use default center - location is optional
    console.log('Location unavailable, using default center:', error);
    // Don't show error to user - location is optional
  };

  const calculateArea = (layer) => {
    const geoJSON = layer.toGeoJSON();
    const polygon = turf.polygon(geoJSON.geometry.coordinates);
    const areaInSquareMeters = turf.area(polygon);

    let area, unit;
    
    switch (unitPreference) {
      case 'hectares':
        area = (areaInSquareMeters / 10000).toFixed(2);
        unit = 'ha';
        break;
      case 'sqm':
        area = areaInSquareMeters.toFixed(2);
        unit = 'm²';
        break;
      case 'acres':
      default:
        area = (areaInSquareMeters / 4046.86).toFixed(2);
        unit = 'acres';
        break;
    }

    return { area, unit, areaInSquareMeters };
  };

  const handleCreated = (e) => {
    const { layer } = e;

    // Validate polygon has at least 3 vertices
    const latlngs = layer.getLatLngs()[0];
    if (latlngs.length < 3) {
      alert('Polygon must have at least 3 points.');
      return;
    }

    // Check for self-intersecting polygon
    const geoJSON = layer.toGeoJSON();
    try {
      const polygon = turf.polygon(geoJSON.geometry.coordinates);
      const kinks = turf.kinks(polygon);
      
      if (kinks.features.length > 0) {
        alert('Polygon cannot intersect itself. Please redraw.');
        featureGroupRef.current?.removeLayer(layer);
        return;
      }
    } catch (error) {
      console.error('Error validating polygon:', error);
      alert('Invalid polygon. Please try again.');
      featureGroupRef.current?.removeLayer(layer);
      return;
    }

    // Calculate area
    const areaData = calculateArea(layer);
    setDrawnArea(areaData);

    // Pass data to parent component
    if (onFieldDrawn) {
      onFieldDrawn({
        geoJSON,
        coordinates: latlngs.map(ll => [ll.lat, ll.lng]),
        ...areaData
      });
    }
  };

  const handleEdited = (e) => {
    const layers = e.layers;
    layers.eachLayer((layer) => {
      const areaData = calculateArea(layer);
      setDrawnArea(areaData);
      
      if (onFieldDrawn) {
        const geoJSON = layer.toGeoJSON();
        const latlngs = layer.getLatLngs()[0];
        onFieldDrawn({
          geoJSON,
          coordinates: latlngs.map(ll => [ll.lat, ll.lng]),
          ...areaData
        });
      }
    });
  };

  const handleDeleted = (_e) => {
    setDrawnArea(null);
    if (onFieldDrawn) {
      onFieldDrawn(null);
    }
  };

  return (
    <div className="relative w-full h-full">
      {locationError && (
        <div className="absolute top-4 left-1/2 transform -translate-x-1/2 z-[1000] bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-2 rounded-md shadow-lg">
          {locationError}
        </div>
      )}

      {drawnArea && (
        <div className="absolute top-4 right-4 z-[1000] bg-white px-4 py-3 rounded-lg shadow-lg border border-gray-200">
          <div className="text-sm text-gray-600">Area</div>
          <div className="text-2xl font-bold text-green-600">
            {drawnArea.area} {drawnArea.unit}
          </div>
        </div>
      )}

      <MapContainer
        center={center}
        zoom={13}
        className="w-full h-full rounded-lg"
        style={{ minHeight: '500px' }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        <LocationControl
          onLocationFound={handleLocationFound}
          onLocationError={handleLocationError}
        />

        <FeatureGroup ref={featureGroupRef}>
          <EditControl
            position="topright"
            onCreated={handleCreated}
            onEdited={handleEdited}
            onDeleted={handleDeleted}
            draw={{
              rectangle: false,
              circle: false,
              circlemarker: false,
              marker: false,
              polyline: false,
              polygon: {
                allowIntersection: false,
                drawError: {
                  color: '#e74c3c',
                  message: '<strong>Error:</strong> Polygon cannot intersect itself!'
                },
                shapeOptions: {
                  color: '#16a34a',
                  fillOpacity: 0.2
                }
              }
            }}
            edit={{
              edit: true,
              remove: true
            }}
          />
        </FeatureGroup>
      </MapContainer>
    </div>
  );
};

export default FieldMap;

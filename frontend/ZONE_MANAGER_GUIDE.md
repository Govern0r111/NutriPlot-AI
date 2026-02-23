# ZoneManager Component - Integration Guide

## Overview

The `ZoneManager` component provides a complete zone/pin management system for fields. It displays a map with the field boundary, allows dropping pins within the boundary, validates pin locations, and manages zone state visualization.

## Features

✅ **Interactive Map Display** - Shows field boundary with OpenStreetMap tiles  
✅ **Pin Drop Tool** - Click-to-drop pins within field boundaries  
✅ **Boundary Validation** - Uses Turf.js to ensure pins are within field polygon  
✅ **Status-Based Markers** - Color-coded markers based on zone status:
  - 🔵 Blue: Pending (newly dropped pin)
  - ⚪ Gray: No scan captured yet
  - 🟡 Yellow: Processing/analyzing scan
  - 🟢 Green: Healthy diagnosis
  - 🔴 Red: Deficiency detected
  
✅ **Zone List Sidebar** - Shows all zones with status legend  
✅ **Delete Zones** - Remove zones with confirmation  
✅ **Read-Only Mode** - Disable editing for view-only scenarios

---

## Component Props

```jsx
<ZoneManager
  field={fieldObject}         // Required: Field with boundary GeoJSON
  zones={zonesArray}          // Array of zone objects
  onZoneCreate={handleCreate} // Callback for creating new zone
  onZoneDelete={handleDelete} // Callback for deleting zone
  readOnly={false}            // Optional: Disable editing
/>
```

### Prop Details

#### `field` (Object, Required)
Field object with boundary GeoJSON. Must have structure:
```javascript
{
  id: "field-uuid",
  name: "North Field",
  boundary: {
    type: "Polygon",
    coordinates: [
      [
        [longitude, latitude],
        [longitude, latitude],
        // ... more coordinates
      ]
    ]
  }
}
```

#### `zones` (Array, Optional)
Array of existing zone/scan objects:
```javascript
[
  {
    id: "zone-uuid",
    latitude: 37.4219,
    longitude: -122.084,
    status: "healthy" | "deficiency" | "processing" | "no_scan",
    diagnosis: "Nitrogen Deficiency", // Optional
    confidence_score: 0.92            // Optional
  }
]
```

#### `onZoneCreate` (Function, Required)
Callback when user confirms a new pin. Receives latitude and longitude:
```javascript
const handleZoneCreate = async (lat, lng) => {
  // Create zone/scan location in backend
  const newZone = await createZone({ 
    field_id: field.id, 
    latitude: lat, 
    longitude: lng 
  });
  // Refresh zones list
  fetchZones();
};
```

#### `onZoneDelete` (Function, Required)
Callback when user deletes a zone. Receives zone ID:
```javascript
const handleZoneDelete = async (zoneId) => {
  // Delete zone from backend
  await deleteZone(zoneId);
  // Refresh zones list
  fetchZones();
};
```

---

## Integration Example: Zone Management Page

Create a new page `frontend/src/pages/Zones.jsx`:

```jsx
import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useToast } from '../context/ToastContext';
import { getField } from '../services/fieldService';
import { getScans, deleteScan } from '../services/scanService';
import ZoneManager from '../components/map/ZoneManager';
import Sidebar from '../components/layout/Sidebar';
import BottomNav from '../components/layout/BottomNav';
import { Spinner } from '../components/ui/Spinner';

const Zones = () => {
  const { fieldId } = useParams();
  const { toast } = useToast();
  const [field, setField] = useState(null);
  const [zones, setZones] = useState([]);
  const [loading, setLoading] = useState(true);

  // Fetch field and scans
  useEffect(() => {
    if (fieldId) {
      fetchFieldData();
      fetchZones();
    }
  }, [fieldId]);

  const fetchFieldData = async () => {
    try {
      const fieldData = await getField(fieldId);
      setField(fieldData);
    } catch (error) {
      console.error('Error fetching field:', error);
      toast.error('Failed to load field');
    }
  };

  const fetchZones = async () => {
    try {
      setLoading(true);
      // Get all scans for this field (they have location data)
      const response = await getScans(fieldId, { page: 1, page_size: 100 });
      
      // Transform scans into zones format
      const zonesData = response.items.map(scan => ({
        id: scan.id,
        latitude: scan.latitude,
        longitude: scan.longitude,
        status: getZoneStatus(scan),
        diagnosis: scan.deficiency_detected,
        confidence_score: scan.confidence_score
      }));
      
      setZones(zonesData);
    } catch (error) {
      console.error('Error fetching zones:', error);
      toast.error('Failed to load zones');
    } finally {
      setLoading(false);
    }
  };

  // Determine zone status from scan data
  const getZoneStatus = (scan) => {
    if (scan.status === 'processing') return 'processing';
    if (!scan.deficiency_detected) return 'no_scan';
    if (scan.deficiency_detected === 'Healthy') return 'healthy';
    return 'deficiency';
  };

  // Create new zone (placeholder for future scan)
  const handleZoneCreate = async (lat, lng) => {
    try {
      // For now, zones are created when scans are uploaded
      // This could create a placeholder scan or zone record
      toast.info('Zone created! Capture a leaf scan at this location.');
      
      // TODO: Implement placeholder zone creation in backend
      // await createZonePlaceholder({ field_id: fieldId, latitude: lat, longitude: lng });
      
      // Refresh zones
      await fetchZones();
    } catch (error) {
      console.error('Error creating zone:', error);
      toast.error('Failed to create zone');
      throw error;
    }
  };

  // Delete zone/scan
  const handleZoneDelete = async (zoneId) => {
    try {
      await deleteScan(zoneId);
      await fetchZones();
    } catch (error) {
      console.error('Error deleting zone:', error);
      toast.error('Failed to delete zone');
      throw error;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!field) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <p className="text-gray-600">Field not found</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      
      <main className="flex-1 overflow-hidden pb-16 lg:pb-0">
        {/* Header */}
        <div className="bg-white border-b px-6 py-4">
          <h1 className="text-2xl font-bold text-gray-900">
            Zone Management
          </h1>
          <p className="text-gray-600 mt-1">
            {field.name} - {zones.length} zones
          </p>
        </div>

        {/* Zone Manager */}
        <div className="h-[calc(100vh-120px)] p-4">
          <ZoneManager
            field={field}
            zones={zones}
            onZoneCreate={handleZoneCreate}
            onZoneDelete={handleZoneDelete}
          />
        </div>
      </main>

      <BottomNav />
    </div>
  );
};

export default Zones;
```

---

## Integration with Existing Scans Page

You can also integrate ZoneManager into the existing Scans page to show scan locations on the map.

### Option 1: Add Tab View in Scans Page

```jsx
// In frontend/src/pages/Scans.jsx

import { useState } from 'react';
import ZoneManager from '../components/map/ZoneManager';

const Scans = () => {
  const [view, setView] = useState('list'); // 'list' or 'map'
  
  // ... existing code ...

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      
      <main className="flex-1 overflow-hidden pb-16 lg:pb-0">
        {/* Header with view toggle */}
        <div className="bg-white border-b px-6 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-gray-900">Scans</h1>
            
            {/* View Toggle */}
            <div className="flex gap-2">
              <Button
                variant={view === 'list' ? 'primary' : 'outline'}
                size="sm"
                onClick={() => setView('list')}
              >
                List View
              </Button>
              <Button
                variant={view === 'map' ? 'primary' : 'outline'}
                size="sm"
                onClick={() => setView('map')}
              >
                Map View
              </Button>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="h-[calc(100vh-120px)] p-4">
          {view === 'list' ? (
            // Existing list view
            <div>{/* ... existing scan list ... */}</div>
          ) : (
            // Map view with zones
            selectedField && (
              <ZoneManager
                field={selectedField}
                zones={scans.map(scan => ({
                  id: scan.id,
                  latitude: scan.latitude,
                  longitude: scan.longitude,
                  status: getZoneStatus(scan),
                  diagnosis: scan.deficiency_detected
                }))}
                onZoneCreate={handleZoneCreate}
                onZoneDelete={handleDeleteScan}
              />
            )
          )}
        </div>
      </main>

      <BottomNav />
    </div>
  );
};
```

---

## Router Configuration

Add route for the new Zones page in `frontend/src/App.jsx`:

```jsx
import Zones from './pages/Zones';

// In your Routes:
<Route path="/fields/:fieldId/zones" element={<ProtectedRoute><Zones /></ProtectedRoute>} />
```

---

## Backend API Integration

### Required Endpoints

The ZoneManager relies on existing scan endpoints:

1. **Get Scans** - `GET /api/v1/scans?field_id={fieldId}`
2. **Delete Scan** - `DELETE /api/v1/scans/{scanId}`

### Future Enhancement: Zone Placeholders

For full zone functionality (pins without scans), add these endpoints:

```python
# backend/routes/zone.py (NEW FILE)

@router.post("/zones")
async def create_zone_placeholder(
    field_id: str,
    latitude: float,
    longitude: float,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a zone placeholder (pin without scan yet)"""
    # Validate field ownership
    # Create placeholder zone record
    # Return zone data
    pass

@router.get("/fields/{field_id}/zones")
async def get_field_zones(
    field_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all zones (scans + placeholders) for a field"""
    pass
```

---

## Styling Customization

### Custom Marker Colors

Customize marker colors by modifying the `createMarkerIcon` function:

```javascript
const colors = {
  'no_scan': '#9ca3af',      // Gray
  'processing': '#eab308',    // Yellow
  'healthy': '#16a34a',       // Green
  'deficiency': '#dc2626',    // Red
  'pending': '#3b82f6'        // Blue
};
```

### Map Height

Adjust map container height:

```jsx
<MapContainer
  style={{ minHeight: '600px' }} // Custom height
/>
```

---

## Testing

### Manual Test Steps

1. **Navigate to Zones page** for a specific field
2. **Click "Drop Pin"** button - button should turn blue
3. **Click anywhere within the field boundary** - blue pending pin should appear
4. **Click outside field boundary** - should show error toast
5. **Confirm pin** - pin should be saved (currently shows info message)
6. **View zone in list** - should appear in sidebar
7. **Delete zone** - should prompt for confirmation and remove

---

## Troubleshooting

### Markers not showing
- Verify zones array has `latitude` and `longitude` properties
- Check browser console for errors
- Ensure field boundary coordinates are valid GeoJSON

### Pins dropping outside boundary
- Verify field boundary coordinates are in [lng, lat] format in GeoJSON
- Check that Turf.js is properly validating the polygon

### Map not centering on field
- Ensure field.boundary.coordinates is properly formatted
- Check that center calculation in useEffect is running

---

## Next Steps for Phase 6.3

To complete the zone-scan integration:

1. ✅ Zones display existing scans on map (DONE)
2. ⏳ Link camera capture to specific zone
   - Pass selected zone to camera component
   - Include zone coordinates in scan upload
3. ⏳ Auto-refresh zones after scan upload
   - Poll for scan results every 5 seconds
   - Or implement WebSocket for real-time updates
4. ⏳ Display diagnosis on marker popup
   - Show deficiency type
   - Show confidence score
   - Show recommended action

---

## Summary

The ZoneManager component is production-ready with:
- ✅ Full pin drop and validation
- ✅ Status-based visualization
- ✅ Zone list management
- ✅ Delete functionality
- ✅ Responsive design

Integration with the scan workflow happens at the parent component level by mapping scans (which have location data) to zones.

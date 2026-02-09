import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import FieldMap from '../components/map/FieldMap';
import FieldList from '../components/map/FieldList';
import FieldForm from '../components/map/FieldForm';
import Sidebar from '../components/layout/Sidebar';
import BottomNav from '../components/layout/BottomNav';
import { Button } from '../components/ui/Button';
import { Spinner } from '../components/ui/Spinner';
import { Plus, Settings } from 'lucide-react';
import axios from 'axios';

const Fields = () => {
  const { user } = useAuth();
  const { toast } = useToast();
  
  const [fields, setFields] = useState([]);
  const [selectedField, setSelectedField] = useState(null);
  const [drawnFieldData, setDrawnFieldData] = useState(null);
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingField, setEditingField] = useState(null);
  const [loading, setLoading] = useState(true);
  const [unitPreference, setUnitPreference] = useState('acres');
  const [showUnitSelector, setShowUnitSelector] = useState(false);

  // Fetch fields from API
  useEffect(() => {
    fetchFields();
    // Load unit preference from localStorage
    const savedUnit = localStorage.getItem('unitPreference');
    if (savedUnit) {
      setUnitPreference(savedUnit);
    }
  }, []);

  const fetchFields = async () => {
    try {
      setLoading(true);
      // TODO: Replace with actual API call
      // const response = await axios.get(`${import.meta.env.VITE_API_URL}/fields`, {
      //   headers: { Authorization: `Bearer ${token}` }
      // });
      // setFields(response.data);
      
      // Mock data for now
      const mockFields = JSON.parse(localStorage.getItem('mockFields') || '[]');
      setFields(mockFields);
    } catch (error) {
      console.error('Failed to fetch fields:', error);
      toast.error('Failed to load fields');
    } finally {
      setLoading(false);
    }
  };

  const handleFieldDrawn = (fieldData) => {
    setDrawnFieldData(fieldData);
    if (fieldData) {
      toast.success(`Field boundary drawn: ${fieldData.area} ${fieldData.unit}`);
    }
  };

  const handleCreateField = () => {
    if (!drawnFieldData) {
      toast.warning('Please draw a field boundary on the map first');
      return;
    }
    setEditingField(null);
    setIsFormOpen(true);
  };

  const handleEditField = (field) => {
    setEditingField(field);
    setIsFormOpen(true);
  };

  const handleFormSubmit = async (formData) => {
    try {
      if (editingField) {
        // Update existing field
        // TODO: Replace with actual API call
        // await axios.put(`${import.meta.env.VITE_API_URL}/fields/${editingField.id}`, formData);
        
        const updatedFields = fields.map(f => 
          f.id === editingField.id ? { ...f, ...formData } : f
        );
        setFields(updatedFields);
        localStorage.setItem('mockFields', JSON.stringify(updatedFields));
        toast.success('Field updated successfully');
      } else {
        // Create new field
        const newField = {
          id: Date.now().toString(),
          ...formData,
          ...drawnFieldData,
          userId: user?.id,
          createdAt: new Date().toISOString(),
          scanCount: 0,
          zoneCount: 0
        };
        
        // TODO: Replace with actual API call
        // const response = await axios.post(`${import.meta.env.VITE_API_URL}/fields`, newField);
        
        const updatedFields = [...fields, newField];
        setFields(updatedFields);
        localStorage.setItem('mockFields', JSON.stringify(updatedFields));
        toast.success('Field created successfully');
        setDrawnFieldData(null);
      }
      
      setIsFormOpen(false);
      setEditingField(null);
    } catch (error) {
      console.error('Failed to save field:', error);
      throw error;
    }
  };

  const handleDeleteField = async (fieldId) => {
    try {
      // TODO: Replace with actual API call
      // await axios.delete(`${import.meta.env.VITE_API_URL}/fields/${fieldId}`);
      
      const updatedFields = fields.filter(f => f.id !== fieldId);
      setFields(updatedFields);
      localStorage.setItem('mockFields', JSON.stringify(updatedFields));
      toast.success('Field deleted successfully');
      
      if (selectedField?.id === fieldId) {
        setSelectedField(null);
      }
    } catch (error) {
      console.error('Failed to delete field:', error);
      toast.error('Failed to delete field');
    }
  };

  const handleFieldSelect = (field) => {
    setSelectedField(field);
    // TODO: Center map on field boundary
  };

  const handleUnitChange = (unit) => {
    setUnitPreference(unit);
    localStorage.setItem('unitPreference', unit);
    setShowUnitSelector(false);
    toast.success(`Unit changed to ${unit}`);
  };

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <Spinner size="lg" />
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
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">My Fields</h1>
              <p className="text-sm text-gray-600">Manage your agricultural fields</p>
            </div>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="icon"
                onClick={() => setShowUnitSelector(!showUnitSelector)}
                title="Unit settings"
              >
                <Settings className="h-5 w-5" />
              </Button>
              <Button onClick={handleCreateField}>
                <Plus className="h-5 w-5 mr-2" />
                New Field
              </Button>
            </div>
          </div>

          {/* Unit Selector */}
          {showUnitSelector && (
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <div className="text-sm font-medium text-gray-700 mb-2">
                Preferred Unit for Area
              </div>
              <div className="flex gap-2">
                {['acres', 'hectares', 'sqm'].map(unit => (
                  <Button
                    key={unit}
                    variant={unitPreference === unit ? 'default' : 'outline'}
                    size="sm"
                    onClick={() => handleUnitChange(unit)}
                  >
                    {unit === 'acres' ? 'Acres' : unit === 'hectares' ? 'Hectares' : 'Square Meters'}
                  </Button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Content Area */}
        <div className="flex-1 overflow-auto">
          <div className="grid lg:grid-cols-2 gap-6 p-4 sm:p-6">
            {/* Map Section */}
            <div className="bg-white rounded-lg shadow-sm p-4 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">Field Map</h2>
                <div className="text-sm text-gray-600">
                  Draw polygons to create fields
                </div>
              </div>
              <div className="h-[500px] lg:h-[600px]">
                <FieldMap
                  onFieldDrawn={handleFieldDrawn}
                  existingFields={fields}
                  selectedFieldId={selectedField?.id}
                  onFieldClick={handleFieldSelect}
                  unitPreference={unitPreference}
                />
              </div>
            </div>

            {/* Fields List Section */}
            <div className="bg-white rounded-lg shadow-sm p-4 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">
                  Fields ({fields.length})
                </h2>
              </div>
              <div className="overflow-y-auto max-h-[500px] lg:max-h-[600px]">
                <FieldList
                  fields={fields}
                  selectedFieldId={selectedField?.id}
                  onFieldSelect={handleFieldSelect}
                  onFieldEdit={handleEditField}
                  onFieldDelete={handleDeleteField}
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Field Form Modal */}
      <FieldForm
        isOpen={isFormOpen}
        onClose={() => {
          setIsFormOpen(false);
          setEditingField(null);
        }}
        onSubmit={handleFormSubmit}
        initialData={editingField}
        fieldArea={editingField ? null : drawnFieldData}
      />

      {/* Mobile Bottom Navigation */}
      <div className="lg:hidden">
        <BottomNav />
      </div>
    </div>
  );
};

export default Fields;

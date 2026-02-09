import { useState } from 'react';
import Input from '../ui/Input';
import { Button } from '../ui/Button';
import { Modal } from '../ui/Modal';
import { X } from 'lucide-react';

const FieldForm = ({ isOpen, onClose, onSubmit, initialData = null, fieldArea = null }) => {
  const [formData, setFormData] = useState({
    name: initialData?.name || '',
    cropType: initialData?.cropType || '',
    description: initialData?.description || ''
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const cropTypes = [
    'Wheat',
    'Rice',
    'Corn',
    'Soybeans',
    'Cotton',
    'Sugarcane',
    'Potatoes',
    'Tomatoes',
    'Lettuce',
    'Cabbage',
    'Other'
  ];

  const validate = () => {
    const newErrors = {};
    
    if (!formData.name.trim()) {
      newErrors.name = 'Field name is required';
    }
    
    if (!formData.cropType) {
      newErrors.cropType = 'Crop type is required';
    }

    if (!fieldArea && !initialData) {
      newErrors.boundary = 'Please draw a field boundary on the map';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validate()) {
      return;
    }

    setLoading(true);
    try {
      await onSubmit(formData);
      onClose();
    } catch (error) {
      setErrors({ submit: error.message || 'Failed to save field' });
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    // Clear error for this field
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }));
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title={initialData ? 'Edit Field' : 'Create New Field'}>
      <form onSubmit={handleSubmit} className="space-y-4">
        {errors.submit && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md text-sm">
            {errors.submit}
          </div>
        )}

        {fieldArea && (
          <div className="bg-green-50 border border-green-200 rounded-md p-4">
            <div className="text-sm text-gray-600">Field Area</div>
            <div className="text-xl font-semibold text-green-600">
              {fieldArea.area} {fieldArea.unit}
            </div>
          </div>
        )}

        {errors.boundary && (
          <div className="bg-yellow-50 border border-yellow-200 text-yellow-700 px-4 py-3 rounded-md text-sm">
            {errors.boundary}
          </div>
        )}

        <Input
          label="Field Name"
          name="name"
          value={formData.name}
          onChange={handleChange}
          error={errors.name}
          placeholder="e.g., North Field, Main Plot"
          required
        />

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Crop Type <span className="text-red-500">*</span>
          </label>
          <select
            name="cropType"
            value={formData.cropType}
            onChange={handleChange}
            className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 ${
              errors.cropType ? 'border-red-500' : 'border-gray-300'
            }`}
            required
          >
            <option value="">Select a crop type</option>
            {cropTypes.map(crop => (
              <option key={crop} value={crop}>{crop}</option>
            ))}
          </select>
          {errors.cropType && (
            <p className="mt-1 text-sm text-red-600">{errors.cropType}</p>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Description (Optional)
          </label>
          <textarea
            name="description"
            value={formData.description}
            onChange={handleChange}
            rows={3}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
            placeholder="Add any notes about this field..."
          />
        </div>

        <div className="flex gap-3 pt-4">
          <Button type="button" variant="outline" onClick={onClose} className="flex-1">
            Cancel
          </Button>
          <Button type="submit" disabled={loading} className="flex-1">
            {loading ? 'Saving...' : initialData ? 'Update Field' : 'Create Field'}
          </Button>
        </div>
      </form>
    </Modal>
  );
};

export default FieldForm;

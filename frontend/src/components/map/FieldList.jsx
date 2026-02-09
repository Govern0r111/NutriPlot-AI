import { useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '../ui/Card';
import { Button } from '../ui/Button';
import { Modal } from '../ui/Modal';
import { MapPin, Edit2, Trash2, Calendar, Sprout } from 'lucide-react';
import { format } from 'date-fns';

const FieldList = ({ fields = [], onFieldSelect, onFieldEdit, onFieldDelete, selectedFieldId }) => {
  const [deleteConfirm, setDeleteConfirm] = useState(null);

  const handleDeleteClick = (field) => {
    setDeleteConfirm(field);
  };

  const handleConfirmDelete = async () => {
    if (deleteConfirm && onFieldDelete) {
      await onFieldDelete(deleteConfirm.id);
      setDeleteConfirm(null);
    }
  };

  if (fields.length === 0) {
    return (
      <div className="text-center py-12">
        <MapPin className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-4 text-lg font-medium text-gray-900">No fields yet</h3>
        <p className="mt-2 text-sm text-gray-500">
          Start by drawing a field boundary on the map
        </p>
      </div>
    );
  }

  return (
    <>
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {fields.map((field) => (
          <Card
            key={field.id}
            className={`cursor-pointer transition-all hover:shadow-lg ${
              selectedFieldId === field.id ? 'ring-2 ring-green-500' : ''
            }`}
            onClick={() => onFieldSelect && onFieldSelect(field)}
          >
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span className="truncate">{field.name}</span>
                <div className="flex gap-2" onClick={(e) => e.stopPropagation()}>
                  <button
                    onClick={() => onFieldEdit && onFieldEdit(field)}
                    className="p-1 hover:bg-gray-100 rounded"
                    title="Edit field"
                  >
                    <Edit2 className="h-4 w-4 text-gray-600" />
                  </button>
                  <button
                    onClick={() => handleDeleteClick(field)}
                    className="p-1 hover:bg-red-50 rounded"
                    title="Delete field"
                  >
                    <Trash2 className="h-4 w-4 text-red-600" />
                  </button>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center gap-2 text-sm">
                <Sprout className="h-4 w-4 text-green-600" />
                <span className="text-gray-700">{field.cropType}</span>
              </div>

              <div className="bg-green-50 rounded-md p-3">
                <div className="text-xs text-gray-600">Area</div>
                <div className="text-lg font-semibold text-green-600">
                  {field.area} {field.unit}
                </div>
              </div>

              {field.description && (
                <p className="text-sm text-gray-600 line-clamp-2">
                  {field.description}
                </p>
              )}

              {field.lastScanDate && (
                <div className="flex items-center gap-2 text-xs text-gray-500">
                  <Calendar className="h-3 w-3" />
                  <span>Last scan: {format(new Date(field.lastScanDate), 'MMM d, yyyy')}</span>
                </div>
              )}

              <div className="grid grid-cols-2 gap-2 pt-2 border-t">
                <div className="text-center">
                  <div className="text-xs text-gray-500">Scans</div>
                  <div className="text-sm font-semibold">{field.scanCount || 0}</div>
                </div>
                <div className="text-center">
                  <div className="text-xs text-gray-500">Zones</div>
                  <div className="text-sm font-semibold">{field.zoneCount || 0}</div>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={!!deleteConfirm}
        onClose={() => setDeleteConfirm(null)}
        title="Delete Field"
      >
        <div className="space-y-4">
          <p className="text-gray-700">
            Are you sure you want to delete <strong>{deleteConfirm?.name}</strong>?
          </p>
          <p className="text-sm text-gray-600">
            This will also delete all associated scans and zones. This action cannot be undone.
          </p>
          <div className="flex gap-3 pt-4">
            <Button
              variant="outline"
              onClick={() => setDeleteConfirm(null)}
              className="flex-1"
            >
              Cancel
            </Button>
            <Button
              variant="destructive"
              onClick={handleConfirmDelete}
              className="flex-1"
            >
              Delete Field
            </Button>
          </div>
        </div>
      </Modal>
    </>
  );
};

export default FieldList;

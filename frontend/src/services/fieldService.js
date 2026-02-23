import api from './api';

/**
 * Field Service - API calls for field management
 */

/**
 * Create a new field
 * @param {Object} fieldData - Field data
 * @param {string} fieldData.name - Field name
 * @param {string} [fieldData.crop_type] - Crop type
 * @param {string} [fieldData.soil_type] - Soil type
 * @param {Array<Array<number>>} fieldData.coordinates - Boundary coordinates [[lat, lng], ...]
 * @param {string} [fieldData.description] - Field description
 * @returns {Promise<Object>} Created field data
 */
export const createField = async (fieldData) => {
  const response = await api.post('/fields', fieldData);
  return response.data;
};

/**
 * Get list of user's fields
 * @param {Object} [params] - Query parameters
 * @param {number} [params.page] - Page number (default: 1)
 * @param {number} [params.page_size] - Items per page (default: 20)
 * @param {string} [params.crop_type] - Filter by crop type
 * @returns {Promise<Object>} Paginated list of fields
 */
export const getFields = async (params = {}) => {
  const response = await api.get('/fields', { params });
  return response.data;
};

/**
 * Get a single field by ID
 * @param {string} field_id - Field UUID
 * @returns {Promise<Object>} Field data
 */
export const getField = async (field_id) => {
  const response = await api.get(`/fields/${field_id}`);
  return response.data;
};

/**
 * Update a field
 * @param {string} field_id - Field UUID
 * @param {Object} fieldData - Updated field data
 * @returns {Promise<Object>} Updated field data
 */
export const updateField = async (field_id, fieldData) => {
  const response = await api.patch(`/fields/${field_id}`, fieldData);
  return response.data;
};

/**
 * Delete a field
 * @param {string} field_id - Field UUID
 * @returns {Promise<Object>} Deletion confirmation
 */
export const deleteField = async (field_id) => {
  const response = await api.delete(`/fields/${field_id}`);
  return response.data;
};

/**
 * Get field statistics
 * @returns {Promise<Object>} Field statistics summary
 */
export const getFieldStatistics = async () => {
  const response = await api.get('/fields/statistics/summary');
  return response.data;
};

export default {
  createField,
  getFields,
  getField,
  updateField,
  deleteField,
  getFieldStatistics,
};

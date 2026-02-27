import api from './api';

/**
 * Scan Service - API calls for scan management
 */

/**
 * Upload a leaf scan with image
 * @param {Object} scanData - Scan data
 * @param {File} scanData.image - Image file to upload
 * @param {string} scanData.field_id - Field UUID
 * @param {number} [scanData.latitude] - GPS latitude (optional)
 * @param {number} [scanData.longitude] - GPS longitude (optional)
 * @param {string} [scanData.notes] - Additional notes (optional)
 * @param {Function} [onUploadProgress] - Progress callback
 * @returns {Promise<Object>} Scan data with ML prediction results
 */
export const uploadScan = async (scanData, onUploadProgress) => {
  const formData = new FormData();
  formData.append('field_id', scanData.field_id);
  formData.append('image', scanData.image);
  
  if (scanData.latitude) {
    formData.append('latitude', scanData.latitude);
  }
  
  if (scanData.longitude) {
    formData.append('longitude', scanData.longitude);
  }
  
  if (scanData.notes) {
    formData.append('notes', scanData.notes);
  }

  const response = await api.post('/scans', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      if (onUploadProgress && progressEvent.total) {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        onUploadProgress(percentCompleted);
      }
    },
  });

  return response.data;
};

/**
 * Get list of scans for a field
 * @param {string} field_id - Field UUID
 * @param {Object} [params] - Query parameters
 * @param {number} [params.page] - Page number
 * @param {number} [params.page_size] - Items per page
 * @param {string} [params.deficiency] - Filter by deficiency type
 * @returns {Promise<Object>} Paginated list of scans
 */
export const getScans = async (field_id, params = {}) => {
  const response = await api.get('/scans', {
    params: {
      field_id,
      ...params,
    },
  });
  return response.data;
};

/**
 * Get a single scan by ID
 * @param {string} scan_id - Scan UUID
 * @returns {Promise<Object>} Scan data
 */
export const getScan = async (scan_id) => {
  const response = await api.get(`/scans/${scan_id}`);
  return response.data;
};

/**
 * Create a new scan with multipart form data (field_image + optional leaf_image).
 * This replaces / wraps uploadScan for the wizard flow.
 * @param {FormData} formData - Must include 'image' (leaf) or 'field_image', optional 'field_id'
 * @param {Function} [onUploadProgress] - Progress callback
 * @returns {Promise<Object>} Scan data with ML prediction results
 */
export const createScan = async (formData, onUploadProgress) => {
  const response = await api.post('/scans', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (progressEvent) => {
      if (onUploadProgress && progressEvent.total) {
        const pct = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onUploadProgress(pct);
      }
    },
  });
  return response.data;
};

/**
 * Delete a scan
 * @param {string} scan_id - Scan UUID
 * @returns {Promise<Object>} Deletion confirmation
 */
export const deleteScan = async (scan_id) => {
  const response = await api.delete(`/scans/${scan_id}`);
  return response.data;
};

/**
 * Get scan statistics
 * @param {Object} [params] - Query parameters
 * @param {string} [params.field_id] - Filter by field
 * @returns {Promise<Object>} Scan statistics
 */
export const getScanStatistics = async (params = {}) => {
  const response = await api.get('/scans/statistics/summary', { params });
  return response.data;
};

export default {
  uploadScan,
  createScan,
  getScans,
  getScan,
  deleteScan,
  getScanStatistics,
};

import api from './api';

/**
 * Prescription Service - API calls for prescription management
 */

/**
 * Get prescription for a field
 * @param {string} fieldId - Field UUID
 * @returns {Promise<Object>} Prescription data with fertilizer recommendations
 */
export const getPrescription = async (fieldId) => {
  const response = await api.get(`/prescriptions/${fieldId}`);
  return response.data;
};

/**
 * Get all available fertilizers
 * @returns {Promise<Array>} List of available fertilizers
 */
export const getAvailableFertilizers = async () => {
  const response = await api.get('/prescriptions/fertilizers');
  return response.data;
};

/**
 * Generate prescription report data
 * @param {string} fieldId - Field UUID
 * @returns {Promise<Object>} Complete prescription report with field and scan data
 */
export const getPrescriptionReport = async (fieldId) => {
  try {
    const prescription = await getPrescription(fieldId);
    return prescription;
  } catch (error) {
    console.error('Failed to fetch prescription:', error);
    throw error;
  }
};

/**
 * Diagnose a leaf image using ML (no field required)
 * @param {File} imageFile - Leaf image file
 * @returns {Promise<{deficiency: string, confidence: number, is_healthy: boolean, severity: string}>}
 */
export const diagnoseLeaf = async (imageFile) => {
  const formData = new FormData();
  formData.append('image', imageFile);
  const response = await api.post('/prescriptions/diagnose', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

/**
 * Calculate exact fertilizer prescription
 * @param {{deficiency: string, severity: string, crop_type: string, area: number, unit: string}} data
 * @returns {Promise<Object>} Calculation result with total_quantity_kg, cost, timing etc.
 */
export const calculatePrescription = async (data) => {
  const response = await api.post('/prescriptions/calculate', data);
  return response.data;
};

export default {
  getPrescription,
  getAvailableFertilizers,
  getPrescriptionReport,
  diagnoseLeaf,
  calculatePrescription,
};

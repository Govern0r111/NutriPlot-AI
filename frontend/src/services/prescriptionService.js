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

export default {
  getPrescription,
  getAvailableFertilizers,
  getPrescriptionReport,
};

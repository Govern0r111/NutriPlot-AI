import imageCompression from 'browser-image-compression';

/**
 * Compress an image file to meet size and quality requirements
 * @param {File} file - The image file to compress
 * @param {Object} options - Compression options
 * @param {Function} onProgress - Progress callback (0-100)
 * @returns {Promise<File>} - Compressed image file
 */
export const compressImage = async (
  file,
  options = {},
  onProgress = null
) => {
  const defaultOptions = {
    maxSizeMB: 1,
    maxWidthOrHeight: 1280,
    useWebWorker: true,
    fileType: 'image/jpeg',
    initialQuality: 0.8,
  };

  const compressionOptions = { ...defaultOptions, ...options };

  if (onProgress) {
    compressionOptions.onProgress = (progress) => {
      onProgress(Math.round(progress));
    };
  }

  try {
    const compressedFile = await imageCompression(file, compressionOptions);
    
    // Log compression results
    console.log('Original file size:', (file.size / 1024 / 1024).toFixed(2), 'MB');
    console.log('Compressed file size:', (compressedFile.size / 1024 / 1024).toFixed(2), 'MB');
    console.log('Compression ratio:', ((1 - compressedFile.size / file.size) * 100).toFixed(2), '%');

    return compressedFile;
  } catch (error) {
    console.error('Image compression failed:', error);
    throw new Error('Failed to compress image: ' + error.message);
  }
};

/**
 * Validate image file before processing
 * @param {File} file - The image file to validate
 * @param {Object} constraints - Validation constraints
 * @returns {Object} - { valid: boolean, error: string }
 */
export const validateImage = (file, constraints = {}) => {
  const {
    maxSizeMB = 10,
    allowedTypes = ['image/jpeg', 'image/jpg', 'image/png'],
    _minWidth = 0,
    _minHeight = 0,
  } = constraints;

  // Check if file exists
  if (!file) {
    return { valid: false, error: 'No file provided' };
  }

  // Check file type
  if (!allowedTypes.includes(file.type.toLowerCase())) {
    return {
      valid: false,
      error: `Invalid file type. Allowed types: ${allowedTypes.join(', ')}`,
    };
  }

  // Check file size
  const maxSizeBytes = maxSizeMB * 1024 * 1024;
  if (file.size > maxSizeBytes) {
    return {
      valid: false,
      error: `File size exceeds ${maxSizeMB}MB limit (${(file.size / 1024 / 1024).toFixed(2)}MB)`,
    };
  }

  return { valid: true, error: null };
};

/**
 * Get image dimensions from file
 * @param {File} file - The image file
 * @returns {Promise<Object>} - { width, height }
 */
export const getImageDimensions = (file) => {
  return new Promise((resolve, reject) => {
    const img = new Image();
    const url = URL.createObjectURL(file);

    img.onload = () => {
      URL.revokeObjectURL(url);
      resolve({ width: img.width, height: img.height });
    };

    img.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error('Failed to load image'));
    };

    img.src = url;
  });
};

/**
 * Convert image file to base64 string
 * @param {File} file - The image file
 * @returns {Promise<string>} - Base64 string
 */
export const fileToBase64 = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    
    reader.onload = () => {
      resolve(reader.result);
    };
    
    reader.onerror = () => {
      reject(new Error('Failed to read file'));
    };
    
    reader.readAsDataURL(file);
  });
};

/**
 * Create a thumbnail from image file
 * @param {File} file - The image file
 * @param {number} maxSize - Maximum width/height for thumbnail
 * @returns {Promise<File>} - Thumbnail file
 */
export const createThumbnail = async (file, maxSize = 200) => {
  try {
    const thumbnail = await imageCompression(file, {
      maxWidthOrHeight: maxSize,
      useWebWorker: true,
      fileType: 'image/jpeg',
      initialQuality: 0.7,
    });
    return thumbnail;
  } catch (error) {
    console.error('Thumbnail creation failed:', error);
    throw error;
  }
};

/**
 * Calculate optimal compression settings based on file size
 * @param {number} fileSizeBytes - Original file size in bytes
 * @returns {Object} - Compression options
 */
export const getCompressionSettings = (fileSizeBytes) => {
  const sizeMB = fileSizeBytes / 1024 / 1024;

  if (sizeMB < 1) {
    return { maxSizeMB: 0.5, initialQuality: 0.9 };
  } else if (sizeMB < 3) {
    return { maxSizeMB: 0.8, initialQuality: 0.85 };
  } else if (sizeMB < 5) {
    return { maxSizeMB: 1, initialQuality: 0.8 };
  } else {
    return { maxSizeMB: 1, initialQuality: 0.75 };
  }
};

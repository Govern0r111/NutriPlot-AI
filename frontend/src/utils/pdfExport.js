import jsPDF from 'jspdf';
import 'jspdf-autotable';

/**
 * Generate a professional prescription PDF
 * @param {Object} prescription - Prescription data from API
 * @param {Object} field - Field data from API
 * @param {Object} scan - Optional scan data
 */
export const generatePrescriptionPDF = (prescription, field, _scan = null) => {
  const doc = new jsPDF();
  const pageWidth = doc.internal.pageSize.getWidth();
  const pageHeight = doc.internal.pageSize.getHeight();
  let yPos = 20;

  // Colors
  const primaryColor = [22, 163, 74]; // green-600
  const textColor = [31, 41, 55]; // gray-800
  const secondaryColor = [107, 114, 128]; // gray-500

  // Header
  doc.setFillColor(...primaryColor);
  doc.rect(0, 0, pageWidth, 40, 'F');

  // Logo/Title
  doc.setTextColor(255, 255, 255);
  doc.setFontSize(24);
  doc.setFont('helvetica', 'bold');
  doc.text('NutriPlot AI', 20, 25);

  doc.setFontSize(12);
  doc.setFont('helvetica', 'normal');
  doc.text('Field Prescription Report', 20, 33);

  // Reset text color
  doc.setTextColor(...textColor);
  yPos = 50;

  // Field Information Section
  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('Field Information', 20, yPos);
  yPos += 8;

  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  
  const fieldInfo = [
    ['Field Name:', field.name || 'N/A'],
    ['Crop Type:', (field.crop_type || 'N/A').charAt(0).toUpperCase() + (field.crop_type || 'N/A').slice(1)],
    ['Field Area:', `${field.area_acres?.toFixed(2) || 'N/A'} acres (${field.area_hectares?.toFixed(2) || 'N/A'} hectares)`],
  ];

  fieldInfo.forEach(([label, value]) => {
    doc.setFont('helvetica', 'bold');
    doc.text(label, 20, yPos);
    doc.setFont('helvetica', 'normal');
    doc.text(value, 70, yPos);
    yPos += 6;
  });

  yPos += 10;

  // Diagnosis Section
  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('Diagnosis Results', 20, yPos);
  yPos += 8;

  // Diagnosis badge
  const deficiencyLabel = prescription.deficiency_type === 'healthy' 
    ? 'Healthy' 
    : `${prescription.deficiency_type.charAt(0).toUpperCase() + prescription.deficiency_type.slice(1)} Deficiency`;

  doc.setFontSize(12);
  doc.setFont('helvetica', 'bold');
  
  if (prescription.deficiency_type === 'healthy') {
    doc.setTextColor(22, 163, 74); // green
  } else if (prescription.deficiency_type === 'nitrogen') {
    doc.setTextColor(234, 179, 8); // yellow
  } else {
    doc.setTextColor(220, 38, 38); // red
  }
  
  doc.text(deficiencyLabel, 20, yPos);
  doc.setTextColor(...textColor);
  yPos += 8;

  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  
  if (prescription.severity && prescription.deficiency_type !== 'healthy') {
    doc.text(`Severity: ${prescription.severity.charAt(0).toUpperCase() + prescription.severity.slice(1)}`, 20, yPos);
    yPos += 6;
  }

  if (prescription.confidence_score) {
    doc.text(`Confidence: ${(prescription.confidence_score * 100).toFixed(1)}%`, 20, yPos);
    yPos += 6;
  }

  yPos += 10;

  // Recommendations Section (only if not healthy)
  if (prescription.deficiency_type !== 'healthy') {
    // Fertilizer Details
    doc.setFontSize(14);
    doc.setFont('helvetica', 'bold');
    doc.text('Recommended Treatment', 20, yPos);
    yPos += 8;

    doc.setFontSize(10);
    doc.setFont('helvetica', 'normal');
    
    if (prescription.fertilizer_type) {
      doc.text(`Fertilizer Type: ${prescription.fertilizer_type}`, 20, yPos);
      yPos += 8;
    }

    // Calculation Table
    doc.autoTable({
      startY: yPos,
      head: [['Item', 'Value']],
      body: [
        ['Field Area', `${field.area_acres?.toFixed(2) || 'N/A'} acres`],
        ['Application Rate', `${prescription.application_rate_per_acre?.toFixed(1) || 'N/A'} lbs/acre`],
        ['Total Amount Needed', `${prescription.total_amount_needed?.toFixed(1) || 'N/A'} lbs`],
        ...(prescription.estimated_cost ? [['Estimated Cost', `$${prescription.estimated_cost.toFixed(2)}`]] : [])
      ],
      theme: 'grid',
      headStyles: {
        fillColor: primaryColor,
        textColor: [255, 255, 255],
        fontSize: 11,
        fontStyle: 'bold'
      },
      bodyStyles: {
        fontSize: 10
      },
      alternateRowStyles: {
        fillColor: [249, 250, 251]
      },
      margin: { left: 20 }
    });

    yPos = doc.lastAutoTable.finalY + 15;

    // Application Instructions
    if (prescription.recommendations) {
      // Check if we need a new page
      if (yPos > pageHeight - 60) {
        doc.addPage();
        yPos = 20;
      }

      doc.setFontSize(14);
      doc.setFont('helvetica', 'bold');
      doc.text('Application Instructions', 20, yPos);
      yPos += 8;

      doc.setFontSize(10);
      doc.setFont('helvetica', 'normal');
      doc.setTextColor(...secondaryColor);
      
      const lines = doc.splitTextToSize(prescription.recommendations, pageWidth - 40);
      doc.text(lines, 20, yPos);
      yPos += lines.length * 6;
    }
  } else {
    // Healthy status message
    doc.setFontSize(12);
    doc.setFont('helvetica', 'normal');
    doc.setTextColor(22, 163, 74); // green
    doc.text('✓ Field is healthy! No nutrient deficiencies detected.', 20, yPos);
    yPos += 8;
    doc.setTextColor(...textColor);
    doc.setFontSize(10);
    doc.text('Continue with regular maintenance and monitoring.', 20, yPos);
    yPos += 10;
  }

  // Footer
  const footerY = pageHeight - 20;
  doc.setFontSize(8);
  doc.setTextColor(...secondaryColor);
  doc.setFont('helvetica', 'italic');
  
  const generatedDate = new Date(prescription.created_at || new Date()).toLocaleString();
  doc.text(`Generated on: ${generatedDate}`, 20, footerY);
  
  doc.text('Powered by NutriPlot AI', pageWidth - 60, footerY);

  // Line above footer
  doc.setDrawColor(...secondaryColor);
  doc.setLineWidth(0.5);
  doc.line(20, footerY - 5, pageWidth - 20, footerY - 5);

  // Save the PDF
  const fileName = `prescription-${field.name?.replace(/\s+/g, '-') || 'field'}-${new Date().toISOString().split('T')[0]}.pdf`;
  doc.save(fileName);
};

/**
 * Generate a scan report PDF
 * @param {Object} scan - Scan data from API
 * @param {Object} field - Field data from API
 */
export const generateScanReportPDF = (scan, field) => {
  const doc = new jsPDF();
  const pageWidth = doc.internal.pageSize.getWidth();
  const pageHeight = doc.internal.pageSize.getHeight();
  let yPos = 20;

  const primaryColor = [22, 163, 74];
  const textColor = [31, 41, 55];
  const secondaryColor = [107, 114, 128];

  // Header
  doc.setFillColor(...primaryColor);
  doc.rect(0, 0, pageWidth, 40, 'F');

  doc.setTextColor(255, 255, 255);
  doc.setFontSize(24);
  doc.setFont('helvetica', 'bold');
  doc.text('NutriPlot AI', 20, 25);

  doc.setFontSize(12);
  doc.setFont('helvetica', 'normal');
  doc.text('Scan Report', 20, 33);

  doc.setTextColor(...textColor);
  yPos = 50;

  // Scan Details
  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('Scan Information', 20, yPos);
  yPos += 8;

  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');

  const scanInfo = [
    ['Field:', field.name || 'N/A'],
    ['Scan Date:', new Date(scan.created_at).toLocaleString()],
    ['Diagnosis:', scan.deficiency_detected ? 
      (scan.deficiency_detected === 'healthy' ? 'Healthy' : 
       `${scan.deficiency_detected.charAt(0).toUpperCase() + scan.deficiency_detected.slice(1)} Deficiency`) 
      : 'N/A'],
    ['Confidence:', scan.confidence_score ? `${(scan.confidence_score * 100).toFixed(1)}%` : 'N/A'],
  ];

  if (scan.latitude && scan.longitude) {
    scanInfo.push(['Location:', `${scan.latitude.toFixed(4)}, ${scan.longitude.toFixed(4)}`]);
  }

  if (scan.processing_time) {
    scanInfo.push(['Processing Time:', `${scan.processing_time.toFixed(2)} seconds`]);
  }

  scanInfo.forEach(([label, value]) => {
    doc.setFont('helvetica', 'bold');
    doc.text(label, 20, yPos);
    doc.setFont('helvetica', 'normal');
    doc.text(value, 70, yPos);
    yPos += 6;
  });

  if (scan.notes) {
    yPos += 5;
    doc.setFont('helvetica', 'bold');
    doc.text('Notes:', 20, yPos);
    yPos += 6;
    doc.setFont('helvetica', 'normal');
    const notes = doc.splitTextToSize(scan.notes, pageWidth - 40);
    doc.text(notes, 20, yPos);
  }

  // Footer
  const footerY = pageHeight - 20;
  doc.setFontSize(8);
  doc.setTextColor(...secondaryColor);
  doc.setFont('helvetica', 'italic');
  doc.text(`Generated on: ${new Date().toLocaleString()}`, 20, footerY);
  doc.text('Powered by NutriPlot AI', pageWidth - 60, footerY);
  doc.setDrawColor(...secondaryColor);
  doc.setLineWidth(0.5);
  doc.line(20, footerY - 5, pageWidth - 20, footerY - 5);

  const fileName = `scan-report-${scan.id.slice(0, 8)}-${new Date().toISOString().split('T')[0]}.pdf`;
  doc.save(fileName);
};

export default {
  generatePrescriptionPDF,
  generateScanReportPDF,
};

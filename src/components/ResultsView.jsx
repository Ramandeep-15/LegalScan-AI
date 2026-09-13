import React from 'react';
import { IconPlus } from './Icons';

export default function ResultsView({
  capturedImages,
  selectedIndex,
  setSelectedIndex,
  onAddMoreFromCamera,
  onFileUpload
}) {
  const currentImage = capturedImages[selectedIndex] || capturedImages[0];

  const complianceItems = [
    { label: 'MRP / Price Tag Visible', status: 'pass' },
    { label: 'Expiry & Mfg Date Compliant', status: 'pass' },
    { label: 'Net Content Declaration OK', status: 'pass' },
    { label: 'Importer / FSSAI License Missing', status: 'fail' },
    { label: 'Country of Origin Specified', status: 'pass' },
    { label: 'Consumer Care Info Defective', status: 'fail' }
  ];

  return (
    <div className="content-wrapper">
      <div className="results-wrapper">
        <h1 className="results-header-title">Results,</h1>

        {capturedImages.length > 0 && (
          <div className="multi-image-thumbs">
            {capturedImages.map((img, idx) => (
              <div
                key={idx}
                className={`thumb-container ${selectedIndex === idx ? 'active' : ''}`}
                onClick={() => setSelectedIndex(idx)}
              >
                <img src={img} alt={`Thumb ${idx}`} className="thumb-img" />
              </div>
            ))}
            <label className="add-more-thumb-btn">
              <IconPlus size={20} />
              <span>Add</span>
              <input
                type="file"
                accept="image/*"
                multiple
                style={{ display: 'none' }}
                onChange={onFileUpload}
              />
            </label>
          </div>
        )}

        <div className="results-grid">
          <div className="image-preview-panel">
            {currentImage ? (
              <img src={currentImage} alt="Scanned item" className="preview-img" />
            ) : (
              <span style={{ fontSize: '1.5rem', color: '#683c33', fontWeight: 600 }}>Image</span>
            )}
          </div>

          <div className="status-panel">
            <div className="compliance-list">
              {complianceItems.map((item, index) => (
                <div key={index} className={`compliance-item ${item.status}`}>
                  {item.label}
                </div>
              ))}
            </div>

            <button
              className="download-report-btn"
              onClick={() => alert('Downloading compliance report...')}
            >
              Download report
            </button>
          </div>
        </div>

        <div style={{ display: 'flex', gap: 12, marginTop: 12 }}>
          <button
            onClick={onAddMoreFromCamera}
            className="take-more-btn"
          >
            📷 Take More Photos
          </button>
        </div>
      </div>
    </div>
  );
}
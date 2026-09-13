import React from 'react';
import { IconCamera, IconImage } from './Icons';

export default function HomeView({ onTakePhoto, onFileUpload }) {
  return (
    <div className="content-wrapper">
      <div className="main-hero-card">
        <div className="logo-container">
          <svg className="logo-box-svg" viewBox="0 0 100 100" fill="none">
            <path d="M50 15 L85 32 L85 68 L50 85 L15 68 L15 32 Z" fill="#d09a69" stroke="#5c381e" strokeWidth="3" />
            <path d="M50 15 L85 32 L50 50 L15 32 Z" fill="#e8ba8c" stroke="#5c381e" strokeWidth="2" />
            <path d="M50 50 L50 85" stroke="#5c381e" strokeWidth="2" />
            <circle cx="55" cy="55" r="22" fill="white" stroke="#2b7a78" strokeWidth="4" />
            <line x1="70" y1="70" x2="85" y2="85" stroke="#2b7a78" strokeWidth="6" strokeLinecap="round" />
            <path d="M44 55 L52 62 L66 48" stroke="#2b7a78" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>

        <h1 className="app-title">LegalScanAI</h1>
        <p className="app-tagline">Check if your packaged products are legal or not.</p>

        <div className="action-cards-grid">
          <div className="action-card" onClick={onTakePhoto}>
            <IconCamera size={48} color="#4a441b" />
            <span className="action-card-text">Take a photo</span>
          </div>

          <label className="action-card">
            <IconImage size={48} color="#4a441b" />
            <span className="action-card-text">Upload photos</span>
            <input
              type="file"
              accept="image/*"
              multiple
              style={{ display: 'none' }}
              onChange={onFileUpload}
            />
          </label>
        </div>
      </div>
    </div>
  );
}
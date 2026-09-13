import React, { useRef, useState, useEffect } from 'react';
import { IconCamera, IconPlus } from './Icons';

export default function CameraView({ capturedImages, onCapture, onDone, onFileUpload }) {
  const videoRef = useRef(null);
  const [streamStarted, setStreamStarted] = useState(false);

  useEffect(() => {
    let activeStream = null;

    async function startCamera() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        activeStream = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          setStreamStarted(true);
        }
      } catch (err) {
        console.warn('Camera access unavailable:', err);
      }
    }

    startCamera();

    return () => {
      if (activeStream) {
        activeStream.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  const handleSnap = () => {
    if (videoRef.current && streamStarted) {
      const canvas = document.createElement('canvas');
      canvas.width = videoRef.current.videoWidth || 640;
      canvas.height = videoRef.current.videoHeight || 480;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);
        onCapture(canvas.toDataURL('image/png'));
      }
    } else {
      const mockImages = [
        'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=600&q=80',
        'https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?auto=format&fit=crop&w=600&q=80',
      ];
      onCapture(mockImages[capturedImages.length % mockImages.length]);
    }
  };

  return (
    <div className="content-wrapper">
      <div className="camera-view-container">
        <h2 style={{ color: '#594628' }}>Camera View</h2>

        <div className="camera-preview-box">
          <video ref={videoRef} autoPlay playsInline muted className="video-element" />
          {!streamStarted && (
            <div style={{ position: 'absolute', color: '#fff', textAlign: 'center' }}>
              <IconCamera size={48} color="#ffffff" />
              <p style={{ marginTop: 8 }}>Click red button to capture photo</p>
            </div>
          )}
        </div>

        {capturedImages.length > 0 && (
          <div className="multi-image-thumbs">
            {capturedImages.map((img, idx) => (
              <div key={idx} className="thumb-container">
                <img src={img} alt={`Cap ${idx}`} className="thumb-img" />
              </div>
            ))}
          </div>
        )}

        <div style={{ display: 'flex', gap: 16, alignItems: 'center', marginTop: 12 }}>
          <label className="icon-button" style={{ background: '#dfb28e', padding: 12, borderRadius: '50%' }}>
            <IconPlus size={24} />
            <input type="file" accept="image/*" multiple style={{ display: 'none' }} onChange={onFileUpload} />
          </label>

          <button className="shutter-btn" onClick={handleSnap} title="Take Photo" type="button" />

          {capturedImages.length > 0 && (
            <button onClick={onDone} className="done-btn" type="button">
              Done ({capturedImages.length})
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
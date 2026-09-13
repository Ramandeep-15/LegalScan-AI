import React, { useState } from 'react';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import BottomNav from './components/BottomNav';
import LoginView from './components/LoginView';
import HomeView from './components/HomeView';
import CameraView from './components/CameraView';
import ResultsView from './components/ResultsView';
import './App.css';

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(true);
  const [currentScreen, setCurrentScreen] = useState('home');
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [userRole, setUserRole] = useState('inspector');
  const [activeTab, setActiveTab] = useState('input');
  
  const [capturedImages, setCapturedImages] = useState([]);
  const [selectedIndex, setSelectedIndex] = useState(0);

  const handleFileUpload = (e) => {
    const files = Array.from(e.target.files);
    if (files.length > 0) {
      const newImages = files.map((file) => URL.createObjectURL(file));
      setCapturedImages((prev) => [...prev, ...newImages]);
      setCurrentScreen('results');
      setActiveTab('results');
    }
  };

  const handleCapturePhoto = (imageData) => {
    setCapturedImages((prev) => [...prev, imageData]);
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setCurrentScreen('login');
    setIsSidebarOpen(false);
  };

  return (
    <div className="app-container">
      {isLoggedIn && (
        <Navbar onToggleSidebar={() => setIsSidebarOpen(true)} />
      )}

      <Sidebar
        isOpen={isSidebarOpen}
        onClose={() => setIsSidebarOpen(false)}
        role={userRole}
        setRole={setUserRole}
        onLogout={handleLogout}
      />

      {!isLoggedIn || currentScreen === 'login' ? (
        <LoginView
          onLogin={() => {
            setIsLoggedIn(true);
            setCurrentScreen('home');
          }}
        />
      ) : currentScreen === 'home' ? (
        <HomeView
          onTakePhoto={() => setCurrentScreen('camera')}
          onFileUpload={handleFileUpload}
        />
      ) : currentScreen === 'camera' ? (
        <CameraView
          capturedImages={capturedImages}
          onCapture={handleCapturePhoto}
          onDone={() => {
            setCurrentScreen('results');
            setActiveTab('results');
          }}
          onFileUpload={handleFileUpload}
        />
      ) : (
        <ResultsView
          capturedImages={capturedImages}
          selectedIndex={selectedIndex}
          setSelectedIndex={setSelectedIndex}
          onAddMoreFromCamera={() => setCurrentScreen('camera')}
          onFileUpload={handleFileUpload}
        />
      )}

      {isLoggedIn && (
        <BottomNav
          activeTab={activeTab}
          setActiveTab={(tab) => {
            setActiveTab(tab);
            setCurrentScreen(tab === 'input' ? 'home' : 'results');
          }}
        />
      )}
    </div>
  );
}
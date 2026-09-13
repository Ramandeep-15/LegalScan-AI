import React from 'react';
import { IconImagePlus, IconFlask } from './Icons';

export default function BottomNav({ activeTab, setActiveTab }) {
  return (
    <nav className="bottom-float-nav">
      <button
        className={`float-tab ${activeTab === 'input' ? 'active' : ''}`}
        onClick={() => setActiveTab('input')}
      >
        <IconImagePlus size={20} />
      </button>
      <button
        className={`float-tab ${activeTab === 'results' ? 'active' : ''}`}
        onClick={() => setActiveTab('results')}
      >
        <IconFlask size={20} />
      </button>
    </nav>
  );
}
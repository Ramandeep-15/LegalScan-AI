import React from 'react';
import { IconUser, IconChevronDown, IconClock, IconSettings, IconLogOut } from './Icons';

export default function Sidebar({ isOpen, onClose, role, setRole, onLogout }) {
  if (!isOpen) return null;

  return (
    <>
      <div className="sidebar-overlay" onClick={onClose} />
      <aside className="sidebar">
        <div className="sidebar-header">
          <button className="icon-button" onClick={onClose} style={{ color: '#f7e3ca', fontSize: '1.2rem' }}>
            ✕
          </button>
        </div>

        <div className="user-profile">
          <div className="avatar-circle">
            <IconUser size={32} color="#3b2810" />
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 4, cursor: 'pointer' }}>
            <span style={{ fontWeight: 700, fontSize: '1.1rem' }}>Hi, user</span>
            <IconChevronDown size={18} />
          </div>
        </div>

        <div className="role-toggle-container">
          <button
            className={`role-btn ${role === 'consumer' ? 'active' : ''}`}
            onClick={() => setRole('consumer')}
          >
            Consumer
          </button>
          <button
            className={`role-btn ${role === 'inspector' ? 'active' : ''}`}
            onClick={() => setRole('inspector')}
          >
            Inspector
          </button>
        </div>

        <nav className="menu-list">
          <div className="menu-item">
            <IconClock size={20} />
            <span>Recent searches</span>
          </div>
          <div className="menu-item">
            <IconSettings size={20} />
            <span>Settings</span>
          </div>
        </nav>

        <div className="sidebar-footer">
          <div className="menu-item" onClick={onLogout}>
            <IconLogOut size={20} />
            <span>Logout</span>
          </div>
        </div>
      </aside>
    </>
  );
}
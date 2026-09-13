import React from 'react';
import { IconMenu, IconBell } from './Icons';

export default function Navbar({ onToggleSidebar }) {
  return (
    <>
      <header className="top-nav">
        <button className="icon-button" onClick={onToggleSidebar} aria-label="Toggle Menu">
          <IconMenu />
        </button>
        <button className="icon-button" aria-label="Notifications">
          <div style={{ position: 'relative' }}>
            <IconBell />
            <span className="notification-badge" />
          </div>
        </button>
      </header>
      <div className="nav-divider" />
    </>
  );
}
import React from 'react';

export default function LoginView({ onLogin }) {
  return (
    <div className="content-wrapper">
      <div className="main-hero-card" style={{ marginBottom: 20 }}>
        <h1 className="app-title">LegalScanAI</h1>
        <p className="app-tagline">Sign in to check compliance standards</p>
      </div>
      <form
        className="login-card"
        onSubmit={(e) => {
          e.preventDefault();
          onLogin();
        }}
      >
        <div className="form-group">
          <label>Email Address</label>
          <input type="email" placeholder="user@domain.com" required defaultValue="user@legalscan.ai" />
        </div>
        <div className="form-group">
          <label>Password</label>
          <input type="password" placeholder="••••••••" required defaultValue="123456" />
        </div>
        <button type="submit" className="submit-btn" style={{ marginTop: 8 }}>
          Log In
        </button>
        <button
          type="button"
          onClick={onLogin}
          className="guest-btn"
        >
          Continue as Guest
        </button>
      </form>
    </div>
  );
}
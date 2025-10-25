import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { FaKey, FaLock, FaUnlock, FaCube, FaCopy, FaCheckCircle, FaSpinner } from 'react-icons/fa';
import './App.css';

const API_URL = import.meta.env.VITE_PYTHON_API || 'http://127.0.0.1:5000';

function App() {
  const [publicKey, setPublicKey] = useState('');
  const [privateKey, setPrivateKey] = useState('');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [recipientPubKey, setRecipientPubKey] = useState('');
  const [recipientAddress, setRecipientAddress] = useState('');
  const [encryptResult, setEncryptResult] = useState(null);
  const [decryptRecordId, setDecryptRecordId] = useState('');
  const [decryptPrivateKey, setDecryptPrivateKey] = useState('');
  const [decryptedMessage, setDecryptedMessage] = useState('');
  const [totalRecords, setTotalRecords] = useState(0);
  const [notification, setNotification] = useState({ show: false, message: '', type: '' });

  useEffect(() => {
    fetchRecordCount();
  }, []);

  const showNotification = (message, type = 'success') => {
    setNotification({ show: true, message, type });
    setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
  };

  const fetchRecordCount = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/records/count`);
      setTotalRecords(response.data.count);
    } catch (error) {
      console.error('Error fetching record count:', error);
    }
  };

  const generateKeys = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/api/generate-keys`);
      setPublicKey(response.data.public_key);
      setPrivateKey(response.data.private_key);
      showNotification('🔑 Keys generated successfully!', 'success');
    } catch (error) {
      showNotification('❌ Failed to generate keys', 'error');
    } finally {
      setLoading(false);
    }
  };

  const encryptMessage = async () => {
    if (!recipientPubKey || !message || !recipientAddress) {
      showNotification('⚠️ Please fill all fields', 'warning');
      return;
    }
    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/api/encrypt`, {
        recipient_public_key: recipientPubKey,
        message: message,
        recipient_address: recipientAddress
      });
      setEncryptResult(response.data);
      fetchRecordCount();
      showNotification('✅ Message encrypted and stored on blockchain!', 'success');
      setMessage('');
      setRecipientPubKey('');
    } catch (error) {
      showNotification('❌ Encryption failed: ' + (error.response?.data?.error || error.message), 'error');
    } finally {
      setLoading(false);
    }
  };

  const decryptMessage = async () => {
    if (!decryptRecordId || !decryptPrivateKey) {
      showNotification('⚠️ Please provide record ID and private key', 'warning');
      return;
    }
    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/api/decrypt`, {
        record_id: parseInt(decryptRecordId),
        private_key: decryptPrivateKey
      });
      setDecryptedMessage(response.data.message);
      showNotification('🔓 Message decrypted successfully!', 'success');
    } catch (error) {
      showNotification('❌ Decryption failed: ' + (error.response?.data?.error || error.message), 'error');
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    showNotification('📋 Copied to clipboard!', 'success');
  };

  return (
    <div className="App">
      {/* Animated Background */}
      <div className="bg-animation"></div>

      {/* Notification Toast */}
      {notification.show && (
        <div className={`notification ${notification.type}`}>
          {notification.message}
        </div>
      )}

      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="logo">
            <FaCube className="logo-icon" />
            <h1>Quantum Vault</h1>
          </div>
          <div className="header-stats">
            <div className="stat-badge">
              <span className="stat-label">Total Records</span>
              <span className="stat-value">{totalRecords}</span>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="hero">
        <h2 className="hero-title">
          <span className="gradient-text">Quantum-Resistant</span> Data Vault
        </h2>
        <p className="hero-subtitle">
          Secure your data with Kyber512 post-quantum cryptography on the blockchain
        </p>
        <div className="tech-badges">
          <span className="badge">Kyber512</span>
          <span className="badge">AES-GCM</span>
          <span className="badge">Ethereum</span>
        </div>
      </section>

      {/* Main Content */}
      <main className="main-content">

        {/* Key Generation Card */}
        <div className="card glow-card">
          <div className="card-header">
            <FaKey className="card-icon" />
            <h3>Generate Key Pair</h3>
          </div>
          <p className="card-description">
            Generate a quantum-resistant Kyber512 key pair. Keep your private key secure!
          </p>
          <button
            onClick={generateKeys}
            disabled={loading}
            className="btn btn-primary"
          >
            {loading ? <FaSpinner className="spin" /> : <FaKey />}
            Generate Keys
          </button>

          {publicKey && (
            <div className="key-display">
              <div className="key-section">
                <label>Public Key (Share this)</label>
                <div className="key-value">
                  <code>{publicKey.substring(0, 60)}...</code>
                  <button onClick={() => copyToClipboard(publicKey)} className="btn-icon">
                    <FaCopy />
                  </button>
                </div>
              </div>
              <div className="key-section">
                <label>Private Key (Keep secret!)</label>
                <div className="key-value private">
                  <code>{privateKey.substring(0, 60)}...</code>
                  <button onClick={() => copyToClipboard(privateKey)} className="btn-icon">
                    <FaCopy />
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Encrypt Message Card */}
        <div className="card glow-card">
          <div className="card-header">
            <FaLock className="card-icon" />
            <h3>Encrypt Message</h3>
          </div>
          <p className="card-description">
            Send a quantum-resistant encrypted message to someone
          </p>

          <div className="form-group">
            <label>Recipient's Public Key</label>
            <textarea
              value={recipientPubKey}
              onChange={(e) => setRecipientPubKey(e.target.value)}
              placeholder="Paste recipient's public key here..."
              rows="3"
            />
          </div>

          <div className="form-group">
            <label>Recipient's Ethereum Address</label>
            <input
              type="text"
              value={recipientAddress}
              onChange={(e) => setRecipientAddress(e.target.value)}
              placeholder="0x..."
            />
          </div>

          <div className="form-group">
            <label>Your Message</label>
            <textarea
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Type your secret message here..."
              rows="4"
            />
          </div>

          <button
            onClick={encryptMessage}
            disabled={loading}
            className="btn btn-success"
          >
            {loading ? <FaSpinner className="spin" /> : <FaLock />}
            Encrypt & Store on Blockchain
          </button>

          {encryptResult && (
            <div className="result-box success-box">
              <FaCheckCircle className="result-icon" />
              <div className="result-content">
                <h4>Message Encrypted Successfully!</h4>
                <p><strong>Record ID:</strong> {encryptResult.record_id}</p>
                <p><strong>Transaction Hash:</strong></p>
                <code>{encryptResult.transaction_hash}</code>
                <p className="hint">Share the Record ID with the recipient so they can decrypt it</p>
              </div>
            </div>
          )}
        </div>

        {/* Decrypt Message Card */}
        <div className="card glow-card">
          <div className="card-header">
            <FaUnlock className="card-icon" />
            <h3>Decrypt Message</h3>
          </div>
          <p className="card-description">
            Retrieve and decrypt a message using your private key
          </p>

          <div className="form-group">
            <label>Record ID</label>
            <input
              type="number"
              value={decryptRecordId}
              onChange={(e) => setDecryptRecordId(e.target.value)}
              placeholder="Enter record ID..."
            />
          </div>

          <div className="form-group">
            <label>Your Private Key</label>
            <textarea
              value={decryptPrivateKey}
              onChange={(e) => setDecryptPrivateKey(e.target.value)}
              placeholder="Paste your private key here..."
              rows="3"
            />
          </div>

          <button
            onClick={decryptMessage}
            disabled={loading}
            className="btn btn-warning"
          >
            {loading ? <FaSpinner className="spin" /> : <FaUnlock />}
            Decrypt Message
          </button>

          {decryptedMessage && (
            <div className="result-box decrypt-box">
              <FaCheckCircle className="result-icon" />
              <div className="result-content">
                <h4>Decrypted Message:</h4>
                <div className="decrypted-message">
                  {decryptedMessage}
                </div>
              </div>
            </div>
          )}
        </div>

      </main>

      {/* Footer */}
      <footer className="footer">
        <p>Powered by Kyber512 Post-Quantum Cryptography</p>
        <p className="footer-small">
          Built with React • Flask • Solidity • Hardhat
        </p>
      </footer>
    </div>
  );
}

export default App;
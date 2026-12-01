// Main entry point for PulseSplit

import { State } from './state.js';
import { Ledger } from './ledger.js';
import { IO } from './io.js';

// Initialize app
const state = new State();
const ledger = new Ledger();
const io = new IO();

// Load demo data on startup
state.resetDemoData();

// Render initial UI
function render() {
  // Implement rendering logic here
  // This would update the DOM based on current state
}

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
  render();
  // Add event handlers for form submissions, button clicks, etc.
});
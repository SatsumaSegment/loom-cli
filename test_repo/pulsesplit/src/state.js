// State management for PulseSplit

export class State {
  constructor() {
    this.groupName = '';
    this.currency = 'USD';
    this.members = [];
    this.expenses = [];
    this.currentExpense = {
      title: '',
      amount: 0,
      paidBy: null,
      splitType: 'equal',
      shares: {}
    };
  }

  // Load demo data
  resetDemoData() {
    this.groupName = 'Lake Cabin Weekend';
    this.currency = 'USD';
    this.members = [
      { id: 'm_1', name: 'Alex' },
      { id: 'm_2', name: 'Sam' },
      { id: 'm_3', name: 'Jordan' }
    ];
    this.expenses = [
      {
        id: 'e_1',
        title: 'Groceries & Coffee',
        amount: 96.00,
        paidBy: 'm_1',
        date: '2026-11-28',
        category: 'Food',
        splitType: 'equal',
        shares: {
          'm_1': 32.00,
          'm_2': 32.00,
          'm_3': 32.00
        }
      }
    ];
  }

  // Save state to localStorage
  save() {
    localStorage.setItem('pulsesplit-state', JSON.stringify(this));
  }

  // Load state from localStorage
  load() {
    const saved = localStorage.getItem('pulsesplit-state');
    if (saved) {
      Object.assign(this, JSON.parse(saved));
    }
  }
}
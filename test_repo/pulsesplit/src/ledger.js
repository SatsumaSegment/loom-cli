// Ledger logic for PulseSplit

export class Ledger {
  constructor(state) {
    this.state = state;
  }

  // Validate split configuration
  validateSplit(expense) {
    const { splitType, shares, amount } = expense;
    
    // Equal split validation
    if (splitType === 'equal') {
      const participants = Object.keys(shares);
      if (participants.length === 0) {
        return "No participants selected for equal split";
      }
      const perPerson = amount / participants.length;
      
      // Check for penny drift
      const total = Math.round(participants.length * perPerson * 100) / 100;
      if (Math.abs(total - amount) > 0.01) {
        return `Equal split requires ${participants.length} equal shares of $${perPerson.toFixed(2)} (total $${total.toFixed(2)})`;
      }
    }
    
    // Exact split validation
    if (splitType === 'exact') {
      const total = Object.values(shares).reduce((sum, val) => sum + val, 0);
      if (Math.abs(total - amount) > 0.01) {
        return `Shares total $${total.toFixed(2)}, expected $${amount.toFixed(2)}`;
      }
    }
    
    // Percentage split validation
    if (splitType === 'percentage') {
      const totalPercent = Object.values(shares).reduce((sum, val) => sum + val, 0);
      if (Math.abs(totalPercent - 100) > 0.01) {
        return `Percentages total ${totalPercent}%, expected 100%`;
      }
    }
    
    return null;
  }

  // Calculate net balances
  calculateBalances() {
    const balances = {};
    
    // Initialize balances
    this.state.members.forEach(member => {
      balances[member.id] = 0;
    });
    
    // Update balances for each expense
    this.state.expenses.forEach(expense => {
      const { paidBy, shares } = expense;
      
      // Record payment
      balances[paidBy] -= expense.amount;
      
      // Distribute to participants
      Object.entries(shares).forEach(([memberId, amount]) => {
        balances[memberId] += parseFloat(amount);
      });
    });
    
    return balances;
  }

  // Generate settlement plan
  generateSettlement() {
    const balances = this.calculateBalances();
    const settlement = [];
    const creditors = {};
    const debtors = {};
    
    // Identify creditors and debtors
    Object.entries(balances).forEach(([id, balance]) => {
      if (balance > 0) {
        creditors[id] = balance;
      } else if (balance < 0) {
        debtors[id] = Math.abs(balance);
      }
    });
    
    // Create settlement pairs
    Object.entries(creditors).forEach(([creditor, credit]) => {
      Object.entries(debtors).forEach(([debtor, debt]) => {
        const amount = Math.min(credit, debt);\n        
        // Record transaction
        settlement.push({
          from: debtor,
          to: creditor,
          amount: amount
        });
        
        // Update remaining balances
        creditors[creditor] -= amount;
        debtors[debtor] -= amount;
        
        // Remove if balance is zero
        if (creditors[creditor] === 0) delete creditors[creditor];
        if (debtors[debtor] === 0) delete debtors[debtor];
      });
    });
    
    return settlement;
  }
}
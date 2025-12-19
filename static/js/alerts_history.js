// Alert History Page JavaScript

let allAlerts = [];
let filteredAlerts = [];

document.addEventListener('DOMContentLoaded', function() {
    loadAllAlerts();
    
    document.getElementById('applyFiltersBtn').addEventListener('click', applyFilters);
    document.getElementById('clearFiltersBtn').addEventListener('click', clearFilters);
    
    // Allow Enter key to apply filters
    document.getElementById('symbolFilter').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            applyFilters();
        }
    });
});

async function loadAllAlerts() {
    const loadingDiv = document.getElementById('loadingAlerts');
    const table = document.getElementById('alertsTable');
    const emptyDiv = document.getElementById('emptyHistory');
    
    try {
        loadingDiv.style.display = 'block';
        table.style.display = 'none';
        emptyDiv.style.display = 'none';
        
        const response = await fetch('/api/alerts/all?limit=200&include_acknowledged=true');
        const data = await response.json();
        
        allAlerts = data.alerts || [];
        filteredAlerts = [...allAlerts];
        
        displayAlerts(filteredAlerts);
    } catch (error) {
        console.error('Error loading alerts:', error);
        loadingDiv.innerHTML = '<i class="fas fa-exclamation-triangle"></i> Error loading alerts';
    } finally {
        loadingDiv.style.display = 'none';
    }
}

function applyFilters() {
    const symbolFilter = document.getElementById('symbolFilter').value.trim().toUpperCase();
    const signalFilter = document.getElementById('signalFilter').value;
    
    filteredAlerts = allAlerts.filter(alert => {
        const matchesSymbol = !symbolFilter || alert.symbol.toUpperCase().includes(symbolFilter);
        const matchesSignal = !signalFilter || alert.signal === signalFilter;
        return matchesSymbol && matchesSignal;
    });
    
    displayAlerts(filteredAlerts);
}

function clearFilters() {
    document.getElementById('symbolFilter').value = '';
    document.getElementById('signalFilter').value = '';
    filteredAlerts = [...allAlerts];
    displayAlerts(filteredAlerts);
}

function displayAlerts(alerts) {
    const tableBody = document.getElementById('alertsTableBody');
    const table = document.getElementById('alertsTable');
    const emptyDiv = document.getElementById('emptyHistory');
    
    tableBody.innerHTML = '';
    
    if (alerts.length === 0) {
        table.style.display = 'none';
        emptyDiv.style.display = 'block';
        return;
    }
    
    table.style.display = 'table';
    emptyDiv.style.display = 'none';
    
    alerts.forEach(alert => {
        const row = document.createElement('tr');
        row.setAttribute('data-alert-id', alert.id); // Add data attribute for easy lookup
        
        const date = new Date(alert.timestamp);
        const dateStr = date.toLocaleDateString();
        const timeStr = date.toLocaleTimeString();
        
        const statusText = alert.acknowledged ? 
            '<span style="color: #4caf50;"><i class="fas fa-check-circle"></i> Acknowledged</span>' : 
            '<span style="color: #ff9800;"><i class="fas fa-clock"></i> Pending</span>';
        
        const acknowledgeBtn = alert.acknowledged ? 
            '' : 
            `<button class="acknowledge-btn" onclick="acknowledgeAlert(${alert.id}, event); return false;" title="Mark as acknowledged">
                <i class="fas fa-check"></i> Mark Read
            </button>`;
        
        row.innerHTML = `
            <td>
                <div style="font-weight: 500;">${dateStr}</div>
                <div style="font-size: 0.85em; color: #666;">${timeStr}</div>
            </td>
            <td><strong style="color: #2a5298;">${alert.symbol}</strong></td>
            <td>
                <span class="signal-badge-table ${alert.signal.toLowerCase()}">${alert.signal}</span>
            </td>
            <td><strong>$${alert.price.toFixed(2)}</strong></td>
            <td style="max-width: 300px;">${alert.message || 'No message'}</td>
            <td>
                <div style="display: flex; align-items: center; gap: 10px;">
                    ${statusText}
                    ${acknowledgeBtn}
                </div>
            </td>
        `;
        
        tableBody.appendChild(row);
    });
}

async function acknowledgeAlert(alertId, event) {
    // Prevent any default behavior that might cause page jump
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    
    try {
        const response = await fetch(`/api/alerts/${alertId}/acknowledge`, {
            method: 'POST'
        });
        
        if (response.ok) {
            // Update the specific row without reloading
            const row = document.querySelector(`tr[data-alert-id="${alertId}"]`);
            if (row) {
                // Update the status cell
                const statusCell = row.querySelector('td:last-child');
                statusCell.innerHTML = `
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span style="color: #4caf50;"><i class="fas fa-check-circle"></i> Acknowledged</span>
                    </div>
                `;
                
                // Update the alert in our local array
                const alert = allAlerts.find(a => a.id === alertId);
                if (alert) {
                    alert.acknowledged = true;
                }
            }
        } else {
            console.error('Failed to acknowledge alert');
        }
    } catch (error) {
        console.error('Error acknowledging alert:', error);
    }
    
    return false; // Prevent any default behavior
}


// Update current time every second
function updateCurrentTime() {
    const now = new Date();
    const options = { 
        weekday: 'short', 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        timeZone: 'Asia/Kolkata',
        hour12: true
    };
    
    const istTime = now.toLocaleString('en-IN', options);
    const timeElement = document.getElementById('current-time');
    if (timeElement) {
        timeElement.textContent = istTime;
    }
}

// Countdown timer for auto-refresh
function startCountdown() {
    let minutes = 10;
    let seconds = 0;
    const countdownElement = document.getElementById('countdown');
    
    if (!countdownElement) return;
    
    function updateCountdown() {
        if (seconds === 0) {
            if (minutes === 0) {
                location.reload();
                return;
            }
            minutes--;
            seconds = 59;
        } else {
            seconds--;
        }
        
        countdownElement.textContent = 
            `Auto-refresh in: ${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')} minutes`;
    }
    
    // Update immediately
    updateCountdown();
    
    // Update every second
    setInterval(updateCountdown, 1000);
}

// Add temperature color coding
function addTemperatureColors() {
    const rows = document.querySelectorAll('tbody tr');
    
    rows.forEach(row => {
        const tempCell = row.cells[1]; // Current Temp column
        if (tempCell) {
            const tempText = tempCell.textContent.trim();
            const temp = parseFloat(tempText);
            
            if (!isNaN(temp)) {
                if (temp > 35) {
                    tempCell.classList.add('temp-high');
                    tempCell.title = "High temperature alert";
                } else if (temp < 20) {
                    tempCell.classList.add('temp-low');
                    tempCell.title = "Low temperature";
                } else {
                    tempCell.classList.add('temp-normal');
                }
            }
        }
        
        // Add tooltip for high rain probability
        const rainCell = row.cells[5]; // Rain probability column
        if (rainCell) {
            const rainText = rainCell.textContent.replace('%', '').trim();
            const rainProb = parseFloat(rainText);
            
            if (!isNaN(rainProb)) {
                if (rainProb > 70) {
                    row.classList.add('high-rain');
                    row.title = "⚠️ High rain probability expected (>70%)";
                } else if (rainProb > 40) {
                    row.title = "Moderate rain probability expected";
                }
            }
        }
    });
}

// Add row click functionality
function setupTableInteractivity() {
    const rows = document.querySelectorAll('tbody tr');
    let selectedRows = new Set();
    
    rows.forEach(row => {
        // Click to highlight/unhighlight
        row.addEventListener('click', function(e) {
            if (e.ctrlKey || e.metaKey) {
                // Ctrl+Click to select multiple
                this.classList.toggle('highlight');
                if (this.classList.contains('highlight')) {
                    selectedRows.add(this);
                } else {
                    selectedRows.delete(this);
                }
            } else {
                // Single click to select one
                rows.forEach(r => {
                    r.classList.remove('highlight');
                    selectedRows.delete(r);
                });
                this.classList.add('highlight');
                selectedRows.add(this);
            }
            
            updateSelectedCount();
        });
        
        // Double click to show details
        row.addEventListener('dblclick', function() {
            const district = this.cells[0].textContent;
            const temp = this.cells[1].textContent;
            const rain = this.cells[5].textContent;
            
            alert(`District: ${district}\nCurrent Temperature: ${temp}\nRain Probability: ${rain}`);
        });
    });
    
    function updateSelectedCount() {
        // Optional: Show count of selected rows
        const count = selectedRows.size;
        if (count > 0) {
            console.log(`${count} district(s) selected`);
        }
    }
}

// Export data as CSV
function exportToCSV() {
    const rows = document.querySelectorAll('tbody tr');
    let csvContent = "District,Current Temp (°C),Humidity (%),24h Min Temp (°C),24h Max Temp (°C),Max Rain Probability (%),Updated At (IST)\n";
    
    rows.forEach(row => {
        const cells = row.cells;
        const rowData = Array.from(cells).map(cell => {
            let text = cell.textContent.trim();
            // Remove strong tags from rain percentage
            text = text.replace('<strong>', '').replace('</strong>', '');
            // Wrap in quotes if contains comma
            return text.includes(',') ? `"${text}"` : text;
        }).join(',');
        csvContent += rowData + '\n';
    });
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `andhra_weather_${new Date().toISOString().split('T')[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    // Show notification
    showNotification('Data exported successfully as CSV!', 'success');
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 25px;
        background: ${type === 'success' ? '#27ae60' : '#3498db'};
        color: white;
        border-radius: 8px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        z-index: 1000;
        animation: slideIn 0.3s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Add animation styles
function addNotificationStyles() {
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        @keyframes slideOut {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
        
        .notification {
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .notification::before {
            font-family: 'Font Awesome 6 Free';
            font-weight: 900;
            font-size: 18px;
        }
        
        .notification-success::before {
            content: '✓';
        }
        
        .notification-info::before {
            content: 'ℹ';
        }
    `;
    document.head.appendChild(style);
}

// Initialize everything when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('🌤 Andhra Pradesh Weather Dashboard Loaded');
    console.log('📊 Showing data for 26 districts');
    console.log('🔄 Auto-refresh every 10 minutes');
    
    // Add notification styles
    addNotificationStyles();
    
    // Update time immediately and every second
    updateCurrentTime();
    setInterval(updateCurrentTime, 1000);
    
    // Start countdown
    startCountdown();
    
    // Add temperature color coding
    addTemperatureColors();
    
    // Setup table interactivity
    setupTableInteractivity();
    
    // Auto-refresh every 10 minutes
    setTimeout(function() {
        showNotification('Refreshing weather data...', 'info');
        setTimeout(() => location.reload(), 1000);
    }, 600000); // 10 minutes
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl+R to refresh
        if (e.ctrlKey && e.key === 'r') {
            e.preventDefault();
            showNotification('Manual refresh triggered...', 'info');
            setTimeout(() => location.reload(), 500);
        }
        // Ctrl+E to export
        if (e.ctrlKey && e.key === 'e') {
            e.preventDefault();
            exportToCSV();
        }
        // Escape to clear selection
        if (e.key === 'Escape') {
            document.querySelectorAll('.highlight').forEach(row => {
                row.classList.remove('highlight');
            });
        }
    });
    
    // Add help tooltip
    console.log('\n🎯 Keyboard shortcuts:');
    console.log('   Ctrl+R - Refresh dashboard');
    console.log('   Ctrl+E - Export data as CSV');
    console.log('   Click - Select district');
    console.log('   Ctrl+Click - Select multiple districts');
    console.log('   Double click - View district details');
    console.log('   Escape - Clear selection');
});
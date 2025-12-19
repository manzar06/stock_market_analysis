// Main JavaScript file for Stock Market Analysis System

let currentChart = null;
let currentChartType = 'price';
let currentChartData = null;
let searchTimeout = null;
let currentTopCategory = 'gainers';
let currentStockSymbol = '';
let currentStockName = '';

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    loadAlerts();
    loadPopularStocks();
    loadTopStocks('gainers');
    
    // Auto-refresh alerts every 30 seconds
    setInterval(loadAlerts, 30000);
    // Auto-refresh top stocks every 5 minutes
    setInterval(() => loadTopStocks(currentTopCategory), 300000);
});

function initializeEventListeners() {
    const searchBtn = document.getElementById('searchBtn');
    const symbolInput = document.getElementById('symbolInput');
    const refreshAlertsBtn = document.getElementById('refreshAlertsBtn');
    const tabButtons = document.querySelectorAll('.tab-btn');
    const topStockTabs = document.querySelectorAll('.top-stock-tab');
    
    searchBtn.addEventListener('click', handleSearch);
    symbolInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            handleSearch();
        }
    });
    
    // Search autocomplete
    symbolInput.addEventListener('input', function(e) {
        const query = e.target.value.trim();
        if (query.length >= 2) {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => searchStocks(query), 300);
        } else {
            hideSearchSuggestions();
        }
    });
    
    // Hide suggestions when clicking outside
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.search-wrapper')) {
            hideSearchSuggestions();
        }
    });
    
    refreshAlertsBtn.addEventListener('click', function() {
        refreshAlerts();
    });
    
    tabButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            if (currentChartData) {
                switchChart(this.dataset.chart, currentChartData);
            }
        });
    });
    
    // Top stocks tabs
    topStockTabs.forEach(btn => {
        btn.addEventListener('click', function() {
            const category = this.dataset.category;
            currentTopCategory = category;
            
            // Update active tab
            topStockTabs.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            loadTopStocks(category);
        });
    });
    
    // Terms section toggle
    const toggleTermsBtn = document.getElementById('toggleTermsBtn');
    const termsContent = document.getElementById('termsContent');
    const termsHeader = document.querySelector('.terms-header');
    
    if (toggleTermsBtn && termsContent) {
        function toggleTerms() {
            const isVisible = termsContent.style.display !== 'none';
            termsContent.style.display = isVisible ? 'none' : 'block';
            toggleTermsBtn.classList.toggle('active');
        }
        
        toggleTermsBtn.addEventListener('click', toggleTerms);
        termsHeader.addEventListener('click', toggleTerms);
    }
}

async function handleSearch() {
    const symbol = document.getElementById('symbolInput').value.trim().toUpperCase();
    
    if (!symbol) {
        alert('Please enter a stock symbol');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch(`/api/stock/${symbol}`);
        const data = await response.json();
        
        if (data.error) {
            alert(data.error);
            hideLoading();
            return;
        }
        
        displayStockData(data);
        hideLoading();
    } catch (error) {
        console.error('Error fetching stock data:', error);
        alert('Error fetching stock data. Please try again.');
        hideLoading();
    }
}

function displayStockData(data) {
    // Store current stock info globally
    currentStockSymbol = data.symbol;
    currentStockName = data.stock_info.name;
    
    // Display stock info
    document.getElementById('stockName').textContent = data.stock_info.name;
    document.getElementById('stockSymbol').textContent = data.symbol;
    document.getElementById('currentPrice').textContent = `$${data.current_price.toFixed(2)}`;
    document.getElementById('stockSector').textContent = data.stock_info.sector;
    document.getElementById('stockIndustry').textContent = data.stock_info.industry;
    
    // Display signal
    const signalBadge = document.getElementById('signalBadge');
    const signalText = document.getElementById('signalText');
    signalBadge.className = `signal-badge ${data.signal.toLowerCase()}`;
    signalText.textContent = data.signal;
    
    // Display indicators
    document.getElementById('rsiValue').textContent = data.indicators.rsi.toFixed(2);
    document.getElementById('smaShortValue').textContent = `$${data.indicators.sma_short.toFixed(2)}`;
    document.getElementById('smaLongValue').textContent = `$${data.indicators.sma_long.toFixed(2)}`;
    document.getElementById('macdValue').textContent = data.indicators.macd.toFixed(4);
    document.getElementById('supportValue').textContent = `$${data.indicators.support.toFixed(2)}`;
    document.getElementById('resistanceValue').textContent = `$${data.indicators.resistance.toFixed(2)}`;
    
    // Display reasons
    const reasonsList = document.getElementById('reasonsList');
    reasonsList.innerHTML = '';
    data.reasons.forEach(reason => {
        const reasonItem = document.createElement('div');
        reasonItem.className = 'reason-item';
        reasonItem.textContent = reason;
        reasonsList.appendChild(reasonItem);
    });
    
    document.getElementById('buyScore').textContent = data.buy_score;
    document.getElementById('sellScore').textContent = data.sell_score;
    
    // Show panels
    document.getElementById('stockInfo').style.display = 'block';
    document.getElementById('indicatorsPanel').style.display = 'block';
    document.getElementById('signalReasons').style.display = 'block';
    document.getElementById('chartsContainer').style.display = 'block';
    
    // Store chart data globally
    currentChartData = data.chart_data;
    
    // Update chart
    updateChart(data.chart_data);
}

function updateChart(chartData) {
    currentChartData = chartData;
    switchChart(currentChartType, chartData);
}

function switchChart(chartType, chartData = null) {
    currentChartType = chartType;
    
    // Update tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.chart === chartType) {
            btn.classList.add('active');
        }
    });
    
    // Use stored chart data if none provided
    if (!chartData) {
        chartData = currentChartData;
    }
    
    if (!chartData) {
        return;
    }
    
    // Calculate axis ranges from data
    const allPrices = [
        ...chartData.prices.close,
        ...chartData.indicators.sma_short.filter(v => v > 0),
        ...chartData.indicators.sma_long.filter(v => v > 0)
    ];
    const minPrice = Math.min(...allPrices);
    const maxPrice = Math.max(...allPrices);
    const priceRange = maxPrice - minPrice;
    const pricePadding = priceRange * 0.1; // 10% padding
    
    const allRSI = chartData.indicators.rsi.filter(v => !isNaN(v) && v > 0);
    const minRSI = Math.min(...allRSI, 0);
    const maxRSI = Math.max(...allRSI, 100);
    
    const allMACD = [
        ...chartData.indicators.macd.filter(v => !isNaN(v)),
        ...chartData.indicators.macd_signal.filter(v => !isNaN(v))
    ];
    const minMACD = Math.min(...allMACD);
    const maxMACD = Math.max(...allMACD);
    const macdRange = maxMACD - minMACD;
    const macdPadding = macdRange * 0.2; // 20% padding
    
    let trace = [];
    let layout = {};
    
    switch(chartType) {
        case 'price':
            trace = [
                {
                    x: chartData.dates,
                    y: chartData.prices.close,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Close Price',
                    line: { color: '#2a5298', width: 2 }
                },
                {
                    x: chartData.dates,
                    y: chartData.indicators.sma_short,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'SMA (20)',
                    line: { color: '#ff9800', width: 1, dash: 'dash' }
                },
                {
                    x: chartData.dates,
                    y: chartData.indicators.sma_long,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'SMA (50)',
                    line: { color: '#4caf50', width: 1, dash: 'dash' }
                }
            ];
            layout = {
                title: `${currentStockSymbol} (${currentStockName}) - Stock Price with Moving Averages`,
                xaxis: { 
                    title: 'Date',
                    type: 'date',
                    range: [chartData.dates[0], chartData.dates[chartData.dates.length - 1]]
                },
                yaxis: { 
                    title: 'Price ($)',
                    range: [minPrice - pricePadding, maxPrice + pricePadding]
                },
                hovermode: 'x unified',
                dragmode: 'pan'
            };
            break;
            
        case 'rsi':
            trace = [
                {
                    x: chartData.dates,
                    y: chartData.indicators.rsi,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'RSI',
                    line: { color: '#2a5298', width: 2 }
                },
                {
                    x: chartData.dates,
                    y: Array(chartData.dates.length).fill(70),
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Overbought (70)',
                    line: { color: '#f44336', width: 1, dash: 'dash' }
                },
                {
                    x: chartData.dates,
                    y: Array(chartData.dates.length).fill(30),
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Oversold (30)',
                    line: { color: '#4caf50', width: 1, dash: 'dash' }
                }
            ];
            layout = {
                title: `${currentStockSymbol} (${currentStockName}) - Relative Strength Index (RSI)`,
                xaxis: { 
                    title: 'Date',
                    type: 'date',
                    range: [chartData.dates[0], chartData.dates[chartData.dates.length - 1]]
                },
                yaxis: { 
                    title: 'RSI',
                    range: [Math.max(0, minRSI - 5), Math.min(100, maxRSI + 5)]
                },
                hovermode: 'x unified',
                dragmode: 'pan'
            };
            break;
            
        case 'macd':
            trace = [
                {
                    x: chartData.dates,
                    y: chartData.indicators.macd,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'MACD',
                    line: { color: '#2a5298', width: 2 }
                },
                {
                    x: chartData.dates,
                    y: chartData.indicators.macd_signal,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Signal',
                    line: { color: '#ff9800', width: 2 }
                },
                {
                    x: chartData.dates,
                    y: chartData.indicators.macd_histogram,
                    type: 'bar',
                    name: 'Histogram',
                    marker: { color: chartData.indicators.macd_histogram.map(v => v >= 0 ? '#4caf50' : '#f44336') }
                }
            ];
            layout = {
                title: `${currentStockSymbol} (${currentStockName}) - MACD Indicator`,
                xaxis: { 
                    title: 'Date',
                    type: 'date',
                    range: [chartData.dates[0], chartData.dates[chartData.dates.length - 1]]
                },
                yaxis: { 
                    title: 'MACD',
                    range: [minMACD - macdPadding, maxMACD + macdPadding]
                },
                hovermode: 'x unified',
                dragmode: 'pan'
            };
            break;
            
        case 'bollinger':
            trace = [
                {
                    x: chartData.dates,
                    y: chartData.prices.close,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Close Price',
                    line: { color: '#2a5298', width: 2 }
                },
                {
                    x: chartData.dates,
                    y: chartData.indicators.bb_upper,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Upper Band',
                    line: { color: '#f44336', width: 1, dash: 'dash' }
                },
                {
                    x: chartData.dates,
                    y: chartData.indicators.bb_middle,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Middle Band (SMA)',
                    line: { color: '#999', width: 1 }
                },
                {
                    x: chartData.dates,
                    y: chartData.indicators.bb_lower,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Lower Band',
                    line: { color: '#4caf50', width: 1, dash: 'dash' }
                }
            ];
            const allBBPrices = [
                ...chartData.prices.close,
                ...chartData.indicators.bb_upper.filter(v => v > 0),
                ...chartData.indicators.bb_lower.filter(v => v > 0)
            ];
            const minBBPrice = Math.min(...allBBPrices);
            const maxBBPrice = Math.max(...allBBPrices);
            const bbPriceRange = maxBBPrice - minBBPrice;
            const bbPricePadding = bbPriceRange * 0.1;
            
            layout = {
                title: `${currentStockSymbol} (${currentStockName}) - Bollinger Bands`,
                xaxis: { 
                    title: 'Date',
                    type: 'date',
                    range: [chartData.dates[0], chartData.dates[chartData.dates.length - 1]]
                },
                yaxis: { 
                    title: 'Price ($)',
                    range: [minBBPrice - bbPricePadding, maxBBPrice + bbPricePadding]
                },
                hovermode: 'x unified',
                dragmode: 'pan'
            };
            break;
    }
    
    const config = {
        responsive: true,
        displayModeBar: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['zoom2d', 'lasso2d', 'select2d', 'hoverClosestCartesian', 'hoverCompareCartesian'],
        toImageButtonOptions: {
            format: 'png',
            filename: `${currentStockSymbol}_${currentChartType}`,
            height: 600,
            width: 1200,
            scale: 1
        },
        scrollZoom: true,
        doubleClick: 'reset',
        showTips: true
    };
    
    Plotly.newPlot('chartDiv', trace, layout, config);
}

async function refreshAlerts() {
    const refreshBtn = document.getElementById('refreshAlertsBtn');
    const icon = refreshBtn.querySelector('i');
    
    // Add spinning animation
    icon.classList.add('fa-spin');
    refreshBtn.disabled = true;
    refreshBtn.style.opacity = '0.7';
    
    try {
        await loadAlerts();
    } finally {
        // Remove spinning animation after a short delay
        setTimeout(() => {
            icon.classList.remove('fa-spin');
            refreshBtn.disabled = false;
            refreshBtn.style.opacity = '1';
        }, 500);
    }
}

async function loadAlerts() {
    try {
        // Only show non-acknowledged alerts on home page
        const response = await fetch('/api/alerts?limit=10&include_acknowledged=false');
        const data = await response.json();
        
        displayAlerts(data.alerts);
    } catch (error) {
        console.error('Error loading alerts:', error);
    }
}

function displayAlerts(alerts) {
    const alertsList = document.getElementById('alertsList');
    
    if (alerts.length === 0) {
        alertsList.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-inbox"></i>
                <p>No alerts yet</p>
            </div>
        `;
        return;
    }
    
    alertsList.innerHTML = '';
    
    alerts.forEach(alert => {
        const alertItem = document.createElement('div');
        alertItem.className = `alert-item ${alert.signal.toLowerCase()}`;
        
        const date = new Date(alert.timestamp);
        const timeStr = date.toLocaleString();
        
        alertItem.innerHTML = `
            <div class="alert-header">
                <span class="alert-symbol">${alert.symbol}</span>
                <span class="alert-signal ${alert.signal.toLowerCase()}">${alert.signal}</span>
            </div>
            <div class="alert-price">Price: $${alert.price.toFixed(2)}</div>
            ${alert.message ? `<div class="alert-message">${alert.message}</div>` : ''}
            <div class="alert-time">${timeStr}</div>
        `;
        
        alertsList.appendChild(alertItem);
    });
}

function showLoading() {
    document.getElementById('loadingOverlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingOverlay').style.display = 'none';
}

async function searchStocks(query) {
    try {
        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
        const data = await response.json();
        
        if (data.results && data.results.length > 0) {
            showSearchSuggestions(data.results);
        } else {
            hideSearchSuggestions();
        }
    } catch (error) {
        console.error('Error searching stocks:', error);
        hideSearchSuggestions();
    }
}

function showSearchSuggestions(results) {
    const suggestionsDiv = document.getElementById('searchSuggestions');
    suggestionsDiv.innerHTML = '';
    
    results.forEach(stock => {
        const item = document.createElement('div');
        item.className = 'search-suggestion-item';
        item.innerHTML = `
            <div>
                <div class="suggestion-symbol">${stock.symbol}</div>
                <div class="suggestion-name">${stock.name}</div>
            </div>
        `;
        item.addEventListener('click', function() {
            document.getElementById('symbolInput').value = stock.symbol;
            hideSearchSuggestions();
            handleSearch();
        });
        suggestionsDiv.appendChild(item);
    });
    
    suggestionsDiv.style.display = 'block';
}

function hideSearchSuggestions() {
    document.getElementById('searchSuggestions').style.display = 'none';
}

async function loadPopularStocks() {
    try {
        const response = await fetch('/api/popular-stocks');
        const data = await response.json();
        
        if (data.stocks && data.stocks.length > 0) {
            const popularList = document.getElementById('popularStocksList');
            popularList.innerHTML = '';
            
            data.stocks.slice(0, 10).forEach(stock => {
                const chip = document.createElement('span');
                chip.className = 'popular-stock-chip';
                chip.textContent = stock.symbol;
                chip.title = stock.name;
                chip.addEventListener('click', function() {
                    document.getElementById('symbolInput').value = stock.symbol;
                    handleSearch();
                });
                popularList.appendChild(chip);
            });
        }
    } catch (error) {
        console.error('Error loading popular stocks:', error);
    }
}

async function loadTopStocks(category) {
    const topStocksList = document.getElementById('topStocksList');
    topStocksList.innerHTML = '<div class="loading-stocks"><i class="fas fa-spinner fa-spin"></i> Loading...</div>';
    
    try {
        const response = await fetch(`/api/top-stocks?category=${category}&limit=10`);
        const data = await response.json();
        
        if (data.stocks && data.stocks.length > 0) {
            topStocksList.innerHTML = '';
            
            data.stocks.forEach(stock => {
                const stockItem = document.createElement('div');
                stockItem.className = 'stock-item';
                
                const changeClass = stock.change_percent >= 0 ? 'positive' : 'negative';
                const changeSign = stock.change_percent >= 0 ? '+' : '';
                
                stockItem.innerHTML = `
                    <div class="stock-item-left">
                        <div class="stock-item-symbol">${stock.symbol}</div>
                        <div class="stock-item-name">${stock.name}</div>
                    </div>
                    <div class="stock-item-right">
                        <div class="stock-item-price">$${stock.price.toFixed(2)}</div>
                        <div class="stock-item-change ${changeClass}">
                            ${changeSign}${stock.change_percent.toFixed(2)}% (${changeSign}$${Math.abs(stock.change).toFixed(2)})
                        </div>
                    </div>
                `;
                
                stockItem.addEventListener('click', function() {
                    document.getElementById('symbolInput').value = stock.symbol;
                    handleSearch();
                });
                
                topStocksList.appendChild(stockItem);
            });
        } else {
            topStocksList.innerHTML = '<div class="empty-state"><i class="fas fa-inbox"></i><p>No data available</p></div>';
        }
    } catch (error) {
        console.error('Error loading top stocks:', error);
        topStocksList.innerHTML = '<div class="empty-state"><i class="fas fa-exclamation-triangle"></i><p>Error loading stocks</p></div>';
    }
}


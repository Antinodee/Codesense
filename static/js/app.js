// CodeSense - Frontend JavaScript
// Handles code analysis and UI updates

const API_BASE = window.location.origin;

// DOM Elements
const codeInput = document.getElementById('codeInput');
const languageSelect = document.getElementById('language');
const analyzeBtn = document.getElementById('analyzeBtn');
const clearBtn = document.getElementById('clearBtn');
const sampleBtn = document.getElementById('sampleBtn');
const resultsContainer = document.getElementById('resultsContainer');
const loadingOverlay = document.getElementById('loadingOverlay');

// Sample code for different languages
const sampleCode = {
    python: `def calculate_total(items):
    total = 0
    for item in items:
        if item == True:
            total = total + 1
    print(total)
    return total

MyVariable = 10
try:
    result = calculate_total([1, 2, 3])
except:
    pass`,
    
    javascript: `var myFunction = function(items) {
    var total = 0;
    for (var i = 0; i < items.length; i++) {
        if (items[i] == true) {
            total = total + 1;
        }
    }
    console.log(total);
    return total;
}

// TODO: Fix this later
var result = myFunction([1, 2, 3]);`
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('🤖 CodeSense initialized');
    checkAPIHealth();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    analyzeBtn.addEventListener('click', analyzeCode);
    clearBtn.addEventListener('click', clearCode);
    sampleBtn.addEventListener('click', loadSample);
    
    // Allow Ctrl+Enter to analyze
    codeInput.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') {
            analyzeCode();
        }
    });
}

// Check API health
async function checkAPIHealth() {
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    
    try {
        const response = await fetch(`${API_BASE}/api/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            statusDot.classList.add('online');
            statusText.textContent = '✅ API Online';
            statusText.style.color = '#10b981';
        }
    } catch (error) {
        statusText.textContent = '❌ API Offline';
        statusText.style.color = '#ef4444';
        console.error('Health check failed:', error);
    }
}

// Analyze code
async function analyzeCode() {
    const code = codeInput.value.trim();
    const language = languageSelect.value;
    
    if (!code) {
        alert('Please enter some code to analyze');
        return;
    }
    
    // Show loading
    loadingOverlay.style.display = 'flex';
    analyzeBtn.disabled = true;
    
    try {
        const response = await fetch(`${API_BASE}/api/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ code, language })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayResults(data);
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        console.error('Analysis failed:', error);
        alert('Failed to analyze code. Please try again.');
    } finally {
        loadingOverlay.style.display = 'none';
        analyzeBtn.disabled = false;
    }
}

// Display results
function displayResults(data) {
    // Show results container
    resultsContainer.style.display = 'block';
    resultsContainer.scrollIntoView({ behavior: 'smooth' });
    
    // Update quality score
    const score = data.quality_score;
    document.getElementById('scoreValue').textContent = score;
    document.getElementById('scoreStatus').textContent = data.summary.status;
    
    // Color code based on score
    const scoreCircle = document.getElementById('scoreCircle');
    if (score >= 80) {
        scoreCircle.style.background = 'rgba(16, 185, 129, 0.3)';
    } else if (score >= 60) {
        scoreCircle.style.background = 'rgba(245, 158, 11, 0.3)';
    } else {
        scoreCircle.style.background = 'rgba(239, 68, 68, 0.3)';
    }
    
    // Update metrics
    document.getElementById('metricLines').textContent = data.metrics.total_lines;
    document.getElementById('metricCode').textContent = data.metrics.code_lines;
    document.getElementById('metricComments').textContent = data.metrics.comment_lines;
    document.getElementById('metricFunctions').textContent = data.metrics.functions;
    
    // Update issue counts
    document.getElementById('criticalCount').textContent = data.summary.critical;
    document.getElementById('warningCount').textContent = data.summary.warnings;
    document.getElementById('infoCount').textContent = data.summary.info;
    
    // Display issues
    displayIssues(data.issues);
    
    // Display recommendations
    displayRecommendations(data);
}

// Display issues
function displayIssues(issues) {
    const issuesList = document.getElementById('issuesList');
    
    if (issues.length === 0) {
        issuesList.innerHTML = '<p style="text-align: center; padding: 2rem; color: #10b981;">🎉 No issues found! Great code!</p>';
        return;
    }
    
    // Sort by severity
    const severityOrder = { 'CRITICAL': 1, 'WARNING': 2, 'INFO': 3 };
    issues.sort((a, b) => severityOrder[a.severity] - severityOrder[b.severity]);
    
    issuesList.innerHTML = issues.map(issue => `
        <div class="issue-item ${issue.severity.toLowerCase()}">
            <div class="issue-header">
                <span class="issue-category">${issue.category}</span>
                <span class="issue-line">Line ${issue.line}</span>
            </div>
            <div class="issue-message">${issue.message}</div>
            <div class="issue-suggestion">💡 ${issue.suggestion}</div>
            ${issue.code_snippet ? `<div class="issue-snippet">${escapeHtml(issue.code_snippet)}</div>` : ''}
        </div>
    `).join('');
}

// Display recommendations
function displayRecommendations(data) {
    const recommendations = [];
    
    // Generate recommendations based on issues
    if (data.summary.critical > 0) {
        recommendations.push('Fix critical syntax errors before proceeding');
    }
    
    if (data.metrics.comment_lines === 0 && data.metrics.code_lines > 10) {
        recommendations.push('Add comments to explain complex logic');
    }
    
    if (data.metrics.functions > 5 && data.metrics.complexity_score / data.metrics.functions > 10) {
        recommendations.push('Consider breaking down complex functions into smaller ones');
    }
    
    if (data.summary.warnings > 5) {
        recommendations.push('Address warning-level issues to improve code quality');
    }
    
    if (data.quality_score < 70) {
        recommendations.push('Review and refactor code to improve overall quality');
    } else if (data.quality_score >= 90) {
        recommendations.push('Excellent code quality! Consider code reviews for continuous improvement');
    }
    
    const recommendationsList = document.getElementById('recommendations');
    
    if (recommendations.length === 0) {
        recommendationsList.innerHTML = '<p style="text-align: center; padding: 1rem;">✅ No major recommendations. Keep up the good work!</p>';
    } else {
        recommendationsList.innerHTML = recommendations.map(rec => `
            <div class="recommendation-item">
                <strong>💡</strong> ${rec}
            </div>
        `).join('');
    }
}

// Clear code
function clearCode() {
    codeInput.value = '';
    resultsContainer.style.display = 'none';
    codeInput.focus();
}

// Load sample code
function loadSample() {
    const language = languageSelect.value;
    codeInput.value = sampleCode[language] || sampleCode.python;
}

// Escape HTML for safe display
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Console banner
console.log(`
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🤖 CodeSense - AI Code Review Assistant                ║
║                                                           ║
║   Features:                                               ║
║   • Code quality analysis                                 ║
║   • Bug detection                                         ║
║   • Style checking                                        ║
║   • Best practices review                                 ║
║   • Performance suggestions                               ║
║                                                           ║
║   Built with: Flask + Python AST + JavaScript             ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
`);

// MatchOracle Frontend JavaScript

// DOM Elements
const homeTeamSelect = document.getElementById('homeTeam');
const awayTeamSelect = document.getElementById('awayTeam');
const neutralVenueCheckbox = document.getElementById('neutralVenue');
const predictionForm = document.getElementById('predictionForm');
const predictBtn = document.getElementById('predictBtn');
const btnText = document.querySelector('.btn-text');
const loader = document.querySelector('.loader');
const resultsSection = document.getElementById('resultsSection');
const errorSection = document.getElementById('errorSection');

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    loadTeams();
    setupEventListeners();
});

// Load available teams from API
async function loadTeams() {
    try {
        const response = await fetch('/api/teams');
        const data = await response.json();

        if (data.teams && data.teams.length > 0) {
            populateTeamSelects(data.teams);
        } else {
            showError('No teams available. Please check the server.');
        }
    } catch (error) {
        console.error('Error loading teams:', error);
        showError('Failed to load teams. Please refresh the page.');
    }
}

// Populate team select dropdowns
function populateTeamSelects(teams) {
    teams.forEach(team => {
        const option1 = document.createElement('option');
        option1.value = team;
        option1.textContent = team;
        homeTeamSelect.appendChild(option1);

        const option2 = document.createElement('option');
        option2.value = team;
        option2.textContent = team;
        awayTeamSelect.appendChild(option2);
    });
}

// Setup event listeners
function setupEventListeners() {
    predictionForm.addEventListener('submit', handlePrediction);

    // Prevent same team selection
    homeTeamSelect.addEventListener('change', () => {
        if (homeTeamSelect.value === awayTeamSelect.value && homeTeamSelect.value !== '') {
            awayTeamSelect.value = '';
        }
    });

    awayTeamSelect.addEventListener('change', () => {
        if (awayTeamSelect.value === homeTeamSelect.value && awayTeamSelect.value !== '') {
            homeTeamSelect.value = '';
        }
    });
}

// Handle prediction form submission
async function handlePrediction(event) {
    event.preventDefault();

    const homeTeam = homeTeamSelect.value;
    const awayTeam = awayTeamSelect.value;
    const isNeutral = neutralVenueCheckbox.checked;

    // Validation
    if (!homeTeam || !awayTeam) {
        showError('Please select both teams.');
        return;
    }

    if (homeTeam === awayTeam) {
        showError('Please select different teams.');
        return;
    }

    // Hide previous results/errors
    hideResults();
    hideError();

    // Show loading state
    setLoading(true);

    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                home_team: homeTeam,
                away_team: awayTeam,
                is_neutral: isNeutral
            })
        });

        const data = await response.json();

        if (response.ok) {
            displayResults(data);
        } else {
            showError(data.error || 'Prediction failed. Please try again.');
        }
    } catch (error) {
        console.error('Error making prediction:', error);
        showError('Network error. Please check your connection and try again.');
    } finally {
        setLoading(false);
    }
}

// Display prediction results
function displayResults(data) {
    // Match header
    document.getElementById('resultHomeTeam').textContent = data.match.home_team;
    document.getElementById('resultAwayTeam').textContent = data.match.away_team;
    document.getElementById('homeRank').textContent = data.team_info.home.rank;
    document.getElementById('homePoints').textContent = data.team_info.home.points.toFixed(1);
    document.getElementById('awayRank').textContent = data.team_info.away.rank;
    document.getElementById('awayPoints').textContent = data.team_info.away.points.toFixed(1);

    // Winner prediction
    document.getElementById('winnerDisplay').textContent = data.winner;
    document.getElementById('confidence').textContent = (data.confidence * 100).toFixed(1);

    // Probability bars
    const homeWinPercent = (data.prediction.home_win * 100).toFixed(1);
    const drawPercent = (data.prediction.draw * 100).toFixed(1);
    const awayWinPercent = (data.prediction.away_win * 100).toFixed(1);

    // Update labels
    document.getElementById('homeWinLabel').textContent = `${data.match.home_team} Win`;
    document.getElementById('awayWinLabel').textContent = `${data.match.away_team} Win`;

    // Update percentages
    document.getElementById('homeWinPercent').textContent = `${homeWinPercent}%`;
    document.getElementById('drawPercent').textContent = `${drawPercent}%`;
    document.getElementById('awayWinPercent').textContent = `${awayWinPercent}%`;

    // Animate bars
    setTimeout(() => {
        document.getElementById('homeWinBar').style.width = `${homeWinPercent}%`;
        document.getElementById('drawBar').style.width = `${drawPercent}%`;
        document.getElementById('awayWinBar').style.width = `${awayWinPercent}%`;
    }, 100);

    // Show results
    resultsSection.style.display = 'block';

    // Scroll to results
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 200);
}

// Show error message
function showError(message) {
    document.getElementById('errorMessage').textContent = message;
    errorSection.style.display = 'block';
    hideResults();

    // Scroll to error
    setTimeout(() => {
        errorSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 200);
}

// Hide error message
function hideError() {
    errorSection.style.display = 'none';
}

// Hide results
function hideResults() {
    resultsSection.style.display = 'none';

    // Reset bar widths
    document.getElementById('homeWinBar').style.width = '0%';
    document.getElementById('drawBar').style.width = '0%';
    document.getElementById('awayWinBar').style.width = '0%';
}

// Set loading state
function setLoading(isLoading) {
    predictBtn.disabled = isLoading;

    if (isLoading) {
        btnText.style.display = 'none';
        loader.style.display = 'block';
    } else {
        btnText.style.display = 'block';
        loader.style.display = 'none';
    }
}

// Utility function to format team names
function formatTeamName(name) {
    return name.split('_').map(word =>
        word.charAt(0).toUpperCase() + word.slice(1).toLowerCase()
    ).join(' ');
}

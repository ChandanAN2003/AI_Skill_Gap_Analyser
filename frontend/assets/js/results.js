const params = new URLSearchParams(window.location.search);
const analysisId = params.get('id');

if (!analysisId) {
    window.location.href = 'index.html';
}

async function fetchResults() {
    try {
        const res = await fetch(`/api/v1/analysis/${analysisId}`);
        const data = await res.json();

        if (res.ok) {
            renderResults(data);
        } else {
            alert('Failed to load results');
        }
    } catch (err) {
        console.error(err);
    }
}

function renderResults(data) {
    document.getElementById('loading-state').classList.add('hidden');
    document.getElementById('results-content').classList.remove('hidden');

    // Score
    const scoreVal = document.getElementById('score-val');
    scoreVal.textContent = Math.round(data.suitability_score || 0) + '%';

    // Config score color
    if (data.suitability_score > 75) scoreVal.style.borderColor = 'var(--success)';
    else if (data.suitability_score > 50) scoreVal.style.borderColor = 'var(--warning)';
    else scoreVal.style.borderColor = 'var(--danger)';

    // Gaps
    const gapContainer = document.getElementById('gap-container');
    if (data.gap_summary) {
        data.gap_summary.forEach(gap => {
            const div = document.createElement('div');
            div.className = 'gap-item';
            div.innerHTML = `
                <h3 style="text-transform: capitalize;">${gap.skill}</h3>
                <p style="font-size: 0.9rem; color: var(--text-gray);">
                    Req: <span style="color: white;">${gap.required_level}</span> | 
                    You: <span style="color: white;">${gap.candidate_level}</span>
                </p>
                <div class="badge badge-${gap.gap_severity === 'high' ? 'high' : 'medium'}" 
                     style="display: inline-block; margin-top: 0.5rem;">
                    ${gap.gap_severity.toUpperCase()} GAP
                </div>
            `;
            gapContainer.appendChild(div);
        });
    }

    // Path
    const pathContainer = document.getElementById('path-container');
    if (data.learning_path) {
        data.learning_path.forEach(step => {
            const div = document.createElement('div');
            div.className = 'timeline-item';
            div.innerHTML = `
                <h3>Step ${step.step}: ${step.title}</h3>
                <p>${step.description}</p>
                <p style="color: var(--text-gray); font-size: 0.9rem; margin-top: 0.5rem;">
                    Est: ${step.estimated_hours} hrs
                </p>
            `;
            pathContainer.appendChild(div);
        });
    }

    // Recommendations
    const recContainer = document.getElementById('rec-container');
    if (data.recommendations) {
        data.recommendations.forEach(rec => {
            const div = document.createElement('div');
            div.className = 'rec-card';
            div.innerHTML = `
                <div class="rec-type">${rec.type}</div>
                <h3>${rec.title}</h3>
                <p style="color: var(--text-gray); margin-bottom: 1rem;">${rec.provider || 'Unknown Provider'}</p>
                ${rec.url ? `<a href="${rec.url}" target="_blank" class="btn" style="display: inline-block; width: auto; font-size: 0.9rem; padding: 0.5rem 1rem;">Start Learning</a>` : ''}
            `;
            recContainer.appendChild(div);
        });
    }

    if (data.gap_summary) {
        renderChart(data.gap_summary);
    }
}

function renderChart(gaps) {
    const ctx = document.getElementById('skillChart').getContext('2d');

    // Normalize levels
    const levelMap = { 'none': 20, 'basic': 40, 'beginner': 40, 'intermediate': 70, 'advanced': 100, 'expert': 100 };
    function getScore(lvl) {
        if (!lvl) return 0;
        return levelMap[lvl.toLowerCase()] || 20;
    }

    const labels = gaps.map(g => g.skill);
    const candidateData = gaps.map(g => getScore(g.candidate_level));
    const requiredData = gaps.map(g => getScore(g.required_level));

    new Chart(ctx, {
        type: 'radar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Your Level',
                data: candidateData,
                backgroundColor: 'rgba(79, 70, 229, 0.2)',
                borderColor: '#4F46E5',
                borderWidth: 2,
                pointBackgroundColor: '#4F46E5'
            }, {
                label: 'Required Level',
                data: requiredData,
                backgroundColor: 'rgba(236, 72, 153, 0.2)',
                borderColor: '#ec4899',
                borderWidth: 2,
                pointBackgroundColor: '#ec4899'
            }]
        },
        options: {
            scales: {
                r: {
                    angleLines: { color: 'rgba(255, 255, 255, 0.1)' },
                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                    pointLabels: { color: '#94a3b8', font: { size: 12 } },
                    ticks: { display: false, max: 100, min: 0 }
                }
            },
            plugins: {
                legend: { labels: { color: 'white' } }
            }
        }
    });
}

fetchResults();

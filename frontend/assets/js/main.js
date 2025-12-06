const resumeDrop = document.getElementById('resume-drop');
const resumeInput = document.getElementById('resume-input');
const jobDrop = document.getElementById('job-drop');
const jobInput = document.getElementById('job-input');
const analyzeBtn = document.getElementById('analyze-btn');
const loader = document.getElementById('loader');

let resumeId = null;
let jobId = null;

function handleFileSelect(input, labelId, type) {
    const file = input.files[0];
    if (file) {
        document.getElementById(labelId).textContent = file.name;
        uploadFile(file, type);
    }
}

function setupDropZone(dropZone, input, labelId, type) {
    dropZone.addEventListener('click', () => input.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            input.files = e.dataTransfer.files;
            handleFileSelect(input, labelId, type);
        }
    });

    input.addEventListener('change', () => handleFileSelect(input, labelId, type));
}

async function uploadFile(file, type) {
    const formData = new FormData();
    formData.append('file', file);

    const endpoint = type === 'resume' ? '/api/v1/upload/resume' : '/api/v1/upload/job';

    try {
        const res = await fetch(endpoint, {
            method: 'POST',
            body: formData
        });
        const data = await res.json();

        if (res.ok) {
            if (type === 'resume') resumeId = data.id;
            else jobId = data.id;

            checkReady();
        } else {
            alert('Upload failed: ' + data.error);
        }
    } catch (err) {
        alert('Error uploading file');
        console.error(err);
    }
}

function checkReady() {
    if (resumeId && jobId) {
        analyzeBtn.removeAttribute('disabled');
    }
}

setupDropZone(resumeDrop, resumeInput, 'resume-name', 'resume');
setupDropZone(jobDrop, jobInput, 'job-name', 'job');

analyzeBtn.addEventListener('click', async () => {
    analyzeBtn.classList.add('hidden');
    loader.classList.remove('hidden');

    try {
        const res = await fetch('/api/v1/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ resume_id: resumeId, job_id: jobId })
        });
        const data = await res.json();

        if (res.ok) {
            window.location.href = `dashboard.html?id=${data.analysis_id}`;
        } else {
            alert('Analysis failed: ' + data.error);
            analyzeBtn.classList.remove('hidden');
            loader.classList.add('hidden');
        }
    } catch (err) {
        console.error(err);
        alert('Error starting analysis');
        analyzeBtn.classList.remove('hidden');
        loader.classList.add('hidden');
    }
});

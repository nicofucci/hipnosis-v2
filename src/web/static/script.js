document.addEventListener('DOMContentLoaded', () => {
    // --- STATE ---
    let currentStep = 1;
    let uploadedVoiceFileName = null;

    // Elements
    const form = document.getElementById('wizard-form');
    const steps = document.querySelectorAll('.wizard-step');
    const loadingScreen = document.getElementById('step-loading');
    const playerScreen = document.getElementById('step-player');
    const voiceInput = document.getElementById('input-voice');
    const voiceStatus = document.getElementById('voice-status');

    // --- WIZARD NAVIGATION ---
    document.querySelectorAll('.next-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const nextId = btn.getAttribute('data-next');
            const nextStep = document.getElementById(nextId);

            // Validate current step inputs
            const currentStepEl = btn.closest('.wizard-step');
            const inputs = currentStepEl.querySelectorAll('input, textarea');
            let valid = true;
            inputs.forEach(i => {
                if (i.hasAttribute('required') && !i.value.trim()) {
                    valid = false;
                    i.style.borderColor = "#ff4d6d"; // Red alert
                } else {
                    i.style.borderColor = "rgba(255,255,255,0.1)";
                }
            });

            if (valid && nextStep) {
                // Transition
                currentStepEl.classList.remove('active');
                currentStepEl.classList.add('completed');
                nextStep.classList.add('active');
            }
        });
    });

    // --- FILE UPLOAD ---
    voiceInput.addEventListener('change', async () => {
        if (voiceInput.files.length > 0) {
            const file = voiceInput.files[0];
            voiceStatus.textContent = "Subiendo voz...";

            const formData = new FormData();
            formData.append("file", file);

            try {
                const res = await fetch('/api/upload-voice', { method: 'POST', body: formData });
                if (res.ok) {
                    const d = await res.json();
                    uploadedVoiceFileName = d.filename;
                    voiceStatus.textContent = "✅ Voz Personalizada Lista";
                    voiceStatus.style.color = "#4cc9f0";
                } else {
                    voiceStatus.textContent = "❌ Error";
                }
            } catch (e) {
                voiceStatus.textContent = "❌ Error conexión";
            }
        }
    });

    // --- SUBMIT ---
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Hide form, show loading
        steps.forEach(s => s.classList.remove('active'));
        loadingScreen.classList.add('active');
        startLoadingMessages();

        // Gather Data
        const payload = {
            name: document.getElementById('input-name').value,
            pain_point: document.getElementById('input-pain').value,
            miracle_desire: document.getElementById('input-miracle').value,
            place: document.getElementById('input-place').value,
            anchors: [
                document.getElementById('input-anchor-1').value,
                document.getElementById('input-anchor-2').value,
                document.getElementById('input-anchor-3').value
            ],
            voice_seed: uploadedVoiceFileName
        };

        try {
            // STEP 1: Submit Request & Get Job ID
            const response = await fetch('/api/generate-transformation', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!response.ok) throw new Error("Server error");
            const data = await response.json();

            // STEP 2: Poll Status
            if (data.status === 'queued') {
                pollJobStatus(data.job_id, "Sesión Transformadora para " + payload.name);
            } else {
                throw new Error("Unexpected response format");
            }

        } catch (err) {
            console.error(err);
            alert("Error iniciando sesión. Ver consola.");
            location.reload();
        }
    });

    // --- ANIMATION ---
    function startLoadingMessages() {
        // ... same existing code ...
        const msgs = [
            "Analizando patrones de dolor...",
            "Iniciando disociación neural...",
            "Sintonizando Frecuencia Theta (5Hz)...",
            "Inyectando el Milagro en tu subconsciente...",
            "Anclando gratitud profunda...",
            "Generando realidad..."
        ];
        const txt = document.getElementById('loading-text');
        let i = 0;
        txt.textContent = msgs[0];
        setInterval(() => {
            if (loadingScreen.classList.contains('active')) {
                i = (i + 1) % msgs.length;
                txt.textContent = msgs[i];
            }
        }, 2500);
    }

    // Reset
    document.getElementById('reset-btn').addEventListener('click', () => {
        location.reload();
    });
});

// --- HELPER POLL FUNCTION ---
async function pollJobStatus(jobId, titleText) {
    const loadingScreen = document.getElementById('step-loading');
    const playerScreen = document.getElementById('step-player');
    const loadingText = document.getElementById('loading-text');

    const interval = setInterval(async () => {
        try {
            const res = await fetch(`/api/jobs/${jobId}`);
            if (res.ok) {
                const job = await res.json();

                if (job.status === 'completed') {
                    clearInterval(interval);

                    // Show Player
                    document.getElementById('audio-player').src = job.audio_url;
                    document.getElementById('result-title').textContent = titleText;

                    loadingScreen.classList.remove('active');
                    playerScreen.classList.add('active');
                } else if (job.status === 'failed') {
                    clearInterval(interval);
                    alert("Error en generación: " + job.error);
                    location.reload();
                } else {
                    // processing... keep waiting
                    console.log("Job processing...");
                }
            }
        } catch (e) {
            console.error("Polling error", e);
        }
    }, 2000); // Check every 2s
}

// --- GLOBAL FUNCTIONS ---
// Defined outside DOMContentLoaded to be accessible by onclick attributes
async function generateFrequency(hz) {
    const loadingScreen = document.getElementById('step-loading');
    const sections = document.querySelectorAll('.tab-content');

    // Hide all sections
    sections.forEach(s => s.classList.remove('active'));

    // Show Loading
    loadingScreen.classList.add('active');
    document.getElementById('loading-text').textContent = `Sintonizando Osciladores a ${hz} Hz...`;

    const userName = document.getElementById('freq-user-name').value || "Explorador";

    const payload = {
        name: userName,
        frequency_key: hz,
        place: "Espacio de Vibración Pura"
    };

    try {
        const response = await fetch('/api/generate-frequency', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) throw new Error("Server error");
        const data = await response.json();

        if (data.status === 'queued') {
            pollJobStatus(data.job_id, `Frecuencia ${hz}Hz Activa`);
        } else {
            throw new Error("Unexpected response");
        }

    } catch (err) {
        console.error(err);
        alert("Error generando frecuencia.");
        location.reload();
    }
}

async function generateDeepTrance(goal, duration) {
    const loadingScreen = document.getElementById('step-loading');
    const sections = document.querySelectorAll('.tab-content');

    // Hide all sections
    sections.forEach(s => s.classList.remove('active'));

    // Show Loading
    loadingScreen.classList.add('active');
    document.getElementById('loading-text').textContent = `Iniciando Protocolo de Extracción (${duration} min)...`;

    const userName = document.getElementById('deep-user-name').value || "Explorador";

    const payload = {
        name: userName,
        goal: goal,
        duration_minutes: duration
    };

    try {
        const response = await fetch('/api/generate-deep-trance', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) throw new Error("Server error");
        const data = await response.json();

        if (data.status === 'queued') {
            pollJobStatus(data.job_id, `Deep Trance: ${goal}`);
        } else {
            throw new Error("Unexpected response");
        }

    } catch (err) {
        console.error(err);
        alert("Error iniciando Deep Trance.");
        location.reload();
    }
}

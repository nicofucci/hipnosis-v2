document.addEventListener('DOMContentLoaded', () => {
    const cards = document.querySelectorAll('.state-card');
    const startBtn = document.getElementById('start-btn');
    const bg = document.body;

    let activeVerb = null;
    let audio = null;
    let isPlaying = false;

    // State Selection
    cards.forEach(card => {
        card.addEventListener('click', () => {
            // Remove active from others
            cards.forEach(c => c.classList.remove('active'));
            card.classList.add('active');

            activeVerb = card.dataset.verb;
            const color = card.dataset.color;

            // Visual Feedback
            // bg.style.backgroundColor = color; // Too drastic?
            // Better: update gradient opacity or accent
            document.documentElement.style.setProperty('--bg-color', color);

            // If playing, switch stream? 
            // In Phase 9 MVP: Stop and ask to Restart, OR switch hot?
            // Switch hot:
            if (isPlaying) {
                stopStream();
                startStream(activeVerb);
            }
        });
    });

    // Audio Control
    startBtn.addEventListener('click', () => {
        if (!isPlaying) {
            if (!activeVerb) {
                // Auto select first
                cards[0].click();
            }
            startStream(activeVerb);
        } else {
            stopStream();
        }
    });

    function startStream(verb) {
        console.log("Starting stream:", verb);
        // Add timestamp to prevent caching
        const url = `/api/stream/${verb}?t=${Date.now()}`;
        audio = new Audio(url);
        audio.crossOrigin = "anonymous";
        audio.loop = true; // Infinite stream logic handled by server, but this helps reconnection if drop

        audio.play().then(() => {
            isPlaying = true;
            startBtn.textContent = "Detener";
            startBtn.style.borderColor = "#ff5555";
        }).catch(e => {
            console.error("Playback error:", e);
            alert("Pulsa 'Comenzar' nuevamente (permiso de audio requerido).");
        });
    }

    function stopStream() {
        if (audio) {
            audio.pause();
            audio.src = ""; // Cut connection
            audio = null;
        }
        isPlaying = false;
        startBtn.textContent = "Comenzar";
        startBtn.style.borderColor = "rgba(255,255,255,0.3)";
    }

    // Hidden Research Mode (Press 'L' for Lab)
    document.addEventListener('keydown', (e) => {
        if (e.key === 'l' || e.key === 'L') {
            const secret = confirm("¿Activar Modo Investigación? (Logs en consola)");
            if (secret) {
                console.log("🧪 LAB MODE ACTIVE");
                // In future: show graph overlay
            }
        }
    });
});

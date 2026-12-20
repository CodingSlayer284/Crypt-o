(function () {
    const canvas = document.getElementById("particules");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");

    const COULEUR = getComputedStyle(document.body).getPropertyValue("--theme");;
    let largeur, hauteur, points;

    function nombreDePoints() {
        return Math.min(90, Math.floor((largeur * hauteur) / 16000));
    }

    function creerPoint(departBas) {
        return {
            x: Math.random() * largeur,
            y: departBas ? hauteur + 10 : Math.random() * hauteur,
            rayon: Math.random() * 2 + 0.8,
            vitesse: Math.random() * 0.5 + 0.2,
            oscillation: Math.random() * Math.PI * 2,
            amplitude: Math.random() * 0.4 + 0.1,
            opacite: Math.random() * 0.5 + 0.25
        };
    }

    function redimensionner() {
        const ratio = window.devicePixelRatio || 1;
        largeur = window.innerWidth;
        hauteur = window.innerHeight;
        canvas.width = largeur * ratio;
        canvas.height = hauteur * ratio;
        ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
        points = Array.from({ length: nombreDePoints() }, () => creerPoint(false));
    }

    function dessiner() {
        ctx.clearRect(0, 0, largeur, hauteur);
        for (const p of points) {
            p.y -= p.vitesse;
            p.oscillation += 0.01;
            p.x += Math.sin(p.oscillation) * p.amplitude;

            const fondu = Math.min(1, p.y / (hauteur * 0.25));
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.rayon, 0, Math.PI * 2);
            ctx.fillStyle = "rgba(" + COULEUR + "," + (p.opacite * Math.max(fondu, 0)) + ")";
            ctx.shadowColor = "rgba(" + COULEUR + ", 0.8)";
            ctx.shadowBlur = 8;
            ctx.fill();

            if (p.y < -10) Object.assign(p, creerPoint(true));
        }
        requestAnimationFrame(dessiner);
    }

    redimensionner();
    window.addEventListener("resize", redimensionner);

    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        ctx.clearRect(0, 0, largeur, hauteur);
        for (const p of points) {
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.rayon, 0, Math.PI * 2);
            ctx.fillStyle = "rgba(" + COULEUR + "," + p.opacite * 0.6 + ")";
            ctx.fill();
        }
    } else {
        dessiner();
    }
})();
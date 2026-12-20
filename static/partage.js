(function () {
    const bouton = document.getElementById("partager");
    if (!bouton) return;

    const LARGEUR = 1200;
    const HAUTEUR = 630;

    async function creerImage(pseudo, niveau, code) {
        // On attend que les polices soient chargées, sinon le canvas utilise une police par défaut
        await Promise.all([
            document.fonts.load("700 60px Orbitron"),
            document.fonts.load("700 40px 'JetBrains Mono'")
        ]);

        const canvas = document.createElement("canvas");
        canvas.width = LARGEUR;
        canvas.height = HAUTEUR;
        const ctx = canvas.getContext("2d");

        // Fond dégradé violet nuit
        const fond = ctx.createLinearGradient(0, 0, LARGEUR, HAUTEUR);
        fond.addColorStop(0, "#140A2B");
        fond.addColorStop(1, "#1E0F42");
        ctx.fillStyle = fond;
        ctx.fillRect(0, 0, LARGEUR, HAUTEUR);


        // Nom du site
        ctx.textAlign = "left";
        ctx.textBaseline = "alphabetic";
        ctx.fillStyle = "#00FF9C";
        ctx.font = "700 48px Orbitron";
        ctx.fillText("CRYPTÉO", 80, 120);

        // Avatar : rond vert avec l'initiale
        ctx.shadowColor = "rgba(0, 255, 156, 0.6)";
        ctx.shadowBlur = 40;
        ctx.fillStyle = "#00FF9C";
        ctx.beginPath();
        ctx.arc(230, 340, 100, 0, Math.PI * 2);
        ctx.fill();
        ctx.shadowBlur = 0;

        ctx.fillStyle = "#140A2B";
        ctx.font = "700 100px Orbitron";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(pseudo.charAt(0).toUpperCase(), 230, 345);

        // Pseudo : la police rétrécit si le pseudo est long
        ctx.textAlign = "left";
        ctx.textBaseline = "alphabetic";
        ctx.fillStyle = "#E6EDF3";
        let taille = 80;
        do {
            ctx.font = "700 " + taille + "px Orbitron";
            taille -= 4;
        } while (ctx.measureText(pseudo).width > 760 && taille > 28);
        ctx.fillText(pseudo, 380, 335);

        // Niveau
        ctx.fillStyle = "#00FF9C";
        ctx.font = "700 48px 'JetBrains Mono'";
        ctx.fillText("NIVEAU " + niveau, 380, 410);

        // Code de vérification (contrôlé par le serveur)
        if (code) {
            ctx.fillStyle = "#8B5CF6";
            ctx.font = "700 30px 'JetBrains Mono'";
            ctx.fillText("Code de vérification : " + code, 80, 490);
        }

        // Pied de page
        ctx.fillStyle = "#8B98A9";
        ctx.font = "700 28px 'JetBrains Mono'";
        ctx.fillText("Rejoins l’aventure et gravis les niveaux", 80, 540);

        return canvas;
    }

    bouton.addEventListener("click", async () => {
        const pseudo = bouton.dataset.pseudo || "Aventurier";
        const niveau = bouton.dataset.niveau || "1";
        const code = bouton.dataset.code || "";

        // Lien que les autres ouvrent pour vérifier que le niveau est vrai
        const parametres = new URLSearchParams({ pseudo: pseudo, niveau: niveau, code: code });
        const lienVerif = window.location.origin + "/verifier?" + parametres.toString();

        bouton.disabled = true;
        try {
            const canvas = await creerImage(pseudo, niveau, code);
            const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
            const fichier = new File([blob], "crypteo-profil.png", { type: "image/png" });

            if (navigator.canShare && navigator.canShare({ files: [fichier] })) {
                // Téléphone : ouvre le menu de partage (Messages, WhatsApp, Discord...)
                await navigator.share({
                    files: [fichier],
                    title: "Cryptéo",
                    text: "Je suis niveau " + niveau + " sur Cryptéo ! Vérifie : " + lienVerif
                });
            } else {
                // Ordinateur : on télécharge l'image
                const lien = document.createElement("a");
                lien.href = URL.createObjectURL(blob);
                lien.download = "crypteo-profil.png";
                lien.click();
                setTimeout(() => URL.revokeObjectURL(lien.href), 1000);
            }
        } catch (erreur) {
            // AbortError = la personne a fermé le menu de partage, ce n'est pas une erreur
            if (erreur.name !== "AbortError") console.error(erreur);
        } finally {
            bouton.disabled = false;
        }
    });
})();
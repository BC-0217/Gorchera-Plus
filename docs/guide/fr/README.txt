Gorchera Plus 0.6.0 | Guide en français
Seul GorcheraPlus.exe est requis. Le tableau de bord GorcheraProviders.exe est facultatif.
MCP: 23 (default) / 25 (--worker) / 27 (manual) · CLI: 1 Codex / 2 Claude Code / 3 Gemini / 4 agy

Windows x64 : conservez l’EXE dans un dossier fixe. Choisissez 1 pour Codex, 2 pour Claude Code ou 3 pour le JSON manuel. Installez d’abord la CLI correspondante, puis redémarrez le client après inscription. Le plan initial est une démo. Les commandes Python ci-dessous concernent uniquement le code source.
https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0

Les 23 outils MCP fonctionnent sans Gorchera. Deuxième choix : Entrée pour le contrôle local, 1 pour Codex, 2 pour Claude Code. L’IA nécessite une connexion et un accord sur les frais. Aucun fichier par défaut ; --share transmet les entrées inspect choisies. Tâches parallèles ou chaînes séquentielles. En review, vérifiez les résultats et différences. L’approbation transmet la proposition sans modifier les originaux. Vérifiez les traces du fournisseur avant de reprendre une tâche interrupted. Le moteur externe ne concerne que l’ancien run --engine.

gorchera_start_job {"goal":"Review","request_id":"review-001"}
gorchera_status {"job_id":"ID","wait":true}
gorchera_artifacts {"job_id":"ID"}
gorchera_diff {"job_id":"ID"}

MCP: plus_preflight {} | plus_runs {} | plus_checkpoint_draft {}
+ plus_audit {"jobs":[{"status":"done"}]} | plus_review {"packet": …} (examples/review.json)

Depuis la racine du dépôt, utilisez Python 3.11 ou plus récent. Cet exemple n’appelle aucun modèle. Vérifiez le plan et remplacez PLAN_ID par l’id affiché.

python -m gplus plan examples/plan.json
python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json
python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

1. Contrôle : plan vérifie les chemins et tailles des entrées et, pour le moteur, l’état Git, les commandes et les exécutables. doctor teste la connexion au moteur installé séparément.

2. Règles : placez les consignes validées dans rules. Avec rules_file et rules_sha256, toute modification du document bloque le lancement. Le texte n’est pas interprété automatiquement.

3. Modes : inspect calcule les empreintes des fichiers et verify les compare aux valeurs attendues. Gorchera traite implement, fix et integrate.

4. Routage : le premier profil Codex ou Claude actif et admissible est choisi. Le quota restant n’est pas consulté en direct.

5. Ordonnancement : toutes les tâches de needs doivent réussir. slots limite le nombre de tâches simultanées du moteur à une valeur de 1 à 8.

6. Échecs : audit classe les erreurs d’un tableau JSON de tâches. Si l’état reste sur submitting, vérifiez les traces du moteur avant toute nouvelle tentative.

7. Consommation : le volume des entrées en octets et la longueur des consignes sont plafonnés. Un nombre de jetons non déclaré reste inconnu, pas nul.

8. Transmission : handoff extrait les effectifs par état et une empreinte du relevé. Le brouillon RepoPlane n’est pas envoyé.

9. Relecture : review vérifie les preuves, objections, réponses et noms de modèles fournis. Les désaccords non résolus bloquent les tâches dépendantes. Aucun modèle n’est appelé.

10. Suivi : dashboard lit l’état local chaque seconde avec Tk. MCP: plus_preflight · plus_runs · plus_checkpoint_draft · plus_audit · plus_review.

Les tâches réelles peuvent être payantes. La liste des écritures ne garantit pas l’isolation. Utilisez des dépôts de confiance. La connexion au moteur et des tâches simulées ont été testées, mais pas les appels payants.

https://github.com/BC-0217/Gorchera-Plus

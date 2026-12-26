Gorchera Plus 0.6.0  |  Windows x64  |  Français

https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0
GorcheraPlus.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraPlus.exe
GorcheraProviders.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraProviders.exe
SHA256SUMS.txt  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/SHA256SUMS.txt

GorcheraPlus.exe suffit pour lancer l’application. Lorsque vous l’ouvrez directement, il affiche le menu d’installation et les instructions pour accéder à l’interface de gestion facultative.
En mode MCP, aucun menu ne s’affiche. Il est inutile d’installer GorcheraProviders.exe ou de le laisser ouvert.

Cet outil local en ligne de commande et pour MCP permet d’examiner un plan avant son exécution, puis de consulter les éléments de vérification et les problèmes non résolus.

Un outil compagnon indépendant écrit en Python pour Gorchera (https://github.com/knewstimek/gorchera). Essayez l’exemple local sans clé API ni moteur. Le projet est indépendant du dépôt d’origine et de sa distribution.

=== Installation rapide sous Windows · v0.6.0

1. Enregistrez l’EXE dans son dossier définitif. Dans PowerShell, comparez le résultat de `Get-FileHash .\GorcheraPlus.exe -Algorithm SHA256` avec l’empreinte publiée.
2. Double-cliquez sur l’EXE et choisissez 1 = Codex, 2 = Claude Code ou 3 = Configuration JSON pour un autre client. Les options 1 et 2 exigent que la CLI correspondante soit dans le PATH. L’installation fonctionne sans droits d’administrateur, sans installation distincte de Python et sans le Gorchera d’origine.
   Dans le deuxième menu, choisissez Entrée = validation locale, 1 = Codex, 2 = Claude Code, 3 = Gemini CLI ou 4 = agy. L’utilisation de l’IA nécessite un identifiant de modèle et votre accord sur les coûts.
3. Redémarrez complètement le client IA sélectionné, puis demandez-lui « Appelle plus_preflight de gorchera-plus sans argument et affiche uniquement l’ordre des tâches. » Par défaut, l’outil utilise le fichier d’exemple. Pour examiner un projet réel, il faut le configurer explicitement.
4. L’EXE est lancé directement depuis son emplacement enregistré. Avant de le déplacer ou de le renommer, suivez la procédure de suppression ci-dessous, puis enregistrez-le à nouveau.

=== Utilisation en ligne de commande sans interface de gestion

Pour l’installation de base, suivez la procédure d’installation rapide sous Windows ci-dessous. Pour un pool de modèles fixe, `install json --worker ...` suffit.
Vous pouvez créer un profil de gestion avec le seul exécutable principal. L’exemple suivant montre comment effectuer un transfert manuel sans appeler d’IA externe.

.\GorcheraPlus.exe profile init --worker manual:example --slots 2 --enable
.\GorcheraPlus.exe profile show
.\GorcheraPlus.exe install json --managed

`profile init` préserve tout profil existant. Si vous omettez `--enable`, l’affectation est initialement sur OFF.
Vous pouvez modifier les paramètres des agents d’exécution dans le fichier `~/.gorchera-plus/providers/providers.json` enregistré.
Intégrez uniquement l’entrée `gorchera-plus-managed` du JSON généré à la configuration du client, puis redémarrez le client.
Le planificateur s’exécute dans le serveur MCP. L’interface de gestion affiche l’état du serveur associé au profil de gestion.

=== Gestionnaire de fournisseurs d’IA · Facultatif

Pour utiliser l’interface de gestion, placez GorcheraProviders.exe dans le même dossier que GorcheraPlus.exe, puis lancez-le directement.
Le bandeau supérieur distingue les modèles utilisés et les tâches en cours, en attente d’affectation, en transfert manuel, à examiner ou terminées. Hors connexion, le tiret — indique une valeur indisponible.
Pour exécuter l’outil depuis les sources sous Windows, ouvrez `ProviderManager.vbs` (Python 3.11+, tkinter et pythonw requis).
Les serveurs MCP et tableaux de bord existants restent inchangés.

1. Dans Ajouter un modèle, sélectionnez le fournisseur, l’identifiant exact du modèle, le type de tâche, la priorité et le nombre d’exécutions simultanées.
   Le pont Web utilise default. Pour une application Web manuelle, utilisez un libellé distinctif. Si nécessaire, associez d’abord la configuration JSON d’un adaptateur de confiance.
2. Autoriser l’affectation est sur OFF par défaut. Après avoir ajouté le modèle à la liste, cliquez sur Enregistrer les paramètres.
   Le profil accepte de 1 à 16 modèles et de 1 à 8 créneaux au total. Les voies automatisées réglées sur ON peuvent recevoir l’objectif et le résumé précédemment approuvé.
   Le profil de gestion de l’opérateur accepte uniquement du texte. Le partage de fichiers est indisponible.
3. Cliquez sur Exporter la configuration MCP pour créer dans `~/.gorchera-plus/providers/` les fichiers `codex-managed.toml` et
   `mcp.json`. Dans Codex, intégrez uniquement l’entrée TOML. Dans un client JSON, intégrez uniquement l’entrée du serveur concerné.
   Évitez d’écraser l’ensemble de la configuration. Après avoir redémarré le client, vérifiez, pour le serveur gorchera-plus-managed,
   `plus_scheduler {}` ainsi que l’interface de gestion. N’exécutez qu’un seul serveur par profil.
   Pour afficher uniquement le JSON d’un profil enregistré en ligne de commande, utilisez `GorcheraPlus.exe install json --managed`.
4. L’état d’activation, la priorité, le type de tâche et le nombre d’exécutions simultanées sont relus environ toutes les secondes après l’enregistrement, ainsi que juste avant chaque affectation.
   Les tâches en cours se poursuivent. À priorité égale, les modèles sont sélectionnés à tour de rôle. La priorité 1 est la plus élevée. Le planificateur respecte la limite par modèle, le nombre total de créneaux
   et le plafond de créneaux défini dans le plan. Si l’identifiant d’un modèle, son fournisseur ou son adaptateur change, le serveur de gestion en cours suspend les nouvelles affectations.
   Vérifiez les tâches existantes et la file d’attente, puis exportez de nouveau la configuration et reconnectez le client. L’historique antérieur reste dans un enregistrement distinct et n’est pas transféré.
5. Seul le serveur de gestion permet de spécifier `task_type` dans un outil de démarrage. La valeur `any` (par défaut) autorise tous les types de tâches.
   Les valeurs `code`, `review`, `research` et `writing` limitent la sélection aux modèles autorisés pour le type de tâche indiqué ou pour tous les types.
   La difficulté et le type de tâche ne sont pas déduits du texte libre. Exemple d’arguments pour `plus_start_batch` :

{"request_id":"managed-01","goals":[{"goal":"Review the proposal","task_type":"review"},{"goal":"Draft the summary","task_type":"writing"}]}

- `policy_wait` signale une incohérence de configuration ou l’absence de modèle disponible pour le type de tâche demandé. `quota_wait` signale une mise en attente liée à un quota.
  Si une CLI est introuvable, le modèle correspondant est écarté et les autres candidats sont vérifiés de nouveau. Le passage sur OFF ou la réduction du nombre de créneaux laisse les tâches en cours se poursuivre.
- Vérifier la connexion et l’utilisation lance une vérification manuelle pour le modèle sélectionné. Elle consulte /usage pour Claude Code et, pour agy, les
  métadonnées usage du groupe Gemini Models. Pour Gemini sur le Web, elle consulte uniquement le point de terminaison local /health. Pour les autres voies automatisées, elle vérifie uniquement l’exécutable et la configuration.
  Les chiffres correspondent aux valeurs affichées au moment de la vérification. Les affectations dépendent des paramètres actifs et des refus confirmés. Une valeur non vérifiée est considérée comme inconnue.
- L’interface de gestion lit uniquement des instantanés agrégés. Le nombre d’affectations inclut les nouvelles tentatives. Les transferts manuels sont comptabilisés séparément des créneaux automatiques.
  Les objectifs et les réponses sont exclus du fichier d’état destiné à l’interface, mais restent dans la base de données des tâches. Protégez votre dossier personnel.

=== Connexion des CLI et des applications Web

Commencez par afficher la configuration du nouveau serveur avec `install json`. Vous pouvez conserver votre installation et votre navigateur actuels.
Dans les exemples ci-dessous, remplacez MODEL_ID par le nom réel d’un modèle pris en charge par la CLI concernée.
L’objectif et les résumés des étapes précédentes qui ont été approuvés peuvent être transmis à toutes les voies automatisées enregistrées avec `--worker`.
Enregistrez uniquement les comptes et fournisseurs que vous avez autorisés. Évitez d’envoyer des données sensibles ou des identifiants de connexion.

# 1. Intégrations CLI natives — Gemini CLI et Antigravity (agy) sont deux programmes distincts.
.\GorcheraPlus.exe install json --worker gemini:MODEL_ID --worker agy:gemini-4-neon-xhigh

# 2. Exemple de pont Web Gemini et d’application Web manuelle (pool distinct sans partage de fichiers)
.\GorcheraPlus.exe install json --worker gemini-web:default --worker manual:chatgpt --worker manual:claude

- Intégrations CLI natives : `codex`, `claude`, `gemini`, `agy`. L’exécution avec un seul `--provider` ou avec `--worker` en parallèle est prise en charge.
  L’intégration native d’agy est destinée aux modèles Gemini. Plus demande à Gemini et à agy d’utiliser le mode plan et de renvoyer une réponse JSON.
  Utilisez une version de la CLI qui lit stdin et renvoie la proposition JSON dans le champ response. Vérifiez les règles d’utilisation de la CLI, le compte et les tarifs séparément.
  Le mode d’exécution offre une isolation partielle au niveau du système d’exploitation. Si aucun identifiant de modèle n’est fourni, le modèle qui a répondu reste inconnu.
- `gemini-web:default` se connecte au pont Web local `127.0.0.1:8765/gemini` que l’utilisateur a configuré séparément.
  L’utilisateur lance le navigateur, se connecte et sélectionne le modèle. Chaque voie Web accepte une seule requête à la fois, avec un corps sérialisé de 32 KiB au maximum.
  En cas d’échec ou d’annulation, la requête a peut-être déjà été exécutée sur le site. Vérifiez son état réel.
- `manual:LABEL` fournit une procédure manuelle pour les sites dépourvus d’intégration dédiée. Si vous l’utilisez avec des agents automatisés, sélectionnez explicitement la voie manuelle.
  Le transfert manuel laisse les créneaux automatiques disponibles. Le mode manuel ajoute 2 outils, pour un total de 27.
  Les voies Web et les CLI en mode text sont incompatibles avec `--share`. Les réponses sont limitées à 12 000 caractères.

--- Utilisation manuelle d’une application Web

1. Appelez `gorchera_start_job {"goal":"Question","workers":["manual:chatgpt"]}` pour obtenir l’identifiant de la tâche.
2. Dans `plus_scheduler {}`, vérifiez que l’état est manual_pending ou `awaiting_reply`.
3. Copiez uniquement le champ prompt de `plus_web_request {"job_id":"ID"}` dans l’application Web. Gardez le champ ticket de votre côté.
4. Appelez `plus_web_reply {"job_id":"ID","ticket":"TICKET","answer":"ANSWER"}`.
   Le ticket est valable 30 minutes. Il ne peut servir qu’une fois, pour cette tentative précise. Demandez un nouveau ticket après un redémarrage du serveur ou à son expiration.
5. La source et le modèle de la réponse restent à vérifier. Examinez la réponse avec `gorchera_artifacts`, puis approuvez-la ou rejetez-la.

--- Programmes supplémentaires et pont Web

Cet exemple de configuration JSON locale a été vérifié manuellement. Adaptez le nom, le chemin absolu et les arguments au programme utilisé.
Si vous n’avez pas besoin de transmettre le nom du modèle tel quel, utilisez uniquement des arguments fixes.

{
  "other-cli": {"type":"cli","executable":"D:/AI/worker.exe","args":["--model","{model}"],"output":"text"},
  "other-web": {"type":"web","port":8766,"path":"/ask"}
}

.\GorcheraPlus.exe install json --adapters D:\AI\adapters.json --worker other-cli:MODEL_ID --worker other-web:default

- La CLI utilise uniquement un exécutable local de confiance et un tableau d’arguments fixes. Elle reçoit la requête encodée en UTF-8 sur stdin.
  Les formats de sortie acceptés sont le texte brut `text`, un objet de proposition `proposal` (summary et changes)
  ou une chaîne JSON contenant la proposition, enveloppée dans `response` ou `result`. Tout autre format nécessite un convertisseur distinct.
  Sous Windows, utilisez un fichier .exe directement exécutable. Évitez d’enregistrer un interpréteur de commandes, des clés ou une configuration fournie par un projet sans l’avoir examinée.
  L’empreinte de la configuration JSON est enregistrée lors de l’inscription. Si la configuration change, enregistrez-la de nouveau. Cette empreinte couvre uniquement le fichier de configuration.
- Le pont Web nécessite un programme local distinct qui prend en charge le site concerné. Il utilise exclusivement l’adresse 127.0.0.1,
  avec le protocole POST JSON `{"prompt":"..."}` → HTTP 200 `{"answer":"..."}`. Les redirections et les URL de l’Internet public sont interdites.
  L’opérateur vérifie quel processus utilise le port, quel compte est utilisé et si le pont est sécurisé. Une réponse d’erreur ne déclenche pas de renvoi systématique.
- Cette version a été testée avec un fournisseur simulé en local pour vérifier le format des requêtes et des réponses. La validation de l’automatisation, du fonctionnement avec des comptes réels et de la détection des quotas reste propre à chaque service.

=== Affectation automatique des agents d’exécution (facultatif)

La configuration existante à modèle unique conserve ses 23 outils.
La nouvelle configuration peut envoyer l’objectif, les fichiers partagés et les résumés approuvés des étapes précédentes d’une chaîne à tous les fournisseurs enregistrés.
L’exécution peut consommer le quota de votre abonnement. Enregistrez uniquement les modèles que vous avez autorisés. Voici un exemple qui affiche la configuration JSON.
Remplacez MODEL_A et MODEL_B par des identifiants de modèles utilisables. Les entrées existantes sont préservées.

python -I launch.py install json --worker codex:MODEL_A:2 --worker claude:MODEL_B:1

- `--worker PROVIDER:MODEL[:CAPACITY]` peut être répété et est incompatible avec `--provider/--model`.
  Le plafond global est fixé par `policy.slots` dans le plan (2 par défaut). La limite par modèle est de 1 par défaut. Dans l’exemple ci-dessus, 3 exécutions simultanées
  exigent une valeur slots d’au moins 3. Les modèles d’un même fournisseur partagent les mises en attente liées aux quotas au sein d’un même historique de serveur.
- Ce mode propose 25 outils. Utilisez `plus_scheduler {}` pour voir les tâches en cours, les créneaux occupés par modèle et les mises en attente.
  `plus_start_batch` valide de 1 à 32 objectifs indépendants, puis les ajoute ensemble à la file d’attente.
  Pour retrouver une même demande, utilisez le même request_id et les mêmes arguments.
  Pour chaque tâche, vous pouvez restreindre la liste des candidats avec workers. Si vous omettez ce paramètre, tous les modèles enregistrés sont candidats.

{"request_id":"review-001","goals":[{"goal":"Check edge cases","workers":["codex:MODEL_A"]},{"goal":"Review the requirements"}]}

- Pour les tâches individuelles et les chaînes, les outils de démarrage existants acceptent une liste `workers` facultative.
  Les modèles disponibles sont sélectionnés à tour de rôle. Chaque créneau libéré par une réponse est réattribué immédiatement. Dans une chaîne, l’objectif suivant démarre seulement après approbation de l’étape précédente.
- Lorsqu’un refus explicite lié au quota est détecté, seule l’étape en cours est confiée à un autre candidat autorisé, avec le même identifiant de tâche et un maximum de 10 tentatives au total.
  Les fichiers vérifiés des étapes terminées et le dernier résumé approuvé sont conservés. Les résultats qu’un appel interrompu n’a pas renvoyés sont irrécupérables.
  Les délais dépassés, les échecs d’authentification, les erreurs 429 génériques et les sorties ambiguës ne déclenchent aucune nouvelle tentative automatique.
- Si tous les candidats sont en attente, l’état est `quota_wait`. Si une date et une heure absolues et fiables de réinitialisation sont disponibles (secondes Unix ou format ISO avec fuseau horaire),
  les modèles concernés redeviennent candidats à cette échéance. Le quota restant et la réussite des tâches restent à vérifier.
  Si l’échéance est inconnue (null), vérifiez directement que le fournisseur est de nouveau disponible. Arrêtez ensuite le serveur et reprenez la même commande mcp en y ajoutant
  `--recheck codex` ou `--recheck claude` pour ce seul redémarrage.
  Pour une tâche à l’état interrupted, vérifiez d’abord si l’exécution a eu lieu chez le fournisseur, puis reprenez-la explicitement avec resume. Réservez cette option à un usage ponctuel.
- Une modification du pool de modèles, de leur ordre ou de leur concurrence utilise un historique et un ensemble de fichiers partagés épinglés distincts. La fonction s’applique au mode natif de proposition et
  laisse le dépôt d’origine intact, sans lancer de compilation réelle. Vérifiez séparément les messages d’erreur et les modalités de réinitialisation des quotas propres à chaque fournisseur.

=== Moteur de tâches indépendant · Tâches natives sans Gorchera

Les 23 outils MCP fonctionnent sans installer le Gorchera d’origine. Plus intègre cinq outils de planification et de revue ainsi que 18 outils de gestion des tâches et des chaînes. Cette implémentation indépendante ne prend pas en charge toutes les options du logiciel d’origine. Utilisez les schémas d’outils fournis par ce serveur. Signalez tout paramètre non reconnu.

--- 1. Choisissez séparément le client hôte et l’agent d’exécution

- Client hôte — Il s’agit du client à enregistrer. Lancez l’EXE et choisissez 1 pour Codex, 2 pour Claude Code ou 3 pour obtenir un JSON à intégrer manuellement.
- Agent d’exécution — À la deuxième question, appuyez sur Entrée pour une validation locale uniquement, ou choisissez 1 pour Codex, 2 pour Claude Code, 3 pour Gemini CLI ou 4 pour agy. Si vous choisissez une IA, saisissez un identifiant de modèle disponible et confirmez les coûts et l’envoi de données. Le client hôte et l’agent d’exécution peuvent être différents.
- Local désigne la validation du plan ou la vérification de la syntaxe et des empreintes des fichiers explicitement partagés. Un `done` obtenu en mode local ne signifie pas qu’une IA a exécuté l’objectif formulé en langage naturel. Dans l’EXE Windows, les vérifications locales fonctionnent sans clé API, sans Python et sans agent IA.
- Le mode IA nécessite la CLI du fournisseur, installée séparément avec une session ouverte, ainsi que l’autorisation de transmettre les objectifs. Le fournisseur peut facturer l’utilisation. Utilisez un client hôte de confiance. Tout client autorisé sur ce serveur peut soumettre des tâches. Utilisez le mode local pour examiner des projets inconnus. En mode fournisseur unique, toutes les demandes passent par le même fournisseur. Avec un pool configuré, un refus confirmé lié au quota peut déclencher une nouvelle tentative sur une autre voie admissible. Le partage des fichiers du projet est désactivé par défaut.

--- 2. Contexte facultatif du projet · Sélection des fichiers

À titre d’exemple, remplacez MODEL_ID par un modèle disponible pour votre compte. Choisissez une seule méthode d’enregistrement parmi l’interface graphique et la ligne de commande.

# Client hôte Codex et agent d’exécution Claude Code, sans partage de fichiers du projet
.\GorcheraPlus.exe install codex --provider claude --model MODEL_ID

# Client hôte Claude Code et agent d’exécution Codex, avec épinglage des fichiers issus d’une tâche inspect
.\GorcheraPlus.exe install claude --provider codex --model MODEL_ID --plan "C:\work\plan.json" --share source

Plan minimal pour la deuxième commande, à enregistrer à côté des fichiers texte approuvés :

{"policy":{"slots":2,"engine_allowed":false},"jobs":[{"id":"source","mode":"inspect","inputs":["main.py","config.example.json"]}]}

`engine_allowed` contrôle uniquement la soumission des plans en mode historique. Le paramètre `--provider` de l’opérateur contrôle l’utilisation de l’IA pour les tâches natives. Examinez chaque fichier avant d’autoriser son partage. `--share` rend ces fichiers UTF-8 accessibles au client hôte et, en mode IA, au fournisseur sélectionné. L’entrée sérialisée est limitée à 32 fichiers et à 128 KiB. Gardez les identifiants de connexion et les journaux de production confidentiels. Toute modification de la liste ou du contenu des fichiers épinglés exige un nouvel enregistrement. Les configurations, les autorisations de la CLI et l’authentification auprès du fournisseur font partie du périmètre de confiance. Un répertoire de travail temporaire ne fournit pas une isolation complète au niveau du système d’exploitation.

--- 3. Guide pour les agents IA · 18 outils de gestion

Utilisez les outils `gorchera_*` de ce serveur. Consultez la description de l’outil de démarrage pour connaître le mode actif. Obtenez une autorisation avant de soumettre une tâche payante. Copiez le `id` renvoyé. Réutilisez le même `request_id` uniquement pour une demande identique. Pour une tâche individuelle, définissez `workspace_dir` sur `"."` ou omettez ce paramètre. Évitez de transmettre des commandes shell, des répertoires arbitraires, des paramètres de substitution de modèle ou d’anciennes options de rôle.

| Action | Outil et exemples d’arguments |
|---|---|
| Démarrer une tâche indépendante | `gorchera_start_job {"goal":"Review error handling. Return a summary.","request_id":"review-001"}` |
| Retrouver une demande précédente | `gorchera_list_jobs {}` |
| Interroger l’état avec une attente maximale de 30 secondes | `gorchera_status {"job_id":"ID","wait":true,"wait_timeout":5,"compact":false}` |
| Consulter l’historique des tentatives | `gorchera_events {"job_id":"ID","last_n":20}` |
| Consulter le résumé, les fichiers proposés et leurs empreintes | `gorchera_artifacts {"job_id":"ID"}` |
| Comparer un fichier précis ou omettre pathspec pour les comparer tous | `gorchera_diff {"job_id":"ID","pathspec":"main.py"}` |
| Approuver pour l’étape suivante sans modifier les sources | `gorchera_approve {"job_id":"ID"}` |
| Rejeter une proposition | `gorchera_reject {"job_id":"ID","reason":"Missed an edge case"}` |
| Ajouter des consignes avant la prochaine tentative | `gorchera_steer {"job_id":"ID","message":"Consider empty input"}` |
| Soumettre de nouveau une tâche échouée ou rejetée après vérification des coûts | `gorchera_retry {"job_id":"ID"}` |
| Soumettre de nouveau une tâche interrompue après avoir vérifié son état réel | `gorchera_resume {"job_id":"ID"}` |
| Arrêter une tâche en attente ou en cours | `gorchera_cancel {"job_id":"ID","reason":"No longer needed"}` |
| Enchaîner les propositions en transmettant uniquement les fichiers approuvés | `gorchera_start_chain {"workspace_dir":".","goals":[{"goal":"Propose a fix"},{"goal":"Check the proposed fix"}],"request_id":"chain-001"}` |
| Examiner la chaîne et la tâche en cours | `gorchera_chain_status {"chain_id":"ID"}` |
| Mettre en pause entre deux étapes sans interrompre l’appel CLI en cours | `gorchera_pause_chain {"chain_id":"ID"}` |
| Reprendre une chaîne en pause | `gorchera_resume_chain {"chain_id":"ID"}` |
| Passer l’étape actuelle si elle est inactive | `gorchera_skip_chain_goal {"chain_id":"ID"}` |
| Annuler les étapes inachevées | `gorchera_cancel_chain {"chain_id":"ID"}` |

Déroulement — Les tâches indépendantes s’exécutent en parallèle dans la limite de `policy.slots` (de 1 à 8, avec 2 par défaut par instance). Une chaîne avance dans l’ordre de ses étapes. Pour une tâche IA, examinez `review` à l’aide des artefacts et du diff avant d’approuver ou de rejeter la proposition. Validez séparément le comportement réel. Les contrôles se limitent à la structure JSON, à la liste des fichiers autorisés, à la compilation Python, à l’analyse syntaxique JSON et aux empreintes. Les compilations de projet, les suites de tests et la validation fonctionnelle restent à effectuer séparément. Le résultat est une proposition qui laisse la copie de travail intacte. Une chaîne reçoit les derniers fichiers approuvés, sans l’historique complet de la conversation.

Reprise — L’état est stocké sous `~/.gorchera-plus/runs` dans une base de données SQLite locale. Gardez-la confidentielle. Les objectifs, les événements et les propositions y figurent en texte clair. Le client, le chemin du plan, le fournisseur, le modèle et les fichiers épinglés déterminent l’historique utilisé. Un seul processus peut écrire dans chaque historique. Les partages réseau sont exclus. Les limites sont de 500 tâches par historique, 32 objectifs par chaîne et 10 tentatives par tâche. Un agent dispose de 180 secondes par exécution. L’arrêt du serveur peut laisser une tâche interrompue. Vérifiez son état auprès du fournisseur avant de la reprendre. Le fournisseur peut maintenir les frais déjà engagés malgré l’annulation. Une demande dont l’état est inconnu doit faire l’objet d’une vérification avant toute nouvelle tentative. Le tableau de bord et `plus_runs` couvrent uniquement les instantanés des plans historiques. Pour les exécutions natives, utilisez `gorchera_list_jobs`.

=== Instructions pour les agents IA · Conditions d’installation et d’utilisation

Quand utiliser ces outils — Vérifiez un plan de confiance avant sa soumission, résumez les journaux des tâches en échec, vérifiez si les revues croisées ont reçu des réponses ou préparez un transfert. Exclusions — La recherche arbitraire de fichiers, l’exécution de code, la sollicitation de relecteurs, la démonstration de la validité des tests et le remplacement d’un fournisseur d’IA sont hors périmètre. Les cinq outils plus_* ci-dessous sont en lecture seule. Les outils de gestion des tâches natives présentés plus haut peuvent modifier l’état. Obtenez une autorisation d’exécution distincte même si la vérification préalable réussit.

--- Installation uniquement à la demande de l’utilisateur

- Identifiez d’abord le client visé et le périmètre. Préservez la configuration des autres clients, les entrées existantes et les paramètres de sécurité. Utilisez l’EXE téléchargé depuis son dossier définitif après avoir vérifié son empreinte. Choisissez une seule des commandes suivantes.
  - Codex — `.\GorcheraPlus.exe install codex`
  - Claude Code — `.\GorcheraPlus.exe install claude`
  - Pour les autres clients stdio, `.\GorcheraPlus.exe install json` affiche la configuration. Intégrez uniquement l’entrée du nouveau serveur dans le format pris en charge par le client. L’enregistrement se fait manuellement.
- Pour connecter un projet existant, ajoutez `--plan "C:\work\trusted\plan.json"` à la commande choisie. Sans cet argument, le programme d’installation crée une démonstration dans `~/.gorchera-plus/demo`. Réservez les empreintes et résultats de la démonstration à celle-ci. Examinez le plan de confiance, les règles et les chemins avant l’enregistrement. Utilisez un dossier dédié, car plus_runs peut exposer d’autres historiques d’exécution présents dans le même dossier.
- Installation depuis les sources (Python 3.11+, sans dépendance pip) — Depuis une copie de travail conservée à un emplacement fixe, exécutez `python -I launch.py install codex`, `python -I launch.py install claude` ou `python -I launch.py install json`. Conservez Python et la copie de travail à leurs emplacements.
- Redémarrez le client, vérifiez que le nombre d’outils correspond à la configuration (23 par défaut, 25 en pool, 27 avec transfert manuel), puis appelez `plus_preflight` avec `{}`. La démonstration doit renvoyer `layers: [["inspect","verify"],["review"]]` et `slots: 2`. Si les outils sont indisponibles, consultez `codex mcp get gorchera-plus` ou `claude mcp get gorchera-plus` et vérifiez les chemins. Indiquez séparément si l’enregistrement a réussi et si l’appel de l’outil a abouti.

--- Choisir un outil selon le besoin

| Besoin de l’utilisateur | Nom MCP et arguments | Interprétation du résultat |
| --- | --- | --- |
| « Vérifier les dépendances et les chemins avant l’exécution » | `plus_preflight {}` | Affiche l’identifiant du plan, les niveaux de dépendance, les créneaux et les voies d’accès aux modèles. Aucune tâche n’est lancée. |
| « Où est-ce que ça bloque ? » | `plus_runs {}` | Affiche les instantanés locaux. Un résultat vide indique qu’aucune exécution n’a été enregistrée. Vérifiez l’état d’une demande incertaine avant de la soumettre de nouveau. |
| « Indiquer la cause de l’échec et le total de jetons » | `plus_audit {"jobs":[{"status":"failed","failure_reason":"timeout","token_usage":{"total_tokens":42}}]}` | Le résultat attendu est un dépassement de délai et 42 jetons signalés. La catégorie d’erreur reste à confirmer par un diagnostic. |
| « Vérifier si des objections sont restées sans réponse » | `plus_review` avec `{"packet": ...}` contenant l’objet JSON de revue (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json) complet | L’exemple renvoie 2 relecteurs et 2 échanges. Si human_review=true, transmettez le dossier à une personne. Le contrôle porte uniquement sur la structure. |
| « Préparer un résumé pour le transfert » | `plus_checkpoint_draft {}` | Nécessite une exécution enregistrée pour le plan actuel. Renvoie les décomptes et l’empreinte, sans les publier. |

Utilisez uniquement des données approuvées et expurgées. Évitez de demander des clés ou d’envoyer des journaux privés bruts. Si aucune exécution n’est enregistrée, demandez une autorisation avant d’exécuter un plan. Seule la passerelle historique run --engine nécessite une installation distincte de Gorchera. L’enregistrement MCP seul ne lance aucune tâche.

Supprimer ou changer de plan — Examinez d’abord l’entrée existante. Après autorisation, exécutez uniquement la commande pertinente, `codex mcp remove gorchera-plus` ou `claude mcp remove --scope user gorchera-plus`. Si la configuration JSON a été intégrée manuellement, supprimez uniquement cette entrée. L’EXE, les plans et l’historique d’exécution sont conservés. Pour changer de chemin, procédez à un nouvel enregistrement. Après toute modification du plan, redémarrez le client.

=== Validation locale depuis les sources

Avec Python 3.11 ou une version ultérieure, placez-vous à la racine du dépôt. L’exemple par défaut fonctionne sans paquet externe, sans compte et sans modèle.

python -m gplus plan examples/plan.json

Vérifiez les chemins et l’ordre des tâches affichés, puis remplacez PLAN_ID ci-dessous par l’identifiant réel de 64 caractères. Tout changement de chemin ou de données d’entrée modifie l’identifiant.

python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json

Le plan d’exemple (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/plan.json) vérifie les empreintes des fichiers et les valeurs attendues du rapport de revue simulée (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json), puis contrôle le format de la revue croisée. Si tout est correct, inspect, verify et review affichent tous l’état done. Si le contenu d’un fichier change, l’approbation existante est refusée. Si l’empreinte attendue diffère, verify reste à l’état blocked et review à l’état pending, même après approbation d’un nouveau plan. Modifiez les valeurs attendues uniquement après comparaison avec une source de confiance.

=== Fonctionnalités et limites des plans historiques (run --engine)

1. Vérification préalable — plan vérifie les chemins et la taille des entrées, ainsi que l’état Git, la commande et l’exécutable des tâches confiées au moteur. doctor vérifie le moteur installé séparément et la connexion à celui-ci.
2. Règles — Dans rules, incluez uniquement des consignes que vous avez examinées. Si rules_file et rules_sha256 sont définis, toute modification du fichier d’origine interrompt le traitement. Les documents ne font l’objet d’aucune interprétation automatique.
3. Tâches — inspect enregistre les empreintes des fichiers et verify les compare aux valeurs attendues. implement, fix et integrate sont confiés au moteur Gorchera installé séparément.
4. Sélection de la voie — La première voie admissible parmi les options Codex et Claude activées est sélectionnée. Les quotas restants ne sont pas consultés en temps réel.
5. Ordre d’exécution — Toutes les dépendances définies dans needs doivent réussir avant le démarrage de la tâche suivante. slots limite le nombre de tâches simultanées du moteur à une valeur de 1 à 8.
6. Gestion des échecs — audit regroupe les types d’erreurs dans un tableau JSON de tâches. Si une tâche reste à l’état submitting, consultez l’historique du moteur avant de soumettre de nouveau la demande.
7. Utilisation — La taille des données d’entrée en octets et la longueur des consignes sont limitées. Le nombre de jetons non signalés reste inconnu.
8. Transfert — handoff extrait de l’historique d’exécution les décomptes par état et les empreintes. Il prépare uniquement un brouillon RepoPlane, sans l’envoyer.
9. Revue croisée — review vérifie les éléments à l’appui des avis soumis, les objections, les réponses et la concordance des noms de modèles. Les questions non résolues bloquent les tâches suivantes. Le contrôle s’effectue sans appel à un modèle.
10. Suivi — dashboard utilise Tk pour lire l’état local toutes les secondes. Les cinq outils MCP de planification et de revue servent à la consultation. Le démarrage des tâches passe par les outils dédiés de gestion des tâches.

=== Consulter l’état des plans historiques et connecter MCP

python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

Les deux commandes s’exécutent dans des processus distincts. L’interface graphique nécessite Tk. Dans la configuration du client hôte MCP, indiquez ce dépôt comme dossier de travail, `python` comme commande et `["-m","gplus","mcp","examples/plan.json"]` comme arguments. Le serveur stdio attend des données sur son entrée. Redémarrez-le après toute modification du fichier de plan.

| Outil | Résultat |
| --- | --- |
| plus_audit | Types d’échecs et total des jetons signalés pour le tableau de tâches fourni |
| plus_review | Format du rapport de revue croisée fourni et présence de questions non résolues |
| plus_preflight | Identifiant du plan actuel, niveaux de dépendance, nombre maximal de tâches simultanées et voies sélectionnées |
| plus_runs | Tous les historiques d’exécution .gplus du dossier du plan. Utilisez des dossiers distincts selon le périmètre de partage. |
| plus_checkpoint_draft | Décomptes par état et empreintes après exécution du plan actuel. L’enregistrement se fait manuellement. |

`python -m gplus audit jobs.json` lit le tableau de tâches exporté. Les catégories d’erreurs sont estimées à partir des messages. `python -m gplus handoff examples/.gplus/PLAN_ID.json` résume un historique d’exécution individuel. Conservez les historiques en local, hors des dépôts publics.

=== Connexion d’un moteur externe pour les plans historiques (facultatif et expérimental)

Dans `python -m gplus doctor ENGINE_PATH`, ENGINE_PATH désigne le chemin d’un exécutable Gorchera de confiance, installé séparément. Une fois connecté, vérifiez séparément l’authentification auprès du fournisseur du modèle et le succès des tâches.

Voici un exemple de format. Placez plan.json dans un dossier de travail distinct et préparez dans le sous-dossier project un dépôt Git propre dont les fichiers sont validés dans un commit. Passez enabled à true uniquement après avoir vérifié les outils et les identifiants de modèles réels, les autorisations d’utilisation et les coûts.

{
  "policy": {
    "rules": ["Only change the declared file."],
    "engine_allowed": true, "slots": 1,
    "commands": ["go build ./...", "go test ./..."]
  },
  "profiles": {
    "local": {"provider":"codex","model":"REPLACE_ME","enabled":false,"metered":true}
  },
  "jobs": [{
    "id":"fix", "mode":"fix", "workspace":"project",
    "goal":"Correct empty input handling", "acceptance":"Empty input returns an error",
    "writes":["parse.go"], "routes":["local"], "allow_metered":true,
    "build":"go build ./...", "test":"go test ./..."
  }]
}

Après examen, lancez l’exécution avec `python -m gplus run PATH_TO_PLAN --approve PLAN_ID --engine ENGINE_PATH`. Les racines Git des différentes tâches doivent être disjointes. needs contrôle uniquement l’ordre d’exécution. La fusion des résultats se fait séparément. Les candidats pour lesquels effort ou via ne peuvent pas être imposés sont exclus. Les modèles indiqués pour chaque rôle sont les modèles demandés. Le modèle effectivement utilisé par le fournisseur reste à vérifier.

- Coûts et autorisations — Les tâches externes peuvent transmettre du code et des consignes au fournisseur ou exécuter des scripts du projet. writes fournit des consignes, sans imposer de contrôle d’accès. Utilisez uniquement des dépôts et des outils de confiance.
- Vérification — Vérifiez l’état done renvoyé par le moteur et la présence de l’événement engine_verification_recorded. Examinez séparément les résultats de chaque test et la pertinence des modifications de fichiers.
- Reprise — --seconds fixe la durée d’observation à 120 secondes par défaut. À l’issue du délai, vérifiez si la tâche se poursuit ou a été annulée. Une relance avec la même approbation consulte les tâches à l’état running et laisse les demandes à l’état submitting en attente, sans les renvoyer. Si scheduler.lock subsiste après un arrêt anormal, vérifiez d’abord les autres processus et l’état de la tâche initiale.

=== Validation

Compilation Windows — Depuis la racine du dépôt, exécutez les commandes avec Python 3.11 et PyInstaller 6.22.3.

python -m PyInstaller --onefile --noupx --name GorcheraPlus --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" launch.py
python -m PyInstaller --onefile --windowed --noupx --name GorcheraProviders --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" manager.pyw

python -m unittest discover -s tests -v

Avec la version 0.3.0, le moteur indépendant a reçu de véritables réponses de conseil sous forme de texte de Codex et de Claude Code. L’exécution parallèle a été validée avec deux CLI de test. La compilation automatique d’un projet réel et l’application de modifications aux sources restent à vérifier. La distribution exclut les sources et les exécutables du moteur d’origine.

v0.6.0 — La validation a couvert 66 tests automatisés, la création de profils et la protection contre leur écrasement dans l’EXE Windows autonome, les configurations MCP à 23, 25 et 27 outils, la modification du nombre de créneaux et l’approbation manuelle. L’interface graphique et le basculement lié aux quotas sur des comptes réels restent à vérifier.

https://github.com/BC-0217/Gorchera-Plus

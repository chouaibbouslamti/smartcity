```markdown
# Rapport — Partie 1 : Capture locale et comptage de personnes

## **Contexte et objectif**

- **But du projet :** Concevoir un système de détection et de comptage de personnes pour un système d'éclairage intelligent (Smart Lighting System). Le système capture des images depuis des caméras (webcam locale ou flux publics RTSP/HTTP), détecte les personnes via le modèle YOLOv8 et enregistre les comptages horodatés.
- **Contexte pédagogique :** Ce travail répond à la partie locale (Partie 1) d'un TP qui compare traitement local vs traitement dans le cloud (Azure) et prépare les bases pour des expériences d'évolutivité et de mesure de performance.

## **Ce qui a été implémenté**

- **Capture d'images :** module `src/camera/frame_capture.py` — prise en charge des webcams locales, flux RTSP et HTTP/MJPEG, contrôle de fréquence (FPS) et gestion propre des ressources.
- **Client réseau :** `src/send_socket.py` — capture d'une image, affichage local, option de détection locale pour visualisation, sérialisation (pickle) et envoi de la trame au serveur via TCP.
- **Serveur de traitement :** `src/receive_socket.py` — réception de la trame, reconstruction via `pickle`, exécution de l'inférence YOLOv8, filtrage des détections `person` (classe 0) et enregistrement du résultat dans `people_count.csv`. Renvoie le nombre de personnes au client.
- **Moniteur autonome :** `people_tracking_monitor.py` — capture périodique (par défaut toutes les 5s), utilisation de `track()` de YOLOv8 pour maintenir des identifiants de suivi, sauvegarde CSV et affichage d'un graphe en temps réel (matplotlib).
- **Fichiers auxiliaires :** `yolov8n.pt` (modèle), `requirements.txt` et plusieurs guides (`QUICK_START.md`, `PEOPLE_TRACKING_GUIDE.md`) pour reproduire l'expérience.

## **Expérience utilisateur et sorties**

- **Fenêtre vidéo :** affichage de la trame annotée (boîtes autour des personnes, identifiants de suivi si disponibles, compteur et informations). Contrôles : appuyer sur `q` pour quitter.
- **CSV de sortie :** `people_count.csv` — colonnes `date,people_count` ; format `YYYY-MM-DD HH:MM:SS`.
- **Graphe temps réel :** `people_tracking_monitor.py` met à jour une figure matplotlib montrant l'évolution du nombre de personnes au fil du temps (axe X : heure, axe Y : nombre de personnes).

## **Description des parties cruciales du code**

- **`CameraCapture` (`src/camera/frame_capture.py`) :**
  - Rôle : abstraction de la source vidéo. Gère la connexion (local ou réseau) et le contrôle de cadence via `frame_interval = 1.0 / fps`.
  - Méthodes principales : `connect()` (ouvre `cv2.VideoCapture`), `read_frame()` (respecte l'intervalle, retourne `None` si pas encore l'heure de lecture ou si la lecture échoue), `release()`.

- **Client (`src/send_socket.py`) :**
  - Flux : se connecte à la caméra → lit la trame → (optionnel) exécute un affichage local via YOLO pour la visualisation → sérialise la trame avec `pickle.dumps()` → envoie les octets puis le marqueur `"foto"` sur le socket → attend la réponse (compte renvoyé par le serveur).
  - Points d'attention : la sérialisation par `pickle` est simple mais **dangereuse** si des données non fiables sont acceptées. Le protocole utilise le marqueur littéral `"foto"` pour délimiter un message ; cela fonctionne localement mais est fragile.

- **Serveur (`src/receive_socket.py`) :**
  - Flux : bind sur `host:port` → accepte les clients → boucle de lecture des paquets TCP jusqu'à trouver le marqueur `"foto"` → concatène les octets reçus avant le marqueur → `pickle.loads()` pour reconstruire la trame → exécute `YOLO("yolov8n.pt").predict(source=frame)` → filtre les détections pour `class_id == 0` et `confidence > 0.5` → incrémente `people_count` → journalise dans `people_count.csv` et renvoie le compte au client.
  - Logging : la méthode `log_people_count()` gère l'ajout en mode `append` et crée l'en-tête si besoin.

- **Moniteur & tracking (`people_tracking_monitor.py`) :**
  - Utilise `self.model.track(source=frame, persist=True, conf=self.confidence_threshold, classes=[0])` pour suivre des identifiants entre trames, ce qui permet d'approcher l'exigence avancée (compter une même personne une seule fois sur plusieurs captures).
  - Sauvegarde des données dans `people_count.csv` et mise à jour du graphe via `matplotlib.animation.FuncAnimation`.

## **Graphe : ce qu'il montre et pourquoi c'est utile**

- **Courbe temporelle** : nombre de personnes détectées en fonction du temps. Utile pour : analyser l'occupation d'un lieu, détecter des pics/creux, valider la logique d'échantillonnage (5s par défaut) et comparer l'effet du seuil de confiance.
- **Interprétation** : la cadence faible (par défaut 5s) réduit la charge CPU et réseau et convient pour un cas d'usage d'éclairage (occupation ne change pas très vite). En cas de besoin de latence plus faible, augmenter fps/interval et prévoir ressources supplémentaires.

## **Relation avec Linux (compatibilité et opérations courantes)**

- **Environnement Python & venv :** le projet fournit un `myenv/` (venv) et les guides demandent d'activer l'environnement :

```bash
cd /chemin/vers/Smart-City-Vision-master
source myenv/bin/activate
pip install -r requirements.txt
```

- **Paquets système requis :** pour OpenCV et certains modules, il est souvent nécessaire d'installer des paquets système sur Debian/Ubuntu :

```bash
sudo apt update
sudo apt install -y ffmpeg libsm6 libxext6
```

- **Permissions caméras :** sous Linux, l'accès aux périphériques vidéo (/dev/video*) peut nécessiter que l'utilisateur fasse partie du groupe `video` :

```bash
# vérifier les groupes
groups
# ajouter l'utilisateur au groupe video (si nécessaire)
sudo usermod -a -G video $USER
```

- **Exécution sur VM Linux (Azure)** : le guide PDF fourni explique comment créer une VM Ubuntu, ouvrir les ports (`22` pour SSH, `80` si besoin), et installer les dépendances. Pour déployer le serveur sur une VM, lancez `src/receive_socket.py` puis exécutez `src/send_socket.py` localement en donnant l'IP publique de la VM.

- **Processus en arrière-plan / services :** sur Linux on peut lancer le serveur comme service systemd ou en arrière-plan dans `tmux`/`screen` pour exécutions longues ; la capture et l'inférence peuvent consommer RAM/CPU—surveillez avec `top`/`htop` et `nload` pour le trafic réseau.

## **Limites et recommandations (sécurité et robustesse)**

- **Sécurité :** `pickle` + sockets non chiffrés = risque d'exécution de code si des clients malveillants ont accès. Pour un déploiement sur VM accessible via Internet, remplacer `pickle` par envoi d'images JPEG avec préfixe de longueur, et chiffrer la connexion (TLS) ou exposer via HTTPS.
- **Évolutivité :** le serveur est séquentiel pour la lecture/traitement des clients ; pour plusieurs caméras simultanées, on recommande un modèle concurrent (threads/process pool, queue de traitement, workers) et un stockage asynchrone des résultats.
- **Mesures de performance :** la partie cloud du TP demande des métriques (latence, CPU, RAM, bande passante, coût) — prévoir des scripts (ex : `psutil` pour CPU/RAM, chronométrage pour latence, `ifstat`/`nload` pour bande passante).

## **Annexe — commandes utiles (exécution locale)**

```bash
# Exécuter le serveur (sur la VM ou local)
python3 src/receive_socket.py --host 0.0.0.0 --port 8080 --clients 1 --csv people_count.csv

# Exécuter le client (local ou depuis une machine distante)
python3 src/send_socket.py --host <server_ip> --port 8080 --camera 0 --fps 0.2

# Lancer le moniteur autonome (captures toutes les 5s)
python3 people_tracking_monitor.py --camera 0 --interval 5
```

---

_Ce rapport décrit la Partie 1 (travail local) : capture, détection et sauvegarde. Si vous le souhaitez, je peux :_

- Générer une version PDF de ce rapport à partir du Markdown, prêt à rendre au cours.
- Produire une check‑list précise pour passer aux Parties 2/3 (déploiement Azure + mesure) et commencer l'automatisation.

``` 
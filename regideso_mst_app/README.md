# REGIDESO MST Web App — version démo prête pour alwaysdata (SQLite)

Cette version est prévue pour **une démo simple** sur alwaysdata avec **SQLite**.
Elle garde la base `db.sqlite3` pour éviter de migrer vers MySQL tout de suite.

## Ce qui a été adapté

- conservation de **SQLite** pour une mise en ligne rapide ;
- ajout de **WhiteNoise** pour servir les fichiers statiques ;
- ajout de `STATIC_ROOT` pour `collectstatic` ;
- `settings.py` piloté par variables d'environnement ;
- nettoyage des fichiers `__pycache__`.

## Structure attendue sur alwaysdata

Exemple de dossier :

```bash
/home/toncompte/django/regideso_mst_app
```

## Déploiement rapide sur alwaysdata

### 1. Envoyer le projet

Dézipper ce projet puis l'envoyer sur alwaysdata.

### 2. Créer l'environnement virtuel

```bash
cd ~/django/regideso_mst_app
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Variables d'environnement

Créer un fichier `.env` à partir de `.env.alwaysdata.example` ou définir ces variables dans alwaysdata :

```env
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=une-cle-secrete-forte
DJANGO_ALLOWED_HOSTS=toncompte.alwaysdata.net,www.toncompte.alwaysdata.net
```

### 4. Collecter les statiques

```bash
python manage.py collectstatic --noinput
```

### 5. Créer le site Python dans alwaysdata

Dans **Web > Sites** :

- type : **Python WSGI**
- répertoire du projet : `/home/toncompte/django/regideso_mst_app`
- fichier WSGI : `/home/toncompte/django/regideso_mst_app/config/wsgi.py`

### 6. Vérifier le domaine

Dans `DJANGO_ALLOWED_HOSTS`, mettre le vrai domaine alwaysdata.

## Notes importantes

- Cette version **reste en SQLite**, adaptée pour une **démo** et non pour une charge réelle.
- Le fichier `db.sqlite3` est déjà inclus.
- Si tu veux une version production propre, il faudra ensuite migrer vers **MySQL/MariaDB**.

## Commandes minimales

```bash
cd ~/django/regideso_mst_app
source venv/bin/activate
pip install -r requirements.txt
python manage.py collectstatic --noinput
```

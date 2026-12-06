[1mdiff --git a/README.md b/README.md[m
[1mindex 673bf22..705c1a0 100644[m
[1m--- a/README.md[m
[1m+++ b/README.md[m
[36m@@ -41,7 +41,7 @@[m [mCe TP met en place la première brique d'un pipeline de données : appeler une A[m
 [m
 ## Base de données[m
 [m
[31m-Une seule table de staging, `velib_raw`, créée par `sql/001_init_staging.sql`.[m
[32m+[m[32mUne seule table de staging, `velib_raw`, créée par `tp1-rehane/sql/001_init_staging.sql`.[m
 [m
 | Colonne | Type | Rôle |[m
 |---|---|---|[m
[36m@@ -91,7 +91,7 @@[m [mAucun mot de passe n'est écrit dans le code. Les accès viennent de variables d[m
 pip install -r requirements.txt[m
 ```[m
 [m
[31m-2. Appliquer le squelette : exécuter `sql/001_init_staging.sql` depuis la connexion `staging`.[m
[32m+[m[32m2. Appliquer le squelette : exécuter `tp1-rehane/sql/001_init_staging.sql` depuis la connexion `staging`.[m
 [m
 3. Lancer l'ingestion :[m
 [m
[36m@@ -230,7 +230,6 @@[m [mm1-ingestion-1/[m
 │   ├── 000_create_schemas.sql[m
 │   └── 001_init_staging.sql[m
 └── tp1-rehane/[m
[31m-    ├── README.md[m
     ├── ingest_velib.py[m
     └── sql/[m
         └── 001_init_staging.sql[m

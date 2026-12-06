# TP1 - Staging et ingestion

Nom : Souhila REHANE
API : Velib' Metropole
URL : https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/station_status.json
Liste : data.stations
Identifiant d'un objet : station_id

## Commandes
Appliquer le squelette : script sql/001_init_staging.sql execute depuis la connexion staging
Lancer le script : python ingest_velib.py

## Frontieres
| Connexion | Requete | Resultat |
|---|---|---|
| oracle-free-staging | SELECT count(*) FROM velib_raw; | COUNT(*)
----------
	 0 |
| oracle-free-admin | SELECT count(*) FROM staging.velib_raw; | COUNT(*)
----------
	 0 |
| oracle-free-integration | SELECT count(*) FROM staging.velib_raw; | SELECT count(*) FROM staging.velib_raw
                             *
ERROR at line 1:
ORA-00942: table or view "STAGING"."VELIB_RAW" does not exist
Help: https://docs.oracle.com/error-help/db/ora-00942/ |

## Trois lancements
1. run 20261206T170613-1a88e408 : 1525 inserees, 0 doublons
2. run 20261206T170616-307dcad7 : 0 inserees, 1525 doublons
3. run 20261206T170622-4c8b7982 : 67 inserees, 1458 doublons

Remarque : si les lancements 2 et 3 affichent quelques insertions, c'est que Velib' a mis a jour le nombre de velos de certaines stations entre-temps. Le payload change donc son hash et la ligne est une nouvelle version, ce qui est voulu en staging.


## GROUP BY run_id
```

RUN_ID													 LIGNES DEBUT
---------------------------------------------------------------------------------------------------- ---------- ---------------------------------------------------------------------------
20261206T170613-1a88e408										   1525 06-DEC-26 05.06.14.543059 PM +00:00
20261206T170622-4c8b7982										     67 06-DEC-26 05.06.22.579035 PM +00:00


```

## Extraction d'un champ JSON
```

EXTERNAL_ID	| VELOS    | INGESTED_AT
--------------- | -------- | ---------------------------------------------------------------------------
213688169	| 3	   | 06-DEC-26 05.06.14.543059 PM +00:00
19179944124	| 12	   | 06-DEC-26 05.06.14.553625 PM +00:00
18795078746	| 5	   | 06-DEC-26 05.06.14.557237 PM +00:00
36255		| 0	   | 06-DEC-26 05.06.14.558393 PM +00:00
251039991	| 8	   | 06-DEC-26 05.06.14.559411 PM +00:00
85002689	| 22	   | 06-DEC-26 05.06.14.560183 PM +00:00
2515829865	| 6	   | 06-DEC-26 05.06.14.560913 PM +00:00
516709288	| 2	   | 06-DEC-26 05.06.14.561635 PM +00:00
37874517	| 18	   | 06-DEC-26 05.06.14.562097 PM +00:00
210565680	| 12	   | 06-DEC-26 05.06.14.562701 PM +00:00

10 rows selected.


```

## Controle (1525 + 67 = 1592 lignes, aucun external_id vide)
```

     TOTAL    AVEC_ID
---------- ----------
      1592	 1592


```


## Panne (partie 3.2)
Erreur obtenue avec une fausse URL :
```
Au caractère Ligne:1 : 6
 
  File "C:\Users\souhi\Documents\m1-ingestion-1\tp1-rehane\ingest_velib.py", line 45, in <module>
    inserees, doublons = store(fetch(), run_id)
                               ^^^^^^^
  File "C:\Users\souhi\Documents\m1-ingestion-1\tp1-rehane\ingest_velib.py", line 15, in fetch
    resp.raise_for_status()
  File "C:\Users\souhi\Documents\m1-ingestion-1\tp1-rehane\.venv\Lib\site-packages\requests\models.py", line 1167, in 
raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 403 Client Error: Forbidden for url: 
https://velib-metropole-opendata.smovengo.cloud/faux.json

```

1. Le script a-t-il plante ? Oui. raise_for_status() leve une exception dans fetch(), avant toute connexion a la base.
2. Que contient la base pour ce run_id ? Rien : fetch() echoue avant store(), aucune ligne n'est inseree.
3. Que ferais-je demain matin ? Lire l'erreur, verifier l'URL, le reseau et la disponibilite de l'API, puis relancer. La relance est sans risque grace a la contrainte UNIQUE et au commit unique en fin de store().

Relance avec la bonne URL : run 20261206T170837-e618149f : 288 inserees, 1237 doublons

Nombre de lignes ensuite :
```

  COUNT(*)
----------
      1880


```


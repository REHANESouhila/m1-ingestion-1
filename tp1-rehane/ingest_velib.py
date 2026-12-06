import hashlib, json, os, uuid
from datetime import datetime, timezone
import oracledb, requests
from dotenv import load_dotenv

load_dotenv()

SOURCE = "velib"
URL = os.environ.get("VELIB_URL", "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/station_status.json")
DB = dict(user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], dsn=os.environ["DB_DSN"])


def fetch() -> list[dict]:
    resp = requests.get(URL, timeout=10)
    resp.raise_for_status()
    return resp.json()["data"]["stations"]


def store(items: list[dict], run_id: str) -> tuple[int, int]:
    inserees, doublons = 0, 0
    with oracledb.connect(**DB) as conn:
        with conn.cursor() as cur:
            for item in items:
                external_id = str(item["station_id"])
                raw = json.dumps(item, sort_keys=True)
                payload_hash = hashlib.sha256(raw.encode()).hexdigest()
                try:
                    cur.execute(
                        "INSERT INTO velib_raw (source, endpoint, external_id, run_id, payload, payload_hash) "
                        "VALUES (:1, :2, :3, :4, :5, :6)",
                        [SOURCE, URL, external_id, run_id, raw, payload_hash],
                    )
                    inserees += 1
                except oracledb.IntegrityError as e:
                    if "ORA-00001" in str(e):
                        doublons += 1
                    else:
                        raise
        conn.commit()
    return inserees, doublons


if __name__ == "__main__":
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{uuid.uuid4().hex[:8]}"
    inserees, doublons = store(fetch(), run_id)
    print(f"run {run_id} : {inserees} inserees, {doublons} doublons")

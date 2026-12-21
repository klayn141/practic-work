import psycopg2


class DBManager:
    def __init__(self, db_params: dict) -> None:
        self.db_params = db_params

    def _connect(self):
        return psycopg2.connect(**self.db_params)

    def create_tables(self) -> None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS countries (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) UNIQUE NOT NULL,
                    lamin DOUBLE PRECISION NOT NULL,
                    lomin DOUBLE PRECISION NOT NULL,
                    lamax DOUBLE PRECISION NOT NULL,
                    lomax DOUBLE PRECISION NOT NULL
                );

                CREATE TABLE IF NOT EXISTS aeroplanes (
                    id SERIAL PRIMARY KEY,
                    country_id INTEGER NOT NULL
                        REFERENCES countries(id) ON DELETE CASCADE,
                    icao24 VARCHAR(16) NOT NULL,
                    callsign VARCHAR(32),
                    origin_country VARCHAR(100),
                    longitude DOUBLE PRECISION,
                    latitude DOUBLE PRECISION,
                    baro_altitude DOUBLE PRECISION,
                    velocity DOUBLE PRECISION
                );
                """
            )

    def save_data(self, dataset: list[tuple[dict, list[dict]]]) -> None:
        with self._connect() as conn, conn.cursor() as cur:
            for bbox, aeroplanes in dataset:
                cur.execute(
                    """
                    INSERT INTO countries (name, lamin, lomin, lamax, lomax)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (name) DO UPDATE SET
                        lamin = EXCLUDED.lamin,
                        lomin = EXCLUDED.lomin,
                        lamax = EXCLUDED.lamax,
                        lomax = EXCLUDED.lomax
                    RETURNING id;
                    """,
                    (
                        bbox["name"],
                        bbox["lamin"],
                        bbox["lomin"],
                        bbox["lamax"],
                        bbox["lomax"],
                    ),
                )
                country_id = cur.fetchone()[0]

                cur.execute(
                    "DELETE FROM aeroplanes WHERE country_id = %s;",
                    (country_id,),
                )

                rows = [
                    (
                        country_id,
                        plane["icao24"],
                        plane["callsign"],
                        plane["origin_country"],
                        plane["longitude"],
                        plane["latitude"],
                        plane["baro_altitude"],
                        plane["velocity"],
                    )
                    for plane in aeroplanes
                ]
                if rows:
                    cur.executemany(
                        """
                        INSERT INTO aeroplanes (
                            country_id, icao24, callsign, origin_country,
                            longitude, latitude, baro_altitude, velocity
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                        """,
                        rows,
                    )

    def get_countries_and_aeroplanes_count(self) -> list[tuple[str, int]]:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.name, COUNT(a.id) AS aeroplanes_count
                FROM countries c
                LEFT JOIN aeroplanes a ON a.country_id = c.id
                GROUP BY c.id, c.name
                ORDER BY aeroplanes_count DESC, c.name;
                """
            )
            return cur.fetchall()

    def get_all_aeroplanes(self) -> list[tuple]:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.name, a.icao24, a.callsign, a.origin_country,
                       a.longitude, a.latitude, a.baro_altitude, a.velocity
                FROM aeroplanes a
                JOIN countries c ON c.id = a.country_id
                ORDER BY c.name, a.callsign NULLS LAST;
                """
            )
            return cur.fetchall()

    def get_avg_speed(self) -> float | None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL;"
            )
            return cur.fetchone()[0]

    def get_aeroplanes_with_higher_speed(self) -> list[tuple]:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.name, a.icao24, a.callsign, a.origin_country, a.velocity
                FROM aeroplanes a
                JOIN countries c ON c.id = a.country_id
                WHERE a.velocity > (
                    SELECT AVG(velocity)
                    FROM aeroplanes
                    WHERE velocity IS NOT NULL
                )
                ORDER BY a.velocity DESC;
                """
            )
            return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple]:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.name, a.icao24, a.callsign, a.origin_country, a.velocity
                FROM aeroplanes a
                JOIN countries c ON c.id = a.country_id
                WHERE a.callsign ILIKE %s
                ORDER BY a.callsign;
                """,
                (f"%{keyword}%",),
            )
            return cur.fetchall()

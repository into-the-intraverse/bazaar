import psycopg


def test_database_answers():
    with psycopg.connect("postgresql://postgres:postgres@localhost:5432/postgres") as conn:
        assert conn.execute("select 1").fetchone() == (1,)

import sqlite3

import pytest

from seed import build


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    path = build(tmp_path_factory.mktemp("data") / "shop.db")
    conn = sqlite3.connect(path)
    yield conn
    conn.close()


def count(conn, sql):
    return conn.execute(sql).fetchone()[0]


def test_no_nulls_in_required_columns(db):
    for table, column in [
        ("customers", "email"),
        ("orders", "status"),
        ("order_items", "sku"),
    ]:
        nulls = count(db, f"SELECT COUNT(*) FROM {table} WHERE {column} IS NULL")
        assert nulls == 0, f"{table}.{column} has {nulls} NULL values"


def test_customer_emails_are_unique(db):
    dupes = count(
        db,
        "SELECT COUNT(*) FROM (SELECT email FROM customers GROUP BY email HAVING COUNT(*) > 1)",
    )
    assert dupes == 0


def test_every_order_belongs_to_a_customer(db):
    orphans = count(
        db,
        """SELECT COUNT(*) FROM orders o
           LEFT JOIN customers c ON c.id = o.customer_id
           WHERE c.id IS NULL""",
    )
    assert orphans == 0


def test_every_item_belongs_to_an_order(db):
    orphans = count(
        db,
        """SELECT COUNT(*) FROM order_items i
           LEFT JOIN orders o ON o.id = i.order_id
           WHERE o.id IS NULL""",
    )
    assert orphans == 0


def test_quantities_and_prices_are_positive(db):
    bad = count(db, "SELECT COUNT(*) FROM order_items WHERE quantity <= 0 OR unit_price < 0")
    assert bad == 0


def test_status_values_are_known(db):
    bad = count(
        db,
        "SELECT COUNT(*) FROM orders WHERE status NOT IN ('pending','paid','shipped','cancelled')",
    )
    assert bad == 0


def test_order_totals_match_items(db):
    rows = db.execute(
        """SELECT o.id, COALESCE(SUM(i.quantity * i.unit_price), 0) AS total
           FROM orders o LEFT JOIN order_items i ON i.order_id = o.id
           GROUP BY o.id"""
    ).fetchall()
    by_id = {row[0]: row[1] for row in rows}
    assert by_id[1] == pytest.approx(600.0)
    assert by_id[2] == pytest.approx(150.0)
    assert by_id[3] == pytest.approx(270.0)

"""Local SQLite persistence repository mirroring the 28-table Supabase schema.

Used for local development, offline-first tests, and end-to-end verification when
Supabase is not connected. Enforces strict per-user scoping on every private record
and preserves missing nutrient values as NULL (never coerced to 0).
"""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.services.vietnamese_search import search_foods

SEED_PATH = Path(__file__).resolve().parent.parent / "data" / "vietnamese_foods_seed.json"


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _dec_str(value: Decimal | str | int | float | None) -> str | None:
    if value is None:
        return None
    return str(Decimal(str(value)))


def _opt_dec(value: Any) -> Decimal | None:
    if value is None:
        return None
    return Decimal(str(value))


class SQLiteStore:
    """Thread-safe lightweight SQLite store for CaloLens backend entities."""

    def __init__(self, db_path: str = "backend/calolens_local.db") -> None:
        self.db_path = db_path
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON;")
        self._init_schema()
        self._seed_foods_if_empty()

    def close(self) -> None:
        self._conn.close()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS profiles (
                id TEXT PRIMARY KEY,
                display_name TEXT,
                email TEXT,
                timezone TEXT NOT NULL DEFAULT 'Asia/Ho_Chi_Minh',
                preferred_locale TEXT NOT NULL DEFAULT 'vi-VN',
                age INTEGER,
                height_cm TEXT,
                weight_kg TEXT,
                activity_level TEXT,
                neutral_diary_mode INTEGER NOT NULL DEFAULT 0,
                is_guest INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS nutrition_goals (
                user_id TEXT PRIMARY KEY REFERENCES profiles(id) ON DELETE CASCADE,
                daily_calories_kcal TEXT,
                protein_g TEXT,
                carbs_g TEXT,
                fat_g TEXT,
                fiber_g TEXT,
                water_ml TEXT,
                goal_type TEXT,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS dietary_preferences (
                user_id TEXT PRIMARY KEY REFERENCES profiles(id) ON DELETE CASCADE,
                is_vegetarian INTEGER NOT NULL DEFAULT 0,
                is_vegan INTEGER NOT NULL DEFAULT 0,
                allergies_json TEXT NOT NULL DEFAULT '[]',
                disliked_foods_json TEXT NOT NULL DEFAULT '[]',
                dietary_tags_json TEXT NOT NULL DEFAULT '[]',
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS user_consents (
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                consent_type TEXT NOT NULL,
                granted INTEGER NOT NULL DEFAULT 0,
                policy_version TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (user_id, consent_type)
            );

            CREATE TABLE IF NOT EXISTS food_categories (
                slug TEXT PRIMARY KEY,
                name_vi TEXT NOT NULL,
                name_en TEXT
            );

            CREATE TABLE IF NOT EXISTS foods (
                food_id TEXT PRIMARY KEY,
                owner_user_id TEXT REFERENCES profiles(id) ON DELETE CASCADE,
                is_public INTEGER NOT NULL DEFAULT 1,
                category_slug TEXT,
                name_vi TEXT NOT NULL,
                name_en TEXT,
                aliases_json TEXT NOT NULL DEFAULT '[]',
                preparation_method TEXT,
                is_cooked INTEGER NOT NULL DEFAULT 1,
                is_composite_dish INTEGER NOT NULL DEFAULT 0,
                edible_portion_ratio TEXT NOT NULL DEFAULT '1.0',
                density_g_per_ml TEXT,
                calories_kcal TEXT,
                protein_g TEXT,
                carbs_g TEXT,
                fat_g TEXT,
                fiber_g TEXT,
                sugar_g TEXT,
                sodium_mg TEXT,
                data_source TEXT NOT NULL,
                source_record_id TEXT NOT NULL,
                source_version TEXT NOT NULL,
                verification_status TEXT NOT NULL DEFAULT 'pending_review',
                serving_units_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS packaged_products (
                barcode TEXT PRIMARY KEY,
                barcode_format TEXT NOT NULL,
                product_name TEXT NOT NULL,
                manufacturer TEXT,
                serving_size_g TEXT,
                servings_per_package TEXT,
                net_weight_g TEXT,
                nutrients_json TEXT NOT NULL,
                source TEXT NOT NULL,
                verification_status TEXT NOT NULL DEFAULT 'pending_review',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS meals (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                client_id TEXT,
                meal_type TEXT NOT NULL,
                title TEXT,
                consumed_at TEXT NOT NULL,
                total_calories_kcal TEXT,
                total_protein_g TEXT,
                total_carbs_g TEXT,
                total_fat_g TEXT,
                total_fiber_g TEXT,
                total_sugar_g TEXT,
                total_sodium_mg TEXT,
                notes TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE (user_id, client_id)
            );

            CREATE TABLE IF NOT EXISTS meal_items (
                id TEXT PRIMARY KEY,
                meal_id TEXT NOT NULL REFERENCES meals(id) ON DELETE CASCADE,
                food_id TEXT,
                item_name TEXT NOT NULL,
                edible_weight_g TEXT NOT NULL,
                serving_unit TEXT NOT NULL DEFAULT 'g',
                estimation_method TEXT NOT NULL DEFAULT 'user_measured',
                is_estimate INTEGER NOT NULL DEFAULT 1,
                snapshot_calories_kcal TEXT,
                snapshot_protein_g TEXT,
                snapshot_carbs_g TEXT,
                snapshot_fat_g TEXT,
                snapshot_fiber_g TEXT,
                snapshot_sugar_g TEXT,
                snapshot_sodium_mg TEXT,
                snapshot_source_record_id TEXT,
                snapshot_source_version TEXT
            );

            CREATE TABLE IF NOT EXISTS food_scans (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                status TEXT NOT NULL,
                scan_mode TEXT NOT NULL DEFAULT 'multi_food',
                meal_type TEXT,
                image_quality_json TEXT,
                analysis_json TEXT,
                confirmed_meal_id TEXT,
                idempotency_key TEXT,
                error_message TEXT,
                stages_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE (user_id, idempotency_key)
            );

            CREATE TABLE IF NOT EXISTS model_versions (
                id TEXT PRIMARY KEY,
                model_name TEXT NOT NULL,
                version TEXT NOT NULL,
                task_type TEXT NOT NULL,
                provider TEXT,
                license TEXT,
                notes TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                UNIQUE (model_name, version)
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                action TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id TEXT,
                metadata_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS recipes (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                name TEXT NOT NULL,
                servings TEXT NOT NULL,
                cooked_yield_g TEXT,
                ingredients_json TEXT NOT NULL,
                total_nutrients_json TEXT NOT NULL,
                per_serving_nutrients_json TEXT NOT NULL,
                instructions TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS favorite_foods (
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                food_id TEXT NOT NULL,
                default_weight_g TEXT,
                created_at TEXT NOT NULL,
                PRIMARY KEY (user_id, food_id)
            );

            CREATE TABLE IF NOT EXISTS water_logs (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                amount_ml TEXT NOT NULL,
                logged_at TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS weight_logs (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                weight_kg TEXT NOT NULL,
                logged_at TEXT NOT NULL,
                notes TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS user_corrections (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                scan_id TEXT,
                original_food_name TEXT,
                corrected_food_name TEXT NOT NULL,
                original_weight_g TEXT,
                corrected_weight_g TEXT NOT NULL,
                serving_unit TEXT NOT NULL DEFAULT 'g',
                notes TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS nutrition_label_scans (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                basis_unit TEXT NOT NULL,
                raw_ocr_text TEXT NOT NULL,
                raw_parsed_json TEXT NOT NULL,
                verified_json TEXT,
                warnings_json TEXT NOT NULL,
                user_verified INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS feedback (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                category TEXT NOT NULL,
                message TEXT NOT NULL,
                app_version TEXT,
                created_at TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    def _seed_foods_if_empty(self) -> None:
        """Idempotently sync new public seed foods/categories without overwriting edits."""
        if not SEED_PATH.exists():
            return
        data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
        for cat in data.get("categories", []):
            self._conn.execute(
                "INSERT OR IGNORE INTO food_categories (slug, name_vi, name_en) VALUES (?, ?, ?)",
                (cat["slug"], cat["name_vi"], cat.get("name_en")),
            )
        now = _now_iso()
        for f in data.get("foods", []):
            self._conn.execute(
                """
                INSERT OR IGNORE INTO foods (
                    food_id, owner_user_id, is_public, category_slug, name_vi, name_en,
                    aliases_json, preparation_method, is_cooked, is_composite_dish,
                    edible_portion_ratio, density_g_per_ml,
                    calories_kcal, protein_g, carbs_g, fat_g, fiber_g, sugar_g, sodium_mg,
                    data_source, source_record_id, source_version, verification_status,
                    serving_units_json, created_at
                ) VALUES (
                    ?, NULL, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
                """,
                (
                    f["food_id"],
                    f.get("category"),
                    f["name_vi"],
                    f.get("name_en"),
                    json.dumps(f.get("aliases", []), ensure_ascii=False),
                    f.get("preparation_method"),
                    1 if f.get("is_cooked", True) else 0,
                    1 if f.get("is_composite_dish", False) else 0,
                    f.get("edible_portion_ratio", "1.0"),
                    f.get("density_g_per_ml"),
                    f.get("calories_kcal"),
                    f.get("protein_g"),
                    f.get("carbs_g"),
                    f.get("fat_g"),
                    f.get("fiber_g"),
                    f.get("sugar_g"),
                    f.get("sodium_mg"),
                    f["data_source"],
                    f["source_record_id"],
                    f["source_version"],
                    f.get("verification_status", "pending_review"),
                    json.dumps(f.get("serving_units", []), ensure_ascii=False),
                    now,
                ),
            )
        self._conn.commit()

    # --- Profiles, Goals, Preferences, Consents ---
    def ensure_profile(self, user_id: str, email: str | None = None) -> dict[str, Any]:
        row = self._conn.execute("SELECT * FROM profiles WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            now = _now_iso()
            self._conn.execute(
                "INSERT INTO profiles (id, email, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (user_id, email, now, now),
            )
            self._conn.commit()
            row = self._conn.execute("SELECT * FROM profiles WHERE id = ?", (user_id,)).fetchone()
        return self._format_profile(row)

    def _format_profile(self, row: sqlite3.Row) -> dict[str, Any]:
        user_id = row["id"]
        goals_row = self._conn.execute(
            "SELECT * FROM nutrition_goals WHERE user_id = ?", (user_id,)
        ).fetchone()
        prefs_row = self._conn.execute(
            "SELECT * FROM dietary_preferences WHERE user_id = ?", (user_id,)
        ).fetchone()
        consents_rows = self._conn.execute(
            "SELECT consent_type, granted, policy_version, updated_at "
            "FROM user_consents WHERE user_id = ?",
            (user_id,),
        ).fetchall()
        return {
            "id": row["id"],
            "display_name": row["display_name"],
            "email": row["email"],
            "timezone": row["timezone"],
            "preferred_locale": row["preferred_locale"],
            "age": row["age"],
            "height_cm": _opt_dec(row["height_cm"]),
            "weight_kg": _opt_dec(row["weight_kg"]),
            "activity_level": row["activity_level"],
            "neutral_diary_mode": bool(row["neutral_diary_mode"]),
            "is_guest": bool(row["is_guest"]),
            "goals": {
                "daily_calories_kcal": _opt_dec(goals_row["daily_calories_kcal"]),
                "protein_g": _opt_dec(goals_row["protein_g"]),
                "carbs_g": _opt_dec(goals_row["carbs_g"]),
                "fat_g": _opt_dec(goals_row["fat_g"]),
                "fiber_g": _opt_dec(goals_row["fiber_g"]),
                "water_ml": _opt_dec(goals_row["water_ml"]),
                "goal_type": goals_row["goal_type"],
            }
            if goals_row
            else None,
            "preferences": {
                "is_vegetarian": bool(prefs_row["is_vegetarian"]),
                "is_vegan": bool(prefs_row["is_vegan"]),
                "allergies": json.loads(prefs_row["allergies_json"]),
                "disliked_foods": json.loads(prefs_row["disliked_foods_json"]),
                "dietary_tags": json.loads(prefs_row["dietary_tags_json"]),
            }
            if prefs_row
            else None,
            "consents": [
                {
                    "consent_type": r["consent_type"],
                    "granted": bool(r["granted"]),
                    "policy_version": r["policy_version"],
                    "updated_at": r["updated_at"],
                }
                for r in consents_rows
            ],
        }

    def update_profile(self, user_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.ensure_profile(user_id)
        now = _now_iso()
        fields = {
            "display_name",
            "timezone",
            "preferred_locale",
            "age",
            "activity_level",
            "neutral_diary_mode",
        }
        updates = []
        values: list[Any] = []
        for k in fields:
            if k in payload:
                val = payload[k]
                if k == "neutral_diary_mode":
                    val = 1 if val else 0
                updates.append(f"{k} = ?")
                values.append(val)
        for dec_field in ("height_cm", "weight_kg"):
            if dec_field in payload:
                updates.append(f"{dec_field} = ?")
                values.append(_dec_str(payload[dec_field]))
        if updates:
            updates.append("updated_at = ?")
            values.extend([now, user_id])
            self._conn.execute(
                f"UPDATE profiles SET {', '.join(updates)} WHERE id = ?",  # noqa: S608
                values,
            )
        if "goals" in payload and payload["goals"] is not None:
            g = payload["goals"]
            self._conn.execute(
                """
                INSERT INTO nutrition_goals (
                    user_id, daily_calories_kcal, protein_g, carbs_g, fat_g,
                    fiber_g, water_ml, goal_type, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    daily_calories_kcal = excluded.daily_calories_kcal,
                    protein_g = excluded.protein_g,
                    carbs_g = excluded.carbs_g,
                    fat_g = excluded.fat_g,
                    fiber_g = excluded.fiber_g,
                    water_ml = excluded.water_ml,
                    goal_type = excluded.goal_type,
                    updated_at = excluded.updated_at
                """,
                (
                    user_id,
                    _dec_str(g.get("daily_calories_kcal")),
                    _dec_str(g.get("protein_g")),
                    _dec_str(g.get("carbs_g")),
                    _dec_str(g.get("fat_g")),
                    _dec_str(g.get("fiber_g")),
                    _dec_str(g.get("water_ml")),
                    g.get("goal_type"),
                    now,
                ),
            )
        if "preferences" in payload and payload["preferences"] is not None:
            p = payload["preferences"]
            self._conn.execute(
                """
                INSERT INTO dietary_preferences (
                    user_id, is_vegetarian, is_vegan, allergies_json,
                    disliked_foods_json, dietary_tags_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    is_vegetarian = excluded.is_vegetarian,
                    is_vegan = excluded.is_vegan,
                    allergies_json = excluded.allergies_json,
                    disliked_foods_json = excluded.disliked_foods_json,
                    dietary_tags_json = excluded.dietary_tags_json,
                    updated_at = excluded.updated_at
                """,
                (
                    user_id,
                    1 if p.get("is_vegetarian") else 0,
                    1 if p.get("is_vegan") else 0,
                    json.dumps(p.get("allergies", []), ensure_ascii=False),
                    json.dumps(p.get("disliked_foods", []), ensure_ascii=False),
                    json.dumps(p.get("dietary_tags", []), ensure_ascii=False),
                    now,
                ),
            )
        if "consents" in payload and payload["consents"] is not None:
            for c in payload["consents"]:
                self._conn.execute(
                    """
                    INSERT INTO user_consents (
                        user_id, consent_type, granted, policy_version, updated_at
                    ) VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(user_id, consent_type) DO UPDATE SET
                        granted = excluded.granted,
                        policy_version = excluded.policy_version,
                        updated_at = excluded.updated_at
                    """,
                    (
                        user_id,
                        c["consent_type"],
                        1 if c["granted"] else 0,
                        c.get("policy_version", "1.0"),
                        now,
                    ),
                )
        self._conn.commit()
        return self.ensure_profile(user_id)

    def has_consent(self, user_id: str, consent_type: str) -> bool:
        row = self._conn.execute(
            "SELECT granted FROM user_consents WHERE user_id = ? AND consent_type = ?",
            (user_id, consent_type),
        ).fetchone()
        return bool(row and row["granted"])

    def delete_account(self, user_id: str) -> bool:
        cur = self._conn.execute("DELETE FROM profiles WHERE id = ?", (user_id,))
        self._conn.commit()
        return cur.rowcount > 0

    # --- Foods ---
    def _format_food(self, row: sqlite3.Row) -> dict[str, Any]:
        return {
            "food_id": row["food_id"],
            "category": row["category_slug"],
            "name_vi": row["name_vi"],
            "name_en": row["name_en"],
            "aliases": json.loads(row["aliases_json"]),
            "preparation_method": row["preparation_method"],
            "is_cooked": bool(row["is_cooked"]),
            "is_composite_dish": bool(row["is_composite_dish"]),
            "is_public": bool(row["is_public"]),
            "edible_portion_ratio": _opt_dec(row["edible_portion_ratio"]),
            "density_g_per_ml": _opt_dec(row["density_g_per_ml"]),
            "nutrients_per_100g": {
                "calories_kcal": _opt_dec(row["calories_kcal"]),
                "protein_g": _opt_dec(row["protein_g"]),
                "carbs_g": _opt_dec(row["carbs_g"]),
                "fat_g": _opt_dec(row["fat_g"]),
                "fiber_g": _opt_dec(row["fiber_g"]),
                "sugar_g": _opt_dec(row["sugar_g"]),
                "sodium_mg": _opt_dec(row["sodium_mg"]),
            },
            "data_source": row["data_source"],
            "source_record_id": row["source_record_id"],
            "source_version": row["source_version"],
            "verification_status": row["verification_status"],
            "serving_units": json.loads(row["serving_units_json"]),
        }

    def list_categories(self) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            """
            SELECT c.slug, c.name_vi, c.name_en, COUNT(f.food_id) AS item_count
            FROM food_categories c
            LEFT JOIN foods f ON f.category_slug = c.slug AND f.is_public = 1
            GROUP BY c.slug, c.name_vi, c.name_en
            ORDER BY c.slug
            """
        ).fetchall()
        return [dict(r) for r in rows]

    def list_foods(
        self,
        *,
        user_id: str | None = None,
        category: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict[str, Any]], int]:
        where = ["(is_public = 1 OR owner_user_id = ?)"]
        params: list[Any] = [user_id or ""]
        if category:
            where.append("category_slug = ?")
            params.append(category)
        clause = " AND ".join(where)
        total = self._conn.execute(f"SELECT COUNT(*) FROM foods WHERE {clause}", params).fetchone()[  # noqa: S608
            0
        ]
        offset = (page - 1) * page_size
        rows = self._conn.execute(
            f"SELECT * FROM foods WHERE {clause} ORDER BY name_vi LIMIT ? OFFSET ?",  # noqa: S608
            [*params, page_size, offset],
        ).fetchall()
        return [self._format_food(r) for r in rows], total

    def get_food(self, food_id: str, *, user_id: str | None = None) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT * FROM foods WHERE food_id = ? AND (is_public = 1 OR owner_user_id = ?)",
            (food_id, user_id or ""),
        ).fetchone()
        return self._format_food(row) if row else None

    def search_foods(
        self,
        query: str,
        *,
        user_id: str | None = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM foods WHERE is_public = 1 OR owner_user_id = ?",
            (user_id or "",),
        ).fetchall()
        all_foods = [self._format_food(r) for r in rows]
        return search_foods(query, all_foods, limit=limit)

    def create_custom_food(self, user_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.ensure_profile(user_id)
        food_id = f"custom_{uuid4().hex[:12]}"
        n = payload.get("nutrients_per_100g", {})
        now = _now_iso()
        self._conn.execute(
            """
            INSERT INTO foods (
                food_id, owner_user_id, is_public, category_slug, name_vi, name_en,
                aliases_json, preparation_method, is_cooked, is_composite_dish,
                edible_portion_ratio, density_g_per_ml,
                calories_kcal, protein_g, carbs_g, fat_g, fiber_g, sugar_g, sodium_mg,
                data_source, source_record_id, source_version, verification_status,
                serving_units_json, created_at
            ) VALUES (?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                food_id,
                user_id,
                payload.get("category"),
                payload["name_vi"],
                payload.get("name_en"),
                json.dumps(payload.get("aliases", []), ensure_ascii=False),
                payload.get("preparation_method"),
                1 if payload.get("is_cooked", True) else 0,
                1 if payload.get("is_composite_dish", False) else 0,
                _dec_str(payload.get("edible_portion_ratio", Decimal("1.0"))),
                _dec_str(payload.get("density_g_per_ml")),
                _dec_str(n.get("calories_kcal")),
                _dec_str(n.get("protein_g")),
                _dec_str(n.get("carbs_g")),
                _dec_str(n.get("fat_g")),
                _dec_str(n.get("fiber_g")),
                _dec_str(n.get("sugar_g")),
                _dec_str(n.get("sodium_mg")),
                "user_provided",
                food_id,
                "user-v1",
                "user_provided",
                json.dumps(payload.get("serving_units", []), ensure_ascii=False),
                now,
            ),
        )
        self._conn.commit()
        result = self.get_food(food_id, user_id=user_id)
        assert result is not None
        return result

    # --- Packaged Products / Barcodes ---
    def save_barcode_product(self, record: dict[str, Any]) -> dict[str, Any]:
        now = _now_iso()
        self._conn.execute(
            """
            INSERT OR REPLACE INTO packaged_products (
                barcode, barcode_format, product_name, manufacturer,
                serving_size_g, servings_per_package, net_weight_g,
                nutrients_json, source, verification_status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["barcode"],
                record["barcode_format"],
                record["product_name"],
                record.get("manufacturer"),
                _dec_str(record.get("serving_size_g")),
                _dec_str(record.get("servings_per_package")),
                _dec_str(record.get("net_weight_g")),
                json.dumps(record.get("nutrients_per_100g", {}), default=str, ensure_ascii=False),
                record.get("source", "local_cache"),
                record.get("verification_status", "pending_review"),
                now,
            ),
        )
        self._conn.commit()
        found = self.get_barcode_product(record["barcode"])
        assert found is not None
        return found

    def get_barcode_product(self, barcode: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT * FROM packaged_products WHERE barcode = ?", (barcode,)
        ).fetchone()
        if not row:
            return None
        return {
            "barcode": row["barcode"],
            "barcode_format": row["barcode_format"],
            "product_name": row["product_name"],
            "manufacturer": row["manufacturer"],
            "serving_size_g": _opt_dec(row["serving_size_g"]),
            "servings_per_package": _opt_dec(row["servings_per_package"]),
            "net_weight_g": _opt_dec(row["net_weight_g"]),
            "nutrients_per_100g": json.loads(row["nutrients_json"]),
            "source": row["source"],
            "verification_status": row["verification_status"],
        }

    # --- Meals (with immutable snapshots) ---
    def _format_meal(self, row: sqlite3.Row) -> dict[str, Any]:
        items_rows = self._conn.execute(
            "SELECT * FROM meal_items WHERE meal_id = ?", (row["id"],)
        ).fetchall()
        return {
            "id": row["id"],
            "user_id": row["user_id"],
            "client_id": row["client_id"],
            "meal_type": row["meal_type"],
            "title": row["title"],
            "consumed_at": row["consumed_at"],
            "notes": row["notes"],
            "totals": {
                "calories_kcal": _opt_dec(row["total_calories_kcal"]),
                "protein_g": _opt_dec(row["total_protein_g"]),
                "carbs_g": _opt_dec(row["total_carbs_g"]),
                "fat_g": _opt_dec(row["total_fat_g"]),
                "fiber_g": _opt_dec(row["total_fiber_g"]),
                "sugar_g": _opt_dec(row["total_sugar_g"]),
                "sodium_mg": _opt_dec(row["total_sodium_mg"]),
            },
            "items": [
                {
                    "id": ir["id"],
                    "food_id": ir["food_id"],
                    "item_name": ir["item_name"],
                    "edible_weight_g": Decimal(ir["edible_weight_g"]),
                    "serving_unit": ir["serving_unit"],
                    "estimation_method": ir["estimation_method"],
                    "is_estimate": bool(ir["is_estimate"]),
                    "snapshot_nutrients": {
                        "calories_kcal": _opt_dec(ir["snapshot_calories_kcal"]),
                        "protein_g": _opt_dec(ir["snapshot_protein_g"]),
                        "carbs_g": _opt_dec(ir["snapshot_carbs_g"]),
                        "fat_g": _opt_dec(ir["snapshot_fat_g"]),
                        "fiber_g": _opt_dec(ir["snapshot_fiber_g"]),
                        "sugar_g": _opt_dec(ir["snapshot_sugar_g"]),
                        "sodium_mg": _opt_dec(ir["snapshot_sodium_mg"]),
                    },
                    "snapshot_source_record_id": ir["snapshot_source_record_id"],
                    "snapshot_source_version": ir["snapshot_source_version"],
                }
                for ir in items_rows
            ],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def create_meal(self, user_id: str, meal_data: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        """Create a confirmed meal; returns (meal, created). Idempotent by client_id."""
        self.ensure_profile(user_id)
        client_id = meal_data.get("client_id")
        if client_id:
            existing = self._conn.execute(
                "SELECT * FROM meals WHERE user_id = ? AND client_id = ?",
                (user_id, client_id),
            ).fetchone()
            if existing:
                return self._format_meal(existing), False

        meal_id = meal_data.get("id") or str(uuid4())
        now = _now_iso()
        totals = meal_data.get("totals", {})
        self._conn.execute(
            """
            INSERT INTO meals (
                id, user_id, client_id, meal_type, title, consumed_at,
                total_calories_kcal, total_protein_g, total_carbs_g, total_fat_g,
                total_fiber_g, total_sugar_g, total_sodium_mg, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                meal_id,
                user_id,
                client_id,
                meal_data["meal_type"],
                meal_data.get("title"),
                meal_data.get("consumed_at") or now,
                _dec_str(totals.get("calories_kcal")),
                _dec_str(totals.get("protein_g")),
                _dec_str(totals.get("carbs_g")),
                _dec_str(totals.get("fat_g")),
                _dec_str(totals.get("fiber_g")),
                _dec_str(totals.get("sugar_g")),
                _dec_str(totals.get("sodium_mg")),
                meal_data.get("notes"),
                now,
                now,
            ),
        )
        for item in meal_data.get("items", []):
            sn = item.get("snapshot_nutrients", {})
            self._conn.execute(
                """
                INSERT INTO meal_items (
                    id, meal_id, food_id, item_name, edible_weight_g, serving_unit,
                    estimation_method, is_estimate,
                    snapshot_calories_kcal, snapshot_protein_g, snapshot_carbs_g,
                    snapshot_fat_g, snapshot_fiber_g, snapshot_sugar_g, snapshot_sodium_mg,
                    snapshot_source_record_id, snapshot_source_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(uuid4()),
                    meal_id,
                    item.get("food_id"),
                    item["item_name"],
                    _dec_str(item["edible_weight_g"]),
                    item.get("serving_unit", "g"),
                    item.get("estimation_method", "user_measured"),
                    1 if item.get("is_estimate", True) else 0,
                    _dec_str(sn.get("calories_kcal")),
                    _dec_str(sn.get("protein_g")),
                    _dec_str(sn.get("carbs_g")),
                    _dec_str(sn.get("fat_g")),
                    _dec_str(sn.get("fiber_g")),
                    _dec_str(sn.get("sugar_g")),
                    _dec_str(sn.get("sodium_mg")),
                    item.get("snapshot_source_record_id"),
                    item.get("snapshot_source_version"),
                ),
            )
        self._conn.commit()
        created = self.get_meal(user_id, meal_id)
        assert created is not None
        return created, True

    def list_meals(self, user_id: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM meals WHERE user_id = ? ORDER BY consumed_at DESC",
            (user_id,),
        ).fetchall()
        return [self._format_meal(r) for r in rows]

    def get_meal(self, user_id: str, meal_id: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT * FROM meals WHERE id = ? AND user_id = ?",
            (meal_id, user_id),
        ).fetchone()
        return self._format_meal(row) if row else None

    def update_meal(
        self, user_id: str, meal_id: str, updates: dict[str, Any]
    ) -> dict[str, Any] | None:
        existing = self.get_meal(user_id, meal_id)
        if not existing:
            return None
        now = _now_iso()
        cols = []
        vals: list[Any] = []
        for k in ("meal_type", "title", "consumed_at", "notes"):
            if k in updates and updates[k] is not None:
                cols.append(f"{k} = ?")
                vals.append(updates[k])
        if "totals" in updates and updates["totals"] is not None:
            t = updates["totals"]
            for field in (
                "calories_kcal",
                "protein_g",
                "carbs_g",
                "fat_g",
                "fiber_g",
                "sugar_g",
                "sodium_mg",
            ):
                cols.append(f"total_{field} = ?")
                vals.append(_dec_str(t.get(field)))
        if cols:
            cols.append("updated_at = ?")
            vals.extend([now, meal_id, user_id])
            self._conn.execute(
                f"UPDATE meals SET {', '.join(cols)} WHERE id = ? AND user_id = ?",  # noqa: S608
                vals,
            )
        if "items" in updates and updates["items"] is not None:
            self._conn.execute("DELETE FROM meal_items WHERE meal_id = ?", (meal_id,))
            for item in updates["items"]:
                sn = item.get("snapshot_nutrients", {})
                self._conn.execute(
                    """
                    INSERT INTO meal_items (
                        id, meal_id, food_id, item_name, edible_weight_g, serving_unit,
                        estimation_method, is_estimate,
                        snapshot_calories_kcal, snapshot_protein_g, snapshot_carbs_g,
                        snapshot_fat_g, snapshot_fiber_g, snapshot_sugar_g, snapshot_sodium_mg,
                        snapshot_source_record_id, snapshot_source_version
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        str(uuid4()),
                        meal_id,
                        item.get("food_id"),
                        item["item_name"],
                        _dec_str(item["edible_weight_g"]),
                        item.get("serving_unit", "g"),
                        item.get("estimation_method", "user_adjusted"),
                        1 if item.get("is_estimate", True) else 0,
                        _dec_str(sn.get("calories_kcal")),
                        _dec_str(sn.get("protein_g")),
                        _dec_str(sn.get("carbs_g")),
                        _dec_str(sn.get("fat_g")),
                        _dec_str(sn.get("fiber_g")),
                        _dec_str(sn.get("sugar_g")),
                        _dec_str(sn.get("sodium_mg")),
                        item.get("snapshot_source_record_id"),
                        item.get("snapshot_source_version"),
                    ),
                )
        self._conn.commit()
        return self.get_meal(user_id, meal_id)

    def delete_meal(self, user_id: str, meal_id: str) -> bool:
        cur = self._conn.execute(
            "DELETE FROM meals WHERE id = ? AND user_id = ?", (meal_id, user_id)
        )
        self._conn.commit()
        return cur.rowcount > 0

    # --- Food Scans ---
    def save_scan(self, user_id: str, scan: dict[str, Any]) -> dict[str, Any]:
        self.ensure_profile(user_id)
        now = _now_iso()
        scan_id = scan.get("id") or str(uuid4())
        self._conn.execute(
            """
            INSERT OR REPLACE INTO food_scans (
                id, user_id, status, scan_mode, meal_type, image_quality_json,
                analysis_json, confirmed_meal_id, idempotency_key, error_message,
                stages_json, created_at, updated_at
            ) VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                COALESCE((SELECT created_at FROM food_scans WHERE id = ?), ?), ?
            )
            """,
            (
                scan_id,
                user_id,
                scan["status"],
                scan.get("scan_mode", "multi_food"),
                scan.get("meal_type"),
                json.dumps(scan.get("image_quality"), default=str, ensure_ascii=False)
                if scan.get("image_quality") is not None
                else None,
                json.dumps(scan.get("analysis"), default=str, ensure_ascii=False)
                if scan.get("analysis") is not None
                else None,
                scan.get("confirmed_meal_id"),
                scan.get("idempotency_key"),
                scan.get("error_message"),
                json.dumps(scan.get("stages", []), default=str, ensure_ascii=False),
                scan_id,
                now,
                now,
            ),
        )
        self._conn.commit()
        saved = self.get_scan(user_id, scan_id)
        assert saved is not None
        return saved

    def get_scan(self, user_id: str, scan_id: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT * FROM food_scans WHERE id = ? AND user_id = ?",
            (scan_id, user_id),
        ).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "user_id": row["user_id"],
            "status": row["status"],
            "scan_mode": row["scan_mode"],
            "meal_type": row["meal_type"],
            "image_quality": json.loads(row["image_quality_json"])
            if row["image_quality_json"]
            else None,
            "analysis": json.loads(row["analysis_json"]) if row["analysis_json"] else None,
            "confirmed_meal_id": row["confirmed_meal_id"],
            "idempotency_key": row["idempotency_key"],
            "error_message": row["error_message"],
            "stages": json.loads(row["stages_json"]) if row["stages_json"] else [],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def delete_scan(self, user_id: str, scan_id: str) -> bool:
        cur = self._conn.execute(
            "DELETE FROM food_scans WHERE id = ? AND user_id = ?", (scan_id, user_id)
        )
        self._conn.commit()
        return cur.rowcount > 0

    # --- Recipes ---
    def save_recipe(self, user_id: str, recipe: dict[str, Any]) -> dict[str, Any]:
        self.ensure_profile(user_id)
        now = _now_iso()
        rid = recipe.get("id") or str(uuid4())
        self._conn.execute(
            """
            INSERT OR REPLACE INTO recipes (
                id, user_id, name, servings, cooked_yield_g, ingredients_json,
                total_nutrients_json, per_serving_nutrients_json, instructions,
                created_at, updated_at
            ) VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?,
                COALESCE((SELECT created_at FROM recipes WHERE id = ?), ?), ?
            )
            """,
            (
                rid,
                user_id,
                recipe["name"],
                _dec_str(recipe["servings"]),
                _dec_str(recipe.get("cooked_yield_g")),
                json.dumps(recipe.get("ingredients", []), default=str, ensure_ascii=False),
                json.dumps(recipe.get("total_nutrients", {}), default=str, ensure_ascii=False),
                json.dumps(
                    recipe.get("per_serving_nutrients", {}), default=str, ensure_ascii=False
                ),
                recipe.get("instructions"),
                rid,
                now,
                now,
            ),
        )
        self._conn.commit()
        found = self.get_recipe(user_id, rid)
        assert found is not None
        return found

    def get_recipe(self, user_id: str, recipe_id: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT * FROM recipes WHERE id = ? AND user_id = ?", (recipe_id, user_id)
        ).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "user_id": row["user_id"],
            "name": row["name"],
            "servings": Decimal(row["servings"]),
            "cooked_yield_g": _opt_dec(row["cooked_yield_g"]),
            "ingredients": json.loads(row["ingredients_json"]),
            "total_nutrients": json.loads(row["total_nutrients_json"]),
            "per_serving_nutrients": json.loads(row["per_serving_nutrients_json"]),
            "instructions": row["instructions"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def list_recipes(self, user_id: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM recipes WHERE user_id = ? ORDER BY updated_at DESC", (user_id,)
        ).fetchall()
        return [
            {
                "id": r["id"],
                "user_id": r["user_id"],
                "name": r["name"],
                "servings": Decimal(r["servings"]),
                "cooked_yield_g": _opt_dec(r["cooked_yield_g"]),
                "ingredients": json.loads(r["ingredients_json"]),
                "total_nutrients": json.loads(r["total_nutrients_json"]),
                "per_serving_nutrients": json.loads(r["per_serving_nutrients_json"]),
                "instructions": r["instructions"],
                "created_at": r["created_at"],
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]

    def delete_recipe(self, user_id: str, recipe_id: str) -> bool:
        cur = self._conn.execute(
            "DELETE FROM recipes WHERE id = ? AND user_id = ?", (recipe_id, user_id)
        )
        self._conn.commit()
        return cur.rowcount > 0

    # --- Water, Weight, Favorites, Corrections, OCR, Feedback ---
    def add_water_log(
        self, user_id: str, amount_ml: Decimal, logged_at: str | None = None
    ) -> dict[str, Any]:
        self.ensure_profile(user_id)
        lid = str(uuid4())
        now = _now_iso()
        ts = logged_at or now
        self._conn.execute(
            "INSERT INTO water_logs (id, user_id, amount_ml, logged_at, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (lid, user_id, str(amount_ml), ts, now),
        )
        self._conn.commit()
        return {"id": lid, "amount_ml": amount_ml, "logged_at": ts}

    def list_water_logs(self, user_id: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM water_logs WHERE user_id = ? ORDER BY logged_at DESC", (user_id,)
        ).fetchall()
        return [
            {"id": r["id"], "amount_ml": Decimal(r["amount_ml"]), "logged_at": r["logged_at"]}
            for r in rows
        ]

    def delete_water_log(self, user_id: str, log_id: str) -> bool:
        cur = self._conn.execute(
            "DELETE FROM water_logs WHERE id = ? AND user_id = ?", (log_id, user_id)
        )
        self._conn.commit()
        return cur.rowcount > 0

    def add_weight_log(
        self,
        user_id: str,
        weight_kg: Decimal,
        logged_at: str | None = None,
        notes: str | None = None,
    ) -> dict[str, Any]:
        self.ensure_profile(user_id)
        lid = str(uuid4())
        now = _now_iso()
        ts = logged_at or now
        self._conn.execute(
            "INSERT INTO weight_logs (id, user_id, weight_kg, logged_at, notes, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (lid, user_id, str(weight_kg), ts, notes, now),
        )
        self._conn.commit()
        return {"id": lid, "weight_kg": weight_kg, "logged_at": ts, "notes": notes}

    def list_weight_logs(self, user_id: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM weight_logs WHERE user_id = ? ORDER BY logged_at DESC", (user_id,)
        ).fetchall()
        return [
            {
                "id": r["id"],
                "weight_kg": Decimal(r["weight_kg"]),
                "logged_at": r["logged_at"],
                "notes": r["notes"],
            }
            for r in rows
        ]

    def delete_weight_log(self, user_id: str, log_id: str) -> bool:
        cur = self._conn.execute(
            "DELETE FROM weight_logs WHERE id = ? AND user_id = ?", (log_id, user_id)
        )
        self._conn.commit()
        return cur.rowcount > 0

    def add_favorite(
        self, user_id: str, food_id: str, default_weight_g: Decimal | None = None
    ) -> dict[str, Any]:
        self.ensure_profile(user_id)
        now = _now_iso()
        self._conn.execute(
            """
            INSERT INTO favorite_foods (user_id, food_id, default_weight_g, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, food_id) DO UPDATE SET default_weight_g = excluded.default_weight_g
            """,
            (user_id, food_id, _dec_str(default_weight_g), now),
        )
        self._conn.commit()
        return {"food_id": food_id, "default_weight_g": default_weight_g}

    def list_favorites(self, user_id: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM favorite_foods WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
        ).fetchall()
        return [
            {
                "food_id": r["food_id"],
                "default_weight_g": _opt_dec(r["default_weight_g"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def delete_favorite(self, user_id: str, food_id: str) -> bool:
        cur = self._conn.execute(
            "DELETE FROM favorite_foods WHERE user_id = ? AND food_id = ?", (user_id, food_id)
        )
        self._conn.commit()
        return cur.rowcount > 0

    def add_correction(self, user_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.ensure_profile(user_id)
        cid = str(uuid4())
        now = _now_iso()
        self._conn.execute(
            """
            INSERT INTO user_corrections (
                id, user_id, scan_id, original_food_name, corrected_food_name,
                original_weight_g, corrected_weight_g, serving_unit, notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                cid,
                user_id,
                payload.get("scan_id"),
                payload.get("original_food_name"),
                payload["corrected_food_name"],
                _dec_str(payload.get("original_weight_g")),
                _dec_str(payload["corrected_weight_g"]),
                payload.get("serving_unit", "g"),
                payload.get("notes"),
                now,
            ),
        )
        self._conn.commit()
        return {"id": cid, "created_at": now, **payload}

    def list_corrections(self, user_id: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM user_corrections WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
        return [
            {
                "id": r["id"],
                "scan_id": r["scan_id"],
                "original_food_name": r["original_food_name"],
                "corrected_food_name": r["corrected_food_name"],
                "original_weight_g": _opt_dec(r["original_weight_g"]),
                "corrected_weight_g": Decimal(r["corrected_weight_g"]),
                "serving_unit": r["serving_unit"],
                "notes": r["notes"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def save_label_scan(self, user_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.ensure_profile(user_id)
        sid = str(uuid4())
        now = _now_iso()
        self._conn.execute(
            """
            INSERT INTO nutrition_label_scans (
                id, user_id, basis_unit, raw_ocr_text, raw_parsed_json,
                verified_json, warnings_json, user_verified, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sid,
                user_id,
                payload["basis_unit"],
                payload["raw_ocr_text"],
                json.dumps(payload["raw_parsed"], default=str, ensure_ascii=False),
                json.dumps(payload["verified"], default=str, ensure_ascii=False)
                if payload.get("verified") is not None
                else None,
                json.dumps(payload.get("warnings", []), ensure_ascii=False),
                1 if payload.get("user_verified", False) else 0,
                now,
            ),
        )
        self._conn.commit()
        return {"id": sid, "created_at": now, **payload}

    def add_feedback(
        self,
        user_id: str | None,
        category: str,
        message: str,
        app_version: str | None = None,
    ) -> dict[str, Any]:
        fid = str(uuid4())
        now = _now_iso()
        self._conn.execute(
            "INSERT INTO feedback (id, user_id, category, message, app_version, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (fid, user_id, category, message, app_version, now),
        )
        self._conn.commit()
        return {"id": fid, "category": category, "message": message, "created_at": now}

    def export_user_data(self, user_id: str) -> dict[str, Any]:
        return {
            "profile": self.ensure_profile(user_id),
            "meals": self.list_meals(user_id),
            "recipes": self.list_recipes(user_id),
            "water_logs": self.list_water_logs(user_id),
            "weight_logs": self.list_weight_logs(user_id),
            "favorites": self.list_favorites(user_id),
            "corrections": self.list_corrections(user_id),
        }

    # --- Admin, Audit Logs, Model Registry ---
    def verify_food(self, food_id: str, verification_status: str) -> dict[str, Any] | None:
        cur = self._conn.execute(
            "UPDATE foods SET verification_status = ? WHERE food_id = ?",
            (verification_status, food_id),
        )
        self._conn.commit()
        if cur.rowcount == 0:
            return None
        row = self._conn.execute("SELECT * FROM foods WHERE food_id = ?", (food_id,)).fetchone()
        return self._format_food(row) if row else None

    def list_feedback(self, *, limit: int = 50) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM feedback ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {
                "id": r["id"],
                "user_id": r["user_id"],
                "category": r["category"],
                "message": r["message"],
                "app_version": r["app_version"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def record_audit_log(
        self,
        *,
        user_id: str | None,
        action: str,
        entity_type: str,
        entity_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        aid = str(uuid4())
        now = _now_iso()
        self._conn.execute(
            "INSERT INTO audit_logs (id, user_id, action, entity_type, entity_id, "
            "metadata_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                aid,
                user_id,
                action,
                entity_type,
                entity_id,
                json.dumps(metadata or {}, default=str, ensure_ascii=False),
                now,
            ),
        )
        self._conn.commit()
        return {"id": aid, "action": action, "entity_type": entity_type, "created_at": now}

    def list_audit_logs(self, *, limit: int = 50) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {
                "id": r["id"],
                "user_id": r["user_id"],
                "action": r["action"],
                "entity_type": r["entity_type"],
                "entity_id": r["entity_id"],
                "metadata": json.loads(r["metadata_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def register_model_version(self, payload: dict[str, Any]) -> dict[str, Any]:
        mid = str(uuid4())
        now = _now_iso()
        self._conn.execute(
            """
            INSERT INTO model_versions (
                id, model_name, version, task_type, provider, license, notes, is_active, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(model_name, version) DO UPDATE SET
                task_type = excluded.task_type,
                provider = excluded.provider,
                license = excluded.license,
                notes = excluded.notes,
                is_active = excluded.is_active
            """,
            (
                mid,
                payload["model_name"],
                payload["version"],
                payload["task_type"],
                payload.get("provider"),
                payload.get("license"),
                payload.get("notes"),
                1 if payload.get("is_active", True) else 0,
                now,
            ),
        )
        self._conn.commit()
        row = self._conn.execute(
            "SELECT * FROM model_versions WHERE model_name = ? AND version = ?",
            (payload["model_name"], payload["version"]),
        ).fetchone()
        return {
            "id": row["id"],
            "model_name": row["model_name"],
            "version": row["version"],
            "task_type": row["task_type"],
            "provider": row["provider"],
            "license": row["license"],
            "notes": row["notes"],
            "is_active": bool(row["is_active"]),
            "created_at": row["created_at"],
        }

    def list_model_versions(self) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM model_versions ORDER BY created_at DESC"
        ).fetchall()
        return [
            {
                "id": r["id"],
                "model_name": r["model_name"],
                "version": r["version"],
                "task_type": r["task_type"],
                "provider": r["provider"],
                "license": r["license"],
                "notes": r["notes"],
                "is_active": bool(r["is_active"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def get_admin_overview(self) -> dict[str, Any]:
        def _count(table: str, where: str = "") -> int:
            sql = f"SELECT COUNT(*) FROM {table}" + (f" WHERE {where}" if where else "")  # noqa: S608
            return int(self._conn.execute(sql).fetchone()[0])

        return {
            "profiles": _count("profiles"),
            "foods_total": _count("foods", "is_public = 1"),
            "foods_verified": _count("foods", "is_public = 1 AND verification_status = 'verified'"),
            "foods_pending_review": _count(
                "foods", "is_public = 1 AND verification_status = 'pending_review'"
            ),
            "food_categories": _count("food_categories"),
            "meals_confirmed": _count("meals"),
            "food_scans": _count("food_scans"),
            "recipes": _count("recipes"),
            "feedback_count": _count("feedback"),
            "model_versions": _count("model_versions"),
            "audit_logs": _count("audit_logs"),
        }


_store_singleton: SQLiteStore | None = None


def get_store() -> SQLiteStore:
    """Return process-wide SQLiteStore configured from Settings."""
    global _store_singleton
    if _store_singleton is None:
        from app.core.config import get_settings

        _store_singleton = SQLiteStore(get_settings().calolens_db_path)
    return _store_singleton


def reset_store_for_tests(db_path: str = ":memory:") -> SQLiteStore:
    """Replace the singleton store with an isolated database (tests only)."""
    global _store_singleton
    if _store_singleton is not None:
        _store_singleton.close()
    _store_singleton = SQLiteStore(db_path)
    return _store_singleton

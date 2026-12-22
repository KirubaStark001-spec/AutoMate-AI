import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from database.db import get_connection


def recommend_products(category, brand, model, top_n=5):
    try:
        # Fetch live products from SQLite
        connection = get_connection()

        try:
            rows = connection.execute("""
                SELECT
                    id AS part_id,
                    part_name,
                    category,
                    brand,
                    compatible_model,
                    price,
                    stock
                FROM parts
                WHERE stock > 0
            """).fetchall()
        finally:
            connection.close()

        if not rows:
            return []

        columns = [
            "part_id",
            "part_name",
            "category",
            "brand",
            "compatible_model",
            "price",
            "stock"
        ]

        df = pd.DataFrame(rows, columns=columns)

        # Clean text fields
        text_columns = [
            "part_name", "category", "brand", "compatible_model"
        ]

        for column in text_columns:
            df[column] = (
                df[column].fillna("").astype(str).str.strip()
            )

        # TF-IDF product features
        df["features"] = (
            df["part_name"] + " " +
            df["category"] + " " +
            df["brand"] + " " +
            df["compatible_model"]
        )

        vectorizer = TfidfVectorizer()
        product_vectors = vectorizer.fit_transform(df["features"])

        user_input = f"{category} {brand} {model}"
        user_vector = vectorizer.transform([user_input])

        text_similarity = cosine_similarity(
            user_vector, product_vectors
        ).flatten()

        # Matching factors
        brand_match = (
            df["brand"].str.casefold() == brand.strip().casefold()
        ).astype(float)

        model_match = (
            df["compatible_model"].str.casefold() == model.strip().casefold()
        ).astype(float)

        category_match = (
            df["category"].str.casefold() == category.strip().casefold()
        ).astype(float)

        # Weighted relevance score
        df["similarity"] = (
            text_similarity * 0.25 +
            brand_match * 0.30 +
            model_match * 0.35 +
            category_match * 0.10
        )

        df["brand_match"] = brand_match
        df["model_match"] = model_match
        df["category_match"] = category_match

        # Recommendation explanation
        def get_reason(row):
            reasons = []

            if row["brand_match"] == 1:
                reasons.append("Same vehicle brand")

            if row["model_match"] == 1:
                reasons.append("Same vehicle model")

            if row["category_match"] == 1:
                reasons.append("Same product category")

            if not reasons:
                reasons.append("Text similarity")

            return ", ".join(reasons)

        df["recommendation_reason"] = df.apply(
            get_reason, axis=1
        )

        # Rank products
        recommendations = df.sort_values(
            by=["similarity", "stock"],
            ascending=False
        )

        return recommendations.head(top_n).to_dict(
            orient="records"
        )

    except Exception as error:
        print("Recommendation Error:", error)
        return []


if __name__ == "__main__":
    results = recommend_products(
        "Air Filter", "Hyundai", "Creta"
    )

    print("\nLIVE DATABASE AI RECOMMENDATIONS")
    print("-" * 50)

    for product in results:
        print(
            product["part_name"],
            "| Score:",
            round(product["similarity"] * 100, 1),
            "%",
            "| Reason:",
            product["recommendation_reason"],
            "| Stock:",
            product["stock"]
        )

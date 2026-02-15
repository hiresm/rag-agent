from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

import polars as pl
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams


def parse_args() -> argparse.Namespace:
	default_data_dir = Path(__file__).resolve().parents[1] / "sample-data"
	parser = argparse.ArgumentParser(
		description="Load embeddings from Parquet and upload them to Qdrant."
	)
	parser.add_argument(
		"--input",
		type=Path,
		default=default_data_dir / "product_embeddings.parquet",
		help="Path to embeddings parquet file.",
	)
	parser.add_argument(
		"--collection",
		type=str,
		default="products",
		help="Qdrant collection name.",
	)
	parser.add_argument(
		"--distance",
		type=str,
		choices=["cosine", "dot", "euclid"],
		default="cosine",
		help="Distance metric used when creating collection.",
	)
	parser.add_argument(
		"--batch-size",
		type=int,
		default=256,
		help="Number of points per upsert request.",
	)
	parser.add_argument(
		"--limit",
		type=int,
		default=0,
		help="Optional number of rows to process (0 means all rows).",
	)
	parser.add_argument(
		"--recreate",
		action="store_true",
		help="Delete existing collection and create it again.",
	)
	parser.add_argument(
		"--store-text",
		action="store_true",
		help="Store text_for_embedding in payload.",
	)
	return parser.parse_args()


def to_distance(value: str) -> Distance:
	mapping = {
		"cosine": Distance.COSINE,
		"dot": Distance.DOT,
		"euclid": Distance.EUCLID,
	}
	return mapping[value]


def build_qdrant_client() -> QdrantClient:
	url = os.getenv("QDRANT_URL", "http://localhost:6333")
	api_key = os.getenv("QDRANT_API_KEY") or None
	return QdrantClient(url=url, api_key=api_key)


def ensure_collection(
	*,
	client: QdrantClient,
	collection: str,
	vector_size: int,
	distance: Distance,
	recreate: bool,
) -> None:
	exists = client.collection_exists(collection_name=collection)

	if exists and recreate:
		client.delete_collection(collection_name=collection)
		exists = False
		print(f"Deleted existing collection: {collection}")

	if not exists:
		client.create_collection(
			collection_name=collection,
			vectors_config=VectorParams(size=vector_size, distance=distance),
		)
		print(
			f"Created collection: {collection} "
			f"(vector_size={vector_size}, distance={distance.name.lower()})"
		)


def load_rows(file_path: Path, limit: int) -> list[dict[str, Any]]:
	df = pl.read_parquet(file_path)
	if limit > 0:
		df = df.head(limit)
	return df.to_dicts()


def build_point(row: dict[str, Any], store_text: bool) -> PointStruct:
	point_id = row.get("id")
	if point_id is None:
		raise ValueError("Missing point id in parquet row.")

	embedding = row.get("embedding")
	if not isinstance(embedding, list) or not embedding:
		raise ValueError(f"Missing or invalid embedding for id: {point_id}")

	payload_json = row.get("payload_json")
	payload: dict[str, Any]
	if isinstance(payload_json, str) and payload_json:
		parsed_payload = json.loads(payload_json)
		payload = parsed_payload if isinstance(parsed_payload, dict) else {}
	else:
		payload = {}

	payload["source_id"] = point_id
	if store_text and isinstance(row.get("text_for_embedding"), str):
		payload["text_for_embedding"] = row["text_for_embedding"]

	return PointStruct(id=point_id, vector=embedding, payload=payload)


def iter_batches(items: list[PointStruct], batch_size: int) -> list[list[PointStruct]]:
	return [items[index : index + batch_size] for index in range(0, len(items), batch_size)]


def main() -> None:
	load_dotenv()
	args = parse_args()

	if args.batch_size <= 0:
		raise ValueError("--batch-size must be a positive integer.")
	if args.limit < 0:
		raise ValueError("--limit cannot be negative.")

	if not args.input.exists():
		raise FileNotFoundError(f"Input parquet file not found: {args.input}")

	rows = load_rows(args.input, args.limit)
	if not rows:
		raise ValueError(f"No rows found in parquet file: {args.input}")

	points = [build_point(row, args.store_text) for row in rows]
	vector_size = len(points[0].vector)

	client = build_qdrant_client()
	ensure_collection(
		client=client,
		collection=args.collection,
		vector_size=vector_size,
		distance=to_distance(args.distance),
		recreate=args.recreate,
	)

	point_batches = iter_batches(points, args.batch_size)
	for batch_index, batch in enumerate(point_batches, start=1):
		client.upsert(collection_name=args.collection, points=batch, wait=True)
		print(f"Upserted batch {batch_index}/{len(point_batches)} ({len(batch)} points)")

	print(
		f"Uploaded {len(points)} points to collection '{args.collection}' "
		f"from {args.input}"
	)


if __name__ == "__main__":
	main()
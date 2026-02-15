from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from product_to_embeddings import build_lookup_map, prepare_product_embedding_record


def parse_args() -> argparse.Namespace:
	default_data_dir = Path(__file__).resolve().parents[1] / "sample-data"
	default_output = default_data_dir / "product_embedding_records.jsonl"

	parser = argparse.ArgumentParser(
		description="Prepare embedding-ready product records from source JSON files."
	)
	parser.add_argument(
		"--producers",
		type=Path,
		default=default_data_dir / "producers.json",
		help="Path to producers JSON file.",
	)
	parser.add_argument(
		"--certifications",
		type=Path,
		default=default_data_dir / "certifications.json",
		help="Path to certifications JSON file.",
	)
	parser.add_argument(
		"--allergens",
		type=Path,
		default=default_data_dir / "allergens.json",
		help="Path to allergens JSON file.",
	)
	parser.add_argument(
		"--output",
		type=Path,
		default=default_output,
		help="Output JSONL file path.",
	)
	return parser.parse_args()


def load_json_array(file_path: Path, label: str) -> list[dict[str, Any]]:
	with file_path.open("r", encoding="utf-8") as file:
		data = json.load(file)

	if not isinstance(data, list):
		raise ValueError(f"{label} file must contain a JSON array: {file_path}")

	items = [item for item in data if isinstance(item, dict)]
	return items


def write_jsonl(file_path: Path, rows: list[dict[str, Any]]) -> None:
	file_path.parent.mkdir(parents=True, exist_ok=True)
	with file_path.open("w", encoding="utf-8") as file:
		for row in rows:
			file.write(json.dumps(row, ensure_ascii=False) + "\n")


def build_embedding_records(
	*,
	producers: list[dict[str, Any]],
	certifications_by_id: dict[str, dict[str, Any]],
	allergens_by_id: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, int]]:
	records: list[dict[str, Any]] = []
	stats = {
		"producer_count": len(producers),
		"product_count": 0,
		"record_count": 0,
		"skipped_missing_product_id": 0,
		"missing_certification_mapping": 0,
	}

	for producer in producers:
		products = producer.get("products", [])
		if not isinstance(products, list):
			continue

		for product in products:
			if not isinstance(product, dict):
				continue

			stats["product_count"] += 1
			if not product.get("productId"):
				stats["skipped_missing_product_id"] += 1
				continue

			certification_id = producer.get("certificationId")
			if certification_id and certification_id not in certifications_by_id:
				stats["missing_certification_mapping"] += 1

			record = prepare_product_embedding_record(
				product=product,
				producer=producer,
				certifications_by_id=certifications_by_id,
				allergens_by_id=allergens_by_id,
			)
			records.append(record)

	stats["record_count"] = len(records)
	return records, stats


def main() -> None:
	args = parse_args()

	producers = load_json_array(args.producers, "Producers")
	certifications = load_json_array(args.certifications, "Certifications")
	allergens = load_json_array(args.allergens, "Allergens")

	certifications_by_id = build_lookup_map(certifications, "certificationId")
	allergens_by_id = build_lookup_map(allergens, "allergenId")

	records, stats = build_embedding_records(
		producers=producers,
		certifications_by_id=certifications_by_id,
		allergens_by_id=allergens_by_id,
	)

	write_jsonl(args.output, records)

	print(f"Output: {args.output}")
	print(f"Producers: {stats['producer_count']}")
	print(f"Products: {stats['product_count']}")
	print(f"Records written: {stats['record_count']}")
	print(f"Skipped products without productId: {stats['skipped_missing_product_id']}")
	print(f"Missing certification mappings: {stats['missing_certification_mapping']}")


if __name__ == "__main__":
	main()

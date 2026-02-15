from __future__ import annotations

import argparse
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import polars as pl
from openai import AzureOpenAI
from dotenv import load_dotenv


def parse_args() -> argparse.Namespace:
	default_data_dir = Path(__file__).resolve().parents[1] / "sample-data"
	parser = argparse.ArgumentParser(
		description="Generate Azure OpenAI embeddings from JSONL and save to Parquet."
	)
	parser.add_argument(
		"--input",
		type=Path,
		default=default_data_dir / "product_embedding_records.jsonl",
		help="Input JSONL with fields: id, text_for_embedding, payload.",
	)
	parser.add_argument(
		"--output",
		type=Path,
		default=default_data_dir / "product_embeddings.parquet",
		help="Output Parquet file path.",
	)
	parser.add_argument(
		"--deployment",
		type=str,
		default=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small"),
		help="Azure OpenAI embedding deployment name.",
	)
	parser.add_argument(
		"--batch-size",
		type=int,
		default=64,
		help="Number of records sent per embeddings request.",
	)
	return parser.parse_args()


def require_env(name: str) -> str:
	value = os.getenv(name)
	if not value:
		raise ValueError(f"Missing required environment variable: {name}")
	return value


def load_jsonl(file_path: Path) -> list[dict[str, Any]]:
	records: list[dict[str, Any]] = []
	with file_path.open("r", encoding="utf-8") as file:
		for line_no, line in enumerate(file, start=1):
			line = line.strip()
			if not line:
				continue
			try:
				record = json.loads(line)
			except json.JSONDecodeError as exc:
				raise ValueError(f"Invalid JSONL at line {line_no}: {exc}") from exc
			if not isinstance(record, dict):
				continue
			records.append(record)
	return records


def batched(items: list[dict[str, Any]], batch_size: int) -> list[list[dict[str, Any]]]:
	return [items[index : index + batch_size] for index in range(0, len(items), batch_size)]


def build_client() -> AzureOpenAI:
	endpoint = require_env("AZURE_OPENAI_ENDPOINT")
	api_key = require_env("AZURE_OPENAI_API_KEY")
	api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01")

	return AzureOpenAI(
		azure_endpoint=endpoint,
		api_key=api_key,
		api_version=api_version,
	)


def generate_embeddings(
	*,
	client: AzureOpenAI,
	records: list[dict[str, Any]],
	deployment: str,
	batch_size: int,
) -> list[dict[str, Any]]:
	output_rows: list[dict[str, Any]] = []
	created_at = datetime.now(UTC).isoformat()

	batches = batched(records, batch_size=batch_size)
	for batch_index, batch in enumerate(batches, start=1):
		texts = [str(row.get("text_for_embedding", "")) for row in batch]

		response = client.embeddings.create(
			model=deployment,
			input=texts,
		)

		embeddings_by_index = {item.index: item.embedding for item in response.data}

		for row_index, row in enumerate(batch):
			embedding = embeddings_by_index.get(row_index)
			if embedding is None:
				raise RuntimeError(
					f"Embedding missing for batch {batch_index} row {row_index}."
				)

			payload = row.get("payload")
			payload_json = json.dumps(payload, ensure_ascii=False)

			output_rows.append(
				{
					"id": row.get("id"),
					"text_for_embedding": row.get("text_for_embedding"),
					"payload_json": payload_json,
					"embedding": embedding,
					"embedding_model": deployment,
					"embedding_dim": len(embedding),
					"created_at": created_at,
				}
			)

		print(f"Processed batch {batch_index}/{len(batches)} ({len(batch)} records)")

	return output_rows


def write_parquet(file_path: Path, rows: list[dict[str, Any]]) -> None:
	file_path.parent.mkdir(parents=True, exist_ok=True)

	dataframe = pl.DataFrame(rows, strict=False)
	if "embedding" in dataframe.columns:
		dataframe = dataframe.with_columns(
			pl.col("embedding").cast(pl.List(pl.Float32), strict=False)
		)
	if "embedding_dim" in dataframe.columns:
		dataframe = dataframe.with_columns(
			pl.col("embedding_dim").cast(pl.Int32, strict=False)
		)

	dataframe.write_parquet(file_path)


def main() -> None:
	load_dotenv()

	args = parse_args()
	if args.batch_size <= 0:
		raise ValueError("--batch-size must be a positive integer.")

	records = load_jsonl(args.input)
	if not records:
		raise ValueError(f"No records found in input file: {args.input}")

	client = build_client()
	rows = generate_embeddings(
		client=client,
		records=records,
		deployment=args.deployment,
		batch_size=args.batch_size,
	)

	write_parquet(args.output, rows)
	print(f"Saved {len(rows)} embedded records to: {args.output}")


if __name__ == "__main__":
	main()
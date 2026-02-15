from __future__ import annotations

from typing import Any


def build_lookup_map(items: list[dict[str, Any]], id_key: str) -> dict[str, dict[str, Any]]:
	return {
		item[id_key]: item
		for item in items
		if isinstance(item, dict) and item.get(id_key)
	}


def build_product_embedding_text(
	*,
	product: dict[str, Any],
	producer: dict[str, Any],
	certification: dict[str, Any] | None,
	allergens: list[dict[str, Any]],
) -> str:
	product_name = str(product.get("name", "")).strip()
	product_description = str(product.get("description", "")).strip()

	producer_name = str(producer.get("name", "")).strip()
	producer_description = str(producer.get("description", "")).strip()

	certification_name = ""
	certification_description = ""
	if certification:
		certification_name = str(certification.get("name", "")).strip()
		certification_description = str(certification.get("description", "")).strip()

	allergen_names = [
		str(allergen.get("name", "")).strip()
		for allergen in allergens
		if isinstance(allergen, dict) and allergen.get("name")
	]

	allergen_descriptions = [
		str(allergen.get("description", "")).strip()
		for allergen in allergens
		if isinstance(allergen, dict) and allergen.get("description")
	]

	lines = [
		f"Product: {product_name}",
		f"Product description: {product_description}",
		f"Producer: {producer_name}",
	]

	if producer_description:
		lines.append(f"Producer profile: {producer_description}")

	if certification_name:
		lines.append(f"Certification: {certification_name}")
	if certification_description:
		lines.append(f"Certification details: {certification_description}")

	if allergen_names:
		lines.append(f"Allergens: {', '.join(allergen_names)}")
	else:
		lines.append("Allergens: none")

	if allergen_descriptions:
		lines.append(f"Allergen notes: {' | '.join(allergen_descriptions)}")

	return "\n".join(lines)


def build_product_payload(
	*,
	product: dict[str, Any],
	producer: dict[str, Any],
	certification: dict[str, Any] | None,
	allergens: list[dict[str, Any]],
) -> dict[str, Any]:
	return {
		"product_id": product.get("productId"),
		"product_name": product.get("name"),
		"producer_id": producer.get("producerId"),
		"producer_name": producer.get("name"),
		"certification_id": producer.get("certificationId"),
		"certification_name": certification.get("name") if certification else None,
		"allergen_ids": product.get("allergenIds", []),
		"allergen_names": [
			allergen.get("name")
			for allergen in allergens
			if isinstance(allergen, dict) and allergen.get("name")
		],
	}


def prepare_product_embedding_record(
	*,
	product: dict[str, Any],
	producer: dict[str, Any],
	certifications_by_id: dict[str, dict[str, Any]],
	allergens_by_id: dict[str, dict[str, Any]],
) -> dict[str, Any]:
	certification_id = producer.get("certificationId")
	certification = certifications_by_id.get(certification_id) if certification_id else None

	product_allergen_ids = product.get("allergenIds", [])
	allergens = [
		allergens_by_id[allergen_id]
		for allergen_id in product_allergen_ids
		if allergen_id in allergens_by_id
	]

	return {
		"id": product.get("productId"),
		"text_for_embedding": build_product_embedding_text(
			product=product,
			producer=producer,
			certification=certification,
			allergens=allergens,
		),
		"payload": build_product_payload(
			product=product,
			producer=producer,
			certification=certification,
			allergens=allergens,
		),
	}

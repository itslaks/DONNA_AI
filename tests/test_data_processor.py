import pytest

from data_processor import extract_entities, normalize_results, aggregate_statistics, build_confidence_scores


def test_extract_entities_simple():
  content = {
      "a": "Contact admin@example.com from 192.168.0.1 about example.org and deadbeef" * 2,
  }
  entities = extract_entities(content)
  assert "admin@example.com" in entities["emails"]
  assert "192.168.0.1" in entities["ips"]
  assert "example.org" in entities["domains"]


def test_normalize_results_deduplicates():
  results = [
      {"title": "One", "link": "http://example.com", "type": "clearnet"},
      {"title": "Duplicate", "link": "http://example.com", "type": "clearnet"},
  ]
  norm = normalize_results(results)
  assert len(norm) == 1
  assert norm[0]["title"] == "One"


def test_aggregate_and_confidence():
  results = [{"title": "Item", "link": "http://example.com", "type": "clearnet"}]
  scraped = {"http://example.com": "some content here"}
  entities = extract_entities(scraped)
  stats = aggregate_statistics(results, scraped, entities)
  conf = build_confidence_scores(entities, stats)
  assert "results_total" in stats
  assert 0.1 <= conf["overall"] <= 0.95



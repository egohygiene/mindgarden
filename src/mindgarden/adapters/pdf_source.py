"""Page-aware PDF source adapter over an explicitly supplied reader port."""

from ..domain.contracts import ContractRegistry, canonical_json, digest_bytes, strict_json
from ..domain.sources import NormalizedBundle, NormalizedUnit
from ..domain.validation import ContractError


class PDFSourceAdapter:
    adapter_id = "local-pdf"
    version = "1.0.0"
    supported_inputs = frozenset({("application/pdf", None)})
    limits = {"capture_bytes": 10 * 1024 * 1024, "units": 1001}

    def __init__(self, reader):
        self.reader = reader
        self.bundle = None

    def normalize(self, captured: bytes, metadata: dict) -> NormalizedBundle:
        original_sha = digest_bytes(captured)
        if metadata["classification_review"]["source_sha256"] != original_sha:
            raise ContractError("DOCUMENT_CHANGED: initial classification names different captured bytes")
        if self.reader is None:
            raise ContractError("DOCUMENT_UNAVAILABLE: select an explicit optional local tool directory")
        result = self.reader.read(captured)
        status = result.get("status") if isinstance(result, dict) else None
        if status != "complete":
            codes = {"ocr-needed": "DOCUMENT_OCR_NEEDED", "partial": "DOCUMENT_PARTIAL",
                     "encrypted": "DOCUMENT_ENCRYPTED", "malformed": "DOCUMENT_MALFORMED",
                     "unsupported": "DOCUMENT_UNSUPPORTED", "unavailable": "DOCUMENT_UNAVAILABLE"}
            code = codes.get(status, "DOCUMENT_MALFORMED") if isinstance(status, str) else "DOCUMENT_MALFORMED"
            raise ContractError(code + ": no complete document bundle was produced")
        parsed_pages, parser = result.get("pages"), result.get("parser")
        if not isinstance(parsed_pages, list) or not 1 <= len(parsed_pages) <= 1000 or not isinstance(parser, dict):
            raise ContractError("DOCUMENT_MALFORMED: document bundle contract is invalid")
        try:
            parser_bytes = canonical_json(parser)
            if strict_json(parser_bytes) != parser:
                raise ValueError()
        except (TypeError, ValueError, RecursionError):
            raise ContractError("DOCUMENT_MALFORMED: reader parser profile is invalid") from None
        parser_sha = digest_bytes(parser_bytes)
        contracts = ContractRegistry()
        units, pages = [], []
        for expected_number, page in enumerate(parsed_pages, 1):
            if (not isinstance(page, dict) or page.get("page") != expected_number
                    or {"schema", "original_sha256"} & page.keys()):
                raise ContractError("DOCUMENT_MALFORMED: reader page identity or order is invalid")
            document = {**page, "schema": "mindgarden.document-page/v1", "original_sha256": original_sha}
            if contracts.errors(document, "document-page"):
                raise ContractError("DOCUMENT_MALFORMED: page contract is invalid")
            if not page["text"].strip():
                raise ContractError("DOCUMENT_MALFORMED: complete reader output requires text on every page")
            raw_text, previous = page["text"].encode("utf8"), 0
            for word in page["words"]:
                start, end = word["start_byte"], word["end_byte"]
                x0, y0, x1, y1 = word["bbox"]
                if (not previous <= start < end <= len(raw_text) or raw_text[start:end] != word["text"].encode("utf8")
                        or raw_text[previous:start].strip(b" \n")
                        or not 0 <= x0 <= x1 <= page["width"] or not 0 <= y0 <= y1 <= page["height"]):
                    raise ContractError("DOCUMENT_MALFORMED: word evidence does not match normalized text")
                previous = end
            if raw_text[previous:].strip(b" \n"):
                raise ContractError("DOCUMENT_MALFORMED: word evidence does not match normalized text")
            content = canonical_json(document)
            pages.append({"page": page["page"], "normalized_sha256": digest_bytes(content),
                          "word_count": len(page["words"])})
            units.append(NormalizedUnit(
                "document:" + original_sha + ":page:" + str(page["page"]), content, "application/json",
                ("json:/text",), {"original_selector": {"sha256": original_sha, "page": page["page"]},
                                   "parser_sha256": parser_sha, "trust": "untrusted-evidence"}))
        bundle = {"schema": "mindgarden.document-bundle/v1", "status": "complete",
                  "original": {"sha256": original_sha, "size_bytes": len(captured), "media_type": "application/pdf"},
                  "scope": metadata["source_scope"], "classification_sha256": metadata["classification_sha256"],
                  "classification": metadata["classification_review"],
                  "parser": parser, "pages": pages,
                  "attachments": "preserved-in-original-only",
                  "losses": ["reading-order-estimated", "formatting-not-preserved", "no-ocr", "no-semantic-outline"],
                  "trust": "untrusted-evidence"}
        if contracts.errors(bundle, "document-bundle"):
            raise ContractError("DOCUMENT_MALFORMED: document bundle contract is invalid")
        units.append(NormalizedUnit("document:" + original_sha + ":bundle", canonical_json(bundle), "application/json"))
        self.bundle = bundle
        return NormalizedBundle(tuple(units), ({"name": "pdf-page-layout", "version": self.version,
                                                "parameters": {"parser_sha256": parser_sha,
                                                               "classification_sha256": metadata["classification_sha256"]}},),
                                {"document_bundle": bundle})

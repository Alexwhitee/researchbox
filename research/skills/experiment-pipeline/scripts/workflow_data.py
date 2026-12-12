"""Data identity for selection and held-out evaluation, separate from raw file integrity."""
from __future__ import annotations

import csv
import hashlib
import json
import re

from workflow_state import artifact, atomic, digest, local, read, require, verification_hash, verify

SMALL = 16 * 1024 * 1024
SPACE = b" \t\r\n"


def compact_json(path):
    """Strip only JSON whitespace outside strings. Carry escape parity across blocks."""
    quoted = escaped = False
    with path.open("rb") as stream:
        for index, block in enumerate(iter(lambda: stream.read(1024 * 1024), b"")):
            if not index:
                block = block.removeprefix(b"\xef\xbb\xbf")
            if b'"' not in block and b'\\' not in block:
                escaped = False
                yield block if quoted else block.translate(None, SPACE)
                continue
            start = 0
            out = bytearray()
            for match in re.finditer(rb'\\+|"', block):
                part = block[start:match.start()]
                out.extend(part if quoted else part.translate(None, SPACE))
                token = match[0]
                out.extend(token)
                if part:
                    escaped = False
                if token == b'"':
                    if not escaped:
                        quoted = not quoted
                    escaped = False
                else:
                    escaped ^= bool(len(token) % 2)
                start = match.end()
            if start < len(block):
                escaped = False
            yield bytes(out) + (block[start:] if quoted else block[start:].translate(None, SPACE))
    require(not quoted, "unterminated JSON string")


def large_rows(blocks):
    """Decode a top-level object array one record at a time, bounded even for long strings."""
    decoder = json.JSONDecoder()
    buffer = b""
    first = True
    ended = False
    separator = False
    seen_object = False
    for block in blocks:
        buffer += block
        if not buffer:
            continue
        if first:
            if buffer[:1] != b"[":
                return
            buffer = buffer[1:]
            first = False
        pos = 0
        text = buffer.decode("utf-8", "surrogateescape")
        while pos < len(text):
            require(not ended, "unexpected data after evaluation list")
            if text[pos] == "]":
                require(separator or not seen_object, "empty or malformed evaluation list")
                ended = True
                pos += 1
                continue
            if separator:
                require(text[pos] == ",", "malformed evaluation list")
                separator = False
                pos += 1
                continue
            if text[pos] != "{":
                if not seen_object:
                    return
                raise ValueError("missing unit_id in evaluation data")
            try:
                row, pos = decoder.raw_decode(text, pos)
            except json.JSONDecodeError:
                break
            seen_object = separator = True
            yield row
        buffer = text[pos:].encode("utf-8", "surrogateescape")
        require(len(buffer) <= SMALL, "evaluation record too large to validate unit_id")
    require(ended and not buffer, "incomplete evaluation list")


def unit_ids(rows, *, required=False):
    ids = set()
    missing = False
    for row in rows:
        if not isinstance(row, dict) or "unit_id" not in row:
            missing = True
            continue
        value = row["unit_id"]
        require(type(value) in (str, int) and str(value).strip(), "empty or invalid unit_id")
        key = str(value).strip()
        require(key not in ids, "duplicate unit_id")
        ids.add(key)
    require(not (missing and ids) and (ids or not required), "missing unit_id in evaluation data")
    return ids


def csv_ids(path, *, required=False):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        fields = rows.fieldnames or []
        require(len(set(fields)) == len(fields), "duplicate CSV columns")
        if required or "unit_id" in fields:
            return unit_ids(rows, required=True)
        return set()


def dataset(root, ref, units=None, file_hash=None):
    file_hash = file_hash or verification_hash()
    path = verify(root, ref, file_hash)
    identity = {"raw": ref["sha256"]}
    ids = set()
    if path.suffix.lower() == ".json":
        hasher = hashlib.sha256()
        blocks = compact_json(path)

        def hashed():
            for block in blocks:
                hasher.update(block)
                yield block

        stream = hashed()
        if path.stat().st_size <= SMALL:
            obj = read(path)
            identity["canonical"] = digest(obj)
            if isinstance(obj, list):
                ids = unit_ids(obj)
        else:
            ids = unit_ids(large_rows(stream))
        for _ in stream:
            pass
        identity["compact"] = hasher.hexdigest()
    elif path.suffix.lower() == ".csv":
        ids = csv_ids(path)
    if units:
        declared = csv_ids(verify(root, units, file_hash), required=True)
        require(not ids or ids == declared, "unit list differs from evaluation data")
        ids = declared
    file_hash.finish()
    return identity, ids


def freeze_selection(root, batch, ids):
    # Keep per-unit digests out of workflow.json and retain overlap checks if data paths are reused.
    name = f"runs/_batches/{batch}/selection.sha256"
    path = local(root, name)
    content = "".join(sorted(digest(key) + "\n" for key in ids))
    if path.exists():
        require(path.read_text(encoding="utf-8") == content, "existing selection snapshot changed")
    else:
        atomic(path, content)
    return artifact(root, name)


def independent(root, batches, identity, ids, file_hash):
    checked = bool(ids and batches)
    hashes = None
    for prior in batches:
        previous = prior.get("data_identity", {})
        known = {prior["data"]["sha256"], prior.get("dataset_hash"), *previous.values()}
        require(known.isdisjoint(identity.values()), "need an independent evaluation set")
        if prior.get("selection"):
            if hashes is None:
                hashes = {digest(key) for key in ids}
            with verify(root, prior["selection"], file_hash).open(encoding="utf-8") as selected:
                require(all(line.strip() not in hashes for line in selected),
                        "need an independent evaluation set: selection overlap")
            continue
        if previous:
            # Current batches without a selection snapshot had no usable unit identifiers.
            checked = False
            continue
        try:
            old, selected = dataset(root, prior["data"], prior.get("units"), file_hash)
        except (FileNotFoundError, ValueError) as exc:
            if not isinstance(exc, FileNotFoundError) and not str(exc).startswith("changed input:"):
                raise
            checked = False
            continue
        require(set(old.values()).isdisjoint(identity.values()) and not ids.intersection(selected),
                "need an independent evaluation set: selection overlap")
        checked = checked and bool(selected)
    return checked

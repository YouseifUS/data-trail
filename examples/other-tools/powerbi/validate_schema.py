"""Small, strict JSON Schema validator for the project files (standard library only).

It covers the keywords that Microsoft's PBIP schemas use, and stops with an error
on any other keyword, so that no rule is skipped silently. Schemas are downloaded
from github.com/microsoft/json-schemas into a cache folder.
"""
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://developer.microsoft.com/json-schemas/"
RAW = "https://raw.githubusercontent.com/microsoft/json-schemas/main/"

ANNOTATIONS = {"$schema", "$id", "title", "description", "default", "definitions"}
RULES = {"$ref", "type", "properties", "additionalProperties", "required", "const", "enum",
         "items", "anyOf", "oneOf", "pattern", "minLength", "maxLength"}

TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "null": lambda v: v is None,
}


class Validator:
    def __init__(self, cache):
        self.cache = Path(cache)
        self.loaded = {}

    def load(self, url):
        if url not in self.loaded:
            if not url.startswith(BASE):
                raise ValueError("schema outside the official repository: " + url)
            rel = url[len(BASE):]
            path = self.cache / rel
            if not path.exists():
                data = urllib.request.urlopen(RAW + rel, timeout=60).read()
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            self.loaded[url] = json.loads(path.read_text(encoding="utf-8-sig"))
        return self.loaded[url]

    def validate(self, instance, url):
        return self._check(instance, self.load(url), url, "$")

    def _check(self, value, schema, url, where):
        if schema is True or schema == {}:
            return []
        if schema is False:
            return [f"{where}: not allowed"]
        unknown = set(schema) - ANNOTATIONS - RULES
        if unknown:
            raise ValueError(f"unsupported schema keyword {unknown} in {url}")
        if "$ref" in schema:  # draft-07: other keywords beside $ref are ignored
            target, fragment = urllib.parse.urldefrag(urllib.parse.urljoin(url, schema["$ref"]))
            node = self.load(target)
            for part in filter(None, fragment.split("/")):
                node = node[part.replace("~1", "/").replace("~0", "~")]
            return self._check(value, node, target, where)

        errors = []
        if "type" in schema:
            wanted = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
            if not any(TYPES[t](value) for t in wanted):
                return [f"{where}: expected {wanted}"]
        if "const" in schema and value != schema["const"]:
            errors.append(f"{where}: must be {schema['const']!r}")
        if "enum" in schema and value not in schema["enum"]:
            errors.append(f"{where}: {value!r} not in {schema['enum']}")
        for key in ("anyOf", "oneOf"):
            if key in schema:
                results = [self._check(value, s, url, where) for s in schema[key]]
                passed = sum(not r for r in results)
                if passed == 0:
                    errors.append(f"{where}: matches no option of {key}; closest: "
                                  f"{min(results, key=len)[:3]}")
                elif key == "oneOf" and passed > 1:
                    errors.append(f"{where}: matches {passed} options of oneOf")
        if isinstance(value, str):
            if "pattern" in schema and not re.search(schema["pattern"], value):
                errors.append(f"{where}: does not match {schema['pattern']}")
            if len(value) < schema.get("minLength", 0):
                errors.append(f"{where}: too short")
            if len(value) > schema.get("maxLength", len(value)):
                errors.append(f"{where}: too long")
        if isinstance(value, list) and "items" in schema:
            if isinstance(schema["items"], list):
                raise ValueError("tuple-form items is not supported")
            for i, item in enumerate(value):
                errors += self._check(item, schema["items"], url, f"{where}[{i}]")
        if isinstance(value, dict):
            known = schema.get("properties", {})
            errors += [f"{where}: missing {k}" for k in schema.get("required", []) if k not in value]
            for key, item in value.items():
                if key in known:
                    errors += self._check(item, known[key], url, f"{where}.{key}")
                elif "additionalProperties" in schema:
                    errors += self._check(item, schema["additionalProperties"], url, f"{where}.{key}")
        return errors

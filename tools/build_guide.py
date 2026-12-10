#!/usr/bin/env python3
"""OCRDb guide file: the domain/area/category routing hierarchy as one TSV.

    build/ocrdb-<ver>-guide.tsv     written by tools/build_bundle.py

One record per physical line, tab-separated, hierarchical key first, so an
agent greps the rows it needs instead of loading the whole catalog:

    SEC             domain    Security                      <domain guide>
    SEC-A           area      Injection and unsafe ...      <area guide>
    SEC-A1          category  Command execution             <category guide>
    SEC-A1A         code      <name>   <SEV (floor-ceiling)>  see_also: <codes>

THE FORMAT IS FIXED BY ITS CONSUMER. Panopticon generates the same file from
the bundle (skill/scripts/ocrdb.py: render_guide_tsv and its helpers). This
module is a port of that generator and must stay byte-identical to it for the
same bundle; panopticon is the reference. The port keeps panopticon's
tolerance of malformed nodes (skipped, never fatal) so the two cannot drift on
an odd bundle either. Pure and deterministic: no timestamps, sorted keys.
"""
import re

# Panopticon's assumed severity for an entry that omits default_severity. The
# validator rejects such an entry, so this is latent here; kept for identity.
_MENU_SEVERITY_WHEN_ABSENT = "MEDIUM"


def _safe_get_dict(mapping, key):
    if not isinstance(mapping, dict):
        return {}
    val = mapping.get(key)
    return val if isinstance(val, dict) else {}


def _entries_for(bundle, domain):
    doms = _safe_get_dict(bundle, "domains")
    dom = _safe_get_dict(doms, domain)
    return _safe_get_dict(dom, "entries")


def _domain_of(code):
    if not isinstance(code, str) or "-" not in code:
        return None
    return code.split("-", 1)[0]


def domain_outline(bundle, domain):
    """The domain's guide hierarchy, or None when it carries no guide at all."""
    domains = _safe_get_dict(bundle, "domains")
    dom = _safe_get_dict(domains, domain)
    domain_guide = dom.get("guide")
    areas = _safe_get_dict(dom, "areas")
    domain_guide_text = domain_guide if isinstance(domain_guide, str) else ""
    has_guide = bool(domain_guide_text)
    if not has_guide:
        has_guide = any(
            isinstance(area, dict)
            and ((isinstance(area.get("guide"), str) and bool(area.get("guide")))
                 or any(isinstance(value, str) and bool(value)
                        for value in _safe_get_dict(area, "category_guides").values()))
            for area in areas.values()
        )
    if not has_guide:
        return None

    outline = {"guide": domain_guide_text, "areas": []}
    for area_key in sorted(areas):
        area = areas[area_key]
        if not isinstance(area, dict):
            continue
        categories = _safe_get_dict(area, "categories")
        category_guides = _safe_get_dict(area, "category_guides")
        category_rows = []
        for category_key in sorted(
                categories, key=lambda key: (not str(key).isdigit(),
                                             int(key) if str(key).isdigit() else str(key))):
            category_rows.append({
                "key": str(category_key),
                "name": str(categories[category_key] or ""),
                "guide": (category_guides.get(category_key)
                          if isinstance(category_guides.get(category_key), str) else ""),
            })
        outline["areas"].append({
            "key": str(area_key),
            "name": str(area.get("name") or ""),
            "guide": area.get("guide") if isinstance(area.get("guide"), str) else "",
            "categories": category_rows,
        })
    return outline


def severity_range(bundle, code):
    """A code's ``severity_range`` when it has a string floor and ceiling."""
    domain = _domain_of(code)
    entry = _safe_get_dict(_entries_for(bundle, domain), code) if domain else {}
    value = entry.get("severity_range")
    if not isinstance(value, dict):
        return None
    if not (isinstance(value.get("floor"), str)
            and isinstance(value.get("ceiling"), str)):
        return None
    return value


def domain_menu(bundle, domain):
    """The domain's entries as [{code, name, severity}], sorted by code."""
    if not isinstance(bundle, dict):
        return []
    entries = _entries_for(bundle, domain)
    menu = []
    for code in sorted(entries):
        entry = entries[code]
        if not isinstance(entry, dict):
            continue
        sev = entry.get("default_severity")
        menu.append({"code": code,
                     "name": entry.get("name", ""),
                     "severity": sev or _MENU_SEVERITY_WHEN_ABSENT})
    return menu


def _guide_field(value):
    """One TSV field: deterministic, single-line, and tab-free."""
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _guide_name(value):
    """Turn the catalog's slugs into compact display names."""
    return _guide_field(str(value or "").replace("-", " ").replace("_", " ")).capitalize()


def _guide_row(*fields):
    return "\t".join(_guide_field(field) for field in fields)


def _guide_groups(menu, outline):
    """Assign codes to their longest area/category prefix."""
    groups = {}
    assigned = set()
    for item in menu:
        code = item["code"]
        suffix = code.split("-", 1)[1] if "-" in code else ""
        choices = []
        for area in outline["areas"]:
            area_key = area["key"]
            if not suffix.startswith(area_key):
                continue
            tail = suffix[len(area_key):]
            for category in area["categories"]:
                category_key = category["key"]
                if tail.startswith(category_key):
                    choices.append((len(category_key), area_key, category_key))
        if choices:
            _, area_key, category_key = max(choices)
            groups.setdefault((area_key, category_key), []).append(item)
            assigned.add(code)
    return groups, assigned


def _guide_code_row(bundle, domain, item):
    code = item["code"]
    bounds = severity_range(bundle, code)
    compact_range = item["severity"]
    if bounds:
        compact_range += " (%s-%s)" % (bounds["floor"], bounds["ceiling"])
    entry = _safe_get_dict(_entries_for(bundle, domain), code)
    references = entry.get("see_also")
    if not isinstance(references, list):
        references = []
    see_also = ", ".join(value for value in references if isinstance(value, str))
    return _guide_row(code, "code", _guide_name(item["name"]), compact_range,
                      "see_also: " + see_also)


def render_guide_tsv(bundle):
    """The all-domain guide TSV, or None when no domain carries a guide
    (a pre-0.7.0 catalog)."""
    domains = _safe_get_dict(bundle, "domains")
    outlines = {domain: domain_outline(bundle, domain) for domain in domains}
    if not any(outlines.values()):
        return None

    rows = []
    for domain in sorted(domains):
        dom = _safe_get_dict(domains, domain)
        outline = outlines[domain] or {"guide": "", "areas": []}
        rows.append(_guide_row(domain, "domain", _guide_name(dom.get("name")),
                               outline["guide"]))
        menu = domain_menu(bundle, domain)
        groups, assigned = _guide_groups(menu, outline)
        for area in outline["areas"]:
            area_key = area["key"]
            rows.append(_guide_row("%s-%s" % (domain, area_key), "area",
                                   _guide_name(area["name"]), area["guide"]))
            for category in area["categories"]:
                category_key = category["key"]
                rows.append(_guide_row(
                    "%s-%s%s" % (domain, area_key, category_key),
                    "category", _guide_name(category["name"]), category["guide"]))
                rows.extend(
                    _guide_code_row(bundle, domain, item)
                    for item in groups.get((area_key, category_key), [])
                )

        # A code whose area/category metadata has not caught up stays discoverable.
        rows.extend(_guide_code_row(bundle, domain, item) for item in menu
                    if item["code"] not in assigned)
    return "\n".join(rows) + "\n"

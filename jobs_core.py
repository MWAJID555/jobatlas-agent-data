"""Core search logic for the JobAtlas agent data service.

No network, no keys, no payments. Reads a local JSON snapshot only.
Eligibility and sponsorship are reported exactly as stated in the source
listing and are never inferred.
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from pathlib import Path

DATA_FILE = Path(os.environ.get("JOBS_DATA_FILE") or Path(__file__).parent / "data" / "sample-jobs.json")


def _job_id(job: dict) -> str:
    path = (job.get("url_path") or "").strip("/")
    if path.startswith("jobs/"):
        path = path[len("jobs/"):]
    if path:
        return path
    slug = re.sub(r"[^a-z0-9]+", "-", f"{job.get('title','')} {job.get('company','')}".lower()).strip("-")
    return slug or "unknown"


def load_jobs(path: Path = DATA_FILE) -> list[dict]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    jobs = raw if isinstance(raw, list) else raw.get("jobs", [])
    out = []
    for job in jobs:
        item = dict(job)
        item["id"] = _job_id(job)
        out.append(item)
    return out


def _contains(value, needle: str) -> bool:
    return needle.lower() in str(value or "").lower()


def search_jobs(jobs, query="", country="", category="", sponsorship="",
                international="", work_arrangement="", limit=10):
    """Filter jobs. country matches permitted_locations/location text.

    sponsorship / international match the stated fields, e.g.
    "Not stated", "Not offered", "Mentioned". Nothing is inferred.
    """
    limit = max(1, min(int(limit or 10), 50))
    results = []
    for job in jobs:
        if query and not any(_contains(job.get(f), query)
                             for f in ("title", "company", "category")):
            continue
        if country and not (_contains(job.get("permitted_locations"), country)
                            or _contains(job.get("location"), country)):
            continue
        if category and not _contains(job.get("category"), category):
            continue
        if sponsorship and not _contains(job.get("visa"), sponsorship):
            continue
        if international and not _contains(job.get("international_applicants"), international):
            continue
        if work_arrangement and not _contains(job.get("work_arrangement"), work_arrangement):
            continue
        results.append(job)
    return {
        "total_matching": len(results),
        "returned": min(len(results), limit),
        "jobs": [_public(j) for j in results[:limit]],
        "note": "Eligibility and visa sponsorship are shown exactly as stated "
                "in the source listing. 'Not stated' means the listing does "
                "not say; it is never inferred.",
    }


def _public(job: dict) -> dict:
    return {
        "id": job["id"],
        "title": job.get("title"),
        "company": job.get("company"),
        "category": job.get("category"),
        "location": job.get("location"),
        "permitted_locations": job.get("permitted_locations"),
        "international_applicants": job.get("international_applicants"),
        "visa_sponsorship": job.get("visa"),
        "work_arrangement": job.get("work_arrangement"),
        "salary": job.get("salary"),
        "posted": job.get("posted"),
        "closing": job.get("closing"),
        "source": job.get("source"),
        "apply_url": job.get("apply_url"),
    }


def get_job(jobs, job_id: str):
    for job in jobs:
        if job["id"] == job_id or job.get("url_path", "").strip("/") == job_id.strip("/"):
            result = _public(job)
            result["eligibility"] = job.get("eligibility")
            return {"found": True, "job": result}
    return {"found": False, "error": f"No job with id '{job_id}' in this snapshot."}


def dataset_stats(jobs):
    return {
        "total_jobs": len(jobs),
        "by_category": dict(Counter(j.get("category") for j in jobs).most_common(10)),
        "by_source": dict(Counter(j.get("source") for j in jobs).most_common(10)),
        "visa_sponsorship_values": dict(Counter(j.get("visa") for j in jobs)),
        "international_applicants_values": dict(
            Counter(j.get("international_applicants") for j in jobs)),
        "work_arrangement_values": dict(Counter(j.get("work_arrangement") for j in jobs)),
        "note": "Local snapshot copied 2027-01-01 from the existing JobAtlas "
                "site data (~/workspace/jobs-site/site/jobs.json). "
                "Prototype only; check each source's terms before any "
                "public listing or paid use.",
    }

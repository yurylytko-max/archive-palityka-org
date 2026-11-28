"""Additional views."""

from flask import Blueprint, abort, render_template, request
from flask_login import login_required
from invenio_access.permissions import Permission, superuser_access, system_identity
from invenio_communities.proxies import current_communities
from invenio_rdm_records.records.api import RDMRecord
from invenio_search import current_search_client
from invenio_search.utils import prefix_index

#
# Registration
#
def create_blueprint(app):
    """Register blueprint routes on app."""
    blueprint = Blueprint(
        "research_archive_palityka_org",
        __name__,
        template_folder="./templates",
    )

    # Add URL rules
    return blueprint


blueprint = Blueprint(
    "reports", __name__, template_folder="templates", url_prefix="/reports"
)

# label -> field. Add/remove entries here and the table follows.
METRICS = {
    "views": "stats.all_versions.views",
    "unique_views": "stats.all_versions.unique_views",
    "downloads": "stats.all_versions.downloads",
    "unique_downloads": "stats.all_versions.unique_downloads",
    "data_volume": "stats.all_versions.data_volume",
}

SUBJECT_FIELD = "metadata.subjects.subject.keyword"  # adjust after checking mapping


def _metric_aggs():
    return {name: {"sum": {"field": field}} for name, field in METRICS.items()}


def _metric_values(bucket):
    return {name: bucket[name]["value"] or 0 for name in METRICS}


def communities_report(filters=None, group_by=None):
    aggs = _metric_aggs()
    if group_by:
        aggs["by_group"] = {
            "terms": {"field": group_by, "size": 100},
            "aggs": _metric_aggs(),
        }

    body = {
        "size": 0,
        "query": {
            "bool": {
                "filter": [
                    {"term": {"versions.is_latest": True}},
                    {"term": {"is_deleted": False}},
                ]
                + (filters or [])
            }
        },
        "aggs": {
            "communities": {
                "terms": {"field": "parent.communities.ids", "size": 1000},
                "aggs": aggs,
            }
        },
    }
    #res = current_search_client.search(index=RDMRecord.index._name, body=body)
    res = current_search_client.search(
        index=prefix_index("rdmrecords-records"), body=body
    )
    buckets = res["aggregations"]["communities"]["buckets"]

    meta = {}
    if buckets:
        found = current_communities.service.read_many(
            system_identity, [b["key"] for b in buckets]
        )
        meta = {c["id"]: c for c in found.hits}

    rows = []
    for b in buckets:
        c = meta.get(b["key"], {})
        rows.append(
            {
                "id": b["key"],
                "title": c.get("metadata", {}).get("title", b["key"]),
                "slug": c.get("slug"),
                "records": b["doc_count"],
                **_metric_values(b),
                "groups": [
                    {"key": g["key"], "records": g["doc_count"], **_metric_values(g)}
                    for g in b.get("by_group", {}).get("buckets", [])
                ],
            }
        )
    rows.sort(key=lambda r: r["views"], reverse=True)
    return rows


@blueprint.route("/communities")
#@login_required
def communities():
    #if not Permission(superuser_access).can():
    #    abort(403)

    filters = []
    if subject := request.args.get("subject"):
        filters.append({"term": {SUBJECT_FIELD: subject}})
    if year := request.args.get("year"):
        filters.append(
            {"range": {"created": {"gte": f"{int(year)}-01-01", "lt": f"{int(year) + 1}-01-01"}}}
        )

    group_by = SUBJECT_FIELD if request.args.get("group_by") == "subject" else None
    rows = communities_report(filters, group_by)
    return render_template(
        "reports/communities.html", rows=rows, metrics=list(METRICS), grouped=bool(group_by)
    )

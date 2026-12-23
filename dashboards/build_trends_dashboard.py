#!/usr/bin/env python3
"""
Generate the CVETriage CVE-trends dashboard as an OpenSearch Dashboards
saved-objects NDJSON (import via Dashboards -> Stack Management -> Saved Objects).

Reads nothing; emits dashboards/cvetriage-trends.ndjson deterministically.
Index pattern: cvetriage-findings*  (time field @timestamp), populated by the
workflow's "Index Payload -> OpenSearch Index" nodes.
"""
import json
import os

INDEX_PATTERN_ID = "cvetriage-findings"
INDEX_PATTERN_TITLE = "cvetriage-findings*"
TIME_FIELD = "@timestamp"
OUT = os.path.join(os.path.dirname(__file__), "cvetriage-trends.ndjson")

# ---- shared blocks -------------------------------------------------------
INDEX_REF = {
    "name": "kibanaSavedObjectMeta.searchSourceJSON.index",
    "type": "index-pattern",
    "id": INDEX_PATTERN_ID,
}
SEARCH_SOURCE = json.dumps({
    "query": {"query": "", "language": "kuery"},
    "filter": [],
    "indexRefName": "kibanaSavedObjectMeta.searchSourceJSON.index",
})


def viz(obj_id, title, vis_type, params, aggs):
    vis_state = {"title": title, "type": vis_type, "aggs": aggs, "params": params}
    return {
        "id": obj_id,
        "type": "visualization",
        "attributes": {
            "title": title,
            "visState": json.dumps(vis_state),
            "uiStateJSON": "{}",
            "description": "",
            "version": 1,
            "kibanaSavedObjectMeta": {"searchSourceJSON": SEARCH_SOURCE},
        },
        "references": [INDEX_REF],
    }


def count_metric(_id="1"):
    return {"id": _id, "enabled": True, "type": "count", "schema": "metric", "params": {}}


def date_hist(_id="2"):
    return {"id": _id, "enabled": True, "type": "date_histogram", "schema": "segment",
            "params": {"field": TIME_FIELD, "useNormalizedOpenSearchInterval": True,
                       "interval": "auto", "drop_partials": False, "min_doc_count": 1,
                       "extended_bounds": {}}}


def terms(_id, field, schema, size=10, order_metric="1"):
    return {"id": _id, "enabled": True, "type": "terms", "schema": schema,
            "params": {"field": field, "orderBy": order_metric, "order": "desc",
                       "size": size, "otherBucket": False, "missingBucket": False}}


BAR_PARAMS = {
    "type": "histogram", "grid": {"categoryLines": False},
    "categoryAxes": [{"id": "CategoryAxis-1", "type": "category", "position": "bottom",
                      "show": True, "scale": {"type": "linear"},
                      "labels": {"show": True, "filter": True, "truncate": 100}, "title": {}}],
    "valueAxes": [{"id": "ValueAxis-1", "name": "LeftAxis-1", "type": "value", "position": "left",
                   "show": True, "scale": {"type": "linear", "mode": "normal"},
                   "labels": {"show": True, "rotate": 0, "filter": False, "truncate": 100},
                   "title": {"text": "Count"}}],
    "seriesParams": [{"show": True, "type": "histogram", "mode": "stacked",
                      "data": {"label": "Count", "id": "1"}, "valueAxis": "ValueAxis-1",
                      "drawLinesBetweenPoints": True, "lineWidth": 2, "showCircles": True}],
    "addTooltip": True, "addLegend": True, "legendPosition": "right", "times": [],
    "addTimeMarker": False, "labels": {"show": False},
    "thresholdLine": {"show": False, "value": 10, "width": 1, "style": "full", "color": "#E7664C"},
}
PIE_PARAMS = {"type": "pie", "addTooltip": True, "addLegend": True, "legendPosition": "right",
              "isDonut": True, "labels": {"show": True, "values": True, "last_level": True, "truncate": 100}}
LINE_PARAMS = json.loads(json.dumps(BAR_PARAMS))
LINE_PARAMS["seriesParams"][0]["type"] = "line"
LINE_PARAMS["valueAxes"][0]["title"]["text"] = "Avg CVSS"


def avg_metric(_id, field):
    return {"id": _id, "enabled": True, "type": "avg", "schema": "metric", "params": {"field": field}}


def table(obj_id, title, aggs):
    params = {"perPage": 10, "showPartialRows": False, "showMetricsAtAllLevels": False,
              "showTotal": False, "totalFunc": "sum", "percentageCol": ""}
    return viz(obj_id, title, "table", params, aggs)


# ---- the six visualizations ---------------------------------------------
objs = []

objs.append(viz("cvetriage-findings-over-time", "CVETriage - Findings Over Time (by severity)",
                "histogram", BAR_PARAMS,
                [count_metric(), date_hist(), terms("3", "severity", "group", 4)]))

objs.append(viz("cvetriage-severity-breakdown", "CVETriage - Severity Breakdown",
                "pie", PIE_PARAMS, [count_metric(), terms("2", "severity", "segment", 4)]))

objs.append(table("cvetriage-top-cves", "CVETriage - Top CVEs",
                  [count_metric("1"),
                   {"id": "3", "enabled": True, "type": "max", "schema": "metric", "params": {"field": "cvss"}},
                   terms("2", "cve_id", "bucket", 25)]))

objs.append(viz("cvetriage-findings-by-host", "CVETriage - Findings by Host",
                "pie", PIE_PARAMS, [count_metric(), terms("2", "host", "segment", 15)]))

objs.append(viz("cvetriage-avg-cvss-over-time", "CVETriage - Average CVSS Over Time",
                "line", LINE_PARAMS, [avg_metric("1", "cvss"), date_hist()]))

objs.append(viz("cvetriage-findings-by-service", "CVETriage - Findings by Service",
                "histogram", BAR_PARAMS, [count_metric(), terms("2", "service", "segment", 15)]))

# ---- the index pattern ---------------------------------------------------
index_pattern = {
    "id": INDEX_PATTERN_ID,
    "type": "index-pattern",
    "attributes": {"title": INDEX_PATTERN_TITLE, "timeFieldName": TIME_FIELD},
    "references": [],
}

# ---- dashboard: 2-column grid of the six panels --------------------------
panel_ids = [o["id"] for o in objs]
layout = [  # (x, y, w, h) on a 48-col grid
    (0, 0, 32, 15), (32, 0, 16, 15),
    (0, 15, 24, 15), (24, 15, 24, 15),
    (0, 30, 32, 15), (32, 30, 16, 15),
]
panels, refs = [], []
for i, (pid, (x, y, w, h)) in enumerate(zip(panel_ids, layout)):
    ref_name = f"panel_{i}"
    panels.append({"version": "2.0.0", "gridData": {"x": x, "y": y, "w": w, "h": h, "i": str(i)},
                   "panelIndex": str(i), "embeddableConfig": {}, "panelRefName": ref_name})
    refs.append({"name": ref_name, "type": "visualization", "id": pid})

dashboard = {
    "id": "cvetriage-cve-trends",
    "type": "dashboard",
    "attributes": {
        "title": "CVETriage - CVE Trends",
        "hits": 0,
        "description": "High/Critical CVE findings over time, by severity, host, service and CVSS.",
        "panelsJSON": json.dumps(panels),
        "optionsJSON": json.dumps({"useMargins": True, "hidePanelTitles": False}),
        "version": 1,
        "timeRestore": True,
        "timeTo": "now",
        "timeFrom": "now-90d",
        "refreshInterval": {"pause": True, "value": 0},
        "kibanaSavedObjectMeta": {"searchSourceJSON": json.dumps({"query": {"query": "", "language": "kuery"}, "filter": []})},
    },
    "references": refs,
}

all_objs = [index_pattern] + objs + [dashboard]
with open(OUT, "w") as fh:
    for o in all_objs:
        fh.write(json.dumps(o) + "\n")
    # export footer that OpenSearch Dashboards writes/accepts
    fh.write(json.dumps({"exportedCount": len(all_objs),
                         "missingRefCount": 0, "missingReferences": []}) + "\n")

print(f"wrote {OUT} with {len(all_objs)} saved objects (+footer)")

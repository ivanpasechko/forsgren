"""End-to-end tests for a running Compose stack; no third-party dependencies."""
import json
import time
import urllib.request
import urllib.error
import urllib.parse

def get(url):
    with urllib.request.urlopen(url, timeout=5) as response:
        return response.read().decode()

def eventually(check, timeout=240):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if check():
                return
        except (OSError, ValueError):
            pass
        time.sleep(3)
    raise AssertionError(f"Timed out: {check.__name__}")

def main():
    eventually(lambda: json.loads(get("http://localhost:8000/health"))["status"] == "ok")
    eventually(lambda: json.loads(get("http://localhost:3000/api/health"))["database"] == "ok")
    eventually(lambda: json.loads(get("http://localhost:5601/api/status"))["status"]["overall"]["level"] == "available")
    for _ in range(12):
        get("http://localhost:8000/api/work")
    try:
        get("http://localhost:8000/api/work?fail=true")
        raise AssertionError("Expected HTTP 503")
    except urllib.error.HTTPError as error:
        assert error.code == 503
    def metrics():
        query = urllib.parse.urlencode({"query": 'forsgren_requests_total{status="503"}'})
        result = json.loads(get("http://localhost:9090/api/v1/query?" + query))
        return any(float(x["value"][1]) >= 1 for x in result["data"]["result"])
    eventually(metrics)
    def logs():
        data = json.loads(get("http://localhost:9200/forsgren-logs-*/_search?q=status:503"))
        return data["hits"]["total"]["value"] >= 1
    eventually(logs)
    print("API, Grafana, Kibana, Prometheus and ELK smoke checks passed")

if __name__ == "__main__":
    main()

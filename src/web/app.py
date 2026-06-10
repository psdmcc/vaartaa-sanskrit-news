from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from src.web.dashboard_api import router as dashboard_router

app = FastAPI(title="Sanskrit Vaarta Corpus Dashboard")

# ---------------------------
# API ROUTES
# ---------------------------
app.include_router(dashboard_router)


# ---------------------------
# SIMPLE INLINE DASHBOARD UI
# (avoids Jinja2 setup issues)
# ---------------------------
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Sanskrit Vaarta Corpus</title>

    <style>
        body {
            font-family: monospace;
            background: #0e0e0e;
            color: #d0d0d0;
            padding: 20px;
        }

        h1 { color: #6ee7ff; }
        h2 { color: #9effa1; }

        .box {
            border: 1px solid #333;
            padding: 12px;
            margin-bottom: 20px;
            border-radius: 6px;
        }

        .fail { color: #ff6b6b; }
        .ok { color: #51cf66; }
        .muted { color: #888; }
    </style>

    <script>
        async function load() {
            const res = await fetch("/stats");
            const data = await res.json();

            document.getElementById("status").innerHTML =
                data.status.map(x => `<div>${x[0]}: ${x[1]}</div>`).join("");

            document.getElementById("failed").innerHTML =
                data.failed.map(x =>
                    `<div class="fail">${x[0]} | ${x[1]} | retries=${x[2]}</div>`
                ).join("");

            document.getElementById("clusters").innerHTML =
                data.clusters.length
                    ? data.clusters.map(x =>
                        `<div>cluster ${x[0]}: ${x[1]}</div>`
                    ).join("")
                    : "<div class='muted'>no clusters yet</div>";
        }

        setInterval(load, 2000);
        window.onload = load;
    </script>
</head>

<body>

<h1>📊 Sanskrit Vaarta Corpus Dashboard</h1>

<div class="box">
    <h2>Pipeline Status</h2>
    <div id="status" class="ok"></div>
</div>

<div class="box">
    <h2>Failures</h2>
    <div id="failed"></div>
</div>

<div class="box">
    <h2>Clusters</h2>
    <div id="clusters"></div>
</div>

</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return HTML


@app.get("/health")
def health():
    return {"status": "ok"}

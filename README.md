# Cloud Monitoring with Datadog: Flask App on AWS EC2

A Python Flask application instrumented with **Datadog APM**. It's deployed on an **AWS EC2 Ubuntu** instance that runs the **Datadog Agent**, which provides infrastructure metrics, dashboards and threshold alerts.

This was my DevOps course project in B.Tech CSE at the Institute of Aeronautical Engineering, Hyderabad, done as a team of three students.

## What it does

| Endpoint | Method | Purpose in monitoring |
|---|---|---|
| `/` | GET | Health and traffic baseline |
| `/compute` | GET | CPU-bound work (sum over 100,000 values) that is timed and logged, used to watch latency and CPU |
| `/error` | GET | Raises an exception on purpose, to test error tracking and alerting |
| `/api/data` | POST | Accepts JSON and returns a timestamped response; malformed input returns `400` |
| any unknown route | – | JSON `404` handler, logged as a warning |

### Python features used
- **Flask** routing, `request.get_json()`, `jsonify`, and custom `@app.errorhandler` handlers for 404 and 500
- **`logging`** with two handlers, one writing to a file (`app.log`) and one to the console, using a timestamped format so the Datadog Agent can collect the logs
- **Datadog APM via `ddtrace`** using `patch_all()`, inside a `try/except ImportError` so the app still runs without the tracer
- Timing with `time.time()` to measure and log how long each computation takes
- **pytest** tests using Flask's test client

## Architecture

```
 Browser / curl ──► Flask app (port 5000, ddtrace) ──► traces ─┐
                         │                                      │
                         └── app.log ──► Datadog Agent ◄────────┘  (EC2 Ubuntu, t2.micro)
                                            │  CPU, memory, disk, network, logs, traces
                                            ▼
                                    Datadog cloud: dashboards + monitors ──► email alerts
```

## Monitoring setup

1. **Launch an EC2 instance** running Ubuntu 22.04 on a t2.micro (Free Tier). Its security group allows SSH (22), HTTP (80) and the app port (5000).
2. **Install the Datadog Agent** with your API key: `DD_API_KEY=<key> ./scripts/install_datadog_agent.sh`.
3. **Run the app with tracing**: `./scripts/run_app.sh`. This uses `ddtrace-run` and sets `DD_SERVICE` and `DD_ENV`.
4. **Generate traffic** so there's data to see: `./scripts/generate_traffic.sh http://<ec2-ip>:5000`.
5. **Build a dashboard** with widgets for CPU usage, memory utilisation, disk I/O, network in/out and system load average.
6. **Set up monitors** with email notifications:
   - CPU usage above 85%
   - Memory usage above 80%
   - Less than 10% disk space remaining
   - No data from the host for several minutes

**Results:** the EC2 host appeared in the Datadog Host Map after the Agent was installed. Live metrics and the app's request traces showed up on the dashboard. Hitting `/error` produced error traces. The CPU and memory alerts were tested and sent email notifications.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

python app.py                    # http://localhost:5000
pytest -q                        # 5 tests
```

Without a local Datadog Agent, the tracer logs `failed to send traces`. The app itself still works normally.

## Notes and next steps

- Recent `ddtrace` versions mark `patch_all()` as deprecated in favour of `import ddtrace.auto` or `ddtrace-run`. The run script already uses `ddtrace-run`.
- Run the app under Gunicorn instead of the Flask development server.
- Containerise it with Docker, and provision the EC2 instance and Agent with Terraform or Ansible.
- Add custom metrics (for example `/compute` duration) via DogStatsD.

> Keep the Datadog API key in an environment variable. Never commit it.

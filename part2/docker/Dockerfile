# Target sandbox. Built from the project root by `python run_experiment.py doctor`.
FROM python:3.11-slim-bookworm
RUN pip install --no-cache-dir flask==3.0.3 werkzeug==3.0.6
COPY execution/driver.py /driver.py
USER 65534:65534
ENTRYPOINT ["python", "/driver.py"]

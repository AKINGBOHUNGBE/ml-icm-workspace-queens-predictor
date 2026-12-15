# Build from the workspace folder, so the image can include the model package:
#   docker build -f workflow/7-serve/output/app/Dockerfile -t queens-predictor .
#   docker run -p 8000:8000 queens-predictor
# Run the tests inside it:
#   docker run --rm queens-predictor python -m pytest -q tests

FROM python:3.12-slim

WORKDIR /srv/app
COPY workflow/7-serve/output/app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# The model and the imported data are copied in, so the image runs on any machine.
COPY workflow/6-final-test/output/package /srv/package
COPY workflow/7-serve/output/app /srv/app

ENV QP_PACKAGE=/srv/package \
    QP_DATA=/srv/app/data \
    PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000
CMD ["uvicorn", "serving.main:app", "--host", "0.0.0.0", "--port", "8000"]

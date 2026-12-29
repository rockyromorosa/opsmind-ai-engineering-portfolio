FROM python:3.12-slim
WORKDIR /service
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY data ./data
COPY static ./static
EXPOSE 8000
RUN useradd --create-home --uid 10001 opsmind && mkdir -p /service/.cache && chown opsmind:opsmind /service/.cache
USER opsmind
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]

FROM python:3.12-slim
# relie l'image ghcr à ce dépôt (sinon ghcr refuse le push)
LABEL org.opencontainers.image.source=https://github.com/leoooo25/k3s-gitops
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .
# pas root dans le conteneur
USER nobody
EXPOSE 5000
# gunicorn et pas le serveur de flask (lui c'est pour le dev)
CMD ["gunicorn", "-b", "0.0.0.0:5000", "main:app"]

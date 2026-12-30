# k3s-gitops

![CI](https://github.com/leoooo25/k3s-gitops/actions/workflows/ci.yml/badge.svg)

Une petite appli Flask déployée sur Kubernetes (k3s) avec un chart Helm, et mise à jour par **Argo CD** dès que je pousse sur Git. Je ne lance plus de commande pour déployer : Git décrit ce qui doit tourner, le cluster suit.

```
 git push (app/) ──> GitHub Actions : tests, image sur ghcr.io, nouveau tag dans values.yaml
                                            │
                     Argo CD lit le dépôt   ▼
        cluster k3s (k3d, 2 nœuds)
        Ingress Traefik ──> Service ──> 2 pods de l'appli
```

## Ce qu'il y a dans le dépôt

| Dossier | C'est quoi |
|---|---|
| `app/` | l'appli Flask (`/` et `/health`), ses tests et son Dockerfile |
| `k8s/` | la première version, déployée à la main avec `kubectl` |
| `chart/` | le chart Helm, toutes les valeurs dans `values.yaml` |
| `argocd/` | l'Application Argo CD qui suit le dossier `chart/` |
| `.github/workflows/` | la CI |

## Lancer le projet

Il faut Docker, k3d, kubectl et helm.

```bash
# le cluster : 1 serveur + 1 agent, le port 8082 de ma machine arrive sur Traefik
k3d cluster create gitops -p "8082:80@loadbalancer" --agents 1

# argo cd
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl apply -f argocd/application.yaml

# l'appli
curl -H "Host: app.localhost" localhost:8082
```

L'interface Argo CD :
```bash
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d; echo
kubectl -n argocd port-forward svc/argocd-server 8443:443
# https://localhost:8443, utilisateur admin
```

## Comment ça marche

1. Je modifie l'appli dans `app/` et je pousse.
2. La CI lance les tests, construit l'image et la publie sur `ghcr.io/leoooo25/gitops-app` avec les 7 premiers caractères du commit comme étiquette.
3. La CI change `image.tag` dans `chart/values.yaml` et pousse ce commit.
4. Argo CD voit le changement dans Git et met à jour le cluster.

La mise à jour se fait **sans coupure** :
- `maxUnavailable: 0` : il y a toujours 2 pods prêts ;
- la `readinessProbe` sur `/health` : un nouveau pod ne reçoit du trafic que quand il répond ;
- le `preStop` de 5 s : un pod qui s'arrête a le temps de finir ses requêtes. Sans lui, j'avais parfois une erreur 504.

## Ce que j'ai testé

- **Répartition :** les réponses alternent entre les 2 pods (le champ `pod`).
- **Réparation :** je supprime un pod, Kubernetes en recrée un tout seul.
- **selfHeal :** `kubectl scale --replicas=1`, Argo CD remet le nombre écrit dans Git.
- **Retour arrière :** `git revert` puis push, et le cluster revient à la version d'avant.

## Les limites

- C'est un cluster local (k3d), pas un vrai cluster sur plusieurs machines.
- L'image sur ghcr.io doit être publique pour que le cluster puisse la télécharger.
- Pas de HTTPS sur l'Ingress, ni de supervision (Prometheus) pour l'instant.

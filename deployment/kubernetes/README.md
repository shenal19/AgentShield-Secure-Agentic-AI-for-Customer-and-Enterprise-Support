# Optional Kubernetes Demo (Minikube / Kind)

Kubernetes is an optional later-stage deployment profile. Docker Compose is the primary local deployment route.

## 1. Create the namespace

```bash
kubectl apply -f deployment/kubernetes/namespace.yaml
```

## 2. Create a Kubernetes Secret

Set the three token environment variables in your terminal, then run:

```bash
kubectl -n agentshield create secret generic agentshield-auth \
  --from-literal=customer-token="$AGENTSHIELD_CUSTOMER_TOKEN" \
  --from-literal=employee-token="$AGENTSHIELD_EMPLOYEE_TOKEN" \
  --from-literal=admin-token="$AGENTSHIELD_ADMIN_TOKEN"
```

Never commit token values in YAML or Git.

## 3. Build and load the image

```bash
docker build -t agentshield:phase5 .
minikube image load agentshield:phase5
```

For Kind use `kind load docker-image agentshield:phase5`.

## 4. Apply manifests

```bash
kubectl apply -f deployment/kubernetes/persistent-volume-claim.yaml
kubectl apply -f deployment/kubernetes/deployment.yaml
kubectl apply -f deployment/kubernetes/service.yaml
kubectl -n agentshield rollout status deployment/agentshield-api
kubectl -n agentshield get pods,svc,pvc
```

## 5. Access the API

```bash
kubectl -n agentshield port-forward service/agentshield-api 8000:8000
```

Open `http://127.0.0.1:8000/health` and `/docs`.

## Remove the demo

```bash
kubectl delete namespace agentshield
```

Namespace deletion removes the demo Secret and PVC. This starter manifest set is not a production cluster design; validate it in your target local cluster.

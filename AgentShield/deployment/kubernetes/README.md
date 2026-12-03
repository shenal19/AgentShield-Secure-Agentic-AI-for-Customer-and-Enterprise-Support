# Optional Kubernetes Demo (Minikube / Kind)

Kubernetes is an optional final-phase deployment demonstration. Docker Compose remains the primary development and MVP deployment path.

## 1. Build the image
```bash
docker build -t agentshield:phase1 .
```

## 2. Make the image available to the local cluster

For Minikube:
```bash
minikube image load agentshield:phase1
```

For Kind:
```bash
kind load docker-image agentshield:phase1
```

## 3. Apply manifests
```bash
kubectl apply -f deployment/kubernetes/
kubectl -n agentshield rollout status deployment/agentshield-api
kubectl -n agentshield get pods,svc,pvc
```

## 4. Access the API locally
```bash
kubectl -n agentshield port-forward service/agentshield-api 8000:8000
```
Then open `http://127.0.0.1:8000/health` and `/docs`.

## 5. Remove the demo
```bash
kubectl delete namespace agentshield
```

## Notes
- This is a single Deployment, Service and PVC; it is not a production cluster design.
- The default local storage class must support a 1Gi ReadWriteOnce PVC.
- For local Kubernetes, ensure the image is loaded into the cluster before applying manifests.
- No Ingress, external database, secrets, autoscaling or cloud resources are included.
- Confirm the image starts and the volume is writable in your target cluster. Kubernetes manifests are supplied as a starter profile and have not been runtime-tested here.

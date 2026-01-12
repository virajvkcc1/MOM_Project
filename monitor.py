from kubernetes import client, config

class ClusterMonitor:
    def __init__(self):
        config.load_kube_config()
        self.v1 = client.CoreV1Api()
        self.custom_api = client.CustomObjectsApi()

    def get_live_state(self):
        nodes = self.v1.list_node()
        node_stats = {}
        
        try:
            # Metrics API real data CPU/RAM 
            metrics = self.custom_api.list_cluster_custom_object("metrics.k8s.io", "v1beta1", "nodes")
            usage_map = {item['metadata']['name']: item['usage'] for item in metrics['items']}
        except Exception:
            usage_map = {}

        for node in nodes.items:
            name = node.metadata.name
            capacity = node.status.capacity
            
            # Using CPU get real metrix
            cpu_usage = 40.0 # Default value if metrics fail
            if name in usage_map:
                usage_cpu = int(usage_map[name]['cpu'].replace('n', '')) / 1000000
                allocatable_cpu = int(node.status.allocatable['cpu']) * 1000
                cpu_usage = (usage_cpu / allocatable_cpu) * 100

            node_stats[name] = {
                'cpu_util_perc': round(cpu_usage, 2),
                'cost': 1.0 if 'cloud' in name else 2.5,
                'latency_ms': 5 if 'edge' in name else 40
            }
        return node_stats

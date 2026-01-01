from kubernetes import client, config

class ClusterMonitor:
    def __init__(self):
        # MicroK8s configuration 
       # config.load_kube_config(config_file="/var/snap/microk8s/current/credentials/client.config")
        config.load_kube_config()
        self.v1 = client.CoreV1Api()
        self.custom_api = client.CustomObjectsApi()

    def get_live_state(self):
        nodes = self.v1.list_node()
        node_stats = {}
        for node in nodes.items:
            name = node.metadata.name
            # give basic Cost/Latency values ​​according to the type of Node
            node_stats[name] = {
                'cpu_util_perc': 40.0,  # Metrics Server
                'cost': 1.0 if 'cloud' in name else 2.5,
                'latency_ms': 5 if 'edge' in name else 40
            }
        return node_stats

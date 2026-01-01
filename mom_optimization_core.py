import numpy as np
from pymoo.core.problem import Problem
from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.optimize import minimize
from pymoo.util.ref_dirs import get_reference_directions
from kubernetes import client, config

class VMIPlacementProblem(Problem):
    def __init__(self, node_data, n_replicas):
        self.NODE_DATA = node_data
        self.NODE_NAMES = list(node_data.keys())
        self.n_replicas = n_replicas
        # n_obj=3 (Cost, CPU, Latency), n_constr=0 
        super().__init__(n_var=len(self.NODE_NAMES), n_obj=3, n_constr=0, xl=0, xu=1, type_var=int)

    def _evaluate(self, X, out, *args, **kwargs):
        F = np.zeros((X.shape[0], self.n_obj))
        
        for i, x in enumerate(X):
            selected_indices = np.where(x == 1)[0]
            
            # 
            if len(selected_indices) == 0:
                F[i, :] = 1e6
            else:
                nodes = [self.NODE_DATA[self.NODE_NAMES[j]] for j in selected_indices]
                # Objectives: 1. Cost, 2. CPU, 3. Latency
                F[i, 0] = sum(n.get('cost', 1.0) for n in nodes)
                F[i, 1] = max(n.get('cpu', 10.0) for n in nodes)
                F[i, 2] = sum(n.get('latency', 50) for n in nodes) / len(nodes)
        
        out["F"] = F

def run_optimization(n_replicas_required=1):
    try:
        config.load_kube_config()
        v1 = client.CoreV1Api()
        nodes_in_cluster = v1.list_node()
        
        live_data = {}
        for node in nodes_in_cluster.items:
            name = node.metadata.name
        if 'control' in name:
            live_data[name] = {
                'cpu': 5.0, 
                'cost': 0.1,
                #'latency': 5
                'latency':80
            }
        else:
            live_data[name] = {
                    'cpu': 80.0,     
                    'cost': 5.0,     
                    #'latency': 80
                    'latency':5
    
                }
        
        if len(live_data) < 1:
            return {"status": "error", "message": "No nodes found"}

        # 
        problem = VMIPlacementProblem(live_data, n_replicas_required)
        ref_dirs = get_reference_directions("das-dennis", 3, n_partitions=4)
        
        # NSGA-III 
        res = minimize(problem, NSGA3(ref_dirs=ref_dirs), termination=('n_gen', 20), seed=1)
         
        # 
        if res.X is None:
            # 
            selected_nodes = [list(live_data.keys())[0]]
        else:
            X_final = np.atleast_2d(res.X)
            # 
            selected_nodes = []
            for sol in X_final:
                idx = np.where(sol == 1)[0]
                if len(idx) > 0:
                    selected_nodes = [list(live_data.keys())[j] for j in idx]
                    break
            
            if not selected_nodes:
                selected_nodes = [list(live_data.keys())[0]]

        return {
            "status": "success",
            "pareto_solutions": [{"nodes_selected": selected_nodes}]
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}

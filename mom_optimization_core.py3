import numpy as np
from pymoo.core.problem import Problem
from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.optimize import minimize
from pymoo.util.ref_dirs import get_reference_directions

# සරල කළ Problem Class එක
class VMIPlacementProblem(Problem):
    def __init__(self, node_data, n_replicas):
        self.NODE_DATA = node_data
        self.NODE_NAMES = list(node_data.keys())
        self.n_replicas = n_replicas
        super().__init__(n_var=len(self.NODE_NAMES), n_obj=3, n_constr=1, xl=0, xu=1, type_var=int)

    def _evaluate(self, X, out, *args, **kwargs):
        F = np.zeros((X.shape[0], self.n_obj))
        G = np.zeros((X.shape[0], self.n_constr))
        
        for i, x in enumerate(X):
            selected_indices = np.where(x == 1)[0]
            # Constraint: හරියටම අවශ්‍ය Replicas ගණන තිබිය යුතුය
            G[i, 0] = abs(len(selected_indices) - self.n_replicas)
            
            if len(selected_indices) == 0:
                F[i, :] = 1e6 # විසඳුමක් නැතිනම් වැඩි අගයක් ලබා දෙයි
            else:
                # Objectives: Cost, CPU, Latency
                nodes = [self.NODE_DATA[self.NODE_NAMES[j]] for j in selected_indices]
                F[i, 0] = sum(n.get('cost', 1.0) for n in nodes)
                F[i, 1] = max(n.get('cpu_util_perc', 10.0) for n in nodes)
                F[i, 2] = sum(n.get('latency_ms', 50) for n in nodes) / len(nodes)
        
        out["F"], out["G"] = F, G

def run_optimization(n_replicas_required=1):
    # ඔබේ Nodes වල දත්ත (මේවා සජීවීව වෙනස් විය හැක)
    live_data = {
        'mc-control': {'cpu_util_perc': 30, 'cost': 1.0, 'latency_ms': 5},
        'mc-cloud': {'cpu_util_perc': 10, 'cost': 0.5, 'latency_ms': 40},
        'mc-edge': {'cpu_util_perc': 15, 'cost': 2.0, 'latency_ms': 10}
    }
    
    problem = VMIPlacementProblem(live_data, n_replicas_required)
    ref_dirs = get_reference_directions("das-dennis", 3, n_partitions=12)
    
    res = minimize(problem, NSGA3(ref_dirs=ref_dirs), termination=('n_gen', 50), seed=1)
    
    # විසඳුමක් ලැබුණේ දැයි පරීක්ෂාව
    if res.X is None or len(res.X) == 0:
        return {"status": "error", "message": "No optimal solution found by NSGA-III"}
    
    # හොඳම විසඳුම තෝරා ගැනීම
    solutions = []
    # එක් විසඳුමක් පමණක් තිබේ නම් එය list එකක් බවට පත් කරයි
    X_final = res.X if res.X.ndim > 1 else [res.X]
    F_final = res.F if res.F.ndim > 1 else [res.F]

    for i in range(len(X_final)):
        selected_nodes = [list(live_data.keys())[j] for j, val in enumerate(X_final[i]) if val == 1]
        if selected_nodes:
            solutions.append({
                "nodes_selected": selected_nodes,
                "objectives": {"cost": float(F_final[i][0]), "latency": float(F_final[i][2])}
            })

    return {"status": "success", "pareto_solutions": solutions}

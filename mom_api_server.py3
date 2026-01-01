from flask import Flask, request, jsonify
from mom_optimization_core import run_optimization
from executor import execute_deployment # මෙතනින් import වේ

app = Flask(__name__)

@app.route('/api/v1/optimize', methods=['POST'])
def optimize():
    data = request.get_json()
    policy = data.get('policy', 'low_latency')
    vmi_name = data.get('vmi_name', 'mom-test-vmi')

    # NSGA-III ධාවනය
    opt_result = run_optimization(n_replicas_required=1)
    
    if opt_result['status'] == 'success':
        # හොඳම විසඳුම තෝරාගෙන migration එක trigger කරයි
        best_nodes = opt_result['pareto_solutions'][0]['nodes_selected']
        success, logs = execute_deployment(best_nodes, vmi_name)
        
        return jsonify({
            "status": "success" if success else "error",
            "migration_logs": logs,
            "optimization_details": opt_result['pareto_solutions']
        })
    
    return jsonify({"status": "error", "message": "Optimization failed"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)

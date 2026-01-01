from flask import Flask, request, jsonify
import sys

# වැදගත්: ඔබේ Project folder එක path එකට එකතු කිරීම
sys.path.append('/home/ubuntu/MOM_Project')

try:
    from mom_optimization_core import run_optimization
    from executor import execute_deployment
except ImportError as e:
    print(f"CRITICAL IMPORT ERROR: {e}")

app = Flask(__name__)

@app.route('/api/v1/optimize', methods=['POST'])
def optimize():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "No JSON data received"}), 400
            
        vmi_name = data.get('vmi_name', 'mom-test-vmi')
        
        print(f"DEBUG: Running optimization for {vmi_name}...")
        
        # 1. NSGA-III ඇල්ගොරිතමය ධාවනය
        opt_result = run_optimization(n_replicas_required=1)
        
        if opt_result.get('status') == 'success':
            # සාර්ථක විසඳුම් අතරින් පළමුවැන්න තෝරාගැනීම
            best_solution = opt_result['pareto_solutions'][0]
            target_nodes = best_solution['nodes_selected']
            
            print(f"DEBUG: Optimization success. Target nodes: {target_nodes}")
            
            # 2. සැබෑ Migration එක Execute කිරීම
            success, logs = execute_deployment(target_nodes, vmi_name)
            
            return jsonify({
                "status": "success" if success else "error",
                "message": "Migration triggered" if success else "Execution failed",
                "migration_logs": logs,
                "selected_nodes": target_nodes
            })
        else:
            print(f"DEBUG: Optimization failed message: {opt_result.get('message')}")
            return jsonify({
                "status": "error", 
                "message": opt_result.get('message', 'Optimization failed')
            }), 200 # මෙතැන 200 දීමෙන් Flask crash වීම වළකී

    except Exception as e:
        print(f"SERVER ERROR: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    # ඔබගේ Node එකේ IP එක මෙහි නිවැරදි දැයි බලන්න
    app.run(host='0.0.0.0', port=5001, debug=True)

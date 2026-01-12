from kubernetes import client, config
import time
import csv
from datetime import datetime

def execute_deployment(target_nodes, vmi_name):
    try:
        start_time = time.time() # Testing time
        config.load_kube_config()
        custom_api = client.CustomObjectsApi()
        
        if not target_nodes:
            return False, ["No target nodes provided"]

        target_node = target_nodes[0] 
        
        migration_body = {
            "apiVersion": "kubevirt.io/v1",
            "kind": "VirtualMachineInstanceMigration",
            "metadata": {"generateName": f"migrate-{vmi_name}-"},
            "spec": {"vmiName": vmi_name}
        }

        custom_api.create_namespaced_custom_object(
            group="kubevirt.io", version="v1",
            namespace="default", plural="virtualmachineinstancemigrations",
            body=migration_body
        )
        
        end_time = time.time()
        duration = round(end_time - start_time, 4)

        # JSON (CSV)
        with open('migration_results.csv', mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([datetime.now(), vmi_name, target_node, duration])

        return True, {
            "log": f"SUCCESS: Migration triggered for {vmi_name} to {target_node}",
            "migration_duration_sec": duration,
            "timestamp": str(datetime.now())
        }
        
    except Exception as e:
        return False, [f"ERROR: Migration failed: {str(e)}"]

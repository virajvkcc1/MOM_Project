from kubernetes import client, config

def execute_deployment(target_nodes, vmi_name):
    """
    KubeVirt හරහා සැබෑ VMI Migration එකක් සිදු කරයි.
    """
    try:
        config.load_kube_config()
        custom_api = client.CustomObjectsApi()
        
        if not target_nodes:
            return False, ["No target nodes provided"]

        #
        target_node = target_nodes[0] 
        
        # Migration සඳහා අවශ්‍ය දත්ත (CRD Object)
        migration_body = {
            "apiVersion": "kubevirt.io/v1",
            "kind": "VirtualMachineInstanceMigration",
            "metadata": {"generateName": f"migrate-{vmi_name}-"},
            "spec": {"vmiName": vmi_name}
        }

        # KubeVirt Migration 
        custom_api.create_namespaced_custom_object(
            group="kubevirt.io", version="v1",
            namespace="default", plural="virtualmachineinstancemigrations",
            body=migration_body
        )
        return True, [f"SUCCESS: Migration triggered for {vmi_name} to {target_node}"]
        
    except Exception as e:
        return False, [f"ERROR: Migration failed: {str(e)}"]

"""
Pulumi program: oci-object-storage

Creates an OCI Object Storage bucket. The Object Storage namespace is resolved
dynamically. The compartment_id defaults to the tenancy root compartment and
can be overridden via stack config.
"""

import pulumi
import pulumi_oci as oci

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

config = pulumi.Config()
oci_config = pulumi.Config("oci")

# Use compartment_id from config if provided, otherwise fall back to the
# tenancy OCID (root compartment).
tenancy_ocid = oci_config.require("tenancyOcid")
compartment_id = config.get("compartmentId") or tenancy_ocid

# ---------------------------------------------------------------------------
# Resolve the Object Storage namespace for this tenancy (read-only invoke).
# ---------------------------------------------------------------------------

namespace_result = oci.objectstorage.get_namespace(
    compartment_id=compartment_id,
)

# ---------------------------------------------------------------------------
# OCI Object Storage bucket
# ---------------------------------------------------------------------------

bucket = oci.objectstorage.Bucket(
    "oci-bucket",
    compartment_id=compartment_id,
    namespace=namespace_result.namespace,
    # Standard storage tier; private access only (default).
    storage_tier="Standard",
    access_type="NoPublicAccess",
    # Versioning disabled by default; set to "Enabled" to protect objects.
    versioning="Disabled",
    freeform_tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
    },
)

# ---------------------------------------------------------------------------
# Stack outputs
# ---------------------------------------------------------------------------

pulumi.export("bucket_name", bucket.name)
pulumi.export("bucket_namespace", bucket.namespace)
pulumi.export("compartment_id", bucket.compartment_id)
pulumi.export("storage_tier", bucket.storage_tier)

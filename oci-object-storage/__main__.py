"""
Pulumi program: oci-object-storage

Provisions an OCI Object Storage bucket.
Credentials are sourced from the 'oci/credentials' ESC environment linked to
this stack — no secrets are stored in code or stack config.

Configuration:
  compartment_ocid  (optional) OCID of the compartment to create the bucket in.
                    Defaults to the tenancy root compartment (oci:tenancyOcid).
  storage_tier      (optional) Standard | Archive. Defaults to Standard.
  versioning        (optional) Enabled | Disabled. Defaults to Disabled.
"""

import pulumi
import pulumi_oci as oci

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

config = pulumi.Config()
oci_config = pulumi.Config("oci")

# Use an explicit compartment OCID if provided; fall back to the tenancy root.
compartment_id: str = config.get("compartmentOcid") or oci_config.require("tenancyOcid")

storage_tier: str = config.get("storageTier") or "Standard"
versioning: str = config.get("versioning") or "Disabled"

# ---------------------------------------------------------------------------
# Object Storage namespace (one per tenancy, looked up at deploy time)
# ---------------------------------------------------------------------------

namespace_data = oci.objectstorage.get_namespace(compartment_id=compartment_id)

# ---------------------------------------------------------------------------
# Bucket
# ---------------------------------------------------------------------------

bucket = oci.objectstorage.Bucket(
    "demo-bucket",
    compartment_id=compartment_id,
    namespace=namespace_data.namespace,
    # storage_tier and versioning are immutable after creation, so they are
    # intentionally driven by stack config to support different tiers per env.
    storage_tier=storage_tier,
    versioning=versioning,
    # Block all public access by default.
    access_type="NoPublicAccess",
    freeform_tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
    },
)

# ---------------------------------------------------------------------------
# Stack outputs
# ---------------------------------------------------------------------------

pulumi.export("namespace", namespace_data.namespace)
pulumi.export("bucket_name", bucket.name)
pulumi.export("compartment_id", bucket.compartment_id)
pulumi.export("storage_tier", bucket.storage_tier)
pulumi.export("versioning", bucket.versioning)

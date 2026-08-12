"""
Pulumi program: oci-object-storage

Provisions OCI Object Storage buckets.
Credentials are sourced from the 'oci/credentials' ESC environment linked to
this stack — no secrets are stored in code or stack config.

Configuration:
  compartmentOcid  (optional) OCID of the default compartment. Defaults to
                   the tenancy root compartment (oci:tenancyOcid).
  storageTier      (optional) Standard | Archive. Defaults to Standard.
  versioning       (optional) Enabled | Disabled. Defaults to Disabled.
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

# windows_compute compartment (looked up via OCI CLI, stored as a constant).
WINDOWS_COMPUTE_COMPARTMENT_ID = (
    "ocid1.compartment.oc1..aaaaaaaatz4a5kpkvbaz3ki7t26rxgqha2r6htg7k7wj7ucwxqc62vyc4wua"
)

# ---------------------------------------------------------------------------
# Object Storage namespace (one per tenancy, looked up at deploy time)
# ---------------------------------------------------------------------------

namespace_data = oci.objectstorage.get_namespace(compartment_id=compartment_id)

# ---------------------------------------------------------------------------
# Bucket 1: default compartment (tenancy root unless overridden by config)
# ---------------------------------------------------------------------------

bucket = oci.objectstorage.Bucket(
    "demo-bucket",
    compartment_id=compartment_id,
    namespace=namespace_data.namespace,
    # storage_tier and versioning are immutable after creation.
    storage_tier=storage_tier,
    versioning=versioning,
    access_type="NoPublicAccess",
    freeform_tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
    },
)

# ---------------------------------------------------------------------------
# Bucket 2: windows_compute compartment
# ---------------------------------------------------------------------------

windows_bucket = oci.objectstorage.Bucket(
    "windows-compute-bucket",
    compartment_id=WINDOWS_COMPUTE_COMPARTMENT_ID,
    namespace=namespace_data.namespace,
    storage_tier="Standard",
    versioning="Disabled",
    access_type="NoPublicAccess",
    freeform_tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
        "Compartment": "windows_compute",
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
pulumi.export("windows_compute_bucket_name", windows_bucket.name)
pulumi.export("windows_compute_compartment_id", windows_bucket.compartment_id)

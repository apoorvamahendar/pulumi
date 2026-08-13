"""
Pulumi program: oci-object-storage

Manages OCI Object Storage buckets across two API keys:
  - Primary provider  : oci-1/oci-1 (User A, Key 3)
  - Secondary provider: oci/credentials → oci-secondary:* (User B)
"""

import pulumi
import pulumi_oci as oci

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

oci_config = pulumi.Config("oci")
oci_secondary_config = pulumi.Config("oci-secondary")

# Root (tenancy) compartment OCID.
tenancy_ocid = oci_config.require("tenancyOcid")

# Compartment used by the windows_compute bucket.
windows_compartment_id = (
    "ocid1.compartment.oc1..aaaaaaaatz4a5kpkvbaz3ki7t26rxgqha2r6htg7k7wj7ucwxqc62vyc4wua"
)

# ---------------------------------------------------------------------------
# Secondary OCI provider (User B credentials from oci/credentials env)
# ---------------------------------------------------------------------------

secondary_provider = oci.Provider(
    "secondary-provider",
    tenancy_ocid=oci_secondary_config.require("tenancyOcid"),
    user_ocid=oci_secondary_config.require("userOcid"),
    fingerprint=oci_secondary_config.require_secret("fingerprint"),
    private_key=oci_secondary_config.require_secret("privateKey"),
    region=oci_secondary_config.require("region"),
)

# ---------------------------------------------------------------------------
# Resolve the Object Storage namespace (read-only, uses primary provider).
# ---------------------------------------------------------------------------

namespace_result = oci.objectstorage.get_namespace(
    compartment_id=tenancy_ocid,
)

# ---------------------------------------------------------------------------
# Existing bucket 1: demo-bucket (primary provider, root compartment)
# ---------------------------------------------------------------------------

demo_bucket = oci.objectstorage.Bucket(
    "demo-bucket",
    compartment_id=tenancy_ocid,
    namespace=namespace_result.namespace,
    storage_tier="Standard",
    access_type="NoPublicAccess",
    versioning="Disabled",
    freeform_tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
    },
)

# ---------------------------------------------------------------------------
# Existing bucket 2: windows-compute-bucket (primary provider, windows
# compartment)
# ---------------------------------------------------------------------------

windows_compute_bucket = oci.objectstorage.Bucket(
    "windows-compute-bucket",
    compartment_id=windows_compartment_id,
    namespace=namespace_result.namespace,
    storage_tier="Standard",
    access_type="NoPublicAccess",
    versioning="Disabled",
    freeform_tags={
        "ManagedBy": "Pulumi",
        "Compartment": "windows_compute",
        "Environment": pulumi.get_stack(),
    },
)

# ---------------------------------------------------------------------------
# Existing bucket 3: secondary-key-bucket (secondary provider, User B)
# ---------------------------------------------------------------------------

secondary_key_bucket = oci.objectstorage.Bucket(
    "secondary-key-bucket",
    compartment_id=tenancy_ocid,
    namespace=namespace_result.namespace,
    storage_tier="Standard",
    access_type="NoPublicAccess",
    versioning="Disabled",
    freeform_tags={
        "ManagedBy": "Pulumi",
        "ApiKey": "secondary",
        "Environment": pulumi.get_stack(),
    },
    opts=pulumi.ResourceOptions(provider=secondary_provider),
)

# ---------------------------------------------------------------------------
# New bucket: oci-bucket (primary provider, Key 3 via oci-1/oci-1)
# ---------------------------------------------------------------------------

oci_bucket = oci.objectstorage.Bucket(
    "oci-bucket",
    compartment_id=tenancy_ocid,
    namespace=namespace_result.namespace,
    storage_tier="Standard",
    access_type="NoPublicAccess",
    versioning="Disabled",
    freeform_tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
    },
)

# ---------------------------------------------------------------------------
# Stack outputs
# ---------------------------------------------------------------------------

pulumi.export("bucket_name", oci_bucket.name)
pulumi.export("bucket_namespace", oci_bucket.namespace)
pulumi.export("namespace", namespace_result.namespace)
pulumi.export("demo_bucket_name", demo_bucket.name)
pulumi.export("windows_compute_bucket_name", windows_compute_bucket.name)
pulumi.export("windows_compute_compartment_id", windows_compute_bucket.compartment_id)
pulumi.export("secondary_bucket_name", secondary_key_bucket.name)
pulumi.export("secondary_bucket_compartment_id", secondary_key_bucket.compartment_id)
pulumi.export("versioning", "Disabled")

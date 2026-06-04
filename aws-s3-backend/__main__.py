"""
Pulumi program: aws-s3-backend

Creates two S3 buckets (demo-bucket and bucket-testing-11), with state
stored in Pulumi Cloud.
"""

import pulumi
import pulumi_aws as aws

# ---------------------------------------------------------------------------
# AWS provider — region is inherited from the AWS_DEFAULT_REGION env var or
# the aws:region stack config value.
# ---------------------------------------------------------------------------

config = pulumi.Config("aws")
region = config.get("region") or "us-east-1"

# ---------------------------------------------------------------------------
# demo-bucket: auto-named to avoid global S3 name collisions.
# ---------------------------------------------------------------------------

demo_bucket = aws.s3.Bucket(
    "demo-bucket",
    tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
    },
)

demo_bucket_public_access_block = aws.s3.BucketPublicAccessBlock(
    "demo-bucket-public-access-block",
    bucket=demo_bucket.id,
    block_public_acls=True,
    block_public_policy=True,
    ignore_public_acls=True,
    restrict_public_buckets=True,
)

# ---------------------------------------------------------------------------
# bucket-testing-11: auto-named (Pulumi appends a unique suffix) since the
# plain name "bucket-testing-11" is taken in the global S3 namespace.
# ---------------------------------------------------------------------------

bucket_testing_11 = aws.s3.Bucket(
    "bucket-testing-11",
    tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
    },
)

bucket_testing_11_public_access_block = aws.s3.BucketPublicAccessBlock(
    "bucket-testing-11-public-access-block",
    bucket=bucket_testing_11.id,
    block_public_acls=True,
    block_public_policy=True,
    ignore_public_acls=True,
    restrict_public_buckets=True,
)

# ---------------------------------------------------------------------------
# Stack outputs
# ---------------------------------------------------------------------------

pulumi.export("demo_bucket_name", demo_bucket.id)
pulumi.export("demo_bucket_arn", demo_bucket.arn)
pulumi.export("bucket_testing_11_name", bucket_testing_11.id)
pulumi.export("bucket_testing_11_arn", bucket_testing_11.arn)

"""
Pulumi program: aws-s3-backend

Demonstrates using an S3 bucket as the Pulumi remote state backend.
State files are written to s3://bucket-testing-10 instead of Pulumi Cloud.

Usage (first time):
    export PULUMI_CONFIG_PASSPHRASE="<your-passphrase>"
    pulumi stack init dev
    pulumi up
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
# Demo resource: a simple S3 bucket that proves the stack deploys correctly
# and that state is persisted in the remote S3 backend.
# ---------------------------------------------------------------------------

demo_bucket = aws.s3.BucketV2(
    "demo-bucket",
    tags={
        "ManagedBy": "Pulumi",
        "BackendBucket": "bucket-testing-10",
        "Environment": pulumi.get_stack(),
    },
)

# Block all public access on the demo bucket.
demo_bucket_public_access_block = aws.s3.BucketPublicAccessBlock(
    "demo-bucket-public-access-block",
    bucket=demo_bucket.id,
    block_public_acls=True,
    block_public_policy=True,
    ignore_public_acls=True,
    restrict_public_buckets=True,
)

# ---------------------------------------------------------------------------
# bucket-testing-11: explicitly named bucket as requested.
# ---------------------------------------------------------------------------

bucket_testing_11 = aws.s3.BucketV2(
    "bucket-testing-11",
    bucket="bucket-testing-11",
    tags={
        "ManagedBy": "Pulumi",
        "Environment": pulumi.get_stack(),
    },
)

# Block all public access on bucket-testing-11.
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
pulumi.export("state_backend", "s3://bucket-testing-10?region=us-east-1")

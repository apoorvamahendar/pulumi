# aws-s3-backend

A Pulumi Python project that demonstrates storing Pulumi state in an **S3 remote backend** instead of Pulumi Cloud.

State is stored in `s3://bucket-testing-10` (us-east-1). The project deploys a demo S3 bucket to confirm the setup works end-to-end.

## Architecture

```
bucket-testing-10 (us-east-1)
└── .pulumi/
    └── stacks/
        └── aws-s3-backend/
            └── dev.json   ← Pulumi state file
```

## Prerequisites

- AWS credentials with access to `bucket-testing-10` and permission to create S3 buckets.
- Pulumi CLI installed.
- Python 3.8+.

## Getting Started

### 1. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Set required environment variables

```bash
# AWS credentials (or use aws configure / AWS_PROFILE)
export AWS_ACCESS_KEY_ID="..."
export AWS_SECRET_ACCESS_KEY="..."
export AWS_DEFAULT_REGION="ap-south-1"

# Passphrase used to encrypt secrets in the state file
export PULUMI_CONFIG_PASSPHRASE="<your-passphrase>"
```

> The `Pulumi.dev.yaml` was initialized with `PULUMI_CONFIG_PASSPHRASE="pulumi-s3-state-dev"`.
> Change the passphrase by running `pulumi stack change-secrets-provider` after first deployment.

### 3. Select the stack

```bash
# The stack state is already seeded in S3; select it:
pulumi stack select dev
```

### 4. Preview and deploy

```bash
pulumi preview
pulumi up
```

### 5. Verify state in S3

```bash
aws s3 ls s3://bucket-testing-10 --recursive
```

## Configuration

| Key          | Description             | Default       |
|--------------|-------------------------|---------------|
| `aws:region` | AWS region for resources | `ap-south-1`  |

## Outputs

| Output             | Description                      |
|--------------------|----------------------------------|
| `demo_bucket_name` | Auto-named demo S3 bucket ID     |
| `demo_bucket_arn`  | ARN of the demo S3 bucket        |
| `state_backend`    | S3 URL where state is stored     |

## Tear down

```bash
pulumi destroy
pulumi stack rm dev
```

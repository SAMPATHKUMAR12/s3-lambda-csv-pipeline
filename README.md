# S3 → Lambda CSV Pipeline

![CI](https://github.com/SAMPATHKUMAR12/s3-lambda-csv-pipeline/actions/workflows/ci.yml/badge.svg)
![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC?logo=terraform)
![AWS](https://img.shields.io/badge/AWS-Serverless-FF9900?logo=amazonaws)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python)

An **event-driven, serverless ETL pipeline** on AWS, fully provisioned with **Terraform**.

Upload a CSV → a Python Lambda validates and cleans it → JSON lands in an output bucket → you get an email.
No servers, no manual steps, near-zero cost.

## Architecture

```mermaid
flowchart LR
    U[User uploads CSV] --> A[(S3 input bucket<br/>raw/*.csv)]
    A -- ObjectCreated event --> L[Lambda<br/>Python 3.13]
    L -- cleaned JSON --> B[(S3 output bucket<br/>processed/date/*.json)]
    L -- success / failure --> S[SNS topic]
    C[CloudWatch alarm<br/>Lambda errors] --> S
    S --> E[Email]
```

## What the Lambda does

| Input problem | Result |
|---|---|
| Messy headers (` Order ID `) | Normalised to `order_id` |
| Extra whitespace in values | Trimmed |
| Empty rows | Removed |
| Duplicate rows | Removed |
| Missing required columns | Fails fast + failure email |

Output is partitioned by date: `processed/YYYY-MM-DD/<file>.json`

**Example:** `sales.csv` → 7 rows in, 2 empty removed, 1 duplicate removed, **4 rows out**.

## Tech stack

**Infrastructure:** Terraform · AWS S3 · Lambda · IAM · SNS · CloudWatch
**Code:** Python 3.13 · boto3 · pytest
**CI/CD:** GitHub Actions

## Key design decisions

- **Two separate buckets**: the Lambda's output can never re-trigger it (no infinite loop)
- **Least-privilege IAM**: read-only on input, write-only on output, publish to one SNS topic only
- **No automatic retries**: bad data won't fix itself; avoids duplicate failure alerts
- **Defence-in-depth alerting**: the code reports its own errors, and a CloudWatch alarm catches crashes the code can't (timeouts, out-of-memory)
- **Secure buckets**: encryption at rest, versioning, all public access blocked
- **Config via environment variables**: required columns, bucket names and topic are set by Terraform, not hardcoded
- **CI without cloud credentials**: `fmt`, `validate` and unit tests run on every PR with no AWS secrets stored in GitHub

## Repository structure

```
├── .github/workflows/ci.yml    # CI: Terraform checks + unit tests
├── lambda/handler.py           # CSV cleaning logic
├── tests/test_handler.py       # Unit tests
├── sample-data/                # Example good and bad CSVs
└── terraform/
    ├── providers.tf            # AWS + archive providers, default tags
    ├── variables.tf
    ├── s3.tf                   # Input/output buckets (for_each)
    ├── iam.tf                  # Least-privilege Lambda role
    ├── lambda.tf               # Function, trigger, permissions
    ├── sns.tf                  # Notification topic + email subscription
    ├── monitoring.tf           # CloudWatch error alarm
    └── outputs.tf
```

## Getting started

### Prerequisites
- AWS account + AWS CLI configured (`aws configure`)
- Terraform >= 1.6
- Python >= 3.12 (for running tests)

### Deploy
```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars   # set your email
terraform init
terraform apply
```
Confirm the SNS subscription email from AWS.

### Test
```bash
INPUT=$(terraform output -raw input_bucket_name)
aws s3 cp ../sample-data/sales.csv s3://$INPUT/raw/sales.csv   # success email
aws s3 cp ../sample-data/bad.csv   s3://$INPUT/raw/bad.csv     # failure email + alarm
```

### Run unit tests
```bash
pip install boto3 pytest
pytest -v
```

### Clean up
```bash
terraform destroy
```

## Screenshots

**Success notification**
![Success email](docs/success-email.png)


**CI checks on a pull request**
![CI checks](docs/ci-checks.png)

## Possible improvements

- Remote Terraform state in S3 with state locking
- `terraform plan` in CI using GitHub OIDC (no stored AWS keys)
- Parquet output + Glue crawler + Athena for SQL queries
- SQS dead-letter queue for failed events
- Split into reusable Terraform modules for multiple environments
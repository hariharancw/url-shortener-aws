# 🔗 Serverless URL Shortener — AWS

A fully serverless URL shortener built on AWS, provisioned entirely with Terraform and deployed automatically via a GitHub Actions CI/CD pipeline. Built to run 100% within the AWS Free Tier.

**Live demo:** http://url-shortener-frontend-d20d0c02.s3-website.ap-south-1.amazonaws.com

![AWS](https://img.shields.io/badge/AWS-Serverless-orange?logo=amazonaws)
![Terraform](https://img.shields.io/badge/Terraform-IaC-844FBA?logo=terraform)
![GitHub Actions](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?logo=githubactions)
![Python](https://img.shields.io/badge/Lambda-Python%203.11-3776AB?logo=python)

---

## Overview

Paste a long URL into the web app, get back a short code, and visiting the short link redirects to the original URL — the same pattern behind services like bit.ly, built from scratch on AWS-native infrastructure.

Input:  https://www.amazon.in/products/electronics/mobile/samsung?ref=homepage
Output: https://xxxxxxxx.execute-api.ap-south-1.amazonaws.com/abc123

## Architecture

Browser --> S3 (Static Website) --> API Gateway --> Lambda (Python)
Lambda writes to/reads from DynamoDB (short_code -> URL map)
Lambda also logs to CloudWatch, which triggers SNS email alerts on errors

**Flow:** User opens the S3-hosted page → pastes a URL → API Gateway routes the request to Lambda → Lambda generates a short code and writes it to DynamoDB → short URL is returned. Visiting the short URL triggers Lambda to look up the code in DynamoDB and issue a 301 redirect to the original URL.

## Tech Stack

| Layer | Service | Purpose |
|---|---|---|
| Frontend | Amazon S3 | Static website hosting for the HTML/JS UI |
| API | API Gateway (HTTP API) | Public REST endpoint, routes to Lambda |
| Compute | AWS Lambda (Python 3.11) | Generates short codes, handles redirects |
| Database | DynamoDB | Stores short_code to original_url mappings |
| Monitoring | CloudWatch | Logs every request, alarms on Lambda errors |
| Alerting | SNS | Email notification on error alarms |
| IaC | Terraform | Provisions all AWS infrastructure, with S3 remote state backend |
| CI/CD | GitHub Actions | Auto-deploys on every push to main |

## Project Structure

url-shortener-aws/
- lambda/handler.py — Lambda function, create + redirect logic
- terraform/main.tf — all AWS resources
- terraform/variables.tf — configurable inputs
- terraform/outputs.tf — API URL + S3 website URL
- terraform/backend.tf — S3 remote state backend config
- .github/workflows/deploy.yml — CI/CD pipeline definition
- index.html — frontend UI
- .gitignore

## Getting Started

### Prerequisites
- AWS account (Free Tier eligible)
- Terraform >= 1.x
- AWS CLI, configured (aws configure)
- Python 3.11, Git

### Deploy

git clone https://github.com/hariharancw/url-shortener-aws.git
cd url-shortener-aws/terraform
terraform init
terraform plan
terraform apply

Grab the outputs:

terraform output
# api_url         = "https://xxxxxxxx.execute-api.ap-south-1.amazonaws.com"
# s3_website_url  = "url-shortener-frontend-xxxx.s3-website.ap-south-1.amazonaws.com"

Update index.html with your api_url, then upload it:

cd ..
BUCKET=$(cd terraform && terraform output -raw s3_website_url | cut -d'.' -f1)
aws s3 cp index.html s3://$BUCKET/index.html

Open the s3_website_url in your browser.

### Test the API directly

curl -X POST https://YOUR_API_URL/shorten -H "Content-Type: application/json" -d '{"url": "https://www.google.com"}'
curl -L https://YOUR_API_URL/abc123

## CI/CD Pipeline

Every push to main triggers .github/workflows/deploy.yml, which:
1. Checks out the code
2. Authenticates to AWS using repo secrets (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
3. Runs terraform init against the shared S3 remote state backend
4. Runs terraform apply -auto-approve to sync infrastructure with the latest code

Using a remote (S3) state backend, rather than local state, was a deliberate fix: it ensures GitHub Actions and any local developer machine are always working from the same source of truth, avoiding "resource already exists" conflicts when both CI and a human run Terraform against the same infrastructure.

## Monitoring & Alerting

- CloudWatch Logs — every Lambda invocation is logged at /aws/lambda/url-shortener
- CloudWatch Alarm — triggers when Lambda errors exceed 0 in a 5-minute window
- SNS Topic — sends an email notification when the alarm fires

## Cost

Every service used stays within AWS Free Tier limits (S3, Lambda, API Gateway, DynamoDB, CloudWatch, SNS all included). Estimated cost for typical personal/portfolio use: $0.00/month.

## Cleanup

cd terraform
terraform destroy

Deletes all AWS resources. Code remains safe in this repository — redeploy anytime with terraform apply.

## Possible Improvements

- DynamoDB-based Terraform state locking to prevent concurrent-apply conflicts
- Custom domain via Route 53 + CloudFront (HTTPS for the frontend)
- Click analytics per short URL
- Rate limiting on the /shorten endpoint
- Custom/vanity short codes instead of random 6-character strings

---

Built as a hands-on DevOps portfolio project to demonstrate Infrastructure as Code, serverless architecture, and CI/CD automation on AWS.


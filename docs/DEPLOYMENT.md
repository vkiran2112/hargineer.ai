# AWS Deployment Guide - Hargineer.AI

## Overview

This guide explains how to deploy Hargineer.AI to AWS using infrastructure-as-code (AWS CDK).

**Architecture**: ECS Fargate + RDS PostgreSQL + ElastiCache Redis + Application Load Balancer

**Estimated Monthly Cost**:
- **Development**: ~$50-80/month
- **Production**: ~$200-300/month (with auto-scaling, multi-AZ)

---

## Prerequisites

### Required Tools

1. **AWS CLI** (v2.x)
   ```bash
   aws --version
   ```

2. **AWS CDK** (v2.x)
   ```bash
   npm install -g aws-cdk
   cdk --version
   ```

3. **Docker** (for building container images)
   ```bash
   docker --version
   ```

4. **Node.js** (18.x or later, for CDK)
   ```bash
   node --version
   ```

### AWS Account Setup

1. **Create AWS Account** (if you don't have one)
   - Visit: https://aws.amazon.com/
   - Sign up for free tier (12 months free for eligible services)

2. **Configure AWS CLI**
   ```bash
   aws configure
   ```
   
   You'll need:
   - AWS Access Key ID
   - AWS Secret Access Key
   - Default region (e.g., `us-east-1`)

3. **Bootstrap CDK** (one-time per account/region)
   ```bash
   cd infrastructure
   cdk bootstrap
   ```

---

## Deployment Steps

### Step 1: Install Dependencies

```bash
# Install CDK dependencies
cd infrastructure
npm install

# Install Python dependencies (for Lambda functions if any)
cd ../backend
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

Create `.env` file in `backend/`:

```bash
# Development
ENVIRONMENT=dev
DATABASE_URL=postgresql://hargineer:password@localhost:5432/hargineer
REDIS_URL=redis://localhost:6379
ANTHROPIC_API_KEY=your_api_key_here
SECRET_KEY=your_secret_key_here
```

**Note**: In production, DATABASE_URL and REDIS_URL are automatically populated by CDK from AWS resources.

### Step 3: Review Infrastructure Code

```bash
cd infrastructure
cdk diff HargineerDevStack
```

This shows what AWS resources will be created.

### Step 4: Deploy to Development

```bash
cdk deploy HargineerDevStack
```

**What this creates**:
- VPC with public/private/isolated subnets
- RDS PostgreSQL database (t3.micro, 20GB)
- ElastiCache Redis cluster (t3.micro)
- ECS Fargate cluster
- Application Load Balancer
- CloudWatch log groups
- Security groups for all resources

**Deployment time**: ~15-20 minutes (first time)

### Step 5: Verify Deployment

After deployment completes, CDK outputs the Load Balancer DNS:

```bash
# Example output:
Outputs:
HargineerDevStack.LoadBalancerDNS = hargineer-dev-alb-xxxxx.us-east-1.elb.amazonaws.com
HargineerDevStack.DatabaseEndpoint = hargineer-dev-db.xxxxx.us-east-1.rds.amazonaws.com
HargineerDevStack.RedisEndpoint = hargineer-dev-redis.xxxxx.cache.amazonaws.com
```

Test the deployment:

```bash
# Health check
curl http://<LoadBalancerDNS>/api/health

# Expected response:
{
  "status": "healthy",
  "timestamp": "2025-01-15T10:30:00Z",
  "version": "0.1.0",
  "personas_loaded": 3
}
```

### Step 6: Run Database Migrations

```bash
# SSH into ECS task or run locally pointing to RDS
export DATABASE_URL=<from CDK output>
cd backend
alembic upgrade head
```

### Step 7: Deploy to Production

```bash
cd infrastructure
cdk deploy HargineerProdStack
```

**Production differences**:
- RDS: t3.small (multi-AZ for HA)
- Redis: t3.small
- ECS: 2-10 tasks with auto-scaling
- 7-day database backups
- Deletion protection enabled

---

## Post-Deployment Configuration

### 1. Set Up Domain Name (Optional)

If you have a domain (e.g., `app.hargineer.ai`):

1. **Create Route 53 hosted zone**
   ```bash
   aws route53 create-hosted-zone --name hargineer.ai
   ```

2. **Update CDK stack** to add ACM certificate and Route 53 alias
   - See: `infrastructure/lib/hargineer-stack.ts`
   - Uncomment domain configuration section

3. **Redeploy**
   ```bash
   cdk deploy HargineerProdStack
   ```

### 2. Configure Secrets

Store sensitive values in AWS Secrets Manager:

```bash
# Anthropic API key
aws secretsmanager create-secret \
  --name hargineer-prod-anthropic-key \
  --secret-string "your_api_key_here"

# JWT secret key
aws secretsmanager create-secret \
  --name hargineer-prod-jwt-secret \
  --secret-string "$(openssl rand -hex 32)"
```

Update ECS task definition to inject these secrets.

### 3. Set Up Monitoring

**CloudWatch Dashboards**:
```bash
# Create dashboard
aws cloudwatch put-dashboard \
  --dashboard-name Hargineer-Prod \
  --dashboard-body file://monitoring/dashboard.json
```

**Alarms**:
```bash
# High CPU alarm
aws cloudwatch put-metric-alarm \
  --alarm-name hargineer-prod-high-cpu \
  --alarm-description "Alert when CPU exceeds 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/ECS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold
```

---

## CI/CD Pipeline (GitHub Actions)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to AWS

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      
      - name: Install CDK
        run: npm install -g aws-cdk
      
      - name: Deploy to dev
        run: |
          cd infrastructure
          npm install
          cdk deploy HargineerDevStack --require-approval never
```

---

## Cost Optimization

### Development Environment

**Current monthly cost**: ~$50-80

**How to reduce**:
1. **Stop when not in use**:
   ```bash
   # Scale ECS to 0
   aws ecs update-service \
     --cluster hargineer-dev \
     --service hargineer-dev-backend \
     --desired-count 0
   
   # Stop RDS
   aws rds stop-db-instance --db-instance-identifier hargineer-dev-db
   ```

2. **Use smaller instance types**:
   - RDS: t3.micro → t4g.micro (ARM, cheaper)
   - Redis: t3.micro → t4g.micro

3. **Delete when not needed**:
   ```bash
   cdk destroy HargineerDevStack
   ```

### Production Environment

**Current monthly cost**: ~$200-300

**Optimization strategies**:
1. **Reserved Instances** (1-year commitment = 40% savings)
2. **Savings Plans** for ECS Fargate
3. **Right-size instances** based on actual usage
4. **Use Aurora Serverless** instead of RDS (scales to zero)

---

## Scaling Configuration

### Horizontal Scaling (ECS)

**Auto-scaling already configured** in production stack:
- Min: 2 tasks
- Max: 10 tasks
- Triggers: CPU >70%, Memory >80%

**Manual scaling**:
```bash
aws ecs update-service \
  --cluster hargineer-prod \
  --service hargineer-prod-backend \
  --desired-count 5
```

### Vertical Scaling (RDS)

**Upgrade instance type**:
```bash
aws rds modify-db-instance \
  --db-instance-identifier hargineer-prod-db \
  --db-instance-class db.t3.medium \
  --apply-immediately
```

---

## Troubleshooting

### Issue: ECS tasks failing to start

**Check logs**:
```bash
aws logs tail /hargineer/prod/backend --follow
```

**Common causes**:
- Database connection failure → Check security groups
- Missing environment variables → Check task definition
- Docker image issues → Rebuild and push

### Issue: Database connection timeout

**Check security group rules**:
```bash
aws ec2 describe-security-groups \
  --group-ids <db-security-group-id>
```

**Ensure**:
- ECS security group can reach DB security group on port 5432
- DB is in private subnet, ECS has route to it

### Issue: High costs

**Identify expensive resources**:
```bash
aws ce get-cost-and-usage \
  --time-period Start=2025-01-01,End=2025-01-31 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by Type=SERVICE
```

**Top cost drivers**:
1. NAT Gateway (~$32/month) → Use VPC endpoints instead
2. RDS Multi-AZ → Disable in dev
3. ECS Fargate → Right-size CPU/memory

---

## Disaster Recovery

### Backup Strategy

**RDS Automated Backups**:
- Production: 7 days
- Development: 1 day

**Manual snapshot**:
```bash
aws rds create-db-snapshot \
  --db-instance-identifier hargineer-prod-db \
  --db-snapshot-identifier hargineer-manual-snapshot-$(date +%Y%m%d)
```

### Restore from Backup

```bash
# Restore RDS from snapshot
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier hargineer-prod-db-restored \
  --db-snapshot-identifier <snapshot-id>
```

### Blue-Green Deployment

For zero-downtime updates:

1. Deploy new version as separate ECS service
2. Update ALB target group to new service
3. Monitor health
4. Decommission old service

---

## Security Checklist

- [ ] Database credentials in Secrets Manager (not hardcoded)
- [ ] RDS in private subnet (no public access)
- [ ] Redis in private subnet
- [ ] Security groups follow principle of least privilege
- [ ] TLS/SSL enabled for ALB
- [ ] CloudWatch logging enabled
- [ ] Regular security patches applied
- [ ] Multi-factor authentication on AWS account
- [ ] IAM roles follow least privilege principle

---

## Next Steps

1. **Set up custom domain** with Route 53 + ACM certificate
2. **Enable AWS WAF** for DDoS protection
3. **Configure CloudFront CDN** for frontend assets
4. **Set up GuardDuty** for threat detection
5. **Enable AWS Backup** for automated backups
6. **Create runbook** for common operational tasks

---

## Support

**AWS Resources**:
- Documentation: https://docs.aws.amazon.com/
- Support Center: https://console.aws.amazon.com/support/
- Free tier: https://aws.amazon.com/free/

**CDK Resources**:
- Examples: https://github.com/aws-samples/aws-cdk-examples
- API Reference: https://docs.aws.amazon.com/cdk/api/v2/

**Hargineer.AI**:
- Internal docs: `/docs/`
- Architecture: `/docs/ARCHITECTURE.md`
- Issues: Track deployment issues in project management tool

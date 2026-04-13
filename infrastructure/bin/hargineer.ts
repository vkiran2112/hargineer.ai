#!/usr/bin/env node
/**
 * Hargineer.AI AWS CDK App
 * Defines infrastructure for deploying to AWS
 */

import 'source-map-support/register';
import * as cdk from 'aws-cdk-lib';
import { HargineerStack } from '../lib/hargineer-stack';

const app = new cdk.App();

// Development environment
new HargineerStack(app, 'HargineerDevStack', {
  env: {
    account: process.env.CDK_DEFAULT_ACCOUNT,
    region: process.env.CDK_DEFAULT_REGION || 'us-east-1',
  },
  environmentName: 'dev',
  tags: {
    Environment: 'dev',
    Project: 'Hargineer.AI',
    ManagedBy: 'CDK',
  },
});

// Production environment
new HargineerStack(app, 'HargineerProdStack', {
  env: {
    account: process.env.CDK_DEFAULT_ACCOUNT,
    region: process.env.CDK_DEFAULT_REGION || 'us-east-1',
  },
  environmentName: 'prod',
  tags: {
    Environment: 'prod',
    Project: 'Hargineer.AI',
    ManagedBy: 'CDK',
  },
});

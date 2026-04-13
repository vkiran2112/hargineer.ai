/**
 * Hargineer.AI AWS CDK Stack
 * Defines all AWS resources for the application
 * 
 * Architecture:
 * - ECS Fargate for container orchestration
 * - RDS PostgreSQL for database
 * - ElastiCache Redis for caching/pubsub
 * - Application Load Balancer for traffic distribution
 * - CloudWatch for logging and monitoring
 */

import * as cdk from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as ecs_patterns from 'aws-cdk-lib/aws-ecs-patterns';
import * as rds from 'aws-cdk-lib/aws-rds';
import * as elasticache from 'aws-cdk-lib/aws-elasticache';
import * as secretsmanager from 'aws-cdk-lib/aws-secretsmanager';
import * as logs from 'aws-cdk-lib/aws-logs';

interface HargineerStackProps extends cdk.StackProps {
  environmentName: string;
}

export class HargineerStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props: HargineerStackProps) {
    super(scope, id, props);

    const { environmentName } = props;

    // VPC - isolated network for all resources
    const vpc = new ec2.Vpc(this, 'HargineerVPC', {
      maxAzs: 2, // Multi-AZ for high availability
      natGateways: 1, // Cost optimization for dev
      subnetConfiguration: [
        {
          name: 'Public',
          subnetType: ec2.SubnetType.PUBLIC,
          cidrMask: 24,
        },
        {
          name: 'Private',
          subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS,
          cidrMask: 24,
        },
        {
          name: 'Isolated',
          subnetType: ec2.SubnetType.PRIVATE_ISOLATED,
          cidrMask: 24,
        },
      ],
    });

    // Security Groups
    const albSecurityGroup = new ec2.SecurityGroup(this, 'ALBSecurityGroup', {
      vpc,
      description: 'Security group for Application Load Balancer',
      allowAllOutbound: true,
    });
    albSecurityGroup.addIngressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(80),
      'Allow HTTP traffic'
    );
    albSecurityGroup.addIngressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(443),
      'Allow HTTPS traffic'
    );

    const ecsSecurityGroup = new ec2.SecurityGroup(this, 'ECSSecurityGroup', {
      vpc,
      description: 'Security group for ECS tasks',
      allowAllOutbound: true,
    });
    ecsSecurityGroup.addIngressRule(
      albSecurityGroup,
      ec2.Port.tcp(8000),
      'Allow traffic from ALB to backend'
    );

    const dbSecurityGroup = new ec2.SecurityGroup(this, 'DBSecurityGroup', {
      vpc,
      description: 'Security group for RDS database',
      allowAllOutbound: false,
    });
    dbSecurityGroup.addIngressRule(
      ecsSecurityGroup,
      ec2.Port.tcp(5432),
      'Allow PostgreSQL traffic from ECS'
    );

    const redisSecurityGroup = new ec2.SecurityGroup(this, 'RedisSecurityGroup', {
      vpc,
      description: 'Security group for ElastiCache Redis',
      allowAllOutbound: false,
    });
    redisSecurityGroup.addIngressRule(
      ecsSecurityGroup,
      ec2.Port.tcp(6379),
      'Allow Redis traffic from ECS'
    );

    // Database credentials secret
    const dbCredentialsSecret = new secretsmanager.Secret(this, 'DBCredentials', {
      secretName: `hargineer-${environmentName}-db-credentials`,
      generateSecretString: {
        secretStringTemplate: JSON.stringify({ username: 'hargineer' }),
        generateStringKey: 'password',
        excludePunctuation: true,
        includeSpace: false,
      },
    });

    // RDS PostgreSQL Database
    const database = new rds.DatabaseInstance(this, 'Database', {
      engine: rds.DatabaseInstanceEngine.postgres({
        version: rds.PostgresEngineVersion.VER_15_4,
      }),
      instanceType: ec2.InstanceType.of(
        ec2.InstanceClass.T3,
        environmentName === 'prod' ? ec2.InstanceSize.SMALL : ec2.InstanceSize.MICRO
      ),
      vpc,
      vpcSubnets: {
        subnetType: ec2.SubnetType.PRIVATE_ISOLATED,
      },
      securityGroups: [dbSecurityGroup],
      credentials: rds.Credentials.fromSecret(dbCredentialsSecret),
      databaseName: 'hargineer',
      allocatedStorage: environmentName === 'prod' ? 100 : 20,
      maxAllocatedStorage: environmentName === 'prod' ? 200 : 50,
      storageEncrypted: true,
      multiAz: environmentName === 'prod',
      deletionProtection: environmentName === 'prod',
      removalPolicy: environmentName === 'prod' 
        ? cdk.RemovalPolicy.RETAIN 
        : cdk.RemovalPolicy.DESTROY,
      backupRetention: environmentName === 'prod' 
        ? cdk.Duration.days(7) 
        : cdk.Duration.days(1),
    });

    // ElastiCache Redis Subnet Group
    const redisSubnetGroup = new elasticache.CfnSubnetGroup(this, 'RedisSubnetGroup', {
      description: 'Subnet group for Redis cluster',
      subnetIds: vpc.isolatedSubnets.map(subnet => subnet.subnetId),
      cacheSubnetGroupName: `hargineer-${environmentName}-redis-subnet`,
    });

    // ElastiCache Redis Cluster
    const redis = new elasticache.CfnCacheCluster(this, 'RedisCluster', {
      cacheNodeType: environmentName === 'prod' ? 'cache.t3.small' : 'cache.t3.micro',
      engine: 'redis',
      numCacheNodes: 1,
      cacheSubnetGroupName: redisSubnetGroup.cacheSubnetGroupName,
      vpcSecurityGroupIds: [redisSecurityGroup.securityGroupId],
      engineVersion: '7.0',
      port: 6379,
    });
    redis.addDependency(redisSubnetGroup);

    // ECS Cluster
    const cluster = new ecs.Cluster(this, 'Cluster', {
      vpc,
      clusterName: `hargineer-${environmentName}`,
      containerInsights: true,
    });

    // CloudWatch Log Group
    const logGroup = new logs.LogGroup(this, 'BackendLogs', {
      logGroupName: `/hargineer/${environmentName}/backend`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    // Fargate Service with ALB
    const fargateService = new ecs_patterns.ApplicationLoadBalancedFargateService(
      this,
      'BackendService',
      {
        cluster,
        serviceName: `hargineer-${environmentName}-backend`,
        taskImageOptions: {
          image: ecs.ContainerImage.fromAsset('../backend'),
          containerPort: 8000,
          environment: {
            ENVIRONMENT: environmentName,
            LOG_LEVEL: environmentName === 'prod' ? 'INFO' : 'DEBUG',
            LOG_FORMAT: 'json',
          },
          secrets: {
            DATABASE_URL: ecs.Secret.fromSecretsManager(dbCredentialsSecret),
          },
          logDriver: ecs.LogDrivers.awsLogs({
            streamPrefix: 'backend',
            logGroup,
          }),
        },
        cpu: environmentName === 'prod' ? 512 : 256,
        memoryLimitMiB: environmentName === 'prod' ? 1024 : 512,
        desiredCount: environmentName === 'prod' ? 2 : 1,
        publicLoadBalancer: true,
        securityGroups: [ecsSecurityGroup],
      }
    );

    // Health check configuration
    fargateService.targetGroup.configureHealthCheck({
      path: '/api/health/live',
      interval: cdk.Duration.seconds(30),
      timeout: cdk.Duration.seconds(5),
      healthyThresholdCount: 2,
      unhealthyThresholdCount: 3,
    });

    // Auto-scaling (production only)
    if (environmentName === 'prod') {
      const scaling = fargateService.service.autoScaleTaskCount({
        minCapacity: 2,
        maxCapacity: 10,
      });

      scaling.scaleOnCpuUtilization('CpuScaling', {
        targetUtilizationPercent: 70,
        scaleInCooldown: cdk.Duration.seconds(60),
        scaleOutCooldown: cdk.Duration.seconds(60),
      });

      scaling.scaleOnMemoryUtilization('MemoryScaling', {
        targetUtilizationPercent: 80,
        scaleInCooldown: cdk.Duration.seconds(60),
        scaleOutCooldown: cdk.Duration.seconds(60),
      });
    }

    // Outputs
    new cdk.CfnOutput(this, 'LoadBalancerDNS', {
      value: fargateService.loadBalancer.loadBalancerDnsName,
      description: 'DNS name of the load balancer',
    });

    new cdk.CfnOutput(this, 'DatabaseEndpoint', {
      value: database.dbInstanceEndpointAddress,
      description: 'RDS database endpoint',
    });

    new cdk.CfnOutput(this, 'RedisEndpoint', {
      value: redis.attrRedisEndpointAddress,
      description: 'ElastiCache Redis endpoint',
    });

    new cdk.CfnOutput(this, 'ClusterName', {
      value: cluster.clusterName,
      description: 'ECS cluster name',
    });
  }
}

import test from "node:test";
import assert from "node:assert/strict";
import * as cdk from "aws-cdk-lib";
import { Match, Template } from "aws-cdk-lib/assertions";
import { SERVICE_NAME, ServiceStack, type ServiceStackProps } from "../lib/service-stack";

const STANDARD_OUTPUTS = [
  "SiteBucketName",
  "DistributionId",
  "LambdaFunctionName",
  "EcrRepositoryUri",
  "CloudFrontUrl",
  "HttpApiEndpoint",
];

function synth(extra: Partial<ServiceStackProps> = {}): Template {
  const app = new cdk.App();
  const stack = new ServiceStack(app, "ProjectTemplateStack", {
    env: { account: "111122223333", region: "us-east-1" },
    ssmParameterPrefix: `/${SERVICE_NAME}/prod/`,
    ...extra,
  });
  return Template.fromStack(stack);
}

test("Stack synthesizes standard outputs, ARM64 container Lambda, and viewerGate by default", () => {
  const template = synth({
    domainName: "app.example.com",
    hostedZoneName: "example.com",
    hostedZoneId: "Z0000000000000EXAMPLE",
  });
  const outputs = Object.keys(template.toJSON().Outputs ?? {});
  for (const key of [...STANDARD_OUTPUTS, "DomainUrl", "SiteKeyValueStoreArn"]) {
    assert.ok(outputs.includes(key), `missing output ${key}`);
  }
  template.hasResourceProperties("AWS::Lambda::Function", {
    FunctionName: `${SERVICE_NAME}-api`,
    PackageType: "Image",
    Architectures: ["arm64"],
  });
  template.resourceCountIs("AWS::CloudFront::KeyValueStore", 1);
});

test("viewerGate can be disabled for public/multi-user services", () => {
  const template = synth({ enableViewerGate: false });
  const outputs = Object.keys(template.toJSON().Outputs ?? {});
  assert.ok(!outputs.includes("SiteKeyValueStoreArn"));
  template.resourceCountIs("AWS::CloudFront::KeyValueStore", 0);
});

test("without a custom domain, stack synthesizes without ACM or Route53", () => {
  const template = synth();
  template.resourceCountIs("AWS::CertificateManager::Certificate", 0);
  template.resourceCountIs("AWS::Route53::RecordSet", 0);
});

test("non-prod stage suffixes names and firstDeploy uses asset image", () => {
  const dev = synth({ stage: "dev", ssmParameterPrefix: `/${SERVICE_NAME}/dev`, firstDeploy: true });
  dev.hasResourceProperties("AWS::Lambda::Function", {
    FunctionName: `${SERVICE_NAME}-api-dev`,
    Environment: {
      Variables: Match.objectLike({ SSM_PARAMETER_PREFIX: `/${SERVICE_NAME}/dev/` }),
    },
  });
  const fn = Object.values(dev.findResources("AWS::Lambda::Function"))
    .map((r) => JSON.stringify(r))
    .find((r) => r.includes(`${SERVICE_NAME}-api-dev`));
  assert.ok(fn && !fn.includes(":latest"));
});
